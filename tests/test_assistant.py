"""Tests for the persistent T09 Demo/Test assistant chat flow."""

import os
import re
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from app import create_app
from app.database import get_db
from app.inspection_store import new_submission_key, save_inspection
from app.plant_store import create_plant


class AssistantTests(unittest.TestCase):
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
            self.plant = create_plant("ريحان", notes="قرب النافذة")
            self.other_plant = create_plant("نعناع", notes="في الشرفة")

    def tearDown(self):
        self.temp_dir.cleanup()

    def _send(self, content, **extra):
        return self.client.post(
            "/assistant/messages",
            json={"content": content, **extra},
        )

    def test_empty_page_has_rtl_welcome_examples_and_loading_and_error_states(self):
        response = self.client.get("/assistant")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'dir="rtl"', response.data)
        self.assertIn(b'id="assistant-empty"', response.data)
        self.assertIn(b'data-example=', response.data)
        self.assertIn(b'id="assistant-loading"', response.data)
        self.assertIn(b'id="assistant-error"', response.data)
        self.assertIn(b'class="button assistant-new-conversation"', response.data)
        self.assertIn(b'href="/assistant"', response.data)
        self.assertIn(b'id="assistant-history-empty"', response.data)
        self.assertIn(b"Demo/Test", response.data)
        self.assertIn("لا يوجد نموذج أو مزود ذكاء اصطناعي".encode("utf-8"), response.data)

    def test_sending_message_persists_both_roles_under_a_unique_conversation_id(self):
        response = self._send("كيف أعتني بالنبات؟")

        self.assertEqual(response.status_code, 200)
        conversation_id = response.json["conversation_id"]
        self.assertRegex(conversation_id, re.compile(r"^[0-9a-f]{32}$"))
        self.assertEqual([message["role"] for message in response.json["messages"]],
                         ["user", "assistant"])
        self.assertEqual(response.json["messages"][0]["content"], "كيف أعتني بالنبات؟")
        self.assertIn("Demo/Test", response.json["messages"][1]["content"])
        self.assertIn("ليس", response.json["messages"][1]["content"])

        with self.app.app_context():
            db = get_db()
            conversation = db.execute(
                "SELECT id, plant_id FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
            saved_messages = db.execute(
                "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY id",
                (conversation_id,),
            ).fetchall()
        self.assertIsNotNone(conversation)
        self.assertIsNone(conversation["plant_id"])
        self.assertEqual([row["role"] for row in saved_messages], ["user", "assistant"])

    def test_plant_context_uses_only_selected_record_and_available_history(self):
        with self.app.app_context():
            save_inspection(
                self.plant["id"],
                new_submission_key(),
                image_reference=None,
            )

        response = self._send(
            "ما المعلومات المسجلة؟",
            plant_id=self.plant["id"],
        )

        self.assertEqual(response.status_code, 200)
        reply = response.json["messages"][1]["content"]
        self.assertIn(self.plant["name"], reply)
        self.assertIn(self.plant["notes"], reply)
        self.assertIn("يوجد سجل فحص محفوظ", reply)
        self.assertIn("Demo/Test", reply)
        self.assertNotIn(self.other_plant["name"], reply)

        page = self.client.get(
            "/assistant", query_string={"conversation_id": response.json["conversation_id"]}
        )
        self.assertEqual(page.status_code, 200)
        self.assertIn(self.plant["name"].encode("utf-8"), page.data)
        self.assertIn("سياق السجل المحدد".encode("utf-8"), page.data)
        self.assertIn("سجل فحص محفوظ".encode("utf-8"), page.data)

    def test_conversations_are_persistent_and_isolated(self):
        first = self._send("عنوان المحادثة الأولى", plant_id=self.plant["id"])
        first_id = first.json["conversation_id"]
        continued = self._send(
            "رسالة متابعة محفوظة",
            conversation_id=first_id,
            plant_id=self.plant["id"],
        )
        second = self._send("رسالة للمحادثة الثانية")
        second_id = second.json["conversation_id"]

        self.assertEqual(continued.json["conversation_id"], first_id)
        self.assertNotEqual(first_id, second_id)
        main_page = self.client.get("/assistant")
        self.assertEqual(main_page.status_code, 200)
        self.assertIn(f'href="/assistant?conversation_id={first_id}"'.encode(), main_page.data)
        self.assertIn("عنوان المحادثة الأولى".encode("utf-8"), main_page.data)
        self.assertIn(f'href="/assistant?conversation_id={second_id}"'.encode(), main_page.data)
        self.assertIn("محادثة عامة".encode("utf-8"), main_page.data)
        self.assertIn(f"نبتة: {self.plant['name']}".encode("utf-8"), main_page.data)

        resumed = self.client.get("/assistant", query_string={"conversation_id": first_id})
        self.assertEqual(resumed.status_code, 200)
        self.assertIn("عنوان المحادثة الأولى".encode("utf-8"), resumed.data)
        self.assertIn("رسالة متابعة محفوظة".encode("utf-8"), resumed.data)
        transcript = re.search(
            rb'<div\s+id="assistant-messages".*?</div>', resumed.data, re.DOTALL
        )
        self.assertIsNotNone(transcript)
        self.assertNotIn("رسالة للمحادثة الثانية".encode("utf-8"), transcript.group(0))

        with self.app.app_context():
            rows = get_db().execute(
                "SELECT COUNT(*) AS count FROM conversations"
            ).fetchone()
        self.assertEqual(rows["count"], 2)

    def test_plant_details_lists_only_its_conversations_and_reuses_the_same_ids(self):
        first = self._send("المحادثة الأولى للنبتة", plant_id=self.plant["id"])
        second = self._send("المحادثة الثانية للنبتة", plant_id=self.plant["id"])
        general = self._send("محادثة عامة مستقلة")
        other_plant_chat = self._send(
            "محادثة النبتة الأخرى", plant_id=self.other_plant["id"]
        )

        details = self.client.get(f"/plants/{self.plant['id']}")
        self.assertEqual(details.status_code, 200)
        self.assertIn("محادثات المساعد لهذه النبتة".encode("utf-8"), details.data)
        self.assertIn(
            f'href="/assistant?conversation_id={first.json["conversation_id"]}"'.encode(),
            details.data,
        )
        self.assertIn(
            f'href="/assistant?conversation_id={second.json["conversation_id"]}"'.encode(),
            details.data,
        )
        self.assertNotIn(general.json["conversation_id"].encode(), details.data)
        self.assertNotIn(other_plant_chat.json["conversation_id"].encode(), details.data)
        self.assertIn(
            f'href="/assistant?plant_id={self.plant["id"]}"'.encode(), details.data
        )

        assistant = self.client.get("/assistant")
        self.assertIn(
            f'href="/assistant?conversation_id={first.json["conversation_id"]}"'.encode(),
            assistant.data,
        )
        reopened_from_plant_history = self.client.get(
            "/assistant",
            query_string={"conversation_id": first.json["conversation_id"]},
        )
        self.assertEqual(reopened_from_plant_history.status_code, 200)
        self.assertIn("المحادثة الأولى للنبتة".encode("utf-8"), reopened_from_plant_history.data)
        with self.app.app_context():
            count = get_db().execute("SELECT COUNT(*) AS count FROM conversations").fetchone()["count"]
        self.assertEqual(count, 4)

    def test_plant_details_and_inspection_link_to_assistant_with_selected_plant(self):
        details = self.client.get(f"/plants/{self.plant['id']}")
        inspection = self.client.get(f"/plants/{self.plant['id']}/inspection")

        expected = f"/assistant?plant_id={self.plant['id']}".encode("ascii")
        self.assertIn(expected, details.data)
        self.assertIn(expected, inspection.data)
        self.assertIn("لا توجد محادثات محفوظة لهذه النبتة بعد.".encode("utf-8"), details.data)
        assistant = self.client.get(
            "/assistant", query_string={"plant_id": self.plant["id"]}
        )
        self.assertEqual(assistant.status_code, 200)
        self.assertIn(self.plant["name"].encode("utf-8"), assistant.data)

    def test_invalid_plant_and_conversation_references_are_rejected(self):
        self.assertEqual(
            self.client.get("/assistant", query_string={"plant_id": 99999}).status_code,
            404,
        )
        self.assertEqual(
            self.client.get("/assistant", query_string={"conversation_id": "invalid"}).status_code,
            404,
        )
        self.assertEqual(
            self._send("رسالة", plant_id=99999).status_code,
            404,
        )

    def test_existing_conversation_cannot_be_reassociated_with_another_plant(self):
        first = self._send("رسالة", plant_id=self.plant["id"])
        response = self._send(
            "رسالة أخرى",
            conversation_id=first.json["conversation_id"],
            plant_id=self.other_plant["id"],
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("تعذر", response.json["error"])
        with self.app.app_context():
            count = get_db().execute("SELECT COUNT(*) AS count FROM messages").fetchone()["count"]
        self.assertEqual(count, 2)

    def test_empty_or_oversized_messages_are_rejected_without_creating_conversations(self):
        self.assertEqual(self._send("   ").status_code, 400)
        self.assertEqual(self._send("x" * 2001).status_code, 400)
        with self.app.app_context():
            count = get_db().execute("SELECT COUNT(*) AS count FROM conversations").fetchone()["count"]
        self.assertEqual(count, 0)

    def test_storage_failure_returns_a_clear_retryable_error(self):
        with patch("app.send_message", side_effect=sqlite3.OperationalError):
            response = self._send("رسالة تجريبية")

        self.assertEqual(response.status_code, 503)
        self.assertIn("تعذر حفظ الرسالة", response.json["error"])

    def test_user_text_is_rendered_as_text_not_executable_markup(self):
        malicious_text = '<script>alert("x")</script>'
        sent = self._send(malicious_text)
        self.assertEqual(sent.status_code, 200)

        page = self.client.get(
            "/assistant", query_string={"conversation_id": sent.json["conversation_id"]}
        )
        self.assertIn(b"&lt;script&gt;alert(&#34;x&#34;)&lt;/script&gt;", page.data)
        self.assertNotIn(malicious_text.encode("utf-8"), page.data)


if __name__ == "__main__":
    unittest.main()
