"""Slows down password guessing. Counts failed attempts in memory, so run one server process."""
import threading
import time

from fastapi import HTTPException

WINDOW = 15 * 60  # seconds
# A whole school often shares one address, so the limit per address is much higher than per student.
PER_USER_AND_ADDRESS, PER_USER, PER_ADDRESS = 5, 20, 100

_failures = {}
_lock = threading.Lock()


def _recent(key, now):
    kept = [a for a in _failures.get(key, []) if now - a[0] < WINDOW]
    if kept:
        _failures[key] = kept
    else:
        _failures.pop(key, None)
    return kept


class Attempt:
    """Counts as failed from the start, so many guesses at the same moment cannot slip through."""

    def __init__(self, username: str, address: str):
        name, now = username.strip().casefold(), time.monotonic()
        self.pair = ("pair", name, address)
        limits = {self.pair: PER_USER_AND_ADDRESS, ("user", name): PER_USER, ("address", address): PER_ADDRESS}
        self.keys, self.mark = list(limits), [now]
        with _lock:
            if len(_failures) > 10_000:
                for key in list(_failures):
                    _recent(key, now)
            waits = [recent[0][0] + WINDOW - now for key, limit in limits.items() if len(recent := _recent(key, now)) >= limit]
            if waits:
                minutes = int(max(waits) // 60) + 1
                raise HTTPException(
                    status_code=429, headers={"Retry-After": str(int(max(waits)) + 1)},
                    detail=f"Too many wrong attempts. Try again in {minutes} minute{'s' if minutes > 1 else ''}, or ask an admin to reset your password.")
            for key in self.keys:
                _failures.setdefault(key, []).append(self.mark)

    def succeeded(self):
        with _lock:
            for key in self.keys:
                _failures[key] = [a for a in _failures.get(key, []) if a is not self.mark]
            _failures.pop(self.pair, None)


def forgive(username: str):
    """After an admin reset, the student can log in at once."""
    name = username.strip().casefold()
    with _lock:
        for key in [k for k in _failures if k[0] in ("pair", "user") and k[1] == name]:
            del _failures[key]
