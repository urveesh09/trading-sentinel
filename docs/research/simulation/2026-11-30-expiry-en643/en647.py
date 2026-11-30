"""EN647: should E03.2 keep running on SENSEX? Count stale-future "future agrees" bars at its cues. No price is scored.

    python -B en647.py <out.json>

At every SENSEX E03.2 cue (EN584's frozen list, used dates only) E03.2's last condition compares the front future's close
of the last completed bar b[-1] (stamped T-60) with b[-2] (stamped T-120). Such a bar is stale when the raw history has no
row for it or its volume is zero (the close is then carried from an earlier trade). Rule: AMENDMENT.md A4.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common643 as C  # noqa: E402

STALE_SHARE = 0.20           # "more than one cue in five" is strictly above this
PROMPT_BOOK = "E032|CHOSEN|PROMPT|1"
OPPOSITE_BOOK = "E032|OPPOSITE|PROMPT|1"


def is_stale(row):
    """A future bar is stale when it has no row, no volume or no close."""
    return row is None or row[1] is None or row[1] <= 0 or row[0] is None or row[0] <= 0


def recommend(cue_flags, prompt_net_paise):
    """NIFTY_ONLY if more than one cue in five relied on a stale future, or the prompt book is not positive."""
    n = len(cue_flags)
    share = sum(cue_flags) / n if n else None
    reasons = []
    if share is not None and share > STALE_SHARE:
        reasons.append("more than one cue in five relied on a stale future")
    if prompt_net_paise <= 0:
        reasons.append("the SENSEX prompt-lane book net is zero or less")
    return dict(recommendation="NIFTY_ONLY" if reasons else "KEEP_SENSEX_WITH_CAVEAT", reasons=reasons, stale_share=share)


def bars_by_clock(hist, day):
    """Front future (nearest expiry on or after the date): {seconds: (close, volume)} for the date."""
    expiry = hist.execute("SELECT MIN(expiry) FROM candles WHERE kind='future' AND underlying='SENSEX' AND interval='1minute' "
                          "AND substr(datetime,1,10)=? AND expiry>=?", (day, day)).fetchone()[0]
    if expiry is None:
        return None, {}
    rows = hist.execute("SELECT datetime, close, volume FROM candles WHERE kind='future' AND underlying='SENSEX' "
                        "AND interval='1minute' AND expiry=? AND substr(datetime,1,10)=?", (expiry, day))
    return expiry, {int(r[0][11:13]) * 3600 + int(r[0][14:16]) * 60: (r[1], r[2]) for r in rows}


def run():
    C.check_freeze(HERE / "freeze643.json")
    hist = C.history()
    cue_rows, minute_stale, minute_all = [], 0, 0
    for day in C.used_days("SENSEX"):
        cues = C.counts("SENSEX")[day]["clocks"]["E03.2_RAW"]
        if not cues:
            continue
        expiry, bars = bars_by_clock(hist, day)
        for clock, direction in cues:
            last, prev = bars.get(clock - 60), bars.get(clock - 120)
            cue_rows.append(dict(day=day, clock=clock, direction=direction, future_expiry=expiry,
                                 last_bar_stale=is_stale(last), previous_bar_stale=is_stale(prev),
                                 last_volume=None if last is None else last[1], previous_volume=None if prev is None else prev[1]))
    # context: how often is an afternoon minute stale on the cue dates (13:00-14:59)?
    for day in sorted({r["day"] for r in cue_rows}):
        expiry, bars = bars_by_clock(hist, day)
        for sec in range(13 * 3600, 15 * 3600, 60):
            minute_all += 1
            minute_stale += is_stale(bars.get(sec))
    for r in cue_rows:
        r["either_stale"] = r["last_bar_stale"] or r["previous_bar_stale"]
    prompt = [(C.pf_book("SENSEX", d, PROMPT_BOOK), C.pf_book("SENSEX", d, OPPOSITE_BOOK)) for d in C.used_days("SENSEX")]
    prompt_net = sum(p["realized_net"] for p, _ in prompt if p)
    opposite_net = sum(o["realized_net"] for _, o in prompt if o)
    trades = sum(sum(1 for x in p["orders"] if x["side"] == "BUY") for p, _ in prompt if p)
    flags = [r["either_stale"] for r in cue_rows]
    return dict(
        cues=len(cue_rows), dates_with_cue=len({r["day"] for r in cue_rows}),
        last_bar_stale=sum(r["last_bar_stale"] for r in cue_rows), previous_bar_stale=sum(r["previous_bar_stale"] for r in cue_rows),
        either_stale=sum(flags), afternoon_minutes_stale_on_cue_dates=dict(stale=minute_stale, all=minute_all,
                                                                          share=minute_stale / minute_all if minute_all else None),
        prompt_book=dict(net_rupees=prompt_net / 100, opposite_net_rupees=opposite_net / 100, trades=trades),
        decision=recommend(flags, prompt_net), per_cue=cue_rows,
        note="no price scored; the books are read only for their saved net; stale = no row or zero volume in the raw front future")


if __name__ == "__main__":
    out = run()
    C.write_json(sys.argv[1], out)
    print(out["decision"]["recommendation"], out["cues"], out["either_stale"])
