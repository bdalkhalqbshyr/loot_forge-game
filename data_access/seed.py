"""Create a fresh LootForge seed database at a user-selected path."""

import argparse
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile

from data_access.connection import SCHEMA_VERSION, get_connection


def seed(destination, replace=False):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=destination.parent, suffix=".db", delete=False) as temporary:
        database = Path(temporary.name)
    try:
        base = Path(__file__).resolve().parent
        scripts = [base / "schema.sql", base / "seed.sql"]
        with closing(get_connection(database)) as connection:
            sql = "\n".join(script.read_text(encoding="utf-8") for script in scripts)
            connection.executescript(f"BEGIN;\n{sql}\nPRAGMA user_version = {SCHEMA_VERSION};\nCOMMIT;")
            integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok" or connection.execute("PRAGMA foreign_key_check").fetchone():
                raise sqlite3.IntegrityError("The seed failed its integrity check.")
        if replace:
            os.replace(database, destination)
        else:
            os.link(database, destination)
    finally:
        database.unlink(missing_ok=True)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--replace", action="store_true", help="Overwrite the selected database.")
    args = parser.parse_args()
    try:
        print(f"Seeded {seed(args.database, args.replace)}")
    except FileExistsError:
        parser.exit(1, "The destination already exists. Choose another path or pass --replace.\n")


if __name__ == "__main__":
    main()
