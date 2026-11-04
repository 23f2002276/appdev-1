"""SQLite connection lifecycle. SQL for application records lives in models."""

import sqlite3

from flask import current_app, g


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"], timeout=15)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, args=(), one=False):
    cursor = get_db().execute(sql, args)
    return cursor.fetchone() if one else cursor.fetchall()


def begin_write():
    # Lock before business rules read capacities and duplicate bookings.
    get_db().execute("BEGIN IMMEDIATE")
