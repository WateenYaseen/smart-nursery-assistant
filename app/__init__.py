
import os
import sqlite3
import threading
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from flask import Flask, abort, jsonify, redirect, render_template, request, send_file, url_for
from werkzeug.exceptions import RequestEntityTooLarge

from .database import init_app as init_database
from .assistant_store import (
    ConversationContextError,
    ConversationNotFoundError,
    get_conversation,
    list_conversations,
    list_messages,
    send_message,
)
from .care_store import (
    CARE_ACTION_TYPE_LABELS,
    CareActionSubmissionError,
    create_care_action,
    list_care_actions,
    new_care_action_submission_key,
)
from .image_store import (
    ImageStorageError,
    ImageUploadError,
    StagedImageChangedError,
    get_staged_inspection_reference,
    get_stored_image_path,
    has_upload,
    image_content_type,
    open_staged_inspection_image,
    remove_staged_inspection_image,
    remove_plant_image,
    save_plant_image,
    save_staged_inspection_image,
    save_inspection_image_record,
)
from .inspection_store import (
    DEMO_ASSESSMENT,
    get_inspection,
    get_inspection_by_submission_key,
    list_inspections,
    new_submission_key,
    save_inspection,
)
from .plant_store import create_plant, get_dashboard_summary, get_plant, list_plants


class _LockReleaseOnce:
    """Release a response-held plant lock once, even when cleanup is retried."""

    def __init__(self, lock):
        self._lock = lock
        self._guard = threading.Lock()
        self._released = False

    def __call__(self):
        with self._guard:
            if self._released:
                return
            self._lock.release()
            self._released = True


class _LockingFile:
    """Release the staged-image lock even if the file handle close fails."""

    def __init__(self, image_file, release_lock):
        self._image_file = image_file
        self._release_lock = release_lock

    def __getattr__(self, name):
        return getattr(self._image_file, name)

    def close(self):
        try:
            self._image_file.close()
        finally:
            self._release_lock()


def _public_image_url(reference):
    if not reference or not image_content_type(reference):
        return None
    try:
        if get_stored_image_path(reference):
            return url_for("uploaded_image", reference=reference)
    except ImageStorageError:
        return None
    return None


def _saved_inspection_image_url(plant_id, inspection):
    reference = inspection["image_reference"]
    if not reference or not image_content_type(reference):
        return None
    try:
        return (
            url_for(
                "saved_inspection_image",
                plant_id=plant_id,
                inspection_id=inspection["id"],
            )
            if get_stored_image_path(reference) else None
        )
    except ImageStorageError:
        return None


def format_registration_date(value):
    """Format the stored UTC timestamp in the Arabic Jordan-local display."""
    if not isinstance(value, str) or not value.strip():
        return "تاريخ التسجيل غير متاح"

    try:
        registered_at = datetime.strptime(value.strip(), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return "تاريخ التسجيل غير متاح"

    registered_at = registered_at.replace(tzinfo=timezone.utc).astimezone(
        ZoneInfo("Asia/Amman")
    )
    formatted = registered_at.strftime("%d/%m/%Y\u060c %H:%M")
    return formatted.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))


def format_inspection_date(value):
    """Format a stored UTC inspection timestamp in Jordan local time."""
    unavailable = "\u062a\u0627\u0631\u064a\u062e \u0627\u0644\u0641\u062d\u0635 \u063a\u064a\u0631 \u0645\u062a\u0627\u062d"
    if not isinstance(value, str) or not value.strip():
        return unavailable
    try:
        inspected_at = datetime.strptime(value.strip(), "%Y-%m-%d %H:%M:%S")
    except ValueError:
        return unavailable

    local_time = inspected_at.replace(tzinfo=timezone.utc).astimezone(
        ZoneInfo("Asia/Amman")
    )
    formatted = local_time.strftime("%d/%m/%Y\u060c %H:%M")
    digits = str.maketrans(
        "0123456789", "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
    )
    return f"{formatted.translate(digits)} \u0628\u062a\u0648\u0642\u064a\u062a \u0639\u0645\u0627\u0646"


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "nursery.db"),
        UPLOAD_FOLDER=os.path.join(app.instance_path, "uploads"),
        MAX_CONTENT_LENGTH=6 * 1024 * 1024,
    )
    if test_config is not None:
        app.config.update(test_config)

    init_database(app)

    # T02 provides navigation only; these routes are intentionally unprotected.
    @app.route("/")
    def login():
        return render_template("index.html")

    @app.route("/home")
    def home():
        return render_template("home.html")

    @app.get("/api/dashboard")
    def dashboard_data():
        try:
            summary = get_dashboard_summary()
        except sqlite3.Error:
            return jsonify(error="تعذر تحميل ملخص المشتل. يرجى المحاولة مرة أخرى."), 503

        return jsonify(
            counts=summary["counts"],
            plants=[
                {
                    **plant,
                    "registered_at_display": format_registration_date(
                        plant["registered_at"]
                    ),
                    "image_url": _public_image_url(plant["image_reference"]),
                }
                for plant in summary["plants"]
            ],
            activity=[
                {
                    **item,
                    "occurred_at_display": format_inspection_date(
                        item["occurred_at"]
                    ),
                }
                for item in summary["activity"]
            ],
        )

    @app.route("/plants")
    def my_plants():
        return render_template("my_plants.html")

    @app.route("/api/plants")
    def plants_data():
        try:
            plants = list_plants()
        except sqlite3.Error:
            return jsonify(error="تعذر تحميل النباتات. يرجى المحاولة مرة أخرى."), 503

        return jsonify(
            plants=[
                {
                    "id": plant["id"],
                    "name": plant["name"],
                    "registered_at": plant["registered_at"],
                    "registered_at_display": format_registration_date(
                        plant["registered_at"]
                    ),
                    "notes": plant["notes"],
                    "image_url": _public_image_url(plant["image_reference"]),
                    "inspection_count": plant["inspection_count"],
                    "care_action_count": plant["care_action_count"],
                }
                for plant in plants
            ]
        )

    @app.route("/assistant")
    def assistant():
        conversation_id = request.args.get("conversation_id")
        plant = None
        current_conversation_title = None
        try:
            if conversation_id:
                conversation = get_conversation(conversation_id)
                if conversation is None:
                    abort(404)
                conversation_id = conversation["id"]
                if conversation["plant_id"] is not None:
                    plant = get_plant(conversation["plant_id"])
                messages = list_messages(conversation_id)
            else:
                messages = []
                raw_plant_id = request.args.get("plant_id")
                if raw_plant_id is not None:
                    try:
                        plant_id = int(raw_plant_id)
                    except (TypeError, ValueError):
                        abort(404)
                    if plant_id < 1:
                        abort(404)
                    plant = get_plant(plant_id)
                    if plant is None:
                        abort(404)
            conversations = list_conversations()
            if conversation_id:
                current_conversation_title = next(
                    (
                        item["title"]
                        for item in conversations
                        if item["id"] == conversation_id
                    ),
                    None,
                )
        except sqlite3.Error:
            return render_template("assistant.html", retrieval_error=True), 503

        return render_template(
            "assistant.html",
            conversation_id=conversation_id,
            conversations=conversations,
            current_conversation_title=current_conversation_title,
            messages=messages,
            plant=plant,
        )

    @app.post("/assistant/messages")
    def assistant_messages():
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify(error="تعذر إرسال الرسالة. حاول مرة أخرى."), 400

        content = payload.get("content")
        conversation_id = payload.get("conversation_id") or None
        raw_plant_id = payload.get("plant_id")
        plant_id = None
        if raw_plant_id is not None:
            if isinstance(raw_plant_id, bool):
                return jsonify(error="النبتة المحددة غير صالحة."), 400
            try:
                plant_id = int(raw_plant_id)
            except (TypeError, ValueError):
                return jsonify(error="النبتة المحددة غير صالحة."), 400
            if plant_id < 1:
                return jsonify(error="النبتة المحددة غير صالحة."), 400

        try:
            if conversation_id is None and plant_id is not None:
                if get_plant(plant_id) is None:
                    return jsonify(error="النبتة المحددة غير متاحة."), 404
            saved_conversation_id, messages = send_message(
                content,
                conversation_id=conversation_id,
                plant_id=plant_id,
            )
        except ConversationNotFoundError:
            return jsonify(error="المحادثة غير متاحة. ابدأ محادثة جديدة."), 404
        except (ConversationContextError, ValueError):
            return jsonify(error="تعذر استخدام هذه المحادثة أو النبتة المحددة."), 400
        except sqlite3.Error:
            return jsonify(error="تعذر حفظ الرسالة. حاول مرة أخرى."), 503

        return jsonify(
            conversation_id=saved_conversation_id,
            messages=messages,
        )

    @app.route("/plants/add", methods=["GET", "POST"])
    def add_plant():
        if request.method == "POST":
            name = request.form.get("name", "")
            notes = request.form.get("notes", "").strip() or None
            image_reference = None
            try:
                upload = request.files.get("plant_image")
                if has_upload(upload):
                    image_reference = save_plant_image(upload)
                plant = create_plant(name, notes=notes, image_reference=image_reference)
            except ImageUploadError as upload_error:
                if image_reference:
                    remove_plant_image(image_reference)
                return render_template(
                    "add_plant.html",
                    error=str(upload_error),
                    name_value=name,
                    notes_value=request.form.get("notes", ""),
                ), 400
            except ValueError:
                if image_reference:
                    remove_plant_image(image_reference)
                return render_template(
                    "add_plant.html",
                    error="يرجى إدخال اسم النبتة.",
                    name_value=name,
                    notes_value=request.form.get("notes", ""),
                ), 400
            except (sqlite3.Error, ImageStorageError, OSError):
                if image_reference:
                    remove_plant_image(image_reference)
                return render_template(
                    "add_plant.html",
                    error="تعذر حفظ النبتة. يرجى المحاولة مرة أخرى.",
                    name_value=name,
                    notes_value=request.form.get("notes", ""),
                ), 500
            return redirect(
                url_for("plant_details", plant_id=plant["id"], created=1)
            )

        return render_template("add_plant.html", name_value="", notes_value="", error=None)

    @app.route("/plants/<int:plant_id>", methods=["GET", "POST"])
    def plant_details(plant_id):
        try:
            plant = get_plant(plant_id)
        except sqlite3.Error:
            return render_template(
                "plant_details.html",
                retrieval_error=True,
                plant_id=plant_id,
            ), 503

        if plant is None:
            abort(404)
        care_action_error = None
        care_action_status = 200
        care_action_type_value = ""
        care_action_details_value = ""
        care_action_submission_key = new_care_action_submission_key()
        if request.method == "POST":
            care_action_type_value = request.form.get("action_type", "")
            care_action_details_value = request.form.get("details", "")
            submitted_key = request.form.get("submission_key", "")
            try:
                create_care_action(
                    plant_id,
                    care_action_type_value,
                    care_action_details_value,
                    submitted_key,
                )
            except CareActionSubmissionError:
                care_action_error = "انتهت صلاحية النموذج أو أُرسل من قبل. أعد تحميل الصفحة قبل المحاولة مرة أخرى."
                care_action_status = 409
                care_action_submission_key = new_care_action_submission_key()
            except ValueError:
                care_action_error = "يرجى اختيار نوع عناية صالح. أعد تحميل الصفحة إذا انتهت صلاحية النموذج."
                care_action_status = 400
                care_action_submission_key = new_care_action_submission_key()
            except sqlite3.Error:
                care_action_error = "تعذر حفظ إجراء العناية. حاول مرة أخرى."
                care_action_status = 503
                care_action_submission_key = new_care_action_submission_key()
            else:
                return redirect(
                    url_for("plant_details", plant_id=plant_id, care_action_saved=1)
                )
        try:
            inspections = list_inspections(plant_id)
            inspections = [
                {
                    **inspection,
                    "image_url": _saved_inspection_image_url(plant_id, inspection),
                    "inspected_at_display": format_inspection_date(
                        inspection["inspected_at"]
                    ),
                }
                for inspection in inspections
            ]
        except (sqlite3.Error, ValueError):
            return render_template(
                "plant_details.html",
                plant=plant,
                history_error=True,
                conversation_history_error=True,
                plant_id=plant_id,
                plant_created=request.args.get("created") == "1",
                registered_at_display=format_registration_date(plant["registered_at"]),
                plant_image_url=_public_image_url(plant["image_reference"]),
                care_action_error=care_action_error,
                care_action_status=care_action_status,
                care_action_type_value=care_action_type_value,
                care_action_details_value=care_action_details_value,
                care_action_submission_key=care_action_submission_key,
                care_action_type_labels=CARE_ACTION_TYPE_LABELS,
                care_history_error=True,
                care_actions=[],
            ), 503
        try:
            care_actions = [
                {
                    **care_action,
                    "performed_at_display": format_inspection_date(
                        care_action["performed_at"]
                    ),
                }
                for care_action in list_care_actions(plant_id)
            ]
        except sqlite3.Error:
            care_actions = []
            care_history_error = True
            care_action_status = 503
        else:
            care_history_error = False
        try:
            conversations = list_conversations(plant_id=plant_id)
        except sqlite3.Error:
            return render_template(
                "plant_details.html",
                plant=plant,
                inspections=inspections,
                conversation_history_error=True,
                plant_id=plant_id,
                plant_created=request.args.get("created") == "1",
                registered_at_display=format_registration_date(plant["registered_at"]),
                plant_image_url=_public_image_url(plant["image_reference"]),
                care_action_error=care_action_error,
                care_action_status=care_action_status,
                care_action_type_value=care_action_type_value,
                care_action_details_value=care_action_details_value,
                care_action_submission_key=care_action_submission_key,
                care_action_type_labels=CARE_ACTION_TYPE_LABELS,
                care_actions=care_actions,
                care_history_error=care_history_error,
            ), 503
        return render_template(
            "plant_details.html",
            plant=plant,
            plant_created=request.args.get("created") == "1",
            registered_at_display=format_registration_date(plant["registered_at"]),
            plant_image_url=_public_image_url(plant["image_reference"]),
            inspections=inspections,
            conversations=conversations,
            care_actions=care_actions,
            care_history_error=care_history_error,
            care_action_error=care_action_error,
            care_action_status=care_action_status,
            care_action_type_value=care_action_type_value,
            care_action_details_value=care_action_details_value,
            care_action_submission_key=care_action_submission_key,
            care_action_type_labels=CARE_ACTION_TYPE_LABELS,
        ), care_action_status

    @app.route("/plants/<int:plant_id>/inspection", methods=["GET", "POST"])
    def plant_inspection(plant_id):
        try:
            plant = get_plant(plant_id)
        except sqlite3.Error:
            return render_template(
                "inspection.html", retrieval_error=True, plant_id=plant_id
            ), 503
        if plant is None:
            abort(404)
        error = None
        success = request.args.get("uploaded") == "1"
        if request.method == "POST":
            try:
                upload = request.files.get("inspection_image")
                if has_upload(upload):
                    save_staged_inspection_image(upload, plant_id)
                elif not get_staged_inspection_reference(plant_id):
                    raise ImageUploadError("يرجى اختيار صورة قبل الإرسال.")
                return redirect(url_for("plant_inspection", plant_id=plant_id, uploaded=1))
            except ImageUploadError as upload_error:
                error = str(upload_error)
            except ImageStorageError:
                error = "تعذر حفظ صورة الفحص. يرجى المحاولة مرة أخرى."

        staged_reference = get_staged_inspection_reference(plant_id)
        staged_image_url = (
            url_for(
                "staged_inspection_image",
                plant_id=plant_id,
                reference=staged_reference,
            )
            if staged_reference
            else None
        )
        result_available = bool(staged_reference)
        return render_template(
            "inspection.html",
            plant=plant,
            error=error,
            success=success,
            staged_image_url=staged_image_url,
            staged_reference=staged_reference,
            staged_image_reference=staged_reference,
            result_available=result_available,
            demo_assessment=DEMO_ASSESSMENT if result_available else None,
            submission_key=new_submission_key() if result_available else None,
        )

    @app.post("/plants/<int:plant_id>/inspection/save")
    def save_plant_inspection(plant_id):
        try:
            plant = get_plant(plant_id)
        except sqlite3.Error:
            return render_template(
                "inspection.html", retrieval_error=True, plant_id=plant_id
            ), 503
        if plant is None:
            abort(404)

        submission_key = request.form.get("submission_key", "")
        expected_image_reference = request.form.get("staged_image_reference", "")
        stale_submission = False
        try:
            existing = get_inspection_by_submission_key(submission_key)
            if existing is not None:
                if existing["plant_id"] != plant_id:
                    abort(400)
                return redirect(url_for("plant_details", plant_id=plant_id, saved=1))

            def persist_record(image_reference):
                return save_inspection(
                    plant_id,
                    submission_key,
                    image_reference=image_reference,
                )

            save_inspection_image_record(
                plant_id,
                submission_key,
                expected_image_reference,
                persist_record,
            )
            return redirect(url_for("plant_details", plant_id=plant_id, saved=1))
        except StagedImageChangedError:
            stale_submission = True
            error = "\u062a\u063a\u064a\u0631\u062a \u0627\u0644\u0635\u0648\u0631\u0629 \u0627\u0644\u0645\u062d\u062f\u062f\u0629. \u0623\u0639\u062f \u062a\u062d\u0645\u064a\u0644 \u0627\u0644\u0635\u0641\u062d\u0629 \u0648\u0631\u0627\u062c\u0639 \u0627\u0644\u0635\u0648\u0631\u0629 \u0627\u0644\u062d\u0627\u0644\u064a\u0629 \u0642\u0628\u0644 \u0627\u0644\u062d\u0641\u0638."
            status_code = 409
        except (ValueError, ImageUploadError):
            error = "Ø§Ù„Ù†ØªÙŠØ¬Ø© ØºÙŠØ± Ù…ØªØ§Ø­Ø©. Ø§Ø±ÙØ¹ ØµÙˆØ±Ø© Ù„Ù„ÙØ­Øµ Ø£ÙˆÙ„Ø§Ù‹."
            status_code = 400
        except (sqlite3.Error, ImageStorageError, OSError):
            error = "ØªØ¹Ø°Ø± Ø­ÙØ¸ Ø§Ù„ÙØ­Øµ. Ø§Ù„ØµÙˆØ±Ø© Ø§Ù„Ù…Ø¤Ù‚ØªØ© Ù„Ù… ØªÙØ­Ø°ÙØ› Ø­Ø§ÙˆÙ„ Ù…Ø±Ø© Ø£Ø®Ø±Ù‰."
            status_code = 503

        staged_reference = get_staged_inspection_reference(plant_id)
        return render_template(
            "inspection.html",
            plant=plant,
            error=error,
            staged_reference=staged_reference,
            staged_image_url=(
                url_for(
                    "staged_inspection_image",
                    plant_id=plant_id,
                    reference=staged_reference,
                )
                if staged_reference else None
            ),
            result_available=bool(staged_reference),
            demo_assessment=DEMO_ASSESSMENT if staged_reference else None,
            submission_key=(new_submission_key() if stale_submission else submission_key or new_submission_key()),
            staged_image_reference=staged_reference,
        ), status_code

    @app.post("/plants/<int:plant_id>/inspection/remove-image")
    def remove_inspection_image(plant_id):
        try:
            plant = get_plant(plant_id)
        except sqlite3.Error:
            return render_template(
                "inspection.html", retrieval_error=True, plant_id=plant_id
            ), 503
        if plant is None:
            abort(404)
        try:
            remove_staged_inspection_image(plant_id)
        except ImageStorageError:
            return redirect(url_for("plant_inspection", plant_id=plant_id, remove_error=1))
        return redirect(url_for("plant_inspection", plant_id=plant_id, removed=1))

    @app.get("/uploads/<path:reference>")
    def uploaded_image(reference):
        if not reference.startswith("plants/"):
            abort(404)
        content_type = image_content_type(reference)
        if not content_type:
            abort(404)
        try:
            path = get_stored_image_path(reference)
        except ImageStorageError:
            abort(404)
        if not path:
            abort(404)
        response = send_file(path, mimetype=content_type, conditional=True, max_age=0)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @app.get("/plants/<int:plant_id>/inspections/<int:inspection_id>/image")
    def saved_inspection_image(plant_id, inspection_id):
        try:
            inspection = get_inspection(inspection_id, plant_id)
            if inspection is None or not inspection["image_reference"]:
                abort(404)
            reference = inspection["image_reference"]
            content_type = image_content_type(reference)
            path = get_stored_image_path(reference)
        except (sqlite3.Error, ImageStorageError):
            abort(404)
        if not content_type or not path:
            abort(404)
        response = send_file(path, mimetype=content_type, conditional=True, max_age=0)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @app.get("/plants/<int:plant_id>/inspection/image")
    def staged_inspection_image(plant_id):
        expected_reference = request.args.get("reference")
        if not expected_reference:
            abort(404)
        try:
            opened = open_staged_inspection_image(plant_id, expected_reference)
        except ImageStorageError:
            abort(404)
        if opened is None:
            abort(404)
        image_file, content_type, lock = opened
        release_lock = _LockReleaseOnce(lock)
        locked_file = _LockingFile(image_file, release_lock)
        try:
            response = send_file(
                locked_file,
                mimetype=content_type,
                conditional=False,
                max_age=0,
            )
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Cache-Control"] = "private, no-store"
            # Ensure WSGI closes the Response itself, so both the file handle
            # and the per-plant lock are released after streaming completes.
            response.direct_passthrough = False
            response.call_on_close(release_lock)
            return response
        except Exception:
            try:
                locked_file.close()
            except Exception:
                pass
            release_lock()
            raise

    @app.errorhandler(RequestEntityTooLarge)
    def request_too_large(error):
        if request.path.endswith("/inspection"):
            plant_id = request.view_args.get("plant_id") if request.view_args else None
            try:
                plant = get_plant(plant_id) if plant_id else None
            except sqlite3.Error:
                plant = None
            return render_template(
                "inspection.html",
                retrieval_error=plant is None,
                upload_too_large=True,
                plant_id=plant_id,
                plant=plant,
            ), 413
        request_object = request._get_current_object()
        cached_form = request_object.__dict__.get("form")
        name_value = cached_form.get("name", "") if cached_form is not None else ""
        notes_value = cached_form.get("notes", "") if cached_form is not None else ""
        return render_template(
            "add_plant.html",
            error="حجم الطلب أكبر من الحد المسموح. يجب ألا تتجاوز الصورة 5 ميغابايت.",
            name_value=name_value,
            notes_value=notes_value,
        ), 413

    @app.errorhandler(404)
    def not_found(error):
        return render_template("404.html"), 404

    return app
