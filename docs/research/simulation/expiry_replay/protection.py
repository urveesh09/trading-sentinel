"""Registered evidence seals for offline expiry research."""
from datetime import date
from functools import lru_cache
from pathlib import Path
import json

REGISTER = Path(__file__).with_name("protected-sessions.json")
RESERVED = {("NIFTY", "2026-11-23"), ("SENSEX", "2026-11-19")}


@lru_cache(maxsize=1)
def protection():
    register = json.loads(REGISTER.read_text(encoding="utf-8"))
    rows = register["c1"]
    if len(rows) != 52:
        raise ValueError("Incomplete C1 protection register")
    days = frozenset(rows)
    hashes = frozenset(value for row in rows.values() for value in row.values())
    return days, hashes


def protected(underlying, day):
    days, _ = protection()
    return day in days or (underlying, day) in RESERVED


def allow_session(spec, allow_prospective=False):
    underlying, day = spec.underlying, spec.date
    if underlying not in ("NIFTY", "SENSEX") or date.fromisoformat(day).isoformat() != day:
        raise ValueError("Expected an exact expiry date and index")
    if underlying == "NIFTY" and day < "2024-01-01":
        raise PermissionError("Sealed NIFTY data is outside the family engine")
    if protected(underlying, day):
        raise PermissionError(f"Sealed expiry input: {underlying} {day}")
    if not allow_prospective and spec.exposure != "EXPOSED":
        raise PermissionError("Prospective replay requires an explicitly authorized run")


def allow_digest(digest):
    _, hashes = protection()
    if digest.lower() in hashes:
        raise PermissionError("Sealed expiry source identity")
