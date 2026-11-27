"""EN460 prerequisite check, B fallback and same-clock capital fixtures."""
from collections import Counter
from dataclasses import dataclass

from common41 import A, ARMS, CELLS, F, HERE, R, drive, freeze, record, sha, verify
from capital39 import Ledger
from integrate40 import path as inherited_fallback
from repair41 import FIFO

STAGE = "integration"
RESERVE = 500_000
PARENT_INDEXES = ("learn-index.json", "learn-stress-index.json", "session-index.json",
                  "policy-index.json", "deterministic-index.json", "wait-index.json", "held-index.json")


@dataclass(frozen=True)
class Intent:
    key: str
    source: str
    symbol: str
    quantity: int
    unit_reserve: int
    incremental_net: int = 0


def reserve_intents(ledger, intents, priority, live_symbols=()):
    """One real allowance for same-clock confirmed admission requests."""
    if priority not in ("B_FIRST", "INCREMENTAL_NET", "RESERVED_5000"):
        raise ValueError(priority)
    if priority == "INCREMENTAL_NET":
        ordered = sorted(intents, key=lambda x: (-x.incremental_net, x.source != "B", x.source, x.key))
    else:
        ordered = sorted(intents, key=lambda x: (x.source != "B", x.source, x.key))
    admitted, reasons, symbols = [], {}, set(live_symbols)
    for item in ordered:
        need = item.quantity*(item.unit_reserve+ledger.fixed_exit)
        room = ledger.allowance-ledger.amounts()["used"]
        if item.symbol in symbols:
            reasons[item.key] = "SYMBOL_ALREADY_BOUND"
        elif item.source != "B" and priority == "RESERVED_5000" and room-need < RESERVE:
            reasons[item.key] = "B_HEADROOM"
        elif not ledger.can_buy(item.key, item.quantity, item.unit_reserve):
            reasons[item.key] = "RISK_OR_SLOT"
        else:
            ledger.record("buy_intent", "BUY_"+item.key, item.key, item.quantity, item.unit_reserve)
            symbols.add(item.symbol)
            admitted.append(item.key)
    return admitted, reasons


def fixture():
    result = {}
    for cell in CELLS["EN460"]:
        p = cell["parameters"]
        m = p["priority"]
        ledger = Ledger(3_000_000, 1_000_000, FIFO, p["slots"], 2_000, "NORMALIZED_M", "NFO")
        b = Intent("book", "B", "OTM", 1, 370_000, 800)
        side = Intent("aux", "AUX", "ITM1", 1, 500_000, 1810)
        overlap = Intent("duplicate", "TEST", "OTM", 1, 200_000, 400)
        filled, veto = reserve_intents(ledger, [side, overlap, b], m)
        assert set(filled).isdisjoint(veto) and len(filled)+len(veto) == 3 and ledger.amounts()["used"] <= 1_000_000
        if m == "B_FIRST":
            assert filled == (["book"] if p["slots"] == 1 else ["book", "aux"])
        if m == "INCREMENTAL_NET":
            assert filled[0] == "aux"
        if m == "RESERVED_5000":
            assert filled == ["book"] and veto["aux"] == "B_HEADROOM"
        recovered = Ledger.restore(ledger.snapshot())
        assert recovered.amounts() == ledger.amounts()
        for k in filled:
            recovered.record("cancel", "BUY_"+k)
        assert recovered.amounts()["used"] == 0 and recovered.cash == 3_000_000
        result[cell["id"]] = dict(admissions=filled, refusals=veto, restart_balances=True,
                                  fixture_has_genuine_conflicting_same_bar_intents=True)
    return result


def earlier_qualification():
    learned = R.read(HERE / "learn-index.json")
    stress = R.read(HERE / "learn-stress-index.json")
    nominated, rejected = [], {}
    for k, v in learned.items():
        if "CTL" in k or not v["gates"].get("ECONOMICALLY_ADMITTED"):
            continue
        pair = v["outer"]["ADMITTED|PRIMARY"]
        arm = stress[k]["metrics"]
        reason = []
        if not all(x["net"] > 0 and not x["unresolved"] for x in pair):
            reason.append("OUTER_BOTH_FILL_OR_RESOLUTION")
        if not all(arm[label]["net"] > 0 and not arm[label]["unresolved"]
                   for label in ("initial_delay", "sale_delay", "extra_spread", "thin")):
            reason.append("REQUIRED_STRESS")
        if reason:
            rejected[k] = reason
        else:
            nominated.append(k)
    return nominated, rejected


def prepare():
    tests = fixture()
    paths = {name: sha(HERE / name) for name in PARENT_INDEXES}
    freeze(STAGE, ("integration41.py", "repair41.py"), CELLS["EN460"],
           dict(parent_receipts=paths, mechanics=tests,
                scope="B fallback only if all auxiliaries fail their prior calibration or standalone execution support."))


def score():
    path = HERE / "integration-index.json"
    assert not path.exists()
    state = verify(STAGE, CELLS["EN460"])
    assert state["counts"]["parent_receipts"] == {name: sha(HERE / name) for name in PARENT_INDEXES}
    approved, rejected = earlier_qualification()
    if approved:
        raise RuntimeError(f"Mixed-source dispatcher required for eligible sources: {approved}")
    shelves = {name: R.read(HERE / name) for name in ("session-index.json", "policy-index.json", "wait-index.json", "held-index.json")}
    assert not any(v["gates"].get("ECONOMICALLY_ADMITTED", 0) for name, data in shelves.items()
                   if name != "policy-index.json" for v in data.values())
    assert not any(all(m["net"] > 0 for m in v["outer"]["PRIMARY"]) for v in shelves["policy-index.json"].values())
    result = {}
    for u, book in F.C.books().items():
        parent = {}
        for slots in (1, 2):
            cache = {}
            # EN445 mode can be reused only with its original two-slot B bank;
            # a separate one-slot reference is emitted below.
            if slots == 2:
                paths = {label+"|"+arm: inherited_fallback(book, arm, {}, 0, "B_FIRST", floor, cache)
                         for label, floor in A.MANDATES.items() for arm in ARMS}
            else:
                paths = {label+"|"+arm: single_slot(book, arm, floor)
                         for label, floor in A.MANDATES.items() for arm in ARMS}
            parent[str(slots)] = {**record(STAGE, f"{u}|B_FIFO|{slots}", paths),
                                  "metrics": {label: z["metrics"] for label, z in paths.items()}}
            print(u, slots, "B-only", flush=True)
        result[u] = parent
    cells = [{"id": x["id"], "parameters": x["parameters"], "status": "B_ONLY_FALLBACK",
              "mechanics": state["counts"]["mechanics"][x["id"]],
              "historical_two_source_dates": 0, "actual_displacement": None}
             for x in CELLS["EN460"]]
    R.atomic(path, dict(cells=cells, fallback=result, admitted_auxiliaries=approved, failed_learned_lanes=rejected,
                       interpretation="No historical integration. The fixtures exercise capital conflicts, not B coexistence."))


def single_slot(book, arm, floor):
    from statistics import mean
    from run39 import verify_day

    case = A.Case("B_FIFO_EN460_ONE", 421, "B", mode=FIFO, slots=1, ticket=2500, quantity="FIT", adds=True)
    prior = A.OPENING
    net = vault = high = dd = 0
    unresolved = False
    rows = []
    for t in book:
        cash = A.OPENING + net - vault
        budget, prior, _ = A.allowance(cash, prior, floor)
        row, _ = A.replay(t, case, arm, cash, 0 if unresolved else budget)
        verify_day(row, t, arm)
        swing = min([0, row["net"], *[x[1] for x in row["marks"]]])
        dd = max(dd, high-net-swing)
        unresolved |= bool(row["unresolved"])
        net += row["net"]
        high = max(high, net)
        vault = max(vault, net//2)
        rows.append(row)
    n = [r["net"] for r in rows]
    return dict(rows=rows, metrics=dict(net=net, ending_liquid=A.OPENING+net-vault, vault=vault, marked_dd=dd,
                                       funded_dates=sum(r["campaigns"] > 0 for r in rows),
                                       cost=sum(r["expenses"] for r in rows),
                                       unresolved=sum(r["unresolved"] for r in rows),
                                       worst_decile=mean(sorted(n)[:max(1, (len(n)+9)//10)]),
                                       without_top={k: net-sum(sorted((v for v in n if v>0), reverse=True)[:k])
                                                    for k in (1, 2, 5)}))


if __name__ == "__main__":
    drive(prepare, score)
