import os
import tempfile
import unittest

from app import create_app, format_registration_date
from app.database import get_db
from app.plant_store import create_plant


class PlantRegistrationDateDisplayTests(unittest.TestCase):
    def test_format_registration_date_converts_utc_to_jordan_time(self):
        self.assertEqual(
            format_registration_date("2021-01-15 12:05:09"),
            "\u0661\u0665/\u0660\u0661/\u0662\u0660\u0662\u0661\u060c "
            "\u0661\u0664:\u0660\u0665",
        )
        self.assertEqual(
            format_registration_date("2021-07-15 12:05:09"),
            "\u0661\u0665/\u0660\u0667/\u0662\u0660\u0662\u0661\u060c "
            "\u0661\u0665:\u0660\u0665",
        )

    def test_format_registration_date_handles_invalid_or_missing_values(self):
        for value in (None, "", "not-a-date", "2026-99-80 25:61:61"):
            with self.subTest(value=value):
                self.assertEqual(
                    format_registration_date(value), "تاريخ التسجيل غير متاح"
                )

    def test_api_keeps_stored_utc_value_and_adds_display_format(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = os.path.join(directory, "plants.db")
            app = create_app({"TESTING": True, "DATABASE": database_path})
            with app.app_context():
                plant = create_plant("ريحان")

            response = app.test_client().get("/api/plants")

        self.assertEqual(response.status_code, 200)
        saved = response.json["plants"][0]
        self.assertEqual(saved["registered_at"], plant["registered_at"])
        self.assertEqual(
            saved["registered_at_display"],
            format_registration_date(plant["registered_at"]),
        )


    def test_plant_details_renders_jordan_time_and_keeps_utc_database_value(self):
        with tempfile.TemporaryDirectory() as directory:
            database_path = os.path.join(directory, "plants.db")
            app = create_app({"TESTING": True, "DATABASE": database_path})
            with app.app_context():
                plant = create_plant("\u0646\u0628\u062a\u0629")
                utc_timestamp = "2021-07-15 12:05:09"
                db = get_db()
                db.execute(
                    "UPDATE plants SET registered_at = ? WHERE id = ?",
                    (utc_timestamp, plant["id"]),
                )
                db.commit()

            response = app.test_client().get(f"/plants/{plant['id']}")
            with app.app_context():
                stored_timestamp = get_db().execute(
                    "SELECT registered_at FROM plants WHERE id = ?",
                    (plant["id"],),
                ).fetchone()["registered_at"]

        expected_display = (
            "\u0661\u0665/\u0660\u0667/\u0662\u0660\u0662\u0661\u060c "
            "\u0661\u0665:\u0660\u0665"
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(expected_display.encode("utf-8"), response.data)
        self.assertNotIn(b"15:05 UTC", response.data)
        self.assertEqual(stored_timestamp, utc_timestamp)
        response.close()


if __name__ == "__main__":
    unittest.main()
