"""Offline research namespace for EN226-EN240 (round 22).

Reuses the round-21 engine, controllers and corrected round-18 cash/fee/inventory contract without
editing any earlier file. engine22 is a hooked copy of engine21; every new key defaults OFF.
"""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PREV = HERE.parent / '2026-11-24-expiry-en211'
REVIEW = HERE.parent / '2026-11-24-expiry-en226-review'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import run21 as P21   # noqa: E402  (round-21 engine/contract, frozen at 0e5ae036)
P20 = P21.P20; P18 = P21.P18
X, A, L4, M = P21.V.X, P21.V.A, P21.V.L4, P21.V.M
read, atomic, sha, source_sha, clean, git = P21.read, P21.atomic, P21.sha, P21.source_sha, P21.clean, P21.git
sys.path.insert(0, str(HERE))
