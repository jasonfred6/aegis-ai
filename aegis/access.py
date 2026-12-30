"""Short-lived launch grant and process-wide budgets for one local workspace."""
from collections import deque
import secrets
import threading
import time


def matches(value, expected):
    return (isinstance(value, str) and value.isascii() and bool(expected)
            and secrets.compare_digest(value, expected))


class Access:
    LIMITS = {
        "/api/session": 30, "/api/journey": 60,
        "/api/backup": 3, "/api/warm": 6, "/api/chat": 20,
        "/api/models": 30, "/api/model": 30, "/api/studio": 60,
    }

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.lock = threading.Lock()
        self.grant = secrets.token_urlsafe(32)
        self.deadline = clock() + 120
        self.events = {path: deque() for path in self.LIMITS}

    def redeem(self, grant):
        with self.lock:
            if self.clock() >= self.deadline or not matches(grant, self.grant):
                return False
            self.grant = None
            return True

    def allow(self, path):
        if path not in self.LIMITS:
            return True
        with self.lock:
            events = self.events[path]
            now = self.clock()
            while events and events[0] <= now - 60:
                events.popleft()
            if len(events) >= self.LIMITS[path]:
                return False
            events.append(now)
            return True
