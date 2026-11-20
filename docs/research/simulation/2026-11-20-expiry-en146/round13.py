"""Versioned offline imports; prior archives stay immutable."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
R12=HERE.parent/'2026-11-18-expiry-en136'
sys.dont_write_bytecode=True
sys.path.insert(0,str(R12))
import round12
sys.path.insert(0,str(HERE))
