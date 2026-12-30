"""Learning preview regression checks using a temporary workspace."""
import json
import unittest
import test_v2
from aegis import academy
from aegis.practice import TICKET


class Learning(unittest.TestCase):
    setUp = test_v2.ServiceTests.setUp
    tearDown = test_v2.ServiceTests.tearDown
    req = test_v2.ServiceTests.req
    obj = test_v2.ServiceTests.obj

    def test_ticket_requires_clues_and_decision(self):
        payload = {"kind":"case","id":TICKET,"choice":2}
        for marks in ([], [2], [3], [0,2,3]):
            self.assertFalse(self.obj("/api/answer",dict(payload,marks=marks))["correct"])
        self.assertFalse(self.obj("/api/answer",dict(payload,marks=[2,3],choice=1))["correct"])
        self.assertTrue(self.obj("/api/answer",dict(payload,marks=[3,2]))["correct"])
        self.assertEqual(self.req("/api/answer",dict(payload,marks=["3"]))[0],400)

    def test_loop_feedback(self):
        def check(code):
            return self.obj("/api/studio",{"id":"loops","code":code,"check":True})
        self.assertFalse(check("print(10)")["passed"])
        self.assertFalse(check("for i in range(0):\n pass\nprint(10)")["passed"])
        self.assertTrue(check("s=0\nfor i in range(5):\n s+=i\nprint(s)")["passed"])

    def test_all_lesson_starters_offline(self):
        for lesson in academy.LESSONS:
            # Fresh access budget for each simulated session.
            from aegis.access import Access
            self.server.access = Access()
            status,_,body = self.req("/api/chat",{
                "lesson":lesson.id,"model":"",
                "text":f"Help me understand {lesson.title} in simpler terms."
            })
            self.assertEqual(status,200)
            events = [json.loads(line) for line in body.splitlines()]
            self.assertTrue(events[0]["curated"])
            self.assertIn("course reference",events[1]["text"])
            self.assertEqual(events[-1]["type"],"done")
