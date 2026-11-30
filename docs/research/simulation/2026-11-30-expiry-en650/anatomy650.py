"""EN650 anatomy, written after the score (description only, never part of the verdict, nothing here was frozen as a rule).

    python -B anatomy650.py results650.json anatomy650.json

Reads results650.json and the index minute rows of the ten S650 afternoons already named there. For each measured burst: did the index keep going or give back in the
minute after the decision (EN644's d1: direction x (close of the bar stamped T - close of the bar stamped T-60) / close of the bar stamped T-60, in bp), and how the ask
change and the print change line up with it; the good and the bad days, bursts, and what E would be without the biggest few. Every number is a description of 32 bursts.
"""
from collections import defaultdict
from pathlib import Path
import json
import math
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "2026-11-30-expiry-en643"))
import en650 as P  # noqa: E402


def rank_correlation(a, b):
    ra, rb = np.argsort(np.argsort(a)), np.argsort(np.argsort(b))
    return float(np.corrcoef(ra, rb)[0, 1]) if len(a) > 2 else None


def main(results_path, out_path):
    results = json.loads(Path(results_path).read_text(encoding="utf-8"))
    base = defaultdict(list)
    for r in results["base"]:
        if r["picked"] and r.get("drop60") is not None:
            base[(r["day"], r["side"])].append(r["drop60"])
    rows = P.excess_rows([b for b in results["bursts"] if b["picked"]], base)
    with P.C.history() as conn:
        bars = {day: P.read_bars(conn, day)[0] for day in sorted({r["day"] for r in rows})}
    for r in rows:
        ix = bars[r["day"]]
        c0, c1 = ix[r["t"] - 1][3], ix[r["t"]][3]
        r["d1_bp"] = (1 if r["side"] == "CALL" else -1) * (c1 - c0) / c0 * 1e4
    mean = lambda v: float(np.mean(v)) if v else None
    cut = lambda label, pick: dict(label=label, n=len(pick), mean_drop60=mean([r["drop60"] for r in pick]), mean_excess=mean([r["excess"] for r in pick]),
                                   mean_ltp_drop60=mean([r["ltp_drop60"] for r in pick if r.get("ltp_drop60") is not None]),
                                   share_ask_fell_at_least_fee=mean([r["drop60"] >= P.THRESHOLD for r in pick]), mean_d1_bp=mean([r["d1_bp"] for r in pick]))
    kept, gave = [r for r in rows if r["d1_bp"] > 0], [r for r in rows if r["d1_bp"] <= 0]
    with P.C.history() as conn:
        opens = {}
        def replay_price(r):
            """The replay's lane A buy price: the open of the option's bar stamped T, rounded up to the tick, plus one tick."""
            key = (r["day"], r["strike"], r["type"])
            if key not in opens:
                opens[key] = P.bar_opens_for(conn, r["day"], (r["strike"], r["type"]))
            o = opens[key].get(r["t"])
            return None if o is None else math.ceil(round(o / P.TICK, 6)) * P.TICK + P.TICK
        gaps = {}
        for label, group in (("bursts", rows), ("base", [b for b in results["base"] if b["picked"]])):
            values = [(r["ask0"] - replay_price(r)) * r["lot"] for r in group if replay_price(r) is not None]
            gaps[label] = dict(n=len(values), mean=mean(values), median=float(np.median(values)) if values else None,
                               share_real_ask_above_replay_price=mean([v > 0 for v in values]), share_within_two_ticks=mean([abs(v) <= 2 * P.TICK * 65 + 1e-9 for v in values]))
    order = sorted(rows, key=lambda r: r["excess"])
    drop_extremes = lambda k: mean([r["excess"] for r in order[k:len(order) - k]])
    sides = {s: [r for r in rows if r["side"] == s] for s in ("CALL", "PUT")}
    day_signs = {d: mean([r["excess"] for r in rows if r["day"] == d]) for d in sorted({r["day"] for r in rows})}
    out = dict(
        note="description only; post-hoc cut after the score; 32 bursts on 9 days",
        index_in_the_next_minute=dict(kept_going=cut("index kept going (d1 > 0)", kept), gave_back=cut("index gave back or stood still (d1 <= 0)", gave),
                                      rank_correlation_drop60_with_d1=rank_correlation([r["drop60"] for r in rows], [r["d1_bp"] for r in rows])),
        by_side_and_index=dict({f"{s} kept going": cut(f"{s} kept going", [r for r in v if r["d1_bp"] > 0]) for s, v in sides.items()},
                               **{f"{s} gave back": cut(f"{s} gave back", [r for r in v if r["d1_bp"] <= 0]) for s, v in sides.items()}),
        days_with_positive_mean_excess=sum(v > 0 for v in day_signs.values()), days_measured=len(day_signs), mean_excess_by_day=day_signs,
        largest=[dict(day=r["day"], t=r["t"], side=r["side"], drop60=r["drop60"], excess=r["excess"], d1_bp=r["d1_bp"]) for r in order[-3:][::-1]],
        smallest=[dict(day=r["day"], t=r["t"], side=r["side"], drop60=r["drop60"], excess=r["excess"], d1_bp=r["d1_bp"]) for r in order[:3]],
        mean_excess_all=mean([r["excess"] for r in rows]), median_excess=float(np.median([r["excess"] for r in rows])),
        mean_excess_without_top_and_bottom=drop_extremes(1), mean_excess_without_top2_and_bottom2=drop_extremes(2),
        share_excess_at_least_fee=mean([r["excess"] >= P.THRESHOLD for r in rows]), share_ask_rose=mean([r["drop60"] < 0 for r in rows]),
        real_ask_against_the_replays_lane_a_buy_price=dict(note="rupees a lot; ask0 is the first snapshot 20-40 s after T, the replay price is the open of the bar stamped T plus one tick",
                                                           **gaps),
        unpicked_bursts=dict(n=sum(not b["picked"] for b in results["bursts"]), of=len(results["bursts"]),
                             by_day={d: sum(1 for b in results["bursts"] if b["day"] == d and not b["picked"]) for d in sorted({b["day"] for b in results["bursts"]})}),
        base_unpicked=dict(n=sum(not b["picked"] for b in results["base"]), of=len(results["base"])))
    P.C.write_json(out_path, out)
    print("anatomy written", out_path)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
