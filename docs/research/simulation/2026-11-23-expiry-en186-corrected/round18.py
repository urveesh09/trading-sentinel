"""Strict quote-availability correction; frozen17 sources/results retained."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'2026-11-23-expiry-en186'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PREV))
import run17 as OLD
X,A,L4,M=OLD.X,OLD.A,OLD.V.L4,OLD.V.M
PROPOSAL=OLD.V.PROPOSAL
read,atomic,sha,source_sha,clean,git=OLD.read,OLD.atomic,OLD.sha,OLD.source_sha,OLD.clean,OLD.git
sys.path.insert(0,str(HERE))
