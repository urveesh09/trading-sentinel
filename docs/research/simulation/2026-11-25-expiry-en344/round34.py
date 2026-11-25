"""Immutable ancestry and explicit scientific inputs. No live service imports."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
P33=HERE.parent/'2026-11-25-expiry-en339'
PROPOSAL=HERE.parent/'2026-11-25-expiry-en344-plan'
sys.dont_write_bytecode=True;sys.path.insert(0,str(P33))
import run33 as Q33
Q32=Q33.Q;V=Q32.V
DATA,S32,H32=Q32.DATA,Q32.S,Q33.H
F32=Q32.F
read,atomic,sha,clean,git=V.read,V.atomic,V.sha,V.clean,V.git
sys.path.insert(0,str(HERE))
