"""SQLite connection and schema setup for the application."""

import os
import sqlite3

from flask import current_app, g


def get_db():
    """Return the SQLite connection for the current application context."""
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        g.db = connection
    return g.db


def close_db(error=None):
    """Close the context's connection when Flask tears it down."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    """Create the initial Plant table when it does not already exist."""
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
    db.commit()


def init_app(app):
    """Configure SQLite connection cleanup and initialize the schema."""
    database_path = app.config["DATABASE"]
    os.makedirs(os.path.dirname(os.path.abspath(database_path)), exist_ok=True)

    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()
