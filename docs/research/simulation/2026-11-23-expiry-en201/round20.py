"""Offline research namespace for EN201-EN210 (round 20).

Reuses the corrected round-18 campaign engine (strict quote availability) and the frozen
round-17 cash/fee/inventory contract without editing any earlier file.
"""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PREV = HERE.parent / '2026-11-23-expiry-en186-corrected'
SUPP = HERE.parent / '2026-11-23-expiry-en196-capacity'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import run18 as P18   # noqa: E402  (corrected engine, frozen at 66c9686a)
X, A, L4, M = P18.X, P18.A, P18.V.L4, P18.V.M
read, atomic, sha, source_sha, clean, git = P18.read, P18.atomic, P18.sha, P18.source_sha, P18.clean, P18.git
sys.path.insert(0, str(HERE))
PY = 'C:/Users/Urveesh/sentinel-ml-venv/Scripts/python.exe'
