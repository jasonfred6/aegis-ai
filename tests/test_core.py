import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from aegis.storage import Store
from aegis.ollama import OllamaClient, OllamaError
from aegis.lessons import LESSONS

class StoreTests(unittest.TestCase):
    def test_create_persist_delete(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.sqlite3"
            store = Store(path)
            conversation = store.create("Python tutor")
            store.add(conversation, "user", "Explain lists")
            store.add(conversation, "assistant", "A list is an ordered collection.")
            self.assertEqual(store.list()[0]["title"], "Explain lists")
            store.close()
            store = Store(path)
            self.assertEqual(len(store.messages(conversation)), 2)
            self.assertEqual(store.list()[0]["mode"], "Python tutor")
            store.delete(conversation)
            self.assertEqual(store.list(), [])
            self.assertEqual(store.messages(conversation), [])
            store.close()

    def test_invalid_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(Path(tmp) / "test.sqlite3")
            conversation = store.create("Learning")
            with self.assertRaises(ValueError):
                store.add(conversation, "system", "invalid")
            with self.assertRaises(ValueError):
                store.add(conversation, "user", "  ")
            store.close()

class OllamaTests(unittest.TestCase):
    def test_models(self):
        client = OllamaClient()
        with patch.object(client, "_json", return_value={"models": [{"name": "test:1"}, {"name": "test:1"}, {"name": "another:1"}]}):
            self.assertEqual(client.models(), ["another:1", "test:1"])

    def test_payload(self):
        client = OllamaClient()
        with patch.object(client, "_json", return_value={"message": {"content": "Example answer"}}) as mock:
            self.assertEqual(client.chat("test:1", "Python tutor", [{"role": "user", "content": "Explain loops"}]), "Example answer")
            path, body = mock.call_args.args
            self.assertEqual(path, "/api/chat")
            self.assertFalse(body["stream"])
            self.assertEqual(body["messages"][0]["role"], "system")
            self.assertIn("Python", body["messages"][0]["content"])
            self.assertEqual(body["messages"][-1]["content"], "Explain loops")

    def test_empty_reply(self):
        client = OllamaClient()
        with patch.object(client, "_json", return_value={"message": {"content": ""}}):
            with self.assertRaises(OllamaError):
                client.chat("test:1", "Learning", [])

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            OllamaClient().chat("test:1", "bad", [])

class LessonTests(unittest.TestCase):
    def test_lessons(self):
        self.assertEqual(len(LESSONS), 6)
        for title, body, question, choices, correct, explanation in LESSONS:
            self.assertTrue(all([title, body, question, explanation]))
            self.assertIn(correct, range(len(choices)))

if __name__ == "__main__":
    unittest.main()
