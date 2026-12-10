"""Create and retrieve individual plant records."""

from .database import get_db


def create_plant(name, notes=None, image_reference=None):
    """Save one plant and return its stored record."""
    cleaned_name = name.strip() if isinstance(name, str) else ""
    if not cleaned_name:
        raise ValueError("Plant name is required.")

    db = get_db()
    cursor = db.execute(
        """
        INSERT INTO plants (name, notes, image_reference)
        VALUES (?, ?, ?)
        """,
        (cleaned_name, notes, image_reference),
    )
    db.commit()
    return get_plant(cursor.lastrowid)


def list_plants():
    """Return all saved plants, newest registrations first."""
    return get_db().execute(
        """
        SELECT id, name, registered_at, notes, image_reference
        FROM plants
        ORDER BY registered_at DESC, id DESC
        """
    ).fetchall()


def get_plant(plant_id):
    """Return one plant by unique ID, or None when it does not exist."""
    return get_db().execute(
        """
        SELECT id, name, registered_at, notes, image_reference
        FROM plants
        WHERE id = ?
        """,
        (plant_id,),
    ).fetchone()
