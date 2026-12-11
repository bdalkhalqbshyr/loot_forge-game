"""SQLite connection and transactional, versioned upgrades."""

import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().with_name("rpg.db")
SCHEMA_VERSION = 5


def get_connection(database=DATABASE_PATH):
    connection = sqlite3.connect(database, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def upgrade(connection):
    """Serialize legacy upgrades and recheck the version under the write lock."""
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise ValueError("The save was created by a newer version of LootForge.")
        for target in range(version + 1, SCHEMA_VERSION + 1):
            migration = Path(__file__).with_name(f"migrate_v{target}.sql")
            statement = ""
            for line in migration.read_text(encoding="utf-8").splitlines(keepends=True):
                statement += line
                if sqlite3.complete_statement(statement):
                    connection.execute(statement)
                    statement = ""
            if statement.strip():
                raise ValueError(f"Incomplete SQL statement in {migration.name}.")
