"""Regressions for the local academy and the complete path from a v2 workspace."""
import json
import unittest
from unittest.mock import patch

import test_v2
from aegis import academy, journey
from aegis.fieldwork import LABS, LEADS, EPISODES
from aegis.missions import MODULES
from aegis.practice import ITEMS, TICKET
from aegis.storage import Store, backup_workspace
from aegis.maintenance import restore
from aegis.studio import CHALLENGE_MAP

SOLUTIONS = {
    "hello": 'print("Hello AEGIS!")',
    "variables": "points = 7\npoints += 3\nprint(points)",
    "decisions": 'score = 12\nif score >= 10:\n print("Pass")',
    "lists": 'colors = ["mint","blue","gold"]\nprint(colors[1])',
    "loops": "total=0\nfor x in range(5):\n total+=x\nprint(total)",
    "dict": 'event={"status":"review","count":2}\nprint(event["status"])',
    "count": 'events=["ok","review","ok","review","review"]\nn=0\nfor x in events:\n if x=="review":\n  n+=1\nprint(n)',
}


def lab(i):
    return dict(op="lab", index=i, picks=LABS[i].picks, choice=LABS[i].answer, lead=0)


def quiz(i, kind="exam"):
    return dict(op=kind, index=i, choice=(MODULES[i].exam if kind == "exam" else MODULES[i].review)[2])


class PathTests(unittest.TestCase):
    setUp = test_v2.ServiceTests.setUp
    tearDown = test_v2.ServiceTests.tearDown
    req = test_v2.ServiceTests.req
    obj = test_v2.ServiceTests.obj

    def post(self, payload):
        return self.obj("/api/journey", payload)

    def read(self):
        return self.obj("/api/state")["journey"]

    def test_route_and_catalog(self):
        self.assertEqual(self.req("/api/journey", lab(0), auth=False)[0], 403)
        self.assertEqual(self.req("/api/journey", lab(0), headers={"Origin": "https://example.invalid"})[0], 403)
        for path, mime in [("/journey.js", "text/javascript"), ("/journey.css", "text/css")]:
            code, ct, _ = self.req(path, auth=False)
            self.assertEqual(code, 200)
            self.assertTrue(ct.startswith(mime))
        modules = self.obj("/api/catalog")["journey"]["modules"]
        self.assertEqual(len(modules), 10)
        for m in modules:
            self.assertFalse({"answer", "picks", "debrief"} & m["lab"].keys())
            self.assertEqual(len(m["exam"]), 2)
        self.assertEqual(sum(len(m.work) for m in MODULES), len(journey.INDEX))
        self.assertEqual(set(journey.INDEX), {academy.key(m) for m in academy.LESSONS} |
                         set(ITEMS) | {"studio:"+k for k in SOLUTIONS} | {"lab:network-journey"})

    def test_server_gates_and_types(self):
        for bad in [lab(4), quiz(0), quiz(9), dict(lab(0), index=True), dict(lab(0), choice=False),
                    dict(lab(0), picks=[1,1]), dict(lab(0), picks=[1,False]), dict(lab(0), picks=["1",3]),
                    dict(lab(1), lead=True), {"op":"unlock", "index":0}, {"op":"profile", "profile":{"share":True}},
                    {"op":"profile", "profile":dict(journey.DEFAULTS, style="other")},
                    {"op":"profile", "profile":dict(journey.DEFAULTS, name="unused")}]:
            self.assertEqual(self.req("/api/journey", bad)[0], 400, bad)
        self.assertEqual(self.read()["xp"], 10)
        self.assertFalse(self.read()["finished"])

    def test_evidence_sequence_and_story(self):
        self.assertFalse(self.post(dict(lab(3), picks=LABS[3].picks[::-1]))["correct"])
        self.assertTrue(self.post(dict(lab(1), picks=LABS[1].picks[::-1]))["correct"])
        self.assertEqual(self.read()["levels"][4]["lead"], LEADS[1][0][1])
        self.assertTrue(self.post(dict(lab(1), lead=1))["correct"])
        self.assertEqual(self.read()["levels"][4]["lead"], LEADS[1][1][1])
        self.assertEqual(self.read()["xp"], 35)
        for i in EPISODES[1:]:
            self.assertTrue(self.post(lab(i))["correct"])
        self.assertIn("Night watch", self.read()["badges"])
        self.assertEqual(self.read()["passed"], 0)

    def test_full_path(self):
        for i, m in enumerate(MODULES):
            self.assertEqual(self.req("/api/journey", quiz(i))[0], 400)
            for k in m.work:
                if k.startswith("academy:"):
                    key = k.split(":")[1]
                    response = self.obj("/api/answer", dict(kind="lesson", id=key, choice=academy.BY_ID[key].correct))
                    self.assertTrue(response["correct"])
                elif k.startswith("studio:"):
                    key = k.split(":")[1]
                    self.assertTrue(self.obj("/api/studio", dict(id=key, code=SOLUTIONS[key], check=True))["passed"])
                elif k.startswith("lab:"):
                    self.obj("/api/lab", {"id":"network-journey", "completed":True})
                else:
                    response = self.obj("/api/answer", dict(kind="case", id=k, choice=ITEMS[k][5], marks=[2,3] if k == TICKET else []))
                    self.assertTrue(response["correct"])
            self.assertTrue(self.post(lab(i))["correct"])
            self.assertTrue(self.read()["levels"][i]["ready"])
            self.assertFalse(self.post(dict(quiz(i), choice=(m.exam[2]+1)%3))["correct"])
            self.assertFalse(self.read()["finished"])
            self.assertTrue(self.post(quiz(i))["correct"])
        self.assertTrue(self.read()["finished"])
        self.assertEqual(self.read()["xp"], 1110)
        self.post(quiz(9))
        self.assertEqual(self.read()["xp"], 1110)
        db = Store(self.path)
        try:
            backup = backup_workspace(db)
        finally:
            db.close()
        other = self.path.with_name("roundtrip.db")
        restore(backup, other)
        db = Store(other)
        try:
            self.assertEqual(journey.snapshot(db, db.progress())["xp"], 1110)
            self.assertEqual(db.get("note:academy:cy-start"), "My earlier note")
        finally:
            db.close()

    def test_code_requires_practice(self):
        for key, c in CHALLENGE_MAP.items():
            if key == "hello":
                continue
            code = "print(" + repr(c["expected"].strip()) + ")"
            self.assertFalse(self.obj("/api/studio", dict(id=key, code=code, check=True))["passed"], key)

    def test_spacing_and_streak(self):
        with patch.object(journey, "today", return_value=800001) as day:
            self.post(dict(quiz(1, "review"), choice=0))
            self.assertIn(1, self.read()["due"])
            self.post(quiz(1, "daily"))
            self.post(quiz(1, "daily"))
            snap = self.read()
            self.assertTrue(snap["dailyDone"])
            self.assertEqual(snap["activities"], 1)
            self.assertNotIn(1, snap["due"])
            self.assertIn("Second look", snap["badges"])
            day.return_value += 1
            self.assertIn(1, self.read()["due"])
            self.assertEqual(self.req("/api/journey", quiz(1, "daily"))[0], 400)
            self.post(quiz(1, "review"))
            day.return_value += 2
            self.assertNotIn(1, self.read()["due"])
            self.post(quiz(0, "review"))
            self.assertEqual(self.read()["streak"], 3)
            self.assertTrue(self.read()["rest"])
            day.return_value += 2
            self.assertIn(1, self.read()["due"])
            self.assertEqual(self.read()["streak"], 0)

    def test_retry_links_stay_until_that_activity_passes(self):
        for key in ("cy-start", "cy-cia"):
            self.obj("/api/answer", dict(kind="lesson", id=key, choice=(academy.BY_ID[key].correct+1)%3))
        self.post(quiz(0, "review"))
        self.assertEqual(self.read()["levels"][0]["retry"], ["academy:cy-start", "academy:cy-cia"])
        self.obj("/api/answer", dict(kind="lesson", id="cy-cia", choice=academy.BY_ID["cy-cia"].correct))
        self.assertEqual(self.read()["levels"][0]["retry"], ["academy:cy-start"])
        self.assertIn(0, self.read()["due"])

    def test_tutor_only_uses_opted_in_profile(self):
        captured = []
        def capture(model, mode, messages, cancel):
            captured.append(messages[-1]["content"])
            yield "Example response."
        self.server.client.stream = capture
        for share in (False, True):
            p = dict(journey.DEFAULTS, share=share, interest="Investigations")
            self.post(dict(op="profile", profile=p))
            self.assertEqual(self.read()["levels"][0]["next"], TICKET)
            prompt = dict(stage=0, model="mock:local", text="Explain a fictional poster.")
            self.assertEqual(self.req("/api/chat", prompt)[0], 200)
            self.assertEqual("Learning profile" in captured[-1], share)
            self.assertNotIn("My earlier note", captured[-1])
            self.assertIn(MODULES[0].skill, captured[-1])
        db = Store(self.path)
        try:
            for chat in db.list():
                self.assertNotIn("Learning profile", json.dumps(db.messages(chat["id"])))
        finally:
            db.close()

    def test_offline_starters(self):
        for i,m in enumerate(MODULES):
            code, _, body = self.req("/api/chat", dict(stage=i, model="", text=f"Coach me through {m.skill}."))
            self.assertEqual(code, 200)
            events = [json.loads(row) for row in body.splitlines()]
            self.assertTrue(events[0]["curated"])
            self.assertIn(m.review[0], events[1]["text"])

    def test_invalid_saved_profile_rejected(self):
        db = Store(self.path)
        try:
            raw = '{"profile":{"share":"yes"}}'
            db.put(journey.KEY, raw)
            with self.assertRaises(ValueError):
                db.record("academy:cy-cia", True)
            self.assertNotIn("academy:cy-cia", db.progress())
            self.assertEqual(db.get(journey.KEY), raw)
        finally:
            db.close()
