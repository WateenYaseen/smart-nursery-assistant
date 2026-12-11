"""Tests for saved inspection results and plant-specific history."""

import io
import os
import re
import sqlite3
import tempfile
import unittest
from urllib.parse import parse_qs, urlparse
from unittest.mock import patch

from PIL import Image

import app as app_module
from app import create_app, format_inspection_date
from app.database import get_db
from app.image_store import (
    ImageStorageError,
    get_staged_inspection_reference,
    get_stored_image_path,
)
from app.plant_store import create_plant


def make_image():
    stream = io.BytesIO()
    image = Image.new("RGB", (12, 10), color=(20, 100, 40))
    image.save(stream, format="JPEG")
    image.close()
    stream.seek(0)
    return stream


class InspectionStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app({
            "TESTING": True,
            "DATABASE": os.path.join(self.temp_dir.name, "nursery.db"),
            "UPLOAD_FOLDER": os.path.join(self.temp_dir.name, "uploads"),
        })
        self.client = self.app.test_client()
        with self.app.app_context():
            self.first = create_plant("Plant one")
            self.second = create_plant("Plant two")

    def tearDown(self):
        self.temp_dir.cleanup()

    def _upload_and_get_submission_key(self, plant_id):
        uploaded = self.client.post(
            f"/plants/{plant_id}/inspection",
            data={"inspection_image": (make_image(), "client-name.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(uploaded.status_code, 302)
        uploaded.close()
        page = self.client.get(f"/plants/{plant_id}/inspection")
        self.assertIn(b"Demo/Test assessment", page.data)
        self.assertIn(b"not an AI prediction", page.data)
        match = re.search(rb'name="submission_key" value="([0-9a-f]{32})"', page.data)
        self.assertIsNotNone(match)
        image_match = re.search(
            rb'name="staged_image_reference" value="([^"]+)"', page.data
        )
        self.assertIsNotNone(image_match)
        page.close()
        return match.group(1).decode("ascii"), image_match.group(1).decode("ascii")

    def test_inspection_date_formats_utc_using_jordan_timezone_rules(self):
        self.assertEqual(
            format_inspection_date("2021-01-15 12:00:00"),
            "\u0661\u0665/\u0660\u0661/\u0662\u0660\u0662\u0661\u060c "
            "\u0661\u0664:\u0660\u0660 \u0628\u062a\u0648\u0642\u064a\u062a "
            "\u0639\u0645\u0627\u0646",
        )
        self.assertEqual(
            format_inspection_date("2021-07-15 12:00:00"),
            "\u0661\u0665/\u0660\u0667/\u0662\u0660\u0662\u0661\u060c "
            "\u0661\u0665:\u0660\u0660 \u0628\u062a\u0648\u0642\u064a\u062a "
            "\u0639\u0645\u0627\u0646",
        )

    def test_history_displays_local_time_without_changing_stored_utc_value(self):
        submission_key, staged_reference = self._upload_and_get_submission_key(
            self.first["id"]
        )
        saved = self.client.post(
            f"/plants/{self.first['id']}/inspection/save",
            data={"submission_key": submission_key,
                  "staged_image_reference": staged_reference},
        )
        self.assertEqual(saved.status_code, 302)
        saved.close()
        utc_timestamp = "2021-07-15 12:00:00"
        with self.app.app_context():
            db = get_db()
            db.execute(
                "UPDATE inspections SET inspected_at = ? WHERE plant_id = ?",
                (utc_timestamp, self.first["id"]),
            )
            db.commit()
            stored_timestamp = db.execute(
                "SELECT inspected_at FROM inspections WHERE plant_id = ?",
                (self.first["id"],),
            ).fetchone()["inspected_at"]

        self.assertEqual(stored_timestamp, utc_timestamp)
        response = self.client.get(f"/plants/{self.first['id']}")
        expected_local_timestamp = (
            "\u0661\u0665/\u0660\u0667/\u0662\u0660\u0662\u0661\u060c "
            "\u0661\u0665:\u0660\u0660 \u0628\u062a\u0648\u0642\u064a\u062a "
            "\u0639\u0645\u0627\u0646"
        )
        self.assertIn(
            f"<h3>\u0641\u062d\u0635 {expected_local_timestamp}</h3>".encode("utf-8"),
            response.data,
        )
        self.assertNotIn(utc_timestamp.encode("ascii"), response.data)
        response.close()

    def test_result_is_unavailable_until_a_staged_image_exists(self):
        response = self.client.get(f"/plants/{self.first['id']}/inspection")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'class="empty-state"', response.data)
        self.assertNotIn(b"submission_key", response.data)
        self.assertNotIn(b"Demo/Test assessment", response.data)

    def test_owner_can_leave_a_demo_result_unsaved(self):
        self._upload_and_get_submission_key(self.first["id"])
        with self.app.app_context():
            from app.inspection_store import list_inspections
            self.assertEqual(list_inspections(self.first["id"]), [])
            self.assertIsNotNone(get_staged_inspection_reference(self.first["id"]))

    def test_owner_save_persists_result_image_and_only_selected_plant_history(self):
        key, staged_reference = self._upload_and_get_submission_key(self.first["id"])
        staged_response = self.client.get(
            f"/plants/{self.first['id']}/inspection/image",
            query_string={"reference": staged_reference},
            buffered=False,
        )
        staged_response.close()
        with self.app.app_context():
            staged_reference = get_staged_inspection_reference(self.first["id"])
            staged_path = get_stored_image_path(staged_reference)
            self.assertTrue(os.path.isfile(staged_path))

        saved = self.client.post(
            f"/plants/{self.first['id']}/inspection/save",
            data={"submission_key": key, "staged_image_reference": staged_reference},
        )
        self.assertEqual(saved.status_code, 302)
        saved.close()
        details = self.client.get(f"/plants/{self.first['id']}")
        self.assertIn(b"Demo/Test assessment", details.data)
        self.assertIn(b"not an AI prediction", details.data)
        self.assertIn(b"inspections/", details.data)
        self.assertNotIn(b"Plant one", self.client.get(f"/plants/{self.second['id']}").data)

        with self.app.app_context():
            self.assertIsNone(get_staged_inspection_reference(self.first["id"]))
            from app.inspection_store import list_inspections
            first_history = list_inspections(self.first["id"])
            second_history = list_inspections(self.second["id"])
            self.assertEqual(len(first_history), 1)
            self.assertEqual(second_history, [])
            record = first_history[0]
            self.assertEqual(record["result_source"], "demo_test")
            self.assertIsNotNone(record["inspected_at"])
            self.assertTrue(record["image_reference"].startswith(
                f"inspections/{self.first['id']}/records/"
            ))
            stored_path = get_stored_image_path(record["image_reference"])
            self.assertTrue(os.path.isfile(stored_path))

        replacement = self.client.post(
            f"/plants/{self.first['id']}/inspection",
            data={"inspection_image": (make_image(), "replacement.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(replacement.status_code, 302)
        replacement.close()
        removed = self.client.post(f"/plants/{self.first['id']}/inspection/remove-image")
        self.assertEqual(removed.status_code, 302)
        self.assertTrue(os.path.isfile(stored_path))

        served = self.client.get(
            f"/plants/{self.first['id']}/inspections/{record['id']}/image"
        )
        self.assertEqual(served.status_code, 200)
        self.assertEqual(served.mimetype, "image/jpeg")
        self.assertEqual(served.headers["X-Content-Type-Options"], "nosniff")
        wrong_plant = self.client.get(
            f"/plants/{self.second['id']}/inspections/{record['id']}/image"
        )
        self.assertEqual(wrong_plant.status_code, 404)
        details.close()
        served.close()
        wrong_plant.close()

    def test_duplicate_save_submission_creates_one_record(self):
        key, staged_reference = self._upload_and_get_submission_key(self.first["id"])
        first = self.client.post(
            f"/plants/{self.first['id']}/inspection/save",
            data={"submission_key": key, "staged_image_reference": staged_reference},
        )
        second = self.client.post(
            f"/plants/{self.first['id']}/inspection/save",
            data={"submission_key": key, "staged_image_reference": staged_reference},
        )
        self.assertEqual(first.status_code, 302)
        self.assertEqual(second.status_code, 302)
        with self.app.app_context():
            from app.inspection_store import list_inspections
            self.assertEqual(len(list_inspections(self.first["id"])), 1)
        first.close()
        second.close()

    def test_failed_database_save_preserves_staged_image_and_creates_no_record(self):
        key, staged_reference = self._upload_and_get_submission_key(self.first["id"])
        with patch.object(
            app_module,
            "save_inspection",
            side_effect=sqlite3.OperationalError("private database detail"),
        ):
            response = self.client.post(
                f"/plants/{self.first['id']}/inspection/save",
                data={"submission_key": key, "staged_image_reference": staged_reference},
            )
        self.assertEqual(response.status_code, 503)
        self.assertIn("ØªØ¹Ø°Ø± Ø­ÙØ¸ Ø§Ù„ÙØ­Øµ".encode(), response.data)
        self.assertNotIn(b"private database detail", response.data)
        with self.app.app_context():
            self.assertIsNotNone(get_staged_inspection_reference(self.first["id"]))
            from app.inspection_store import list_inspections
            self.assertEqual(list_inspections(self.first["id"]), [])

    def test_stale_result_page_cannot_save_replacement_image(self):
        submission_key, old_reference = self._upload_and_get_submission_key(
            self.first["id"]
        )
        replacement = self.client.post(
            f"/plants/{self.first['id']}/inspection",
            data={"inspection_image": (make_image(), "new-image.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(replacement.status_code, 302)
        replacement.close()
        with self.app.app_context():
            current_reference = get_staged_inspection_reference(self.first["id"])
        self.assertNotEqual(current_reference, old_reference)

        stale_response = self.client.post(
            f"/plants/{self.first['id']}/inspection/save",
            data={
                "submission_key": submission_key,
                "staged_image_reference": old_reference,
            },
        )
        self.assertEqual(stale_response.status_code, 409)
        self.assertIn("\u0623\u0639\u062f \u062a\u062d\u0645\u064a\u0644 \u0627\u0644\u0635\u0641\u062d\u0629".encode(), stale_response.data)
        with self.app.app_context():
            from app.inspection_store import list_inspections
            self.assertEqual(list_inspections(self.first["id"]), [])
            self.assertEqual(
                get_staged_inspection_reference(self.first["id"]), current_reference
            )

    def test_preview_url_cannot_serve_replacement_after_page_was_rendered(self):
        self.client.post(
            f"/plants/{self.first['id']}/inspection",
            data={"inspection_image": (make_image(), "first.jpg")},
            content_type="multipart/form-data",
        ).close()
        rendered_page = self.client.get(f"/plants/{self.first['id']}/inspection")
        image_tag = re.search(
            rb'<img class="plant-image" src="([^"]+)"', rendered_page.data
        )
        reference_field = re.search(
            rb'name="staged_image_reference" value="([^"]+)"', rendered_page.data
        )
        self.assertIsNotNone(image_tag)
        self.assertIsNotNone(reference_field)
        old_preview_url = image_tag.group(1).decode("ascii")
        old_reference = reference_field.group(1).decode("ascii")
        self.assertEqual(
            parse_qs(urlparse(old_preview_url).query).get("reference"),
            [old_reference],
        )
        rendered_page.close()

        replacement = self.client.post(
            f"/plants/{self.first['id']}/inspection",
            data={"inspection_image": (make_image(), "replacement.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(replacement.status_code, 302)
        replacement.close()

        stale_preview = self.client.get(old_preview_url)
        self.assertEqual(stale_preview.status_code, 404)
        current_page = self.client.get(f"/plants/{self.first['id']}/inspection")
        current_tag = re.search(
            rb'<img class="plant-image" src="([^"]+)"', current_page.data
        )
        self.assertIsNotNone(current_tag)
        current_preview = self.client.get(current_tag.group(1).decode("ascii"))
        self.assertEqual(current_preview.status_code, 200)
        stale_preview.close()
        current_page.close()
        current_preview.close()

    def test_post_commit_staged_cleanup_failure_still_reports_saved_record(self):
        submission_key, staged_reference = self._upload_and_get_submission_key(
            self.first["id"]
        )
        with patch(
            "app.image_store._remove_reference",
            side_effect=ImageStorageError("simulated cleanup failure"),
        ):
            response = self.client.post(
                f"/plants/{self.first['id']}/inspection/save",
                data={
                    "submission_key": submission_key,
                    "staged_image_reference": staged_reference,
                },
            )
        self.assertEqual(response.status_code, 302)
        with self.app.app_context():
            from app.inspection_store import list_inspections
            records = list_inspections(self.first["id"])
            self.assertEqual(len(records), 1)
            self.assertTrue(os.path.isfile(get_stored_image_path(records[0]["image_reference"])))
            self.assertEqual(
                get_staged_inspection_reference(self.first["id"]), staged_reference
            )


if __name__ == "__main__":
    unittest.main()
