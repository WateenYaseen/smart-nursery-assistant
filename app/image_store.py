"""Validate and store uploaded plant and staged inspection images."""

import os
import logging
import re
import threading
import uuid
import warnings

from PIL import Image, ImageOps


MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 25_000_000
FORMATS = {"JPEG": (".jpg", "image/jpeg"), "PNG": (".png", "image/png"), "WEBP": (".webp", "image/webp")}
REFERENCE_PATTERN = re.compile(
    r"^(?:plants/[0-9a-f]{32}\.(?:jpg|png|webp)|inspections/[1-9][0-9]*/(?:[0-9a-f]{32}|records/[0-9a-f]{32})\.(?:jpg|png|webp))$"
)
_PLANT_LOCKS = {}
_PLANT_LOCKS_GUARD = threading.Lock()
_LOGGER = logging.getLogger(__name__)


class ImageUploadError(ValueError):
    """The selected upload is not an acceptable image."""


class ImageStorageError(OSError):
    """An image could not be stored or safely retrieved."""


class StagedImageChangedError(ImageUploadError):
    """The staged image no longer matches the image displayed for saving."""


def has_upload(upload):
    return upload is not None and bool(upload.filename)


def _plant_lock(plant_id):
    """Return the process-local lock used for one plant's staged image."""
    with _PLANT_LOCKS_GUARD:
        if plant_id not in _PLANT_LOCKS:
            _PLANT_LOCKS[plant_id] = threading.RLock()
        return _PLANT_LOCKS[plant_id]


def _validated_image(upload):
    if not has_upload(upload):
        raise ImageUploadError("يرجى اختيار صورة.")

    try:
        upload.stream.seek(0, os.SEEK_END)
        size = upload.stream.tell()
        upload.stream.seek(0)
    except (OSError, AttributeError):
        raise ImageUploadError("تعذر قراءة الصورة. يرجى اختيار ملف آخر.") from None
    if size > MAX_IMAGE_BYTES:
        raise ImageUploadError("يجب ألا يتجاوز حجم الصورة 5 ميغابايت.")
    if size == 0:
        raise ImageUploadError("ملف الصورة فارغ أو غير صالح.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(upload.stream) as image:
                detected = image.format
                if detected not in FORMATS:
                    raise ImageUploadError("الصيغ المدعومة هي JPEG وPNG وWebP فقط.")
                width, height = image.size
                if width <= 0 or height <= 0 or width * height > MAX_IMAGE_PIXELS:
                    raise ImageUploadError("أبعاد الصورة أكبر من الحد المسموح.")
                image.verify()

            upload.stream.seek(0)
            with Image.open(upload.stream) as image:
                if image.format != detected:
                    raise ImageUploadError("ملف الصورة غير صالح.")
                image.load()
                cleaned = ImageOps.exif_transpose(image)
                # Re-encoding without exif/iccinfo/info strips metadata supplied by the client.
                return detected, cleaned.copy()
    except ImageUploadError:
        raise
    except Exception as error:
        raise ImageUploadError("ملف الصورة غير صالح أو يتجاوز الحدود الآمنة.") from error


def _is_link_or_junction(path):
    is_junction = getattr(os.path, "isjunction", None)
    return os.path.islink(path) or (is_junction is not None and is_junction(path))


def _is_within(root, path):
    try:
        return os.path.normcase(os.path.commonpath((root, path))) == os.path.normcase(root)
    except ValueError:
        return False


def _absolute_components(path):
    """Return every component of an absolute native path, starting at its root."""
    absolute = os.path.abspath(path)
    drive, tail = os.path.splitdrive(absolute)
    anchor = drive + os.sep if drive else os.sep
    tail = tail.replace(os.altsep, os.sep) if os.altsep else tail
    components = [anchor]
    current = anchor
    for part in tail.split(os.sep):
        if part:
            current = os.path.join(current, part)
            components.append(current)
    return components


def _reject_link_components(path):
    """Reject existing symlink/junction components in an absolute path."""
    for component in _absolute_components(path):
        if os.path.lexists(component) and _is_link_or_junction(component):
            raise ImageStorageError("Image storage path contains a link.")


def _ensure_directory(path):
    """Create a directory path one component at a time, checking each step."""
    components = _absolute_components(path)
    for component in components[1:]:
        _reject_link_components(component)
        if os.path.lexists(component):
            if not os.path.isdir(component):
                raise ImageStorageError("Image storage path is not a directory.")
            continue
        try:
            os.mkdir(component)
        except FileExistsError:
            pass
        except OSError as error:
            raise ImageStorageError("تعذر إنشاء مساحة حفظ الصور.") from error
        _reject_link_components(component)
        if not os.path.isdir(component):
            raise ImageStorageError("Image storage path is not a directory.")


def _root():
    from flask import current_app

    root = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
    _reject_link_components(root)
    try:
        _ensure_directory(root)
    except OSError as error:
        raise ImageStorageError("تعذر الوصول إلى مساحة حفظ الصور.") from error
    _reject_link_components(root)
    if not os.path.isdir(root):
        raise ImageStorageError("Image storage directory is not safe.")

    resolved_root = os.path.realpath(root)
    instance_path = os.path.abspath(current_app.instance_path)
    default_upload_path = os.path.abspath(os.path.join(instance_path, "uploads"))
    if os.path.normcase(root) == os.path.normcase(default_upload_path):
        resolved_instance = os.path.realpath(instance_path)
        if not _is_within(resolved_instance, resolved_root):
            raise ImageStorageError("Image storage directory is outside the instance folder.")
    return resolved_root


def _path_for(reference, create_parent=False):
    if not isinstance(reference, str) or not REFERENCE_PATTERN.fullmatch(reference):
        raise ImageStorageError("Invalid stored image reference.")
    root = _root()
    resolved_root = root
    parts = reference.split("/")
    parent = root

    # Create/check each directory separately so no intermediate symlink or
    # Windows junction can redirect a later read, write, or deletion.
    for part in parts[:-1]:
        parent = os.path.join(parent, part)
        _reject_link_components(parent)
        if not os.path.lexists(parent) and create_parent:
            _ensure_directory(parent)
        if os.path.lexists(parent):
            if _is_link_or_junction(parent) or not os.path.isdir(parent):
                raise ImageStorageError("Image storage path is not a directory.")
        resolved_parent = os.path.realpath(parent)
        if not _is_within(resolved_root, resolved_parent):
            raise ImageStorageError("Image storage path escapes its root.")

    path = os.path.join(parent, parts[-1])
    _reject_link_components(path)
    resolved_path = os.path.realpath(path)
    if not _is_within(resolved_root, resolved_path):
        raise ImageStorageError("Image storage path escapes its root.")
    return resolved_path


def _save(upload, category, plant_id=None):
    detected, image = _validated_image(upload)
    extension, _content_type = FORMATS[detected]
    filename = f"{uuid.uuid4().hex}{extension}"
    if category == "plants":
        reference = f"plants/{filename}"
    else:
        reference = f"inspections/{int(plant_id)}/{filename}"
    path = _path_for(reference, create_parent=True)
    try:
        save_options = {}
        if detected == "JPEG":
            if image.mode not in ("RGB", "L"):
                image = image.convert("RGB")
            save_options["quality"] = 90
        elif detected == "PNG" and image.mode not in ("1", "L", "LA", "P", "RGB", "RGBA"):
            image = image.convert("RGBA")
        elif detected == "WEBP" and image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGB")
        # Recheck immediately before writing in case a directory was replaced
        # after the initial path validation.
        path = _path_for(reference)
        image.save(path, format=detected, **save_options)
    except Exception as error:
        try:
            os.remove(path)
        except OSError:
            pass
        raise ImageStorageError("تعذر حفظ الصورة. يرجى المحاولة مرة أخرى.") from error
    finally:
        image.close()
    return reference


def save_plant_image(upload):
    return _save(upload, "plants")


def save_staged_inspection_image(upload, plant_id):
    if not isinstance(plant_id, int) or plant_id < 1:
        raise ValueError("A valid plant ID is required.")
    with _plant_lock(plant_id):
        previous_references = _staged_inspection_references(plant_id)
        # _save validates and fully stores the new image before old files are removed.
        new_reference = _save(upload, "inspections", plant_id)
        for previous in previous_references:
            _remove_reference(previous)
        return new_reference


def get_staged_inspection_reference(plant_id):
    if not isinstance(plant_id, int) or plant_id < 1:
        return None
    with _plant_lock(plant_id):
        references = _staged_inspection_references(plant_id)
        if not references:
            return None
        try:
            return max(
                references,
                key=lambda reference: (
                    os.path.getmtime(_path_for(reference)), reference
                ),
            )
        except OSError as error:
            raise ImageStorageError("تعذر قراءة الصورة المحددة.") from error


def open_staged_inspection_image(plant_id, expected_reference):
    """Open the requested current staged image while holding its plant lock.

    The caller owns the returned file and lock and must release both after
    the response has finished streaming.
    """
    if not isinstance(plant_id, int) or plant_id < 1 or not expected_reference:
        return None
    lock = _plant_lock(plant_id)
    lock.acquire()
    try:
        references = _staged_inspection_references(plant_id)
        if not references:
            lock.release()
            return None
        current_reference = max(
            references,
            key=lambda item: (os.path.getmtime(_path_for(item)), item),
        )
        if expected_reference != current_reference:
            lock.release()
            return None
        reference = current_reference
        path = _path_for(reference)
        if not os.path.isfile(path):
            lock.release()
            return None
        image_file = open(path, "rb")
        content_type = image_content_type(reference)
        if content_type is None:
            image_file.close()
            raise ImageStorageError("Invalid staged image format.")
        return image_file, content_type, lock
    except Exception as error:
        lock.release()
        if isinstance(error, ImageStorageError):
            raise
        raise ImageStorageError("تعذر فتح صورة الفحص.") from error


def _staged_inspection_references(plant_id):
    directory = _path_for(f"inspections/{plant_id}/" + "0" * 32 + ".jpg")
    folder = os.path.dirname(directory)
    if not os.path.isdir(folder):
        return []
    try:
        names = [
            name for name in os.listdir(folder)
            if re.fullmatch(r"[0-9a-f]{32}\.(?:jpg|png|webp)", name)
        ]
    except OSError as error:
        raise ImageStorageError("تعذر الوصول إلى الصورة المحددة.") from error
    return [f"inspections/{plant_id}/{name}" for name in names]


def _remove_reference(reference):
    path = _path_for(reference)
    try:
        os.remove(path)
    except FileNotFoundError:
        pass
    except OSError as error:
        raise ImageStorageError("تعذر إزالة الصورة.") from error


def remove_staged_inspection_image(plant_id):
    if not isinstance(plant_id, int) or plant_id < 1:
        return
    with _plant_lock(plant_id):
        for reference in _staged_inspection_references(plant_id):
            _remove_reference(reference)


def save_inspection_image_record(
    plant_id, inspection_id, expected_staged_reference, persist_record
):
    """Copy the staged image into durable record storage and persist under its lock.

    A failed database callback removes the copy and leaves the staged image intact.
    """
    if not isinstance(plant_id, int) or plant_id < 1:
        raise ValueError("A valid plant ID is required.")
    if not isinstance(inspection_id, str) or not re.fullmatch(r"[0-9a-f]{32}", inspection_id):
        raise ValueError("A valid inspection ID is required.")

    with _plant_lock(plant_id):
        references = _staged_inspection_references(plant_id)
        if not references:
            raise StagedImageChangedError("Staged inspection image changed.")
        current_reference = max(
            references, key=lambda item: (os.path.getmtime(_path_for(item)), item)
        )
        if expected_staged_reference != current_reference:
            raise StagedImageChangedError("Staged inspection image changed.")
        source_reference = expected_staged_reference
        extension = os.path.splitext(source_reference)[1]
        record_reference = (
            f"inspections/{plant_id}/records/{inspection_id}{extension}"
        )
        source = _path_for(source_reference)
        destination = _path_for(record_reference, create_parent=True)
        created_destination = False
        try:
            # Resolve/check both paths again immediately before the filesystem operation.
            source = _path_for(source_reference)
            destination = _path_for(record_reference)
            with open(source, "rb") as staged_file:
                with open(destination, "xb") as record_file:
                    created_destination = True
                    while True:
                        chunk = staged_file.read(64 * 1024)
                        if not chunk:
                            break
                        record_file.write(chunk)
                    record_file.flush()
                    os.fsync(record_file.fileno())
            result = persist_record(record_reference)
        except Exception:
            if created_destination:
                try:
                    _remove_reference(record_reference)
                except ImageStorageError:
                    pass
            raise

        # The durable copy and database row now exist. Remove staged copies only
        # after persistence succeeds; per-plant locking prevents replacement races.
        for reference in references:
            try:
                _remove_reference(reference)
            except ImageStorageError:
                _LOGGER.warning(
                    "A staged inspection image could not be removed after its record was saved."
                )
        return result


def remove_plant_image(reference):
    if reference and reference.startswith("plants/"):
        _remove_reference(reference)


def get_stored_image_path(reference):
    path = _path_for(reference)
    if not os.path.isfile(path):
        return None
    return path


def image_content_type(reference):
    if not isinstance(reference, str):
        return None
    extension = os.path.splitext(reference)[1].lower()
    return {".jpg": "image/jpeg", ".png": "image/png", ".webp": "image/webp"}.get(extension)
