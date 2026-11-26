"""Round 36 (EN366-EN380): immutable round-35/34 ancestry, all outputs local to this folder.

Nothing here edits an ancestor. New behaviour lives in default-off hooks (hooks36) installed
as a context manager over the round-34 hook module, exactly the round-35 pattern.
"""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
P35 = HERE.parent / '2026-11-25-expiry-en359'
PLAN = HERE.parent / '2026-11-26-expiry-en366-plan'
sys.dont_write_bytecode = True
sys.path.insert(0, str(P35))
import offline35  # noqa: F401  process-local network denial (inherited guard)
import round35 as R35
P = R35.P                      # run34 module (engine34, sources34, economics34, families34 ...)
R = P.R                        # round34
E = P.E                        # engine34
EC = P.EC                      # economics34
L4 = R.V.L4                    # lot/fee/spread primitives
RISK = R.V.V.OLD.R if hasattr(R.V.V.OLD, 'R') else None
OLD29 = R.V.V.OLD              # run29 (allowance, budget0, P18.trim)
DATA = R.DATA                  # data32 native loader
read, atomic, sha, clean, git = R35.read, R35.atomic, R35.sha, R35.clean, R35.git
sys.path.insert(0, str(HERE))

CLOCKS = tuple(range(780, 898, 3))          # 13:00 .. 14:57, every three minutes (40 clocks)
HARD_EXIT = 914                             # inherited 15:14 flat
SEED = 366380
assert len(CLOCKS) == 40 and CLOCKS[-1] == 897


_BOOKS = {}


def minute_books():
    if not _BOOKS:
        b = P.R.Q32.minute_books()
        _BOOKS.update({u: b[u] for u in ('NIFTY', 'SENSEX')})
    return _BOOKS


def native_books():
    return {u: b for u, b in P.native_books()}
