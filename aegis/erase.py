"""Local-only reset. Never invoked through HTTP or automatically on upgrade."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3

from .maintenance import REQUIRED
from .storage import default_db


def clear_workspace(path):
    """Clear only recognized application tables. Leave files and backups in place."""
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA secure_delete=ON")
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN EXCLUSIVE")
            tables = {name for name, in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            if tables != {"feedback", "messages", "conversations", "practice", "workspace"}:
                raise ValueError("Unrecognized workspace. Nothing cleared.")
            expected = dict(REQUIRED, feedback={"id","message_id","category","comment","created"})
            for name, columns in expected.items():
                if {row[1] for row in db.execute(f"PRAGMA table_info({name})")} != columns:
                    raise ValueError("Unexpected columns. Nothing cleared.")
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='trigger'").fetchone():
                raise ValueError("Unexpected database trigger. Nothing cleared.")
            db.execute("DELETE FROM feedback")
            db.execute("DELETE FROM messages")
            db.execute("DELETE FROM conversations")
            db.execute("DELETE FROM practice")
            db.execute("DELETE FROM workspace")


def main():
    parser = argparse.ArgumentParser(description="Clear AEGIS learning data after closing all instances.")
    parser.add_argument("--db", type=Path, default=default_db())
    path = parser.parse_args().db.resolve()
    if not path.is_file():
        raise SystemExit("No workspace file found.")
    print("Close all AEGIS windows and servers before proceeding.")
    print("This permanently clears chats, feedback, notes, drafts, settings and progress in", path)
    print("Backups and exports are separate. This is not a forensic wipe.")
    if input("Type ERASE AEGIS to confirm: ") != "ERASE AEGIS":
        print("Cancelled.")
        return
    clear_workspace(path)
    print("Workspace cleared.")


if __name__ == "__main__":
    main()
