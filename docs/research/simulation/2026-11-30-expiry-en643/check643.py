"""Separate rebuild of EN643 from the saved order rows. Imports nothing from the study.

    python -B check643.py <results643.json> <out.json>

It re-prices every saved NIFTY lot with its own loops (order by order, totals first, no trade pairing helper), finds each
break-even brokerage by bisection instead of the closed form, and checks the saved sale rates for the 0.15% STT.
"""
from pathlib import Path
import json
import sys

SIM = Path(__file__).resolve().parent.parent
BOOKS = {"en584": SIM / "2026-11-29-expiry-en584/_local/benchmark-books", "pf": SIM / "2026-11-29-expiry-sensex-open/_local/books"}
LANES = {"B1_1tick": ("en584", "E03.2_RAW|0.25|1|0|0"), "B1_1tick_strict": ("en584", "E03.2_RAW|0.25|1|0|1"),
         "B1_3tick": ("en584", "E03.2_RAW|0.25|3|0|0"), "A_1tick": ("pf", "E032|CHOSEN|PROMPT|1"),
         "A_20tick": ("pf", "E032|CHOSEN|PROMPT|20")}
rates = json.loads((SIM / "2026-11-27-expiry-en476/economics-coverage43.json").read_text(encoding="utf-8"))["days"]["NIFTY"]
days = sorted(json.loads((SIM / "2026-11-29-expiry-en584/benchmark-counts.json").read_text(encoding="utf-8"))["NIFTY"]["sessions"])


def orders_of(lane):
    source, key = LANES[lane]
    for day in days:
        book = json.loads((BOOKS[source] / f"NIFTY-{day}.json").read_text(encoding="utf-8"))["books"][key]
        yield day, book


def net_total(lane, brokerage, lots, year=None):
    fixed = round(brokerage * 118)                 # paise, with 18% GST
    total = 0
    for day, book in orders_of(lane):
        if year and day[:4] != year:
            continue
        buy_rate, sell_rate = rates[day]["tariff_component_proxy"]
        sold = {o["key"] for o in book["orders"] if o["side"] == "SELL"}
        for o in book["orders"]:
            if o["side"] == "BUY":
                paid = lots * o["premium"]
                total -= paid + fixed + round(paid * buy_rate)
                if o["key"] not in sold:
                    continue
            else:
                got = lots * o["premium"]
                total += got - fixed - round(got * sell_rate)
    return total


def break_even_by_search(lane, year=None):
    """Largest brokerage in rupees (0.001 step) with a non-negative one-lot net; None if negative even at Rs 0."""
    if net_total(lane, 0, 1, year) < 0:
        return None
    lo, hi = 0.0, 2000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if net_total(lane, mid, 1, year) >= 0:
            lo = mid
        else:
            hi = mid
    return lo


def main(results, out):
    mine = json.loads(Path(results).read_text(encoding="utf-8"))
    report, mismatches, compared = {}, [], 0
    for lane in LANES:
        saved = 0
        for day, book in orders_of(lane):
            saved += book["realized_net"]
        got = mine["lanes"][lane]
        if net_total(lane, 20, 1) != saved:
            mismatches.append((lane, "saved net", net_total(lane, 20, 1), saved))
        for b in (0, 10, 15, 20):
            for k in (1, 2, 3):
                compared += 1
                if net_total(lane, b, k) != got["grid"][f"b{b}_k{k}"]["net"]:
                    mismatches.append((lane, b, k, net_total(lane, b, k), got["grid"][f"b{b}_k{k}"]["net"]))
                for y in ("2024", "2025", "2026"):
                    compared += 1
                    if net_total(lane, b, k, y) != got["grid"][f"b{b}_k{k}"]["by_year"].get(y, 0):
                        mismatches.append((lane, b, k, y))
        be = break_even_by_search(lane)
        mine_be = got["break_even"]["break_even_brokerage_rupees_before_gst"]
        compared += 1
        if (be is None) != (mine_be is None) or (be is not None and abs(be - mine_be) > 0.01):
            mismatches.append((lane, "break-even", be, mine_be))
        for y in ("2024", "2025", "2026"):
            be_y = break_even_by_search(lane, y)
            mine_y = got["break_even_by_year"][y]["break_even_brokerage_rupees_before_gst"]
            compared += 1
            if (be_y is None) != (mine_y is None) or (be_y is not None and abs(be_y - mine_y) > 0.01):
                mismatches.append((lane, "break-even", y, be_y, mine_y))
        report[lane] = dict(saved_net_paise=saved, break_even_by_search=be)
    wrong = [d for d in days if abs(rates[d]["tariff_component_proxy"][1] - (0.0019204 if d >= "2026-04-01" else 0.0014204)) > 1e-6]
    drift = 0
    for lane in ("B1_1tick", "A_1tick"):
        for day, book in orders_of(lane):
            for o in book["orders"]:
                if o["side"] == "SELL":
                    drift += o["fees"] - 2360 != round(o["premium"] * rates[day]["tariff_component_proxy"][1])
    Path(out).write_bytes((json.dumps(dict(compared=compared, mismatches=mismatches, lanes=report, wrong_rate_sessions=wrong,
                                           saved_sale_fee_drift=drift), indent=1) + "\n").encode("utf-8"))
    print("compared", compared, "mismatches", len(mismatches), "wrong stt sessions", len(wrong), "fee drift", drift)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
