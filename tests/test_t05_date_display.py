import os
import tempfile
import unittest

from app import create_app, format_registration_date
from app.plant_store import create_plant


class PlantRegistrationDateDisplayTests(unittest.TestCase):
    def test_format_registration_date_formats_utc_for_arabic_display(self):
        self.assertEqual(
            format_registration_date("2026-12-11 08:05:09"),
            "١١/١٢/٢٠٢٦، ٠٨:٠٥ UTC",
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


if __name__ == "__main__":
    unittest.main()
