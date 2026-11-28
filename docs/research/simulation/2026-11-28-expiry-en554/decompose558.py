"""EN558 route decomposition from the scored fills (descriptive, added after scoring).

For every funded campaign: sale premium minus buy premium equals the option
mid change between the buy and sale packets, less the entry cost above the
entry mid, less the exit cost below the sale mid. Fees are separate. No Greek
model and no new decision, fill or price assumption.
"""
from math import isclose

import study554 as T
from study554 import DELAYS, HERE, PARENT, PROFILES, read, write
import compare554 as C


def mid(tape, token, packet):
    q = tape.row(token, packet)
    return (q.bid[0][0] + q.ask[0][0]) / 2 if q.bid and q.ask else None


def decompose(tape, row):
    total = dict(funded=0, nonfills=0, intents=len(row["trace"]), premium=0, mid_change=0.0,
                 entry_cost_above_mid=0.0, exit_cost_below_mid=0.0, fees=0, net=0,
                 unmeasured=0, one_sided_mid_missing=0)
    for t in row["trace"]:
        buys = [o for o in row["orders"] if o["key"] == t["key"] and o["side"] == "BUY"]
        if not buys:
            total["nonfills"] += 1
            continue
        buy, = buys
        sales = [o for o in row["orders"] if o["key"] == t["key"] and o["side"] == "SELL"]
        total["funded"] += 1
        if sum(o["units"] for o in sales) != buy["units"]:
            total["unmeasured"] += 1
            continue
        entry_mid = mid(tape, buy["token"], buy["packet"])
        sale_mids = [mid(tape, o["token"], o["packet"]) for o in sales]
        if entry_mid is None or any(m is None for m in sale_mids):
            total["one_sided_mid_missing"] += 1
            continue
        gross = sum(o["premium"] for o in sales) - buy["premium"]
        change = sum((m - entry_mid) * o["units"] for m, o in zip(sale_mids, sales))
        entry_cost = buy["premium"] - entry_mid * buy["units"]
        exit_cost = sum(m * o["units"] - o["premium"] for m, o in zip(sale_mids, sales))
        assert isclose(gross, change - entry_cost - exit_cost, abs_tol=1e-6)
        fees = buy["fees"] + sum(o["fees"] for o in sales)
        total["premium"] += buy["premium"]
        total["mid_change"] += change
        total["entry_cost_above_mid"] += entry_cost
        total["exit_cost_below_mid"] += exit_cost
        total["fees"] += fees
        total["net"] += gross - fees
    for key in ("mid_change", "entry_cost_above_mid", "exit_cost_below_mid"):
        total[key] = round(total[key], 2)
    total["net_per_100_premium"] = (round(100 * total["net"] / total["premium"], 3)
                                    if total["premium"] else None)
    return total


def pool(parts):
    keys = ("funded", "nonfills", "intents", "premium", "mid_change", "entry_cost_above_mid",
            "exit_cost_below_mid", "fees", "net", "unmeasured", "one_sided_mid_missing")
    out = {k: round(sum(p[k] for p in parts), 2) for k in keys}
    out["net_per_100_premium"] = round(100 * out["net"] / out["premium"], 3) if out["premium"] else None
    return out


def main():
    spec, tape, arms = T.context()
    data = read(HERE / "EN558-Q.json")
    archive = read(PARENT / "EN527-Q.json")
    out = dict(identity="gross = mid change - entry cost above mid - exit cost below mid; net = gross - fees",
               result_blob=T.blobs([HERE / "EN558-Q.json"]), whole_books={}, one_lot_cohorts={})
    for profile in PROFILES:
        for scenario in DELAYS:
            label = f"{profile}|{scenario}|base"
            out["whole_books"][f"OTM-reference|{label}"] = decompose(tape, archive[f"retest|{label}"])
            for arm in ("EN558-ATM", "EN558-ITM1"):
                out["whole_books"][f"{arm}|{label}"] = decompose(tape, data["records"][f"{arm}|{label}"])
    for key, rows in data["cohorts"].items():
        out["one_lot_cohorts"][key] = pool([decompose(tape, row) for row in rows])
    for key, value in [*out["whole_books"].items(), *out["one_lot_cohorts"].items()]:
        if value["unmeasured"] == 0 and value["one_sided_mid_missing"] == 0:
            print(key, {k: value[k] for k in ("funded", "nonfills", "premium", "mid_change",
                                              "entry_cost_above_mid", "exit_cost_below_mid", "fees",
                                              "net", "net_per_100_premium")})
        else:
            print(key, value)
    write(HERE / "EN558-decomposition.json", out)


if __name__ == "__main__":
    main()
