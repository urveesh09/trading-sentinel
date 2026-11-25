"""Immutable ancestry and local paths, no provider/runtime side effects."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PREV = HERE.parent / '2026-11-25-expiry-en299'
PROPOSAL = HERE.parent / '2026-11-25-expiry-successor'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import run29 as OLD
V = OLD.V
L4, R, I, D, M, K = V.L4, V.R, V.I, V.D, V.M, V.K
read, atomic, sha, clean, git = OLD.read, OLD.atomic, OLD.sha, OLD.clean, OLD.git
sys.path.insert(0, str(HERE))
