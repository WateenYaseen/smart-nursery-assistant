"""Persistence helpers for owner-saved inspection results."""

import json
import uuid

from .database import get_db


DEMO_ASSESSMENT = {
    "label": "Demo/Test assessment — not an AI prediction or plant diagnosis.",
    "conditions": ["Demo condition example (not assessed from this image)."],
    "symptoms": ["Demo symptom example (illustrative only)."],
    "care_guidance": ["Demo care guidance example; verify plant-specific needs."],
    "recommendations": ["Demo recommendation example; no care action was recorded."],
    "uncertainty": (
        "This is test data only. No AI analysis was performed. An image cannot "
        "measure actual soil moisture, and this example is not a diagnosis."
    ),
}


def new_submission_key():
    """Return an unpredictable token to make repeated form submissions idempotent."""
    return uuid.uuid4().hex


def save_inspection(plant_id, submission_key, image_reference=None, result=None):
    """Save one inspection, returning an existing record for a repeated token."""
    if not isinstance(submission_key, str) or len(submission_key) != 32:
        raise ValueError("Invalid inspection submission key.")
    try:
        uuid.UUID(hex=submission_key)
    except ValueError:
        raise ValueError("Invalid inspection submission key.") from None

    db = get_db()
    existing = db.execute(
        "SELECT * FROM inspections WHERE submission_key = ?", (submission_key,)
    ).fetchone()
    if existing is not None:
        if existing["plant_id"] != plant_id:
            raise ValueError("Inspection submission key belongs to another plant.")
        return existing

    assessment = result or DEMO_ASSESSMENT
    try:
        cursor = db.execute(
            """INSERT INTO inspections
               (plant_id, image_reference, result_json, result_source, submission_key)
               VALUES (?, ?, ?, 'demo_test', ?)""",
            (plant_id, image_reference, json.dumps(assessment, ensure_ascii=False), submission_key),
        )
        inspection = db.execute(
            "SELECT * FROM inspections WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        db.commit()
        return inspection
    except Exception:
        db.rollback()
        raise


def get_inspection(inspection_id, plant_id):
    return get_db().execute(
        "SELECT * FROM inspections WHERE id = ? AND plant_id = ?",
        (inspection_id, plant_id),
    ).fetchone()


def get_inspection_by_submission_key(submission_key):
    return get_db().execute(
        "SELECT * FROM inspections WHERE submission_key = ?", (submission_key,)
    ).fetchone()


def list_inspections(plant_id):
    rows = get_db().execute(
        """SELECT id, plant_id, inspected_at, image_reference, result_json, result_source
           FROM inspections WHERE plant_id = ?
           ORDER BY inspected_at DESC, id DESC""",
        (plant_id,),
    ).fetchall()
    return [
        {**dict(row), "result": json.loads(row["result_json"])}
        for row in rows
    ]
