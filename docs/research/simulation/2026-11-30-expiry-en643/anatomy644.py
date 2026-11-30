"""EN644 anatomy (description only, run after the frozen decision): where lanes A, B1 and B2 won and lost, and which cues
each lane added or dropped compared with E03.2 as it is (lane A, the prompt book). No rule or decision depends on it.

    python -B anatomy644.py <out.json>
"""
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent.parent.parent
for p in (str(REPO), str(HERE.parent / "2026-11-29-expiry-en584"), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
import common643 as C  # noqa: E402
import en644 as X  # noqa: E402


def main(out):
    lanes = {k: {} for k in ("A", "B1", "B2")}
    reasons = {k: Counter() for k in lanes}
    for day in C.used_days("NIFTY"):
        row = C.counts("NIFTY")[day]
        cues = [tuple(c) for c in row["clocks"]["E03.2_RAW"]]
        if not cues:
            continue
        books = X.run_lanes(X.make_tape(day, row), cues)
        for lane, shift in (("A", 0), ("B1", 0), ("B2", 60)):
            sells = {o["key"]: o for o in books[lane]["orders"] if o["side"] == "SELL"}
            for cue, (buy, sell) in X.lane_trades(books[lane], shift).items():
                lanes[lane][(day, cue)] = X.trade_net(buy, sell) / 100
                reasons[lane][sells[buy["key"]]["reason"] if buy["key"] in sells else "UNSOLD"] += 1
    def stats(d):
        v = list(d.values())
        return dict(trades=len(v), winners=sum(x > 0 for x in v), net=round(sum(v), 2), mean=round(sum(v) / len(v), 2) if v else None)
    a, b1, b2 = lanes["A"], lanes["B1"], lanes["B2"]
    both = set(a) & set(b1)
    out_data = dict(
        lanes={k: dict(stats(v), exit_reasons=dict(reasons[k])) for k, v in lanes.items()},
        dropped_by_B1_vs_A=dict(stats({k: a[k] for k in set(a) - set(b1)}), cues=sorted(map(list, set(a) - set(b1)))),
        added_by_B1_vs_A=stats({k: b1[k] for k in set(b1) - set(a)}),
        same_cue_in_A_and_B1=dict(A=stats({k: a[k] for k in both}), B1=stats({k: b1[k] for k in both})),
        dropped_by_B2_vs_A=stats({k: a[k] for k in set(a) - set(b2)}), added_by_B2_vs_B1=stats({k: b2[k] for k in set(b2) - set(b1)}),
        dropped_by_B2_vs_B1=stats({k: b1[k] for k in set(b1) - set(b2)}),
        same_cue_in_A_and_B2=dict(A=stats({k: a[k] for k in set(a) & set(b2)}), B2=stats({k: b2[k] for k in set(a) & set(b2)})))
    by_date = defaultdict(float)
    for k in both:
        by_date[k[0]] += b1[k] - a[k]
    ranked = sorted(by_date.items(), key=lambda kv: kv[1])
    out_data["B1_minus_A_by_date"] = dict(best=ranked[-3:][::-1], worst=ranked[:3], dates=len(ranked))
    C.write_json(out, out_data)
    print(out_data["lanes"]["A"]["net"], out_data["lanes"]["B1"]["net"], out_data["lanes"]["B2"]["net"])


if __name__ == "__main__":
    main(sys.argv[1])
