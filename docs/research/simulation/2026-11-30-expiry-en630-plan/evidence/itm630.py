"""EN630 planning evidence: is the one-strike in-the-money contract present at each
committed SENSEX CROSS cue? Row presence only (count(*)); no price column is read.
Exposed dates only (the 63-date SENSEX panel). Read-only SQLite URI.

ITM: an up cue (CE at K) uses CE at K-100; a down cue (PE at K) uses PE at K+100.
Present = a 1-minute row for that contract stamped at the decision minute T (the
prompt-fill bar) and one stamped T-60 (the signal bar). Run: python itm630.py <out.json>
"""
import json
import pathlib
import sqlite3
import sys
import time
from collections import Counter

HOME = pathlib.Path.home()
DB = HOME / "sentinel-operations/breeze-history-20261029/data/breeze-history.sqlite"
SIM = pathlib.Path(__file__).resolve().parents[2]
CUES = SIM / "2026-11-29-expiry-en615-plan" / "evidence" / "cross-cues.json"
STEP = 100.0


def stamp(day, clock):
    return f"{day} {time.strftime('%H:%M:%S', time.gmtime(clock))}"


def present(c, day, strike, opt, at):
    return c.execute("SELECT count(*) FROM candles WHERE kind='option' AND underlying='SENSEX' AND expiry=? "
                     "AND strike=? AND opt=? AND interval='1minute' AND datetime=?",
                     (day, strike, opt, at)).fetchone()[0] > 0


def main(out):
    cues = [q for q in json.loads(CUES.read_text(encoding="utf-8")) if q["index"] == "SENSEX"]
    c = sqlite3.connect(DB.resolve().as_uri() + "?mode=ro", uri=True)
    tally, missing = Counter(), []
    for q in cues:
        k = q["strike"] - STEP if q["right"] == "CE" else q["strike"] + STEP
        t, s = stamp(q["day"], q["clock"]), stamp(q["day"], q["clock"] - 60)
        atm = present(c, q["day"], q["strike"], q["right"], t)
        itm_t, itm_s = present(c, q["day"], k, q["right"], t), present(c, q["day"], k, q["right"], s)
        tally["cues"] += 1
        tally["cue_contract_at_T"] += atm
        tally["itm_at_T"] += itm_t
        tally["itm_at_T_and_signal_bar"] += itm_t and itm_s
        if not (itm_t and itm_s):
            missing.append(dict(day=q["day"], clock=q["clock"], itm_strike=k, right=q["right"]))
    res = dict(source=CUES.name, dates=len({q["day"] for q in cues}), tally=dict(tally), missing=missing,
               note="Presence only; no price, volume or OI value was read.")
    pathlib.Path(out).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(dict(dates=res["dates"], tally=res["tally"], missing=len(missing))))


if __name__ == "__main__":
    main(sys.argv[1])
