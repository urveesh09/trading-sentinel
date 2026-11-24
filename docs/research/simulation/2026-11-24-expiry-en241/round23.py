"""Offline research namespace for EN241-EN245 (round 23: the owner's five learning slots).

Reuses the frozen round-22 engine (engine22), signals and money contract without editing any earlier file.
Round 23 adds admission streams only (passed to engine22.run as an explicit plan map).
"""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PREV = HERE.parent / '2026-11-24-expiry-en226'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import run22 as P22   # noqa: E402  (round-22 engine/contract, frozen at f3b7d17a)
P21 = P22.P21; P18 = P22.P18
X, A, L4, M = P22.V.X, P22.V.A, P22.V.L4, P22.V.M
read, atomic, sha, source_sha, clean, git = P22.read, P22.atomic, P22.sha, P22.source_sha, P22.clean, P22.git
sys.path.insert(0, str(HERE))
