"""SQLite connection and the versioned upgrade of the supplied data."""

import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().with_name("rpg.db")


def get_connection(database=DATABASE_PATH):
    connection = sqlite3.connect(database, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def upgrade(connection):
    """Run each schema migration in one transaction. Repeated calls are safe."""
    version = connection.execute("PRAGMA user_version").fetchone()[0]
    if version < 1:
        script = Path(__file__).with_name("migrate_v1.sql").read_text(encoding="utf-8")
        try:
            connection.executescript("BEGIN IMMEDIATE;\n" + script + "\nCOMMIT;")
        except sqlite3.Error:
            connection.rollback()
            raise
