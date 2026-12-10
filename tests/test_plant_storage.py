import os
import sqlite3
import tempfile
import unittest
from contextlib import closing

from app import create_app
from app.plant_store import create_plant, get_plant, list_plants


class PlantStorageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = os.path.join(self.temp_dir.name, "plants.db")
        self.app = create_app(
            {"TESTING": True, "DATABASE": self.database_path}
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_and_retrieve_plant(self):
        with self.app.app_context():
            plant = create_plant("ريحان", notes="قرب النافذة")
            saved = get_plant(plant["id"])

        self.assertIsNotNone(saved)
        self.assertEqual(saved["name"], "ريحان")
        self.assertEqual(saved["notes"], "قرب النافذة")
        self.assertIsNotNone(saved["registered_at"])
        self.assertIsNone(saved["image_reference"])

    def test_same_name_creates_distinct_plant_records(self):
        with self.app.app_context():
            first = create_plant("نعناع")
            second = create_plant("نعناع")
            plants = list_plants()

        self.assertNotEqual(first["id"], second["id"])
        self.assertEqual(len(plants), 2)
        self.assertEqual({plant["name"] for plant in plants}, {"نعناع"})

    def test_optional_fields_can_be_empty_or_stored(self):
        with self.app.app_context():
            empty = create_plant("صبار")
            with_reference = create_plant(
                "صبار آخر", notes="ملاحظة", image_reference="image-ref"
            )

        self.assertIsNone(empty["notes"])
        self.assertIsNone(empty["image_reference"])
        self.assertEqual(with_reference["notes"], "ملاحظة")
        self.assertEqual(with_reference["image_reference"], "image-ref")

    def test_records_persist_after_app_recreation(self):
        with self.app.app_context():
            plant = create_plant("ياسمين")

        reopened_app = create_app(
            {"TESTING": True, "DATABASE": self.database_path}
        )
        with reopened_app.app_context():
            saved = get_plant(plant["id"])

        self.assertIsNotNone(saved)
        self.assertEqual(saved["name"], "ياسمين")

    def test_add_form_creates_record_and_list_retrieves_it(self):
        response = self.client.post(
            "/plants/add",
            data={"name": "لافندر", "notes": "في الشرفة"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("لافندر".encode(), response.data)
        plants_response = self.client.get("/plants")
        self.assertIn("لافندر".encode(), plants_response.data)
        self.assertIn("في الشرفة".encode(), plants_response.data)

    def test_blank_name_is_rejected_without_creating_a_record(self):
        response = self.client.post(
            "/plants/add", data={"name": "   ", "notes": ""}
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("يرجى إدخال اسم النبتة".encode(), response.data)
        with self.app.app_context():
            self.assertEqual(list_plants(), [])

    def test_missing_plant_ids_return_arabic_404(self):
        for path in ("/plants/999", "/plants/999/inspection"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 404)
                self.assertIn("لم يتم العثور على النبتة".encode(), response.data)

    def test_inspection_route_renders_for_existing_plant(self):
        with self.app.app_context():
            plant = create_plant("ورد")

        response = self.client.get(f"/plants/{plant['id']}/inspection")

        self.assertEqual(response.status_code, 200)
        self.assertIn("ورد".encode(), response.data)
        self.assertIn(
            f'href="/plants/{plant["id"]}"'.encode(), response.data
        )

    def test_only_the_plant_table_is_created(self):
        with closing(sqlite3.connect(self.database_path)) as db:
            tables = db.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()

        self.assertEqual([row[0] for row in tables], ["plants"])


if __name__ == "__main__":
    unittest.main()
