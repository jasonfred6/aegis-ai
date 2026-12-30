"""Regression checks for the single-user, local workspace contract."""
import sqlite3
import unittest
from contextlib import closing
from unittest.mock import patch

from aegis.access import Access
from aegis.erase import clear_workspace, main
from aegis.maintenance import restore
from aegis.storage import Store, backup_workspace
import test_v2


class LocalAccess(unittest.TestCase):
    setUp = test_v2.ServiceTests.setUp
    tearDown = test_v2.ServiceTests.tearDown
    req = test_v2.ServiceTests.req
    obj = test_v2.ServiceTests.obj

    def test_grant_redeemed_once(self):
        body = {"code": self.server.access.grant}
        self.assertEqual(self.req("/api/session", body, False, {"Origin": "https://example.invalid"})[0], 403)
        self.assertEqual(self.req("/api/session", body, False)[0], 200)
        self.assertEqual(self.req("/api/session", body, False)[0], 403)

    def test_expiry_and_budget(self):
        now = [0]
        access = Access(clock=lambda: now[0])
        now[0] = 120
        self.assertFalse(access.redeem(access.grant))
        for path, limit in Access.LIMITS.items():
            for _ in range(limit):
                self.assertTrue(access.allow(path))
            self.assertFalse(access.allow(path))
        now[0] += 60
        self.assertTrue(all(access.allow(p) for p in Access.LIMITS))

    def test_service_requires_session(self):
        for route in ("catalog", "models", "state", "messages", "draft"):
            self.assertEqual(self.req("/api/"+route, auth=False)[0],403)
        for route in ("chat", "warm", "quit", "model", "feedback", "backup",
                      "preferences", "resume", "answer", "note", "studio", "draft/save",
                      "chat/delete", "lab"):
            self.assertEqual(self.req("/api/"+route, {}, False)[0],403)

    def test_unknown_chat_and_feedback(self):
        self.assertEqual(self.req("/api/messages?id=42")[0],404)
        self.assertEqual(self.req("/api/chat/delete", {"id":42})[0],400)
        self.assertEqual(self.req("/api/chat", {"id":42,"text":"Phishing"})[0],400)
        self.assertEqual(self.req("/api/feedback", {"id":42,"message_id":1})[0],400)

    def test_backup_budget(self):
        for _ in range(3):
            self.assertEqual(self.req("/api/backup", {})[0],200)
        self.assertEqual(self.req("/api/backup", {})[0],429)

    def test_reset_and_cancel_use_isolated_workspace(self):
        with closing(Store(self.path)) as db:
            c = db.create("Learning")
            mid = db.add(c,"assistant","Test message")
            db.report(mid,"Other","Test report")
            snap = backup_workspace(db)
        with patch("sys.argv",["erase","--db",str(self.path)]), patch("builtins.input",return_value=""), patch("builtins.print"):
            main()
        with closing(Store(self.path)) as db:
            self.assertTrue(db.list())
        clear_workspace(self.path)
        with closing(Store(self.path)) as db:
            self.assertFalse(db.list() or db.reports() or db.progress() or db.messages(c))
            self.assertFalse(db.get("note:academy:cy-start"))
        with closing(Store(snap)) as db:
            self.assertTrue(db.reports())

    def test_incompatible_feedback_rejected_before_restore_or_reset(self):
        with closing(Store(self.path)) as db:
            snapshot = backup_workspace(db)
        with closing(sqlite3.connect(snapshot)) as db:
            db.execute("ALTER TABLE feedback ADD COLUMN unsupported TEXT")
        with self.assertRaises(ValueError):
            restore(snapshot, self.path)
        with self.assertRaises(ValueError):
            clear_workspace(snapshot)
        with closing(Store(snapshot)) as db:
            self.assertTrue(db.get("note:academy:cy-start"))
