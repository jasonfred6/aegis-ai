"""Release candidate checks, including setup and recovery using temporary data."""
import tempfile
import unittest
from pathlib import Path
from aegis.academy import LESSONS
from aegis.curriculum import GUIDES
from aegis.knowledge import reference_answer, background
from aegis.practice import ITEMS
from aegis.storage import Store,backup_workspace
from aegis.maintenance import restore
from install import install

class ReleaseChecks(unittest.TestCase):
    def test_curated_comparisons(self):
        for prompt,expected in [
            ("What is the difference between phishing and clickjacking?","deceptive communication versus deceptive interaction"),
            ("Authentication vs authorization","Authentication verifies identity"),
            ("Difference between hashing and encryption","Hashing yields a digest"),
            ("DNS vs HTTPS","DNS resolves names"),
            ("MFA and account safety","different categories of evidence"),
        ]:
            with self.subTest(prompt=prompt):
                answer=reference_answer(prompt)
                self.assertIsNotNone(answer)
                self.assertIn(expected,answer)
                self.assertIn("https://",answer)
        self.assertIsNone(reference_answer("A question outside curated references"))
        self.assertIn("not encryption",background("Please help me understand encryption and hashing."))

    def test_learning_content_structure(self):
        ids=[x.id for x in LESSONS];self.assertEqual(len(set(ids)),24)
        self.assertEqual(set(ids),set(GUIDES))
        for l in LESSONS:
            self.assertIn(l.correct,range(len(l.options)))
            self.assertTrue(l.why and l.source.startswith("https://"))
            self.assertTrue(GUIDES[l.id].concepts and GUIDES[l.id].walkthrough)
        for name,(_,_,_,question,options,correct,why,_) in ITEMS.items():
            self.assertTrue(question and why and name)
            self.assertIn(correct,range(len(options)))

    def test_backup_restore_and_safety_snapshot(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
            path=Path(temp)/"workspace.sqlite3"
            db=Store(path);db.put("note:personal","first");source=backup_workspace(db)
            db.put("note:personal","second");db.close()
            safety=restore(source,path);self.assertTrue(safety.is_file())
            db=Store(path);self.assertEqual(db.get("note:personal"),"first");db.close()
            db=Store(safety);self.assertEqual(db.get("note:personal"),"second");db.close()
            with self.assertRaises(ValueError):restore(path,path)
            bad=Path(temp)/"bad.sqlite3";bad.write_text("not a backup")
            import sqlite3
            with self.assertRaises((sqlite3.Error,ValueError)):restore(bad,path)
            db=Store(path);self.assertEqual(db.get("note:personal"),"first");db.close()

    def test_install_clean_copy(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as temp:
            target=Path(temp)/"AEGIS test installation"
            result=install(target)
            self.assertEqual(result,target.resolve())
            self.assertTrue((target/"aegis/server.py").is_file())
            self.assertTrue((target/"web/app.js").is_file())
            self.assertTrue((target/"restore-backup.bat").is_file())
            self.assertFalse(any(target.rglob("*.sqlite3")))
            with self.assertRaises(FileExistsError):install(target)

if __name__=="__main__":unittest.main()
