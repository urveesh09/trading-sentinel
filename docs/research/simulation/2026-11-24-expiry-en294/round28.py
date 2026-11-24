"""Round28 imports immutable round27 source; no hidden acquisition or scheduler."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent;PREV=HERE.parent/'2026-11-24-expiry-en279'
sys.dont_write_bytecode=True;sys.path.insert(0,str(PREV))
import run27 as Q27
import round27 as V27
import families27 as F27
import hooks27 as H27
import signals27 as S27
ORIGINAL_PLANMAP=Q27.planmap
read,atomic,sha,clean,git=Q27.read,Q27.atomic,Q27.sha,Q27.clean,Q27.git
sys.path.insert(0,str(HERE))
