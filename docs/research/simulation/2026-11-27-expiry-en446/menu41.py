"""EN454/EN458 feasibility yields before an economically supported parent."""
from collections import Counter
import math

import numpy as np

from action41 import C, bind, sources
from common41 import A, CELLS, HERE, R, drive, freeze, verify

STAGE = "menu"
MENUS = {
    "FIXED_ITM1_20": (("ITM1",), (20,)),
    "NEAR_10_20": (("ATM", "ITM1"), (10, 20)),
    "ALL_10_20_40": (C.CONTRACTS, (10, 20, 40)),
}
PARENT = "EN453:0002"


def batch_reserve(spec, limit, lots):
    return A.old_risk.reserve(spec, limit, lots)


def after_cost_per_batch(spec, buy, sell, lots):
    return (C.L.paise(spec.lot*sell*lots) - A.old_risk.fee(spec, sell, lots, False)
            - C.L.paise(spec.lot*buy*lots) - A.old_risk.fee(spec, buy, lots, True))


def inventory(u):
    output = {}
    for t in C.books()[u]:
        menu = {c: Counter() for c in C.CONTRACTS}
        size = {lot: Counter() for lot in (1, 2, 3)}
        spec = C.R.L4.spec_of(t)
        for e in sources(t, "EN437_CENTRAL"):
            for side in (1, -1):
                ev = C.Event(e.bar, side, e.origin)
                for c, m in menu.items():
                    m["REQUESTED"] += 1
                    why, action = bind(t, ev, source="EN437_CENTRAL" if c != "ORIGINAL_OTM" else "ACTIVE", contract=c)
                    m[why] += 1
                    if action is not None:
                        m["FITS_8000"] += action.reserve <= 800_000
                        m["FITS_10000"] += action.reserve <= 1_000_000
                    if c != "ITM1":
                        continue
                    for lots, counts in size.items():
                        counts["REQUESTED"] += 1
                        if action is None:
                            counts[why] += 1
                            continue
                        capacity = math.floor(.2*t.q[e.bar, action.j, 4]/spec.lot)
                        risk = batch_reserve(spec, action.limit, lots)
                        counts["KNOWN"] += 1
                        counts["CAPACITY"] += capacity >= lots
                        counts["FITS_8000_AND_CAPACITY"] += capacity >= lots and risk <= 800_000
                        counts["FITS_10000_AND_CAPACITY"] += capacity >= lots and risk <= 1_000_000
        output[t.day] = dict(contracts=menu, same_contract_initial_orders=size)
    return output


def self_check():
    t = C.books()["NIFTY"][0]
    spec = C.R.L4.spec_of(t)
    for lots in (1, 2, 3):
        assert batch_reserve(spec, 80., lots) >= C.L.paise(spec.lot*80.*lots)
    assert batch_reserve(spec, 80., 3) < 3*batch_reserve(spec, 80., 1)
    assert after_cost_per_batch(spec, 80., 82., 3) > 3*after_cost_per_batch(spec, 80., 82., 1)


def cases():
    return dict(menus=MENUS, parent=PARENT, cells=CELLS["EN454"]+CELLS["EN458"],
                admission="Parent regularized ordered model must open an earlier funded economic gate.")


def prepare():
    self_check()
    diag = {u: inventory(u) for u in C.books()}
    freeze(STAGE, ("menu41.py", "action41.py", "learn41.py"), cases(),
           dict(known_decision_only=diag, fixed_fee_order_fixture=True))


def score():
    out = HERE / "menu-feasibility.json"
    assert not out.exists()
    seal = verify(STAGE, cases())
    p = R.read(HERE / "learn-index.json")
    gates = {}
    for u in C.books():
        gates[u] = p[u+"|"+PARENT]["gates"]
        assert gates[u].get("ECONOMICALLY_ADMITTED", 0) == 0, "Bind a funded menu before continuation"
    eligibility = {}
    for u, days in seal["counts"]["known_decision_only"].items():
        menus = {k: Counter() for k in C.CONTRACTS}
        sizes = {k: Counter() for k in ("1", "2", "3")}
        for row in days.values():
            for c, x in row["contracts"].items():
                menus[c].update(x)
            for n, x in row["same_contract_initial_orders"].items():
                sizes[n].update(x)
        eligibility[u] = dict(menus=menus, sizes=sizes)
    R.atomic(out, dict(cells=cases()["cells"], confirmed_parent_gates=gates, eligibility=eligibility,
                       status="STOPPED_AT_PARENT_GATE", funded_variations=0))
    print("12 cells: bound-action feasibility only; no EN453 ordered parent admitted", flush=True)


if __name__ == "__main__":
    drive(prepare, score)
