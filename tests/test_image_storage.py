"""Tests for secure plant-image uploads and staged inspection images."""

import io
import errno
import os
import shutil
import sqlite3
import subprocess
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from flask import request
from PIL import Image, TiffImagePlugin
from werkzeug.exceptions import RequestEntityTooLarge

import app as app_module
from app import create_app
from app.image_store import (
    ImageStorageError,
    get_staged_inspection_reference,
    get_stored_image_path,
    remove_staged_inspection_image,
)
from app.database import get_db
from app.plant_store import create_plant, list_plants


def make_image(image_format="JPEG", size=(12, 9), **save_options):
    image = Image.new("RGB", size, color=(30, 120, 50))
    stream = io.BytesIO()
    image.save(stream, format=image_format, **save_options)
    image.close()
    stream.seek(0)
    return stream


class ImageStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.upload_dir = os.path.join(self.temp_dir.name, "uploads")
        self.database_path = os.path.join(self.temp_dir.name, "plants.db")
        self.app = create_app({
            "TESTING": True,
            "DATABASE": self.database_path,
            "UPLOAD_FOLDER": self.upload_dir,
        })
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def _plant(self, name="ريحان"):
        with self.app.app_context():
            return create_plant(name)

    def _all_files(self, folder):
        return [
            os.path.join(root, name)
            for root, _dirs, files in os.walk(folder)
            for name in files
        ] if os.path.isdir(folder) else []

    def _create_directory_symlink_or_skip(self, target, link):
        try:
            os.symlink(target, link, target_is_directory=True)
        except NotImplementedError as error:
            self.skipTest(f"Directory symlinks are unsupported: {error}")
        except OSError as error:
            denied_codes = {errno.EACCES, errno.EPERM}
            unsupported_codes = {
                getattr(errno, "ENOTSUP", -1),
                getattr(errno, "EOPNOTSUPP", -1),
            }
            if getattr(error, "winerror", None) == 1314:
                self.skipTest(f"Windows denied symlink creation: {error}")
            if error.errno in denied_codes | unsupported_codes:
                self.skipTest(f"The OS denied or does not support symlink creation: {error}")
            raise

    def _create_directory_junction_or_skip(self, target, junction):
        is_junction = getattr(os.path, "isjunction", None)
        if os.name != "nt" or is_junction is None:
            self.skipTest("Windows junction creation is unsupported on this platform/runtime.")
        command_shell = shutil.which("cmd.exe")
        if command_shell is None:
            self.skipTest("cmd.exe is unavailable to create a Windows junction.")

        command = f'mklink /J "{junction}" "{target}"'
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            output = f"{result.stdout}\n{result.stderr}".casefold()
            denied = any(
                phrase in output
                for phrase in ("1314", "access is denied", "permission", "privilege")
            )
            unsupported = any(
                phrase in output
                for phrase in (
                    "local ntfs volumes are required",
                    "not supported",
                    "unsupported",
                    "invalid function",
                )
            )
            if denied or unsupported:
                self.skipTest(
                    "Windows denied or does not support junction creation: "
                    f"{result.stdout.strip()} {result.stderr.strip()}"
                )
            self.fail(
                f"Junction creation failed unexpectedly: "
                f"{result.stdout.strip()} {result.stderr.strip()}"
            )
        if not is_junction(junction):
            if os.path.isdir(junction):
                os.rmdir(junction)
            self.fail("mklink completed but the runtime did not recognize the junction.")

    def test_jpeg_png_and_webp_are_reencoded_and_stored_with_detected_extension(self):
        for image_format, extension in (("JPEG", ".jpg"), ("PNG", ".png"), ("WEBP", ".webp")):
            with self.subTest(image_format=image_format):
                stream = make_image(image_format)
                response = self.client.post(
                    "/plants/add",
                    data={
                        "name": image_format,
                        "plant_image": (stream, "client-name.txt"),
                    },
                    content_type="multipart/form-data",
                )
                self.assertEqual(response.status_code, 302)
                with self.app.app_context():
                    from app.plant_store import get_plant
                    plant = get_plant(int(response.headers["Location"].split("/")[-1].split("?")[0]))
                self.assertTrue(plant["image_reference"].startswith("plants/"))
                self.assertTrue(plant["image_reference"].endswith(extension))
                self.assertRegex(plant["image_reference"].split("/")[-1][:-len(extension)], r"^[0-9a-f]{32}$")
                with self.app.app_context():
                    stored = get_stored_image_path(plant["image_reference"])
                with Image.open(stored) as decoded:
                    decoded.load()
                    self.assertEqual(decoded.format, image_format)

    def test_optional_image_and_plant_creation_without_image(self):
        response = self.client.post("/plants/add", data={"name": "بدون صورة"})
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            from app.plant_store import get_plant
            plant = get_plant(int(response.headers["Location"].split("/")[-1].split("?")[0]))
        self.assertIsNone(plant["image_reference"])
        page = self.client.get("/plants/add")
        self.assertIn(b'enctype="multipart/form-data"', page.data)
        self.assertIn(b'name="plant_image"', page.data)
        self.assertNotIn(b"disabled", page.data)

    def test_unsupported_malformed_oversized_and_over_pixel_limit_uploads_are_rejected(self):
        bomb = io.BytesIO()
        Image.new("1", (9500, 9500), color=0).save(bomb, format="PNG")
        bomb.seek(0)
        cases = [
            (io.BytesIO(b"not an image"), "bad.png"),
            (make_image("BMP"), "unsupported.bmp"),
            (make_image("PNG", size=(5001, 5000)), "huge.png"),
            (bomb, "bomb.png"),
        ]
        for stream, filename in cases:
            with self.subTest(filename=filename):
                response = self.client.post(
                    "/plants/add",
                    data={"name": "Invalid", "plant_image": (stream, filename)},
                    content_type="multipart/form-data",
                )
                self.assertEqual(response.status_code, 400)
                self.assertIn(b"alert", response.data)
                response.close()

        boundary = b"t07-oversized-file"
        body = (
            b"--" + boundary + b"\r\n"
            b'Content-Disposition: form-data; name="name"\r\n\r\n'
            b"Invalid\r\n"
            b"--" + boundary + b"\r\n"
            b'Content-Disposition: form-data; name="plant_image"; filename="large.jpg"\r\n'
            b"Content-Type: image/jpeg\r\n\r\n"
            + b"x" * (5 * 1024 * 1024 + 1)
            + b"\r\n--" + boundary + b"--\r\n"
        )
        response = self.client.post(
            "/plants/add",
            data=body,
            content_type=f"multipart/form-data; boundary={boundary.decode()}",
        )
        self.assertEqual(response.status_code, 400)
        response.close()
        self.assertEqual(self._all_files(self.upload_dir), [])

    def test_content_format_overrides_misleading_client_extension(self):
        response = self.client.post(
            "/plants/add",
            data={"name": "Mismatch", "plant_image": (make_image("PNG"), "photo.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            from app.plant_store import get_plant
            plant_id = int(response.headers["Location"].split("/")[-1].split("?")[0])
            plant = get_plant(plant_id)
        self.assertTrue(plant["image_reference"].endswith(".png"))

    def test_failed_plant_record_creation_removes_uploaded_image(self):
        with self.app.app_context():
            get_db().execute(
                "CREATE TRIGGER reject_test_plant BEFORE INSERT ON plants "
                "BEGIN SELECT RAISE(ABORT, 'database private detail'); END"
            )
            get_db().commit()
        with self.app.app_context():
            response = self.client.post(
                "/plants/add",
                data={"name": "Cleanup", "plant_image": (make_image(), "plant.jpg")},
                content_type="multipart/form-data",
            )
        self.assertEqual(response.status_code, 500)
        self.assertNotIn(b"database private detail", response.data)
        self.assertEqual(self._all_files(self.upload_dir), [])
        with self.app.app_context():
            self.assertEqual(list_plants(), [])

    def test_invalid_plant_upload_shows_safe_validation_message(self):
        response = self.client.post(
            "/plants/add",
            data={"name": "Bad", "plant_image": (io.BytesIO(b"bad"), "bad.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"role=\"alert\"", response.data)

    def test_reencoded_image_does_not_keep_exif_metadata(self):
        exif = Image.Exif()
        exif[270] = "private location metadata"
        exif[34853] = {
            1: "N",
            2: (
                TiffImagePlugin.IFDRational(31, 1),
                TiffImagePlugin.IFDRational(57, 1),
                TiffImagePlugin.IFDRational(0, 1),
            ),
            3: "E",
            4: (
                TiffImagePlugin.IFDRational(35, 1),
                TiffImagePlugin.IFDRational(55, 1),
                TiffImagePlugin.IFDRational(0, 1),
            ),
        }
        response = self.client.post(
            "/plants/add",
            data={"name": "Metadata", "plant_image": (make_image("JPEG", exif=exif), "metadata.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            from app.plant_store import get_plant
            plant_id = int(response.headers["Location"].split("/")[-1].split("?")[0])
            path = get_stored_image_path(get_plant(plant_id)["image_reference"])
        with Image.open(path) as stored:
            self.assertNotIn(270, stored.getexif())
            self.assertNotIn(34853, stored.getexif())

    def test_flask_request_size_limit_returns_safe_413(self):
        boundary = b"t07-large-request"
        body = (
            b"--" + boundary + b"\r\n"
            b'Content-Disposition: form-data; name="name"\r\n\r\n'
            b"Oversized multipart\r\n"
            b"--" + boundary + b"\r\n"
            b'Content-Disposition: form-data; name="plant_image"; filename="large.jpg"\r\n'
            b"Content-Type: image/jpeg\r\n\r\n"
            + b"x" * (6 * 1024 * 1024)
            + b"\r\n--" + boundary + b"--\r\n"
        )
        response = self.client.post(
            "/plants/add",
            data=body,
            content_type=f"multipart/form-data; boundary={boundary.decode()}",
        )
        self.assertEqual(response.status_code, 413)
        self.assertIn("حجم الطلب أكبر من الحد المسموح".encode(), response.data)
        response.close()

    def test_413_handler_preserves_form_values_already_parsed_safely(self):
        @self.app.get("/_test/oversized-after-form-parse")
        def oversized_after_form_parse():
            request._get_current_object().__dict__["form"] = {
                "name": "Preserved plant",
                "notes": "Preserved notes",
            }
            raise RequestEntityTooLarge()

        response = self.client.get("/_test/oversized-after-form-parse")
        self.assertEqual(response.status_code, 413)
        self.assertIn(b'value="Preserved plant"', response.data)
        self.assertIn(b"Preserved notes", response.data)

    def test_staged_inspection_image_is_associated_with_selected_plant(self):
        plant = self._plant()
        other = self._plant("صبار")
        response = self.client.post(
            f"/plants/{plant['id']}/inspection",
            data={"inspection_image": (make_image("PNG"), "inspection.png")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 302)
        self.assertIn(f"/plants/{plant['id']}/inspection?uploaded=1", response.headers["Location"])
        with self.app.app_context():
            reference = get_staged_inspection_reference(plant["id"])
            self.assertIsNone(get_staged_inspection_reference(other["id"]))
        self.assertTrue(reference.startswith(f"inspections/{plant['id']}/"))
        page = self.client.get(response.headers["Location"])
        self.assertIn("تم حفظ صورة الفحص".encode(), page.data)
        self.assertIn("تحليل الصور غير متاح بعد".encode(), page.data)

    def test_new_staged_image_replaces_previous_only_after_successful_save(self):
        plant = self._plant()
        url = f"/plants/{plant['id']}/inspection"
        for fmt in ("JPEG", "WEBP"):
            response = self.client.post(
                url,
                data={"inspection_image": (make_image(fmt), f"image.{fmt.lower()}")},
                content_type="multipart/form-data",
            )
            self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            reference = get_staged_inspection_reference(plant["id"])
            self.assertTrue(reference.endswith(".webp"))
        self.assertEqual(len(self._all_files(os.path.join(self.upload_dir, "inspections", str(plant["id"])))), 1)

    def test_failed_replacement_preserves_previous_staged_image(self):
        plant = self._plant()
        url = f"/plants/{plant['id']}/inspection"
        self.client.post(
            url,
            data={"inspection_image": (make_image(), "first.jpg")},
            content_type="multipart/form-data",
        )
        with self.app.app_context():
            previous = get_staged_inspection_reference(plant["id"])
        with patch("app.image_store._save", side_effect=app_module.ImageStorageError("private")):
            response = self.client.post(
                url,
                data={"inspection_image": (make_image("PNG"), "second.png")},
                content_type="multipart/form-data",
            )
        self.assertEqual(response.status_code, 200)
        with self.app.app_context():
            self.assertEqual(get_staged_inspection_reference(plant["id"]), previous)

    def test_remove_staged_image_is_explicit_and_scoped_to_plant(self):
        plant = self._plant()
        self.client.post(
            f"/plants/{plant['id']}/inspection",
            data={"inspection_image": (make_image(), "stage.jpg")},
            content_type="multipart/form-data",
        )
        response = self.client.post(f"/plants/{plant['id']}/inspection/remove-image")
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            self.assertIsNone(get_staged_inspection_reference(plant["id"]))

    def test_two_plants_keep_independent_staged_images_when_replacing_and_removing(self):
        first = self._plant("نبتة أولى")
        second = self._plant("نبتة ثانية")
        for plant, fmt in ((first, "JPEG"), (second, "PNG")):
            response = self.client.post(
                f"/plants/{plant['id']}/inspection",
                data={"inspection_image": (make_image(fmt), f"{fmt.lower()}.img")},
                content_type="multipart/form-data",
            )
            self.assertEqual(response.status_code, 302)

        with self.app.app_context():
            first_reference = get_staged_inspection_reference(first["id"])
            second_reference = get_staged_inspection_reference(second["id"])

        replacement = self.client.post(
            f"/plants/{first['id']}/inspection",
            data={"inspection_image": (make_image("WEBP"), "replacement.img")},
            content_type="multipart/form-data",
        )
        self.assertEqual(replacement.status_code, 302)
        with self.app.app_context():
            new_first_reference = get_staged_inspection_reference(first["id"])
            self.assertEqual(get_staged_inspection_reference(second["id"]), second_reference)
            self.assertTrue(os.path.isfile(get_stored_image_path(second_reference)))
            self.assertIsNone(get_stored_image_path(first_reference))

        removed = self.client.post(f"/plants/{first['id']}/inspection/remove-image")
        self.assertEqual(removed.status_code, 302)
        with self.app.app_context():
            self.assertIsNone(get_staged_inspection_reference(first["id"]))
            self.assertEqual(get_staged_inspection_reference(second["id"]), second_reference)
            self.assertTrue(os.path.isfile(get_stored_image_path(second_reference)))
        self.assertIsNotNone(new_first_reference)

    def test_overlapping_replacements_leave_exactly_one_staged_image(self):
        plant = self._plant()
        from app import image_store

        initial = self.client.post(
            f"/plants/{plant['id']}/inspection",
            data={"inspection_image": (make_image(), "initial.jpg")},
            content_type="multipart/form-data",
        )
        initial.close()
        original_save = image_store._save
        original_lock = image_store._plant_lock
        shared_lock = original_lock(plant["id"])
        first_inside_save = threading.Event()
        allow_first_to_finish = threading.Event()
        second_lock_attempt = threading.Event()

        class ObservedLock:
            def acquire(self, *args, **kwargs):
                if threading.current_thread().name == "t07-second-upload":
                    second_lock_attempt.set()
                return shared_lock.acquire(*args, **kwargs)

            def release(self):
                return shared_lock.release()

            def __enter__(self):
                self.acquire()
                return self

            def __exit__(self, *_exc_info):
                self.release()

        observed_lock = ObservedLock()

        def monitored_save(upload, category, plant_id=None):
            if threading.current_thread().name == "t07-first-upload":
                first_inside_save.set()
                if not allow_first_to_finish.wait(timeout=5):
                    raise TimeoutError("Test did not release first staged upload.")
            return original_save(upload, category, plant_id)

        def submit(image_format):
            role = "first" if image_format == "JPEG" else "second"
            threading.current_thread().name = f"t07-{role}-upload"
            with self.app.test_client() as client:
                response = client.post(
                    f"/plants/{plant['id']}/inspection",
                    data={"inspection_image": (make_image(image_format), f"{image_format}.img")},
                    content_type="multipart/form-data",
                )
                status = response.status_code
                response.close()
                return status

        def lock_for_plant(plant_id):
            return observed_lock if plant_id == plant["id"] else original_lock(plant_id)

        with patch("app.image_store._plant_lock", side_effect=lock_for_plant), patch(
            "app.image_store._save", side_effect=monitored_save
        ):
            with ThreadPoolExecutor(max_workers=2) as pool:
                first = pool.submit(submit, "JPEG")
                self.assertTrue(first_inside_save.wait(timeout=5))
                second = pool.submit(submit, "PNG")
                self.assertTrue(second_lock_attempt.wait(timeout=5))
                self.assertFalse(second.done(), "Second upload should wait while the first holds the lock.")
                allow_first_to_finish.set()
                statuses = (first.result(timeout=10), second.result(timeout=10))

        self.assertEqual(statuses, (302, 302))
        folder = os.path.join(self.upload_dir, "inspections", str(plant["id"]))
        self.assertEqual(len(self._all_files(folder)), 1)

    def test_symlinked_upload_root_is_rejected(self):
        target = os.path.join(self.temp_dir.name, "outside-root")
        link = os.path.join(self.temp_dir.name, "uploads-link")
        os.mkdir(target)
        self._create_directory_symlink_or_skip(target, link)

        self.app.config["UPLOAD_FOLDER"] = link
        response = self.client.post(
            "/plants/add",
            data={"name": "Symlink root", "plant_image": (make_image(), "plant.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(os.listdir(target), [])
        response.close()

    def test_symlinked_ancestor_of_configured_upload_root_is_rejected(self):
        outside = os.path.join(self.temp_dir.name, "outside-parent")
        os.mkdir(outside)
        linked_parent = os.path.join(self.temp_dir.name, "linked-parent")
        self._create_directory_symlink_or_skip(outside, linked_parent)
        self.app.config["UPLOAD_FOLDER"] = os.path.join(linked_parent, "uploads")

        response = self.client.post(
            "/plants/add",
            data={"name": "Symlink ancestor", "plant_image": (make_image(), "plant.jpg")},
            content_type="multipart/form-data",
        )
        self.assertIn(response.status_code, (400, 500))
        self.assertFalse(os.path.exists(os.path.join(outside, "uploads")))
        response.close()

    def test_symlinked_intermediate_directories_block_reads_and_deletions(self):
        outside = os.path.join(self.temp_dir.name, "outside-intermediate")
        os.mkdir(outside)
        os.makedirs(self.upload_dir, exist_ok=True)
        self._create_directory_symlink_or_skip(
            outside, os.path.join(self.upload_dir, "plants")
        )
        self._create_directory_symlink_or_skip(
            outside, os.path.join(self.upload_dir, "inspections")
        )

        image_name = "a" * 32 + ".jpg"
        outside_file = os.path.join(outside, image_name)
        with open(outside_file, "wb") as stored:
            stored.write(b"outside data")
        with self.app.app_context():
            with self.assertRaises(ImageStorageError):
                get_stored_image_path(f"plants/{image_name}")
            plant = create_plant("Symlinked inspection")
            with self.assertRaises(ImageStorageError):
                remove_staged_inspection_image(plant["id"])
        self.assertEqual(self.client.get(f"/uploads/plants/{image_name}").status_code, 404)
        self.assertTrue(os.path.isfile(outside_file))

    def test_write_through_symlinked_intermediate_directory_is_rejected(self):
        outside = os.path.join(self.temp_dir.name, "outside-write")
        os.mkdir(outside)
        os.makedirs(self.upload_dir)
        self._create_directory_symlink_or_skip(
            outside, os.path.join(self.upload_dir, "plants")
        )

        response = self.client.post(
            "/plants/add",
            data={"name": "Symlink write", "plant_image": (make_image(), "plant.jpg")},
            content_type="multipart/form-data",
        )
        self.assertIn(response.status_code, (400, 500))
        self.assertEqual(os.listdir(outside), [])
        response.close()

    def test_windows_junction_in_upload_path_is_rejected(self):
        if os.name != "nt" or getattr(os.path, "isjunction", None) is None:
            self.skipTest("Windows junction checks are unavailable on this platform/runtime.")

        outside = os.path.join(self.temp_dir.name, "outside-junction")
        os.mkdir(outside)
        os.makedirs(self.upload_dir)
        junction = os.path.join(self.upload_dir, "plants")
        self._create_directory_junction_or_skip(outside, junction)
        try:
            response = self.client.post(
                "/plants/add",
                data={"name": "Junction write", "plant_image": (make_image(), "plant.jpg")},
                content_type="multipart/form-data",
            )
            self.assertIn(response.status_code, (400, 500))
            self.assertEqual(os.listdir(outside), [])
            response.close()
        finally:
            if os.path.isjunction(junction):
                os.rmdir(junction)

    def test_staged_image_serving_holds_lock_until_response_closes(self):
        plant = self._plant()
        initial = self.client.post(
            f"/plants/{plant['id']}/inspection",
            data={"inspection_image": (make_image(), "initial.jpg")},
            content_type="multipart/form-data",
        )
        initial.close()
        from app import image_store

        original_lock = image_store._plant_lock
        shared_lock = original_lock(plant["id"])
        replacement_attempted_lock = threading.Event()
        replacement_started = threading.Event()
        replacement_done = threading.Event()

        class ObservedLock:
            def acquire(self, *args, **kwargs):
                if threading.current_thread().name == "t07-serving-replacement":
                    replacement_attempted_lock.set()
                return shared_lock.acquire(*args, **kwargs)

            def release(self):
                return shared_lock.release()

            def __enter__(self):
                self.acquire()
                return self

            def __exit__(self, *_exc_info):
                self.release()

        observed_lock = ObservedLock()

        def lock_for_plant(plant_id):
            return observed_lock if plant_id == plant["id"] else original_lock(plant_id)

        def replace_image():
            threading.current_thread().name = "t07-serving-replacement"
            replacement_started.set()
            with self.app.test_client() as client:
                response = client.post(
                    f"/plants/{plant['id']}/inspection",
                    data={"inspection_image": (make_image("PNG"), "replacement.png")},
                    content_type="multipart/form-data",
                )
                status = response.status_code
                response.close()
            replacement_done.set()
            return status

        with patch("app.image_store._plant_lock", side_effect=lock_for_plant):
            with self.app.app_context():
                staged_reference = get_staged_inspection_reference(plant["id"])
            served = self.client.get(
                f"/plants/{plant['id']}/inspection/image",
                query_string={"reference": staged_reference},
                buffered=False,
            )
            self.assertEqual(served.status_code, 200)
            with ThreadPoolExecutor(max_workers=1) as pool:
                replacement = pool.submit(replace_image)
                self.assertTrue(replacement_started.wait(timeout=5))
                self.assertTrue(replacement_attempted_lock.wait(timeout=5))
                self.assertFalse(replacement_done.is_set())
                served.close()
                self.assertEqual(replacement.result(timeout=10), 302)

        with self.app.app_context():
            self.assertEqual(len(image_store._staged_inspection_references(plant["id"])), 1)

    def test_staged_image_lock_releases_when_file_close_raises(self):
        class CloseRaises(io.BytesIO):
            fail_once = True

            def close(self):
                if self.fail_once:
                    self.fail_once = False
                    raise OSError("simulated file close failure")
                super().close()

        lock = threading.RLock()
        lock.acquire()
        with patch(
            "app.open_staged_inspection_image",
            return_value=(CloseRaises(b"image bytes"), "image/jpeg", lock),
        ):
            response = self.client.get(
                "/plants/1/inspection/image",
                query_string={"reference": f"inspections/1/{'a' * 32}.jpg"},
                buffered=False,
            )
            self.assertEqual(response.status_code, 200)
            with self.assertRaisesRegex(OSError, "simulated file close failure"):
                response.close()

        lock_available = threading.Event()

        def check_lock_available():
            acquired = lock.acquire(timeout=2)
            lock_available.set()
            if acquired:
                lock.release()

        checker = threading.Thread(target=check_lock_available)
        checker.start()
        checker.join(timeout=3)
        self.assertTrue(lock_available.is_set())

    def test_inspection_requires_new_or_existing_image_and_duplicate_guard_is_present(self):
        plant = self._plant()
        response = self.client.post(f"/plants/{plant['id']}/inspection", data={})
        self.assertEqual(response.status_code, 200)
        self.assertIn("يرجى اختيار صورة قبل الإرسال".encode(), response.data)
        script_response = self.client.get("/static/js/main.js")
        script = script_response.get_data(as_text=True)
        self.assertIn("submitButton?.disabled", script)
        self.assertIn("connectImagePicker(\"inspection-image\"", script)
        script_response.close()
        response.close()

    def test_stored_images_are_served_with_fixed_type_nosniff_and_missing_is_404(self):
        response = self.client.post(
            "/plants/add",
            data={"name": "Serve", "plant_image": (make_image("WEBP"), "serve.webp")},
            content_type="multipart/form-data",
        )
        with self.app.app_context():
            from app.plant_store import get_plant
            plant_id = int(response.headers["Location"].split("/")[-1].split("?")[0])
            plant = get_plant(plant_id)
        page = self.client.get(f"/plants/{plant_id}")
        self.assertIn(f'src="/uploads/{plant["image_reference"]}"'.encode(), page.data)
        served = self.client.get(f"/uploads/{plant['image_reference']}")
        self.assertEqual(served.status_code, 200)
        self.assertEqual(served.mimetype, "image/webp")
        self.assertEqual(served.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(served.headers["Cache-Control"], "private, no-store")
        self.assertEqual(self.client.get("/uploads/../../secret.jpg").status_code, 404)
        self.assertEqual(self.client.get("/uploads/plants/" + "0" * 32 + ".jpg").status_code, 404)
        page.close()
        served.close()

    def test_plant_list_supplies_only_safe_image_url(self):
        self.client.post(
            "/plants/add",
            data={"name": "List", "plant_image": (make_image(), "list.jpg")},
            content_type="multipart/form-data",
        )
        response = self.client.get("/api/plants")
        plant = response.json["plants"][0]
        self.assertTrue(plant["image_url"].startswith("/uploads/plants/"))
        self.assertNotIn("image_reference", plant)


if __name__ == "__main__":
    unittest.main()
