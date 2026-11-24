"""Offline imports for EN261-EN273 (round 25). Every ancestral study stays immutable."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PREV = HERE.parent / '2026-11-24-expiry-en246'
PROPOSAL = HERE.parent / '2026-11-24-expiry-en261-proposal'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import round24 as V24
import run24 as R24
import families24 as F24
import signals24 as S24
import data24 as D24
import clock24 as C24
P22 = V24.P22; P18 = V24.P18; L4 = V24.L4; A = V24.A; X = V24.X
read, atomic, sha, source_sha, clean, git = V24.read, V24.atomic, V24.sha, V24.source_sha, V24.clean, V24.git
sys.path.insert(0, str(HERE))
