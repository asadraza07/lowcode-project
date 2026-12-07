"""Database helpers for the MITS School Daily Diary app."""
import os
import sqlite3
from pathlib import Path

from flask import g

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def database_path():
    """The database file comes from the DATABASE_PATH environment variable."""
    return os.environ.get("DATABASE_PATH", "app.db")


def get_db():
    """Return one connection per request, with foreign keys switched on."""
    if "db" not in g:
        g.db = sqlite3.connect(database_path())
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the tables if they do not exist yet."""
    with sqlite3.connect(database_path()) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def init_app(app):
    app.teardown_appcontext(close_db)
    init_db()
