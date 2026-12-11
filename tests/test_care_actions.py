"""Tests for owner-confirmed care action persistence and plant history."""

import io
import os
import re
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from PIL import Image

import app as app_module
from app import create_app
from app.database import get_db
from app.plant_store import create_plant


class CareActionTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.app = create_app(
            {
                "TESTING": True,
                "DATABASE": os.path.join(self.temp_dir.name, "nursery.db"),
                "UPLOAD_FOLDER": os.path.join(self.temp_dir.name, "uploads"),
            }
        )
        self.client = self.app.test_client()
        with self.app.app_context():
            self.first = create_plant("ريحان")
            self.second = create_plant("نعناع")

    def tearDown(self):
        self.temp_dir.cleanup()

    def _form_token(self, plant_id=None):
        plant_id = plant_id or self.first["id"]
        response = self.client.get(f"/plants/{plant_id}")
        self.assertEqual(response.status_code, 200)
        match = re.search(
            rb'name="submission_key" value="([0-9a-f]{32})"', response.data
        )
        self.assertIsNotNone(match)
        return match.group(1).decode("ascii")

    def _submit(self, plant_id, action_type, details, submission_key):
        return self.client.post(
            f"/plants/{plant_id}",
            data={
                "action_type": action_type,
                "details": details,
                "submission_key": submission_key,
            },
        )

    @staticmethod
    def _inspection_image():
        stream = io.BytesIO()
        image = Image.new("RGB", (8, 8), color=(30, 120, 50))
        image.save(stream, format="JPEG")
        image.close()
        stream.seek(0)
        return stream

    def test_plant_details_has_empty_care_history_and_confirmation_form(self):
        response = self.client.get(f"/plants/{self.first['id']}")

        self.assertEqual(response.status_code, 200)
        self.assertIn("لا توجد إجراءات عناية مسجلة بعد.".encode("utf-8"), response.data)
        self.assertIn(b'id="care-action-form"', response.data)
        self.assertIn(b'name="action_type"', response.data)
        self.assertIn(b'name="details"', response.data)
        self.assertIn(b"submission_key", response.data)
        self.assertIn("تم تنفيذه".encode("utf-8"), response.data)

    def test_saving_action_records_current_utc_time_and_shows_owner_confirmation(self):
        token = self._form_token()
        before_save = datetime.now(timezone.utc)
        response = self._submit(self.first["id"], "watering", "سقي التربة", token)
        self.assertEqual(response.status_code, 302)
        response.close()

        with self.app.app_context():
            row = get_db().execute(
                "SELECT * FROM care_actions WHERE submission_key = ?", (token,)
            ).fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row["plant_id"], self.first["id"])
        self.assertEqual(row["action_type"], "watering")
        self.assertEqual(row["details"], "سقي التربة")
        stored_utc = datetime.strptime(row["performed_at"], "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=timezone.utc
        )
        self.assertLessEqual(abs((stored_utc - before_save).total_seconds()), 10)

        details = self.client.get(f"/plants/{self.first['id']}?care_action_saved=1")
        self.assertEqual(details.status_code, 200)
        self.assertIn("تم تسجيل إجراء العناية".encode("utf-8"), details.data)
        self.assertIn("ريّ النبتة".encode("utf-8"), details.data)
        self.assertIn("سقي التربة".encode("utf-8"), details.data)
        self.assertNotIn("سقي التربة".encode("utf-8"), self.client.get(
            f"/plants/{self.second['id']}"
        ).data)

    def test_optional_details_and_supported_action_types_are_saved(self):
        token = self._form_token()
        response = self._submit(self.first["id"], "cleaning", "", token)
        self.assertEqual(response.status_code, 302)
        response.close()

        with self.app.app_context():
            action = get_db().execute(
                "SELECT action_type, details FROM care_actions WHERE submission_key = ?",
                (token,),
            ).fetchone()
        self.assertEqual(action["action_type"], "cleaning")
        self.assertIsNone(action["details"])

    def test_duplicate_submission_token_creates_only_one_action(self):
        token = self._form_token()
        first = self._submit(self.first["id"], "treatment", "سماد عضوي", token)
        second = self._submit(self.first["id"], "treatment", "سماد عضوي", token)

        self.assertEqual(first.status_code, 302)
        self.assertEqual(second.status_code, 302)
        with self.app.app_context():
            count = get_db().execute(
                "SELECT COUNT(*) AS count FROM care_actions WHERE plant_id = ?",
                (self.first["id"],),
            ).fetchone()["count"]
        self.assertEqual(count, 1)
        first.close()
        second.close()

    def test_reusing_submission_token_with_different_payload_is_rejected(self):
        token = self._form_token()
        first = self._submit(self.first["id"], "watering", "", token)
        self.assertEqual(first.status_code, 302)
        first.close()

        changed = self._submit(self.first["id"], "cleaning", "", token)
        self.assertEqual(changed.status_code, 409)
        self.assertIn("أُرسل من قبل".encode("utf-8"), changed.data)
        with self.app.app_context():
            count = get_db().execute("SELECT COUNT(*) AS count FROM care_actions").fetchone()["count"]
        self.assertEqual(count, 1)

    def test_invalid_type_is_rejected_without_saving_and_keeps_form_values(self):
        token = self._form_token()
        response = self._submit(self.first["id"], "recommendation", "owner note", token)

        self.assertEqual(response.status_code, 400)
        self.assertIn("نوع عناية صالح".encode("utf-8"), response.data)
        self.assertIn(b"owner note", response.data)
        with self.app.app_context():
            count = get_db().execute("SELECT COUNT(*) AS count FROM care_actions").fetchone()["count"]
        self.assertEqual(count, 0)

    def test_database_failure_has_safe_error_and_preserves_entered_details(self):
        token = self._form_token()
        with patch.object(
            app_module,
            "create_care_action",
            side_effect=sqlite3.OperationalError("private database detail"),
        ):
            response = self._submit(self.first["id"], "watering", "entered note", token)

        self.assertEqual(response.status_code, 503)
        self.assertIn("تعذر حفظ إجراء العناية".encode("utf-8"), response.data)
        self.assertIn(b"entered note", response.data)
        self.assertNotIn(b"private database detail", response.data)

    def test_details_are_rendered_as_text(self):
        token = self._form_token()
        malicious = '<script>alert("x")</script>'
        saved = self._submit(self.first["id"], "other", malicious, token)
        self.assertEqual(saved.status_code, 302)
        saved.close()

        response = self.client.get(f"/plants/{self.first['id']}")
        self.assertIn(b"&lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt;", response.data)
        self.assertNotIn(malicious.encode("utf-8"), response.data)

    def test_care_history_displays_jordan_time_without_modifying_utc_storage(self):
        token = self._form_token()
        saved = self._submit(self.first["id"], "watering", "", token)
        self.assertEqual(saved.status_code, 302)
        saved.close()
        utc_timestamp = "2021-07-15 12:00:00"
        with self.app.app_context():
            db = get_db()
            db.execute(
                "UPDATE care_actions SET performed_at = ? WHERE submission_key = ?",
                (utc_timestamp, token),
            )
            db.commit()

        response = self.client.get(f"/plants/{self.first['id']}")
        expected_local = (
            "\u0661\u0665/\u0660\u0667/\u0662\u0660\u0662\u0661\u060c "
            "\u0661\u0665:\u0660\u0660 \u0628\u062a\u0648\u0642\u064a\u062a "
            "\u0639\u0645\u0627\u0646"
        )
        self.assertIn(expected_local.encode("utf-8"), response.data)
        with self.app.app_context():
            stored = get_db().execute(
                "SELECT performed_at FROM care_actions WHERE submission_key = ?",
                (token,),
            ).fetchone()["performed_at"]
        self.assertEqual(stored, utc_timestamp)

    def test_loading_inspection_demo_recommendations_does_not_create_care_actions(self):
        uploaded = self.client.post(
            f"/plants/{self.first['id']}/inspection",
            data={"inspection_image": (self._inspection_image(), "demo.jpg")},
            content_type="multipart/form-data",
        )
        self.assertEqual(uploaded.status_code, 302)
        uploaded.close()
        response = self.client.get(f"/plants/{self.first['id']}/inspection")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Demo/Test assessment", response.data)
        self.assertIn(b"Demo recommendation example", response.data)
        with self.app.app_context():
            count = get_db().execute("SELECT COUNT(*) AS count FROM care_actions").fetchone()["count"]
        self.assertEqual(count, 0)

    def test_action_history_is_isolated_per_individual_plant(self):
        first_token = self._form_token(self.first["id"])
        second_token = self._form_token(self.second["id"])
        self._submit(self.first["id"], "watering", "first plant", first_token).close()
        self._submit(self.second["id"], "watering", "second plant", second_token).close()

        first_page = self.client.get(f"/plants/{self.first['id']}")
        second_page = self.client.get(f"/plants/{self.second['id']}")
        self.assertIn(b"first plant", first_page.data)
        self.assertNotIn(b"second plant", first_page.data)
        self.assertIn(b"second plant", second_page.data)
        self.assertNotIn(b"first plant", second_page.data)


if __name__ == "__main__":
    unittest.main()
