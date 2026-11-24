"""Offline research namespace for EN211-EN225 (round 21).

Reuses the round-20 engine, controllers and corrected round-18 cash/fee/inventory contract without
editing any earlier file. engine21 is a hooked copy of engine20; every new key defaults OFF.
"""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PREV = HERE.parent / '2026-11-23-expiry-en201'
REVIEW = HERE.parent / '2026-11-24-expiry-en201-review'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import run20 as P20   # noqa: E402  (round-20 engine/contract, frozen at edfa8cb6)
P18 = P20.P18
X, A, L4, M = P20.V.X, P20.V.A, P20.V.L4, P20.V.M
read, atomic, sha, source_sha, clean, git = P20.read, P20.atomic, P20.sha, P20.source_sha, P20.clean, P20.git
sys.path.insert(0, str(HERE))
