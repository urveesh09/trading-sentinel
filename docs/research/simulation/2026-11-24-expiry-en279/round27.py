"""Isolated offline imports; ancestors remain immutable."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'2026-11-24-expiry-en274'
sys.dont_write_bytecode=True
sys.path.insert(0,str(PREV))
import round26 as V26
import run26 as Q26
import families26 as F26
Q26.H.install()
V=V26; R24=V.R24; C=V.C24; G=V.G; L4=V.L4; P23=V.P23; F23=V.F23
read,atomic,sha,source_sha,clean,git=V.read,V.atomic,V.sha,V.source_sha,V.clean,V.git
sys.path.insert(0,str(HERE))
