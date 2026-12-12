import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from unittest.mock import patch

import app as app_module
from app import create_app, format_registration_date
from app.care_store import create_care_action, new_care_action_submission_key
from app.inspection_store import new_submission_key, save_inspection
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
        plants_response = self.client.get("/api/plants")
        self.assertEqual(plants_response.status_code, 200)
        self.assertEqual(plants_response.json["plants"][0]["name"], "لافندر")
        self.assertEqual(plants_response.json["plants"][0]["notes"], "في الشرفة")

    def test_my_plants_page_starts_with_loading_skeleton_and_all_states(self):
        response = self.client.get("/plants")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="plants-loading"', response.data)
        self.assertIn(b"plant-skeleton", response.data)
        self.assertEqual(response.data.count(b'class="plant-card plant-skeleton"'), 4)
        self.assertIn(b'id="plants-empty"', response.data)
        self.assertIn(b'id="plants-error"', response.data)
        self.assertIn(b'id="plants-retry"', response.data)
        self.assertIn(b'id="plants-results"', response.data)
        self.assertIn("إضافة نبتة".encode(), response.data)

    def test_dashboard_summary_uses_only_saved_counts_and_recent_records(self):
        with self.app.app_context():
            first = create_plant("ريحان")
            second = create_plant("نعناع")
            save_inspection(first["id"], new_submission_key())
            create_care_action(
                first["id"], "watering", "تم السقي", new_care_action_submission_key()
            )

        response = self.client.get("/api/dashboard")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["counts"], {
            "plant_count": 2, "inspection_count": 1, "care_action_count": 1
        })
        plants = {plant["id"]: plant for plant in response.json["plants"]}
        self.assertEqual(plants[first["id"]]["inspection_count"], 1)
        self.assertEqual(plants[first["id"]]["care_action_count"], 1)
        self.assertEqual(plants[second["id"]]["inspection_count"], 0)
        self.assertEqual({item["event_type"] for item in response.json["activity"]},
                         {"plant", "inspection", "care"})

    def test_plants_api_includes_real_history_counts_for_filters(self):
        with self.app.app_context():
            first = create_plant("ريحان")
            second = create_plant("نعناع")
            save_inspection(first["id"], new_submission_key())
            create_care_action(
                second["id"], "cleaning", None, new_care_action_submission_key()
            )

        response = self.client.get("/api/plants")
        plants = {plant["name"]: plant for plant in response.json["plants"]}
        self.assertEqual(plants["ريحان"]["inspection_count"], 1)
        self.assertEqual(plants["ريحان"]["care_action_count"], 0)
        self.assertEqual(plants["نعناع"]["inspection_count"], 0)
        self.assertEqual(plants["نعناع"]["care_action_count"], 1)
        self.assertNotIn("status", plants["ريحان"])

    def test_my_plants_page_has_search_and_record_based_filters(self):
        response = self.client.get("/plants")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'id="plant-search"', response.data)
        self.assertIn(b'data-filter="inspections"', response.data)
        self.assertIn(b'data-filter="care"', response.data)

    def test_plants_endpoint_returns_individual_records_without_image_reference(self):
        with self.app.app_context():
            first = create_plant("نعناع", image_reference="javascript:alert(1)")
            second = create_plant("نعناع")

        response = self.client.get("/api/plants")

        self.assertEqual(response.status_code, 200)
        plants = response.json["plants"]
        self.assertEqual(len(plants), 2)
        self.assertEqual({plant["name"] for plant in plants}, {"نعناع"})
        self.assertEqual(len({plant["id"] for plant in plants}), 2)
        self.assertNotIn("image_reference", plants[0])
        self.assertNotIn("javascript:alert(1)", response.get_data(as_text=True))
        self.assertNotIn("inspection_date", plants[0])
        self.assertNotIn("status", plants[0])

    def test_plants_endpoint_returns_empty_list(self):
        response = self.client.get("/api/plants")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"plants": []})

    def test_plants_endpoint_reports_retrieval_error_and_can_retry(self):
        with self.app.app_context():
            plant = create_plant("ريحان")

        with patch.object(
            app_module,
            "list_plants",
            side_effect=[sqlite3.OperationalError("private database detail"), [plant]],
        ):
            first_response = self.client.get("/api/plants")
            retry_response = self.client.get("/api/plants")

        self.assertEqual(first_response.status_code, 503)
        self.assertIn("تعذر تحميل النباتات", first_response.json["error"])
        self.assertNotIn(b"private database detail", first_response.data)
        self.assertEqual(retry_response.status_code, 200)
        self.assertEqual(retry_response.json["plants"][0]["name"], "ريحان")

    def test_my_plants_javascript_fetches_retries_and_uses_safe_image_placeholder(self):
        response = self.client.get("/static/js/main.js")
        script = response.get_data(as_text=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn('fetch(apiUrl', script)
        self.assertIn('retryButton.addEventListener("click", loadPlants)', script)
        self.assertIn('showPlantsState("empty")', script)
        self.assertIn('showPlantsState("error")', script)
        self.assertIn('className = "plant-image-placeholder"', script)
        self.assertIn('plant.image_url.startsWith("/uploads/")', script)
        self.assertIn('image.addEventListener("error"', script)
        self.assertNotIn("image_reference", script)
        response.close()

    def test_add_form_has_optional_image_upload(self):
        response = self.client.get("/plants/add")

        self.assertEqual(response.status_code, 200)
        self.assertIn('id="plant-image"'.encode(), response.data)
        self.assertIn(b'type="file"', response.data)
        self.assertIn(b'name="plant_image"', response.data)
        self.assertIn(b'enctype="multipart/form-data"', response.data)
        self.assertIn(b"image/jpeg,image/png,image/webp", response.data)
        self.assertNotIn(b"disabled", response.data)

    def test_add_form_loads_duplicate_submission_guard(self):
        response = self.client.get("/plants/add")
        script_response = self.client.get("/static/js/main.js")

        self.assertIn(b'id="add-plant-form"', response.data)
        self.assertIn(b"/static/js/main.js", response.data)
        self.assertEqual(script_response.status_code, 200)
        self.assertIn(b"submissionStarted", script_response.data)
        self.assertIn("جارٍ الحفظ...".encode(), script_response.data)
        self.assertIn(b"submitButton.disabled = true", script_response.data)
        script_response.close()

    def test_successful_add_shows_confirmation_and_details_link(self):
        response = self.client.post(
            "/plants/add",
            data={"name": "أوركيد", "notes": "داخل المنزل"},
        )

        self.assertEqual(response.status_code, 302)
        details_path = response.headers["Location"]
        self.assertRegex(details_path, r"^/plants/\d+\?created=1$")
        details_response = self.client.get(details_path)
        self.assertEqual(details_response.status_code, 200)
        self.assertIn("تم حفظ النبتة بنجاح".encode(), details_response.data)
        self.assertIn("أوركيد".encode(), details_response.data)

    def test_plant_details_uses_safe_image_placeholder(self):
        with self.app.app_context():
            plant = create_plant("زهرة", image_reference="javascript:alert(1)")

        response = self.client.get(f"/plants/{plant['id']}")

        self.assertEqual(response.status_code, 200)
        self.assertIn("plant-image-placeholder".encode(), response.data)
        self.assertIn("لا تتوفر صورة للنبتة".encode(), response.data)
        self.assertNotIn(b"javascript:alert(1)", response.data)
        self.assertNotIn(b"<img", response.data)

    def test_plant_details_displays_only_selected_plant_and_available_fields(self):
        with self.app.app_context():
            other = create_plant("نبات آخر", notes="ملاحظة أخرى")
            selected = create_plant("وردة", notes="قرب النافذة")

        response = self.client.get(f"/plants/{selected['id']}")

        self.assertEqual(response.status_code, 200)
        self.assertIn("وردة".encode(), response.data)
        self.assertIn(f"<dd>{selected['id']}</dd>".encode(), response.data)
        self.assertIn(
            format_registration_date(selected["registered_at"]).encode(), response.data
        )
        self.assertIn("قرب النافذة".encode(), response.data)
        self.assertNotIn("نبات آخر".encode(), response.data)
        self.assertNotIn("ملاحظة أخرى".encode(), response.data)
        self.assertIn(
            f'href="/plants/{selected["id"]}/inspection"'.encode(), response.data
        )
        self.assertIn("لا توجد سجلات فحص متاحة بعد".encode(), response.data)
        self.assertIn("لا توجد إجراءات عناية مسجلة بعد".encode(), response.data)

    def test_plant_details_escapes_plant_name_and_notes(self):
        with self.app.app_context():
            plant = create_plant(
                "<img src=x onerror=alert(1)>", notes="<script>alert(1)</script>"
            )

        response = self.client.get(f"/plants/{plant['id']}")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"&lt;img src=x onerror=alert(1)&gt;", response.data)
        self.assertIn(b"&lt;script&gt;alert(1)&lt;/script&gt;", response.data)
        self.assertNotIn(b"<img src=x onerror=alert(1)>", response.data)
        self.assertNotIn(b"<script>alert(1)</script>", response.data)

    def test_plant_details_renders_retry_state_for_database_error(self):
        with patch.object(
            app_module,
            "get_plant",
            side_effect=sqlite3.OperationalError("private database detail"),
        ):
            response = self.client.get("/plants/123")

        self.assertEqual(response.status_code, 503)
        self.assertIn("تعذر تحميل تفاصيل النبتة".encode(), response.data)
        self.assertIn(b'href="/plants/123"', response.data)
        self.assertNotIn(b"private database detail", response.data)

    def test_blank_name_is_rejected_without_creating_a_record(self):
        response = self.client.post(
            "/plants/add",
            data={"name": "   ", "notes": "ملاحظة محفوظة"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("يرجى إدخال اسم النبتة".encode(), response.data)
        self.assertIn('value="   "'.encode(), response.data)
        self.assertIn("ملاحظة محفوظة".encode(), response.data)
        self.assertIn(
            '<button class="button" type="submit">حفظ النبتة</button>'.encode(),
            response.data,
        )
        with self.app.app_context():
            self.assertEqual(list_plants(), [])

    def test_storage_error_is_clear_and_preserves_entered_values(self):
        with patch.object(
            app_module,
            "create_plant",
            side_effect=sqlite3.OperationalError("database unavailable"),
        ):
            response = self.client.post(
                "/plants/add",
                data={"name": "نبتة تجريبية", "notes": "ملاحظة محفوظة"},
            )

        self.assertEqual(response.status_code, 500)
        self.assertIn("تعذر حفظ النبتة".encode(), response.data)
        self.assertIn('value="نبتة تجريبية"'.encode(), response.data)
        self.assertIn("ملاحظة محفوظة".encode(), response.data)
        self.assertIn(
            '<button class="button" type="submit">حفظ النبتة</button>'.encode(),
            response.data,
        )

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

    def test_plant_inspection_assistant_and_care_action_tables_are_created(self):
        with closing(sqlite3.connect(self.database_path)) as db:
            tables = db.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()

        self.assertEqual(
            [row[0] for row in tables],
            ["plants", "inspections", "conversations", "messages", "care_actions"],
        )


if __name__ == "__main__":
    unittest.main()
