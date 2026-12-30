"""Local conversation persistence. All writes remain on the computer."""
from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import os
from uuid import uuid4
from contextlib import closing

def default_db():
    root = Path(os.environ.get("LOCALAPPDATA", Path.home() / ".local" / "share"))
    return root / "AEGIS AI" / "conversations.sqlite3"

class Store:
    def __init__(self, path=None):
        path = Path(path or default_db())
        self.path=path.resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.execute("PRAGMA trusted_schema = OFF")
        self.db.execute("PRAGMA secure_delete = ON")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS workspace (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS practice (topic TEXT PRIMARY KEY, attempts INTEGER, passed INTEGER);
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY, title TEXT NOT NULL, mode TEXT NOT NULL,
                updated TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY, message_id INTEGER NOT NULL UNIQUE,
                category TEXT NOT NULL, comment TEXT NOT NULL, created TEXT NOT NULL,
                FOREIGN KEY(message_id) REFERENCES messages(id) ON DELETE CASCADE
            );
        """)

    @staticmethod
    def now():
        return datetime.now(timezone.utc).isoformat()

    def create(self, mode):
        with self.db:
            cur = self.db.execute(
                "INSERT INTO conversations(title, mode, updated) VALUES(?,?,?)",
                ("New conversation", mode, self.now()))
            return cur.lastrowid

    def list(self):
        return [dict(r) for r in self.db.execute(
            "SELECT * FROM conversations ORDER BY updated DESC, id DESC")]

    def has_chat(self, cid):
        return (type(cid) is int and 0 < cid < 2**63 and
                self.db.execute("SELECT 1 FROM conversations WHERE id=?", (cid,)).fetchone() is not None)

    def messages(self, conversation_id):
        return [dict(r) for r in self.db.execute(
            "SELECT id AS message_id, role, content FROM messages WHERE conversation_id=? ORDER BY id",
            (conversation_id,))]

    def add(self, conversation_id, role, content):
        if role not in ("user", "assistant") or not content.strip():
            raise ValueError("Invalid message.")
        with self.db:
            if role == "user" and not self.db.execute("SELECT 1 FROM messages WHERE conversation_id=? LIMIT 1", (conversation_id,)).fetchone():
                title = " ".join(content.split())
                self.db.execute("UPDATE conversations SET title=? WHERE id=?",
                                (title[:72], conversation_id))
            cur=self.db.execute("INSERT INTO messages(conversation_id,role,content) VALUES(?,?,?)",
                            (conversation_id, role, content))
            self.db.execute("UPDATE conversations SET updated=? WHERE id=?",
                            (self.now(), conversation_id))
            return cur.lastrowid

    def delete(self, conversation_id):
        with self.db:
            self.db.execute("DELETE FROM conversations WHERE id=?", (conversation_id,))

    def close(self):
        self.db.close()

    def get(self, key, default=""):
        row = self.db.execute("SELECT value FROM workspace WHERE key=?", (key,)).fetchone()
        return row[0] if row else default

    def put(self, key, value):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO workspace(key,value) VALUES(?,?)", (key,value))

    def rename(self, conversation_id, title):
        if title.strip():
            with self.db:
                self.db.execute("UPDATE conversations SET title=? WHERE id=?",
                                (title.strip()[:72], conversation_id))

    def record(self, topic, correct):
        with self.db:
            self.db.execute("""
                INSERT INTO practice(topic, attempts, passed) VALUES(?,1,?)
                ON CONFLICT(topic) DO UPDATE SET attempts=attempts+1,
                    passed=MAX(practice.passed, excluded.passed)
            """, (topic, int(correct)))

    def progress(self):
        return {r["topic"]: dict(r) for r in self.db.execute("SELECT * FROM practice")}


    def report(self,message_id,category,comment):
        with self.db:
            self.db.execute("""INSERT INTO feedback(message_id,category,comment,created)
                VALUES(?,?,?,?) ON CONFLICT(message_id) DO UPDATE SET
                category=excluded.category,comment=excluded.comment,created=excluded.created""",
                (message_id,category,comment,self.now()))

    def reports(self):
        return [dict(r) for r in self.db.execute("""
            SELECT f.message_id, f.category, f.comment, f.created, m.conversation_id
            FROM feedback f JOIN messages m ON m.id=f.message_id ORDER BY f.created DESC
        """)]

def backup_workspace(store):
    """Create a unique full SQLite snapshot, never overwrite an existing file."""
    folder=store.path.parent/"backups"
    folder.mkdir(exist_ok=True)
    target=folder/("aegis-"+datetime.now().strftime("%Y%m%d-%H%M%S")+"-"+uuid4().hex[:8]+".sqlite3")
    with closing(sqlite3.connect(target)) as dst:
        store.db.backup(dst)
    return target
