"""SENSEX CROSS with no per-lot price limit (owner rule, 2026-11-29; see README.md).

Use this source for new SENSEX expiry work. It is EN608's checked CROSS rule with
the old Rs 1,250 one-lot limit absent, and there is no argument to put it back.
Frozen archives (policies14.py, EN608's CROSS1250) keep the limit as history.
"""
from pathlib import Path
import sys

STUDY = Path(__file__).resolve().parents[1] / "2026-11-29-expiry-en604"
if str(STUDY) not in sys.path:
    sys.path.insert(0, str(STUDY))
import cross608


def events(tape, settings, spec):
    if tape.und != "SENSEX":
        raise ValueError("The no-limit CROSS source is SENSEX only")
    return cross608.events(tape, settings, spec, None)
