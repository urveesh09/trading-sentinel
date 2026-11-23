"""Offline version scope; previous freezes are never edited."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'2026-11-21-expiry-en161'
PROPOSAL=HERE.parent/'2026-11-23-expiry-en171-plan'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PREV))
import round14
import run14 as R14
sys.path.insert(0,str(HERE))
