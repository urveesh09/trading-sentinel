"""Immutable34 ancestry;all scratch/output local to this research folder."""
from pathlib import Path
import sys
import offline35
HERE=Path(__file__).resolve().parent
P34=HERE.parent/'2026-11-25-expiry-en344'
sys.dont_write_bytecode=True;sys.path.insert(0,str(P34))
import run34 as P
R=P.R
read,atomic,sha,clean,git=R.read,R.atomic,R.sha,R.clean,R.git
sys.path.insert(0,str(HERE))
