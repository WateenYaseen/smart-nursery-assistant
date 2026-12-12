"""Create and retrieve individual plant records."""

from .database import get_db


def create_plant(name, notes=None, image_reference=None):
    """Save one plant and return its stored record."""
    cleaned_name = name.strip() if isinstance(name, str) else ""
    if not cleaned_name:
        raise ValueError("Plant name is required.")

    db = get_db()
    try:
        cursor = db.execute(
            """
            INSERT INTO plants (name, notes, image_reference)
            VALUES (?, ?, ?)
            """,
            (cleaned_name, notes, image_reference),
        )
        plant = get_plant(cursor.lastrowid)
        db.commit()
        return plant
    except Exception:
        db.rollback()
        raise


def list_plants():
    """Return all saved plants, newest registrations first."""
    return get_db().execute(
        """
        SELECT p.id, p.name, p.registered_at, p.notes, p.image_reference,
               (SELECT COUNT(*) FROM inspections i WHERE i.plant_id = p.id)
                   AS inspection_count,
               (SELECT COUNT(*) FROM care_actions c WHERE c.plant_id = p.id)
                   AS care_action_count
        FROM plants p
        ORDER BY p.registered_at DESC, p.id DESC
        """
    ).fetchall()


def get_plant(plant_id):
    """Return one plant by unique ID, or None when it does not exist."""
    return get_db().execute(
        """
        SELECT p.id, p.name, p.registered_at, p.notes, p.image_reference,
               (SELECT COUNT(*) FROM inspections i WHERE i.plant_id = p.id)
                   AS inspection_count,
               (SELECT COUNT(*) FROM care_actions c WHERE c.plant_id = p.id)
                   AS care_action_count
        FROM plants p
        WHERE p.id = ?
        """,
        (plant_id,),
    ).fetchone()


def get_dashboard_summary():
    """Return dashboard counts and recent events using persisted records only."""
    db = get_db()
    counts = db.execute(
        """SELECT
               (SELECT COUNT(*) FROM plants) AS plant_count,
               (SELECT COUNT(*) FROM inspections) AS inspection_count,
               (SELECT COUNT(*) FROM care_actions) AS care_action_count"""
    ).fetchone()
    plants = db.execute(
        """SELECT p.id, p.name, p.registered_at, p.notes, p.image_reference,
                  (SELECT COUNT(*) FROM inspections i WHERE i.plant_id = p.id)
                      AS inspection_count,
                  (SELECT COUNT(*) FROM care_actions c WHERE c.plant_id = p.id)
                      AS care_action_count
           FROM plants p ORDER BY p.registered_at DESC, p.id DESC LIMIT 2"""
    ).fetchall()
    activity = db.execute(
        """SELECT event_type, occurred_at, plant_id, plant_name FROM (
               SELECT 'plant' AS event_type, registered_at AS occurred_at,
                      id AS plant_id, name AS plant_name FROM plants
               UNION ALL
               SELECT 'inspection', i.inspected_at, i.plant_id, p.name
               FROM inspections i JOIN plants p ON p.id = i.plant_id
               UNION ALL
               SELECT 'care', c.performed_at, c.plant_id, p.name
               FROM care_actions c JOIN plants p ON p.id = c.plant_id
           ) ORDER BY occurred_at DESC, event_type, plant_id DESC LIMIT 5"""
    ).fetchall()
    return {
        "counts": dict(counts),
        "plants": [dict(plant) for plant in plants],
        "activity": [dict(item) for item in activity],
    }
