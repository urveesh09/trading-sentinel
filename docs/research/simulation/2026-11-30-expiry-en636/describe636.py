"""Description of EN636's loss by cost (post-scoring, exact weights, no new draws).

    python -B describe636.py <tickets636.json> <out.json>

Weights are the same as the draws: each date counts equally, each (clock, side) pair equally within a date, each
fillable ticket equally within a pair. Rupees, one lot. "Before fees" = settlement value less premium paid.
"""
from pathlib import Path
import json
import sys


def main(tickets_path, out_path):
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(out_path)
    data = json.loads(Path(tickets_path).read_text(encoding="utf-8"))
    out = {}
    for arm, flag in (("R-CHEAP", "cheap"), ("R-ATM", "atm")):
        acc = dict(premium=[], buy_fee=[], out_gross=[], out_fee=[], net=[], itm=[], mult=[])
        for dd in data["dates"]:
            pairs = {}
            for x in dd["tickets"]:
                if x[flag] and x["runs"]["1x/hold"]["filled"]:
                    pairs.setdefault((x["t"], x["right"]), []).append(x["runs"]["1x/hold"])
            if not pairs:
                continue
            row = {k: [] for k in acc}
            for runs in pairs.values():
                n = len(runs)
                row["premium"].append(sum(r["premium"] for r in runs) / n / 100)
                row["buy_fee"].append(sum(r["buy_fee"] for r in runs) / n / 100)
                row["out_gross"].append(sum(r["out_gross"] for r in runs) / n / 100)
                row["out_fee"].append(sum(r["out_fee"] for r in runs) / n / 100)
                row["net"].append(sum(r["net"] for r in runs) / n / 100)
                row["itm"].append(sum(r["out_gross"] > 0 for r in runs) / n)
                row["mult"].append(sum((r["out_gross"] - r["out_fee"]) / (r["premium"] + r["buy_fee"]) for r in runs) / n)
            for k in acc:
                acc[k].append(sum(row[k]) / len(row[k]))
        m = {k: sum(v) / len(v) for k, v in acc.items()}
        out[arm] = dict(
            mean_premium=round(m["premium"], 2), mean_buy_fee=round(m["buy_fee"], 2), mean_settlement_value=round(m["out_gross"], 2),
            mean_exercise_cost=round(m["out_fee"], 2), mean_before_fees=round(m["out_gross"] - m["premium"], 2),
            mean_net=round(m["net"], 2), buy_fee_share_of_outlay_pct=round(100 * m["buy_fee"] / (m["premium"] + m["buy_fee"]), 1),
            in_the_money_pct=round(100 * m["itm"], 2), mean_proceeds_per_rupee_staked=round(m["mult"], 3))
    out_path.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
