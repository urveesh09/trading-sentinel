"""Offline imports for EN246-EN260. All ancestral studies remain immutable."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'2026-11-24-expiry-en241'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PREV))
import run23 as OLD
P22=OLD.P22; P18=OLD.P18; L4=OLD.V.L4; A=OLD.V.A; X=OLD.V.X
read,atomic,sha,source_sha,clean,git=OLD.read,OLD.atomic,OLD.sha,OLD.source_sha,OLD.clean,OLD.git
sys.path.insert(0,str(HERE))
