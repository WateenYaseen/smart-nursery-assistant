"""SQLite connection and schema setup for the application."""

import os
import sqlite3

from flask import current_app, g


def get_db():
    """Return the SQLite connection for the current application context."""
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        g.db = connection
    return g.db


def close_db(error=None):
    """Close the context's connection when Flask tears it down."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    """Create the application tables when they do not already exist."""
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS plants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL CHECK (length(trim(name)) > 0),
            registered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            notes TEXT,
            image_reference TEXT
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS inspections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_id INTEGER NOT NULL REFERENCES plants(id) ON DELETE CASCADE,
            inspected_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            image_reference TEXT,
            result_json TEXT NOT NULL,
            result_source TEXT NOT NULL CHECK (result_source = 'demo_test'),
            submission_key TEXT NOT NULL UNIQUE
        )
        """
    )
    db.execute(
        "CREATE INDEX IF NOT EXISTS inspections_plant_date_idx "
        "ON inspections(plant_id, inspected_at DESC, id DESC)"
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            plant_id INTEGER REFERENCES plants(id) ON DELETE SET NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
            role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
            content TEXT NOT NULL CHECK (length(trim(content)) > 0),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    db.execute(
        "CREATE INDEX IF NOT EXISTS messages_conversation_idx "
        "ON messages(conversation_id, id)"
    )
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS care_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plant_id INTEGER NOT NULL REFERENCES plants(id) ON DELETE CASCADE,
            action_type TEXT NOT NULL CHECK (
                action_type IN ('watering', 'treatment', 'cleaning', 'other')
            ),
            details TEXT,
            performed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            submission_key TEXT NOT NULL UNIQUE
        )
        """
    )
    db.execute(
        "CREATE INDEX IF NOT EXISTS care_actions_plant_date_idx "
        "ON care_actions(plant_id, performed_at DESC, id DESC)"
    )
    db.commit()


def init_app(app):
    """Configure SQLite connection cleanup and initialize the schema."""
    database_path = app.config["DATABASE"]
    os.makedirs(os.path.dirname(os.path.abspath(database_path)), exist_ok=True)

    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
