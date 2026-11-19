"""Research-only versioned imports; inherited outbound-network audit guard."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
R11=HERE.parent/'2026-11-18-expiry-en126'
sys.dont_write_bytecode=True
sys.path.insert(0,str(R11))
import round11  # noqa:F401,E402
# The successor wins name resolution without modifying an imported module.
sys.path.insert(0,str(HERE))
