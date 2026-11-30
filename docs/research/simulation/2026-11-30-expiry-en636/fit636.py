"""EN637 fit: beta, b, k and the sigma floors from the kept NIFTY 2024 dates only. Opens no 2025-26 date.

    python -B fit636.py <out.json>
"""
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common636 as C  # noqa: E402
import data636 as D  # noqa: E402
import est636 as E  # noqa: E402


def main(out):
    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    dates = [d for d in D.kept() if d.startswith("2024")]
    days = [D.load_day(d) for d in dates]
    model, detail = E.fit(days)
    out.write_text(json.dumps(dict(
        fit_dates=dates, model=model.as_dict(), detail=detail,
        sessions_sha256=sha256((HERE / "sessions636.json").read_bytes()).hexdigest(),
        note="fit on the kept 2024 dates only (AMENDMENT A1); no 2025-26 date opened"), indent=1) + "\n",
        encoding="utf-8", newline="\n")
    print(len(dates), "fit dates", {k: round(v, 4) for k, v in model.as_dict().items() if k != "floors"})


if __name__ == "__main__":
    main(sys.argv[1])
