"""Offline research namespace; old frozen sources remain untouched."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PROPOSAL=HERE.parent/'2026-11-23-expiry-en186-plan'
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'2026-11-23-expiry-en181'))
import run16 as X
import manage16 as M
sys.path.insert(0,str(HERE))
A=X.A
L4=X.E.L4
read,atomic,sha,source_sha,clean,git=X.read,X.atomic,X.sha,X.source_sha,X.clean,X.git
