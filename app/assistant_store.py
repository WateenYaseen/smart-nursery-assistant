"""Persistent conversation storage and clearly labeled T09 demo responses."""

import uuid

from .database import get_db


MAX_MESSAGE_LENGTH = 2000


class ConversationNotFoundError(ValueError):
    """Raised when a requested conversation does not exist."""


class ConversationContextError(ValueError):
    """Raised when a request tries to change a conversation's plant context."""


def is_conversation_id(value):
    if not isinstance(value, str) or len(value) != 32:
        return False
    try:
        return uuid.UUID(hex=value).hex == value
    except ValueError:
        return False


def get_conversation(conversation_id):
    if not is_conversation_id(conversation_id):
        return None
    row = get_db().execute(
        "SELECT id, plant_id, created_at FROM conversations WHERE id = ?",
        (conversation_id,),
    ).fetchone()
    return dict(row) if row else None


def list_messages(conversation_id):
    if not is_conversation_id(conversation_id):
        return []
    rows = get_db().execute(
        """SELECT id, conversation_id, role, content, created_at
           FROM messages WHERE conversation_id = ? ORDER BY id""",
        (conversation_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def list_conversations(plant_id=None):
    """List conversations newest first, optionally limited to one plant."""
    query = """SELECT c.id, c.plant_id, c.created_at, p.name AS plant_name,
                      (SELECT content FROM messages
                       WHERE conversation_id = c.id AND role = 'user'
                       ORDER BY id LIMIT 1) AS first_message,
                      (SELECT created_at FROM messages
                       WHERE conversation_id = c.id
                       ORDER BY id DESC LIMIT 1) AS last_message_at
               FROM conversations AS c
               LEFT JOIN plants AS p ON p.id = c.plant_id"""
    params = ()
    if plant_id is not None:
        query += " WHERE c.plant_id = ?"
        params = (plant_id,)
    query += """ ORDER BY COALESCE(last_message_at, c.created_at) DESC,
                         c.created_at DESC, c.id DESC"""

    rows = get_db().execute(query, params).fetchall()
    conversations = []
    for row in rows:
        conversation = dict(row)
        title = " ".join((conversation["first_message"] or "").split())
        if not title:
            title = conversation["plant_name"] or "محادثة جديدة"
        if len(title) > 64:
            title = f"{title[:63].rstrip()}…"
        conversation["title"] = title
        conversations.append(conversation)
    return conversations


def _demo_response(db, plant_id):
    if plant_id is None:
        return (
            "هذا رد Demo/Test فقط، وليس إجابة من ذكاء اصطناعي. لا توجد بيانات نبتة "
            "مرتبطة بهذه المحادثة، ولا يتوفر مصدر معرفة موثق هنا."
        )

    plant = db.execute(
        "SELECT id, name, notes FROM plants WHERE id = ?", (plant_id,)
    ).fetchone()
    if plant is None:
        raise ConversationContextError("The selected plant is unavailable.")

    response = (
        "هذا رد Demo/Test فقط، وليس نصيحة أو إجابة من ذكاء اصطناعي. "
        f"المعلومات المسجلة للنبتة المحددة هي: {plant['name']}."
    )
    if plant["notes"]:
        response += f" ملاحظات السجل: {plant['notes']}。"

    latest_inspection = db.execute(
        """SELECT result_source FROM inspections WHERE plant_id = ?
           ORDER BY inspected_at DESC, id DESC LIMIT 1""",
        (plant_id,),
    ).fetchone()
    if latest_inspection is None:
        response += " لا يوجد سجل فحص محفوظ لهذه النبتة."
    elif latest_inspection["result_source"] == "demo_test":
        response += (
            " يوجد سجل فحص محفوظ، لكنه موسوم ببيانات Demo/Test ولا يمثل تحليلاً فعلياً."
        )
    response += " لا تتوفر في هذا الإصدار إجابة نباتية موثقة أو تحليل فعلي."
    return response


def send_message(content, conversation_id=None, plant_id=None):
    """Atomically store a user message and its non-AI demo response."""
    if not isinstance(content, str):
        raise ValueError("Message must be text.")
    content = content.strip()
    if not content or len(content) > MAX_MESSAGE_LENGTH:
        raise ValueError("Message must contain 1 to 2000 characters.")
    if conversation_id is not None and not is_conversation_id(conversation_id):
        raise ValueError("Invalid conversation identifier.")

    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        if conversation_id is None:
            conversation_id = uuid.uuid4().hex
            db.execute(
                "INSERT INTO conversations (id, plant_id) VALUES (?, ?)",
                (conversation_id, plant_id),
            )
        else:
            conversation = db.execute(
                "SELECT id, plant_id FROM conversations WHERE id = ?",
                (conversation_id,),
            ).fetchone()
            if conversation is None:
                raise ConversationNotFoundError("Conversation does not exist.")
            if plant_id is not None and conversation["plant_id"] != plant_id:
                raise ConversationContextError(
                    "Conversation belongs to a different plant context."
                )
            plant_id = conversation["plant_id"]

        db.execute(
            "INSERT INTO messages (conversation_id, role, content) VALUES (?, 'user', ?)",
            (conversation_id, content),
        )
        response = _demo_response(db, plant_id)
        db.execute(
            "INSERT INTO messages (conversation_id, role, content) "
            "VALUES (?, 'assistant', ?)",
            (conversation_id, response),
        )
        messages = list_messages(conversation_id)
        db.commit()
        return conversation_id, messages[-2:]
    except Exception:
        db.rollback()
        raise
