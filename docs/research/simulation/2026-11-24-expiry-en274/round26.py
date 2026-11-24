"""Offline imports for EN274-EN278 (round 26, the owner's five learning slots). Ancestors stay immutable."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PREV = HERE.parent / '2026-11-24-expiry-en261'
sys.dont_write_bytecode = True
sys.path.insert(0, str(PREV))
import round25 as V25
import run25 as Q25
import families25 as F25
import entry25 as N25
import exit25 as X25
import hooks25 as H25
R24 = V25.R24; F24 = V25.F24; P22 = V25.P22; P18 = V25.P18; L4 = V25.L4; C24 = V25.C24
import families23 as F23
import plans23 as P23
import signals22 as G
read, atomic, sha, source_sha, clean, git = V25.read, V25.atomic, V25.sha, V25.source_sha, V25.clean, V25.git
sys.path.insert(0, str(HERE))
