import io
import json
import sqlite3
import tempfile
import threading
import time
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

from aegis.app import App
from aegis.ollama import OllamaClient, OllamaError, payload
from aegis.storage import Store
from aegis.practice import ITEMS, next_topic


class Streaming(unittest.TestCase):
    def chunks(self, raw):
        c = OllamaClient()
        with patch.object(c.opener, "open", return_value=io.BytesIO(raw)) as op:
            result = list(c.stream("demo:local", "Security coach", [], threading.Event()))
            request = op.call_args.args[0]
            self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
            self.assertTrue(json.loads(request.data)["stream"])
            return result

    def test_stream(self):
        self.assertEqual(self.chunks(b'{"message":{"content":"Hi"}}\n{"message":{"content":"!"},"done":true}\n'), ["Hi","!"])

    def test_broken_stream(self):
        for raw in (b'{', b'{"error":"failed"}', b'{"message":{"content":"unfinished"}}'):
            with self.assertRaises(OllamaError):
                self.chunks(raw)

    def test_cloud_tags_and_history_limit(self):
        c = OllamaClient()
        with patch.object(c, "_json", return_value={"models":[{"name":"a:cloud"},{"name":"b:8b-cloud"},
            {"name":"test:3b"},{"name":"remote:1","remote_host":"elsewhere"}]}):
            self.assertEqual(c.models(),["test:3b"])
        with self.assertRaises(ValueError):
            payload("a:cloud","Security coach",[],True)
        messages = [{"role": "user", "content": "x"*1000} for _ in range(40)]
        self.assertEqual(len(payload("demo","Learning",messages,True)["messages"]),9)
        short_messages = [{"role": "user", "content": "hello"} for _ in range(40)]
        self.assertEqual(len(payload("demo","Learning",short_messages,True)["messages"]),17)

    def test_legacy_storage(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"legacy.sqlite3"
            con=sqlite3.connect(path)
            con.executescript("""
            CREATE TABLE conversations(id INTEGER PRIMARY KEY,title TEXT,mode TEXT,updated TEXT);
            CREATE TABLE messages(id INTEGER PRIMARY KEY,conversation_id INTEGER,role TEXT,content TEXT);
            INSERT INTO conversations VALUES(1,'Sample','Learning','2026');
            INSERT INTO messages VALUES(1,1,'user','sample question');
            """)
            con.close()
            db=Store(path)
            self.assertEqual(db.messages(1)[0]["content"],"sample question")
            db.put("note:example","sample")
            db.record("example",False)
            db.record("example",True)
            db.close()
            db=Store(path)
            self.assertEqual(db.progress()["example"]["attempts"],2)
            self.assertEqual(db.get("note:example"),"sample")
            self.assertEqual(db.list()[0]["title"],"Sample")
            db.close()

    def test_practice_keys_and_answers(self):
        self.assertEqual(len(ITEMS),14)
        for topic, (_,body,_,question,choices,correct,why,_) in ITEMS.items():
            self.assertTrue(body and question and why and topic)
            self.assertIn(correct, range(len(choices)))
        self.assertIsNone(next_topic({k:{"passed":1} for k in ITEMS}))


class Tutor:
    def models(self):
        return ["demo:local"]

    def stream(self,model,mode,messages,cancel):
        yield "First "
        yield "words"


class Workflow(unittest.TestCase):
    def setUp(self):
        try:
            self.r=tk.Tk()
        except tk.TclError:
            self.skipTest("Tk display unavailable")
        self.r.attributes("-alpha",0)
        self.app=App(self.r,Store(":memory:"),Tutor())
        self.r.geometry("760x520")
        self.r.update()
        self.wait()

    def tearDown(self):
        self.app.busy=False
        self.app.close()

    def wait(self):
        deadline=time.monotonic()+4
        while (self.app.busy or self.app.refreshing) and time.monotonic()<deadline:
            self.r.update()
            time.sleep(.01)
        self.assertFalse(self.app.busy or self.app.refreshing)

    def test_history_overlay(self):
        a=self.app
        a.toggle_sidebar()
        self.r.update()
        self.assertTrue(a.sidebar.winfo_ismapped())
        a.back.invoke()
        self.r.update()
        self.assertFalse(a.sidebar.winfo_ismapped())
        self.assertTrue(a.input.winfo_ismapped())
        self.r.geometry("1160x750")
        self.r.update()
        if not a.compact:
            self.assertTrue(a.sidebar.winfo_ismapped())

    def test_case_workflow(self):
        a=self.app
        a.show("Practice")
        self.r.update()
        self.assertGreater(a.content.winfo_height(),a.canvas.winfo_height())
        for name, (_,_,_,_,choices,correct,_,_) in ITEMS.items():
            a.exercise(name)
            self.r.update()
            a.answers[(correct+1)%len(choices)].invoke()
            self.assertIn("Try again",a.feedback["text"])
            a.answers[correct].invoke()
            self.assertTrue(a.store.progress()[name]["passed"])
        a.note.insert("1.0","private note")
        a.show("Review")
        self.r.update()
        a.exercise(name)
        self.assertEqual(a.note.get("1.0","end-1c"),"private note")
        a.ask(name)
        self.assertEqual(a.page,"Tutor")
        self.assertNotIn("private note",a.input.get("1.0","end"))

    def test_cancel_and_retry(self):
        a=self.app
        a.input.insert("1.0","sample")
        a.send()
        a.stop()
        self.assertEqual(len(a.store.messages(a.current)),1)
        a.retry_btn.invoke()
        self.wait()
        self.assertEqual([r["content"] for r in a.store.messages(a.current)],["sample","First words"])
        a.search.set("missing")
        self.assertEqual(len(a.rows),0)
        a.search.set("sample")
        self.assertEqual(len(a.rows),1)

    def test_offline_recovery(self):
        a=self.app
        with patch.object(a.client,"models",side_effect=OllamaError("offline")):
            a.refresh_models()
            self.wait()
        self.assertEqual(a.send_button["state"],"disabled")
        a.show("Practice")
        self.r.update()
        a.refresh_models()
        self.wait()
        self.assertEqual(a.send_button["state"],"normal")

