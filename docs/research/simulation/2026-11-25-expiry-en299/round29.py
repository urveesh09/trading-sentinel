"""Round 29 (EN299-EN313) imports. Rounds 27/28 and every ancestor stay immutable; nothing upstream is edited."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
R28 = HERE.parent / '2026-11-24-expiry-en294'
R27 = HERE.parent / '2026-11-24-expiry-en279'
PROPOSAL = HERE.parent / '2026-11-24-expiry-en299-proposal'
sys.dont_write_bytecode = True
sys.path.insert(0, str(R28))
import round28 as V28          # noqa: E402  (inserts round27 and its ancestry)
import run28 as Q28            # noqa: E402
import families28 as F28       # noqa: E402
import signals28 as S28        # noqa: E402
import hooks28 as H28          # noqa: E402
Q27 = V28.Q27; F27 = V28.F27; H27 = V28.H27; S27 = V28.S27; V27 = V28.V27
G = V27.G; P23 = V27.P23; L4 = V27.L4; C = V27.C
P22 = V27.V.P22; P18 = V27.V.P18; K = P22.K
import risk17 as R             # noqa: E402
import inventory24 as I        # noqa: E402
import decisions24 as D        # noqa: E402
import manage24 as M           # noqa: E402
import clock24 as C24          # noqa: E402
import exit25 as E25           # noqa: E402
read, atomic, sha, clean, git = Q27.read, Q27.atomic, Q27.sha, Q27.clean, Q27.git
sys.path.insert(0, str(HERE))
