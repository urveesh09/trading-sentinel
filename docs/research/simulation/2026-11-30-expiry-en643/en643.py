"""EN643: what E03.2 pays. Accounting on the saved NIFTY books; no new replay, no price scored.

    python -B en643.py <out.json>

Every saved book is one lot per order. Re-pricing at brokerage b (rupees, before 18% GST) and k lots per order:
premium and the percentage charges scale with k, the fixed brokerage does not. At Rs 20 and one lot the result
must equal the saved books to the paisa, or the run stops.
"""
from collections import defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common643 as C  # noqa: E402

LANES = {  # name -> (source, key). Primary: the two 1-tick lanes. The rest are stress levels.
    "B1_1tick": ("en584", "E03.2_RAW|0.25|1|0|0"),
    "B1_1tick_strict": ("en584", "E03.2_RAW|0.25|1|0|1"),
    "B1_3tick": ("en584", "E03.2_RAW|0.25|3|0|0"),
    "A_1tick": ("pf", "E032|CHOSEN|PROMPT|1"),
    "A_20tick": ("pf", "E032|CHOSEN|PROMPT|20"),
}
PRIMARY = ("B1_1tick", "A_1tick")
BROKERAGE = (0, 10, 15, 20)
LOTS = (1, 2, 3)
STT_CHANGE = "2026-04-01"


def trades_of(book):
    """(buy, sell or None) per lot, in order. An unsold lot loses its cost."""
    sells = {o["key"]: o for o in book["orders"] if o["side"] == "SELL"}
    return [(o, sells.get(o["key"])) for o in book["orders"] if o["side"] == "BUY"]


def reprice(buy, sell, rates, brokerage, lots):
    """Net of one trade, paise, with `lots` lots in each order and the given brokerage in rupees."""
    fixed = C.brokerage_paise(brokerage)
    b_rate, s_rate = rates
    cost = lots * buy["premium"] + fixed + round(lots * buy["premium"] * b_rate)
    if sell is None:
        return -cost
    return lots * sell["premium"] - fixed - round(lots * sell["premium"] * s_rate) - cost


def split(buy, sell, rates, lots=1):
    """gross, variable (percentage) fees, orders, for `lots` lots, brokerage excluded."""
    b_rate, s_rate = rates
    gross = lots * ((sell["premium"] if sell else 0) - buy["premium"])
    variable = round(lots * buy["premium"] * b_rate) + (round(lots * sell["premium"] * s_rate) if sell else 0)
    return gross, variable, 2 if sell else 1


def collect(lane):
    source, key = LANES[lane]
    load = C.en584_book if source == "en584" else C.pf_book
    cov = C.coverage("NIFTY")
    rows = []
    for day in C.used_days("NIFTY"):
        book = load("NIFTY", day, key)
        if book is None:
            continue
        rates = tuple(cov[day]["tariff_component_proxy"])
        for buy, sell in trades_of(book):
            rows.append(dict(day=day, buy=buy, sell=sell, rates=rates, saved=book["realized_net"]))
    return rows


def saved_totals(lane):
    source, key = LANES[lane]
    load = C.en584_book if source == "en584" else C.pf_book
    total, unsold = 0, 0
    for day in C.used_days("NIFTY"):
        book = load("NIFTY", day, key)
        if book:
            total += book["realized_net"]
            unsold += sum(1 for b, s in trades_of(book) if s is None)
    return total, unsold


def summarise(rows, brokerage, lots):
    nets = defaultdict(int)
    for r in rows:
        nets[r["day"]] += reprice(r["buy"], r["sell"], r["rates"], brokerage, lots)
    flat = [reprice(r["buy"], r["sell"], r["rates"], brokerage, lots) for r in rows]
    best = sorted(nets, key=lambda d: (-nets[d], d))[:2]
    return dict(trades=len(rows), dates=len(nets), net=sum(flat), winners=sum(x > 0 for x in flat),
                net_without_best_two_dates=sum(nets.values()) - sum(nets[d] for d in best),
                by_year={y: sum(v for d, v in nets.items() if d[:4] == y) for y in sorted({d[:4] for d in nets})})


def breakeven(rows):
    """Closed form on the 1-lot rows. net(b, k) = k*(G - V) - orders*F(b)."""
    gross = variable = orders = 0
    for r in rows:
        g, v, o = split(r["buy"], r["sell"], r["rates"])
        gross, variable, orders = gross + g, variable + v, orders + o
    before = gross - variable
    out = dict(trades=len(rows), orders=orders, gross=gross, percentage_fees=variable, gross_less_percentage_fees=before)
    if before > 0:
        out["break_even_brokerage_rupees_before_gst"] = round(before / orders / (100 * C.GST), 2)
        out["break_even_lots_at"] = {str(b): round(orders * C.brokerage_paise(b) / before, 2) for b in BROKERAGE if b}
    else:
        out["break_even_brokerage_rupees_before_gst"] = None
        out["break_even_lots_at"] = None
    return out


def check_stt():
    """Every NIFTY session in the saved books carries the dated sale rate, and 0.15% STT from 2026-04-01."""
    cov = C.coverage("NIFTY")
    days = C.used_days("NIFTY")
    from_april = [d for d in days if d >= STT_CHANGE]
    bad = [d for d in days if abs(cov[d]["tariff_component_proxy"][1] - C.expected_sale_rate(d)) > 1e-6]
    drift = 0
    for lane in ("B1_1tick", "A_1tick"):
        for r in collect(lane):
            if r["sell"] is not None:
                fee = r["sell"]["fees"] - C.FIXED_NOW
                drift += fee != round(r["sell"]["premium"] * r["rates"][1])
    return dict(sessions=len(days), sessions_from_2026_04_01=len(from_april), wrong_rate_sessions=bad,
                saved_sale_fees_not_equal_to_rate_times_premium=drift,
                verdict="OK_NO_FIX_NEEDED" if not bad and not drift else "FIX_NEEDED")


def run():
    C.check_freeze(HERE / "freeze643.json")
    out = dict(note="accounting on saved books; no replay, no price scored", brokerage_rupees=list(BROKERAGE),
               lots_per_order=list(LOTS), stt=check_stt(), lanes={})
    for lane in LANES:
        rows = collect(lane)
        total, unsold = saved_totals(lane)
        base = summarise(rows, 20, 1)
        sold_net = sum(reprice(r["buy"], r["sell"], r["rates"], 20, 1) for r in rows if r["sell"] is not None)
        if sold_net != total:
            raise AssertionError(f"{lane}: re-priced net {sold_net} differs from saved {total}")
        grid = {f"b{b}_k{k}": summarise(rows, b, k) for b in BROKERAGE for k in LOTS}
        by_year = {y: breakeven([r for r in rows if r["day"][:4] == y]) for y in sorted({r["day"][:4] for r in rows})}
        out["lanes"][lane] = dict(saved_net_paise=total, unsold_lots=unsold, reconciles_at_rs20_one_lot=sold_net == total,
                                  grid=grid, break_even=breakeven(rows), break_even_by_year=by_year)
    return out


if __name__ == "__main__":
    result = run()
    C.write_json(sys.argv[1], result)
    for lane in PRIMARY:
        g = result["lanes"][lane]
        print(lane, "net@Rs20x1", g["grid"]["b20_k1"]["net"] / 100, "break-even brokerage",
              g["break_even"]["break_even_brokerage_rupees_before_gst"], "stt", result["stt"]["verdict"])
