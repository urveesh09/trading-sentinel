"""Versioned research imports; activates process-local network denial."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
R10=HERE.parent/'2026-11-18-expiry-en111'
sys.dont_write_bytecode=True
sys.path.insert(0,str(R10))
import round10  # noqa: E402,F401
