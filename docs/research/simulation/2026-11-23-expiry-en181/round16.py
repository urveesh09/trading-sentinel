"""Separate extra-family registration; no prior frozen source edits."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'2026-11-23-expiry-en171'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PREV))
import round15
import run15 as R15
sys.path.insert(0,str(HERE))
