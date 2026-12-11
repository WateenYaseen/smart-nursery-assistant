"""SQLite persistence helpers for owner-confirmed care actions."""

import uuid

from .database import get_db


CARE_ACTION_TYPE_LABELS = {
    "watering": "ريّ النبتة",
    "treatment": "علاج أو تسميد",
    "cleaning": "تنظيف أو تقليم",
    "other": "عناية أخرى",
}


class CareActionSubmissionError(ValueError):
    """Raised when a care-action idempotency token is missing or misused."""


def new_care_action_submission_key():
    """Create a one-use token to protect a form from duplicate submissions."""
    return uuid.uuid4().hex


def _valid_submission_key(value):
    if not isinstance(value, str) or len(value) != 32:
        return False
    try:
        return uuid.UUID(hex=value).hex == value
    except ValueError:
        return False


def create_care_action(plant_id, action_type, details, submission_key):
    """Save an action the owner confirms was performed, idempotently."""
    if action_type not in CARE_ACTION_TYPE_LABELS:
        raise ValueError("Choose a valid care action type.")
    if not isinstance(details, (str, type(None))):
        raise ValueError("Action details must be text.")
    details = details.strip() if details else None
    details = details or None
    if not _valid_submission_key(submission_key):
        raise CareActionSubmissionError("Invalid care action submission key.")

    db = get_db()
    db.execute("BEGIN IMMEDIATE")
    try:
        existing = db.execute(
            """SELECT id, plant_id, action_type, details, performed_at
               FROM care_actions WHERE submission_key = ?""",
            (submission_key,),
        ).fetchone()
        if existing is not None:
            if (
                existing["plant_id"] != plant_id
                or existing["action_type"] != action_type
                or existing["details"] != details
            ):
                raise CareActionSubmissionError("This submission token was already used.")
            db.commit()
            return dict(existing)

        cursor = db.execute(
            """INSERT INTO care_actions
               (plant_id, action_type, details, submission_key)
               VALUES (?, ?, ?, ?)""",
            (plant_id, action_type, details, submission_key),
        )
        saved = db.execute(
            """SELECT id, plant_id, action_type, details, performed_at
               FROM care_actions WHERE id = ?""",
            (cursor.lastrowid,),
        ).fetchone()
        db.commit()
        return dict(saved)
    except Exception:
        db.rollback()
        raise


def list_care_actions(plant_id):
    """Return the actions recorded for one plant, newest first."""
    rows = get_db().execute(
        """SELECT id, plant_id, action_type, details, performed_at
           FROM care_actions WHERE plant_id = ?
           ORDER BY performed_at DESC, id DESC""",
        (plant_id,),
    ).fetchall()
    return [dict(row) for row in rows]
