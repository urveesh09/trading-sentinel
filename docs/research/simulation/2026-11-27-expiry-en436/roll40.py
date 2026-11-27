"""Non-atomic directional rolls and earlier-date auxiliary eligibility."""
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache
from unittest.mock import patch
import argparse

import numpy as np

import adaptive40 as Adaptive
import core40 as C
import entry40 as Entry
import wallet40 as W
from core40 import A, HERE, L, R
from run39 import digest

FREEZE = HERE/"roll-and-wallet-freeze.json"
INDEX = HERE/"roll-and-wallet-index.json"
LABEL = W.label
ARMS = ("ordinary", "adverse")


def milestone(t, action, arm, atr_multiple):
    original = LABEL(t, action, arm)
    if original.filled is None or original.decision is None:
        return original
    sp = R.L4.spec_of(t)
    debit = L.gross(sp, original.buy)+L.fee(sp, original.buy, True)
    anchor = t.x[original.filled, 0]
    end = original.decision + (original.reason in ("TIME", "TARGET"))
    for k in range(original.filled, end):
        if t.minute[k] >= C.FLAT or action.side*(t.close[k]-anchor) < atr_multiple*action.atr:
            continue
        mid = t.q[k, action.j, 3]
        if not np.isfinite(mid) or mid <= 0:
            continue
        bid = R.L4.bid_of(mid)
        mark = L.gross(sp, bid)-L.fee(sp, bid, False)-debit
        if mark <= 0:
            continue
        sale, price = Adaptive.next_sell(t, action, k, arm)
        if sale is None:
            return C.Outcome("UNRESOLVED", k, original.filled, None, original.buy, None, -debit, mark)
        net = L.gross(sp, price)-L.fee(sp, price, False)-debit
        return C.Outcome("ROLL_SALE", k, original.filled, sale, original.buy, price, net, mark)
    return original


def otm(t, action, arm):
    memo = C.cache(t, "roll_otm")
    key = (action.bar, action.j, arm, action.horizon)
    if key in memo:
        return memo[key]
    case = A.Case("EN442_DESTINATION_CONTROL", 422, "ACTIVE", policy="B_PREMIUM_LEASE")
    raw, _ = A.replay(t, case, arm, A.OPENING, C.CAP, [A.Event(action.bar, action.side, action.episode)])
    orders = raw["orders"]
    if not orders:
        answer = C.Outcome("NONFILL", cancel_at=min(t.n-1, action.bar+2))
    else:
        buy = orders[0]
        assert buy["side"] == "BUY" and buy["j"] == action.j and buy["price"] <= action.limit
        debit = buy["premium"] + buy["fees"]
        proposed_sale = orders[-1] if len(orders) > 1 else None
        deadline = min(C.FLAT, int(t.minute[buy["i"]])-1+action.horizon)
        k = int(np.searchsorted(t.minute, deadline))
        if proposed_sale is not None and proposed_sale["decision_i"] <= k:
            sale = proposed_sale
            answer = C.Outcome(sale["reason"], sale["decision_i"], buy["i"], sale["i"], buy["price"],
                               sale["price"], sale["premium"]-sale["fees"]-debit)
        else:
            sale, price = Adaptive.next_sell(t, action, k, arm)
            sp = R.L4.spec_of(t)
            net = L.gross(sp, price)-L.fee(sp, price, False)-debit if price is not None else -debit
            answer = C.Outcome("TIME" if price is not None else "UNRESOLVED", k, buy["i"], sale,
                               buy["price"], price, net)
    memo[key] = answer
    return answer


def destination(t, action, contract, bar, source):
    return C.bind(t, C.Event(bar, action.side, action.episode), contract,
                  source=source, horizon=10)[1]


def replay_day(t, starters, arm, cash, allowance, contract, multiple, flavor, counts):
    accepted = []
    descendants = {}
    free_bar = -1
    if flavor == "KEEP_STARTER":
        return W.book_day(t, starters, arm, cash, allowance, "FIFO_LOT")
    if flavor == "DIRECT_DESTINATION":
        accepted = [destination(t, a, contract, a.bar, "ACTIVE") for a in starters]
        accepted = [replace(a, vintage="ROLL_DESTINATION") for a in accepted if a is not None]
    def override(tn, a, scenario):
        if a.vintage == "ROLL_DESTINATION":
            return otm(tn, a, scenario) if a.contract == "ORIGINAL_OTM" else LABEL(tn, a, scenario)
        key = (a.bar, a.j)
        if key not in descendants:
            descendants[key] = milestone(tn, a, scenario, multiple)
        return descendants[key]
    with patch.object(W, "label", override):
        if flavor == "DIRECT_DESTINATION":
            return W.book_day(t, accepted, arm, cash, allowance, "FIFO_LOT")
        for action in starters:
            if action.bar < free_bar:
                continue
            receipt = W.book_day(t, [*accepted, action], arm, cash, allowance, "FIFO_LOT")
            new = any(row[1] == action.bar and row[2] == "BUY_INTENT" and row[3]["j"] == action.j
                      for row in receipt["decisions"])
            if not new:
                continue
            accepted.append(action)
            outcome = descendants[action.bar, action.j]
            free_bar = (outcome.cancel_at if outcome.filled is None else
                        outcome.sold if outcome.sold is not None else t.n)
            if outcome.reason != "ROLL_SALE" or flavor == "CLOSE_WITHOUT_REPLACEMENT":
                continue
            counts["CONFIRMED_STARTER_SALES"] += 1
            # Release must precede both the choice and new order, and a second
            # purchase must consume a full new reserve on the same ledger.
            roll = destination(t, action, contract, outcome.sold, "ACTIVE")
            if roll is None:
                counts["MISSING_REPLACEMENT"] += 1
                continue
            roll = replace(roll, vintage="ROLL_DESTINATION")
            both = W.book_day(t, [*accepted, roll], arm, cash, allowance, "FIFO_LOT")
            attempted = any(row[2] == "BUY_INTENT" and row[3]["vintage"] == "ROLL_DESTINATION" and
                            row[1] == outcome.sold for row in both["decisions"])
            if not attempted:
                counts["REPLACEMENT_RISK_REFUSAL"] += 1
                continue
            accepted.append(roll)
            counts["REPLACEMENT_ATTEMPT"] += 1
            z = override(t, roll, arm)
            counts["REPLACEMENT_FUNDED"] += z.filled is not None
            free_bar = z.cancel_at if z.filled is None else z.sold if z.sold is not None else t.n
            assert free_bar is not None
        return W.book_day(t, accepted, arm, cash, allowance, "FIFO_LOT")


def rolls(book, cell):
    spec = cell["parameters"]
    origin, dest = spec["roll"].split("_TO_")
    multiple = spec["milestone_ATR20"]
    cases = ("ROLL", "KEEP_STARTER", "CLOSE_WITHOUT_REPLACEMENT", "DIRECT_DESTINATION")
    actions = {t.day: Entry.plans(t, Entry.Case("EN442", contract=origin, source="EVENT"))[0] for t in book}
    original = W.book_day
    full, results = {}, {}
    for flavor in cases:
        for arm in ARMS:
            counts = Counter()
            # The continuous wrapper feeds the actual liquid cash for each replay day.
            def run(t, starters, mode_arm, cash, budget, mode, slots):
                with patch.object(W, "book_day", original):
                    return replay_day(t, starters, mode_arm, cash, budget, dest, multiple, flavor, counts)
            with patch.object(W, "book_day", run):
                path = W.path(book, actions, arm, A.MANDATES["PRIMARY"], "FIFO_LOT")
            key = f"{flavor}|{arm}"
            full[key] = path
            results[key] = dict(metrics=path["metrics"], transition_counts=counts)
    return dict(paths=full, results=results)


def parent_gates(u, entry_index):
    positions = {"EN436": "EN436:0003", "EN437": "EN437:0003"}
    parents = {}
    for name, cell in positions.items():
        rec = entry_index[f"{u}|{cell}"]
        raw = HERE/"_local"/rec["file"]
        assert R.sha(raw) == rec["sha256"]
        book = R.read(raw)
        arms = {a: book["INDEPENDENT|"+a]["days"] for a in ARMS}
        dates = [r["day"] for r in arms["ordinary"]]
        candidates = []
        for i, date in enumerate(dates):
            prev = [j for j in range(max(0, i-60), i)
                    if any(arms[arm][j]["actions"].get("ATTEMPT", 0) for arm in ARMS)][-10:]
            evidence = [W.metrics([arms[arm][j] for j in prev]) for arm in ARMS]
            allow = len(prev) == 10 and all(s["net"] > 0 and s["funded_dates"] >= 5 and s["campaigns"] >= 10 and
                                           not s["unresolved"] for s in evidence)
            candidates.append(dict(date=date, previous=[dates[j] for j in prev], allow=allow,
                                   evidence=[{k: s[k] for k in ("net", "funded_dates", "campaigns", "unresolved")}
                                             for s in evidence]))
        parents[name] = candidates
    return parents


def prepare():
    assert not FREEZE.exists()
    Entry.guard(Entry.FREEZE)
    counts = {}
    for u, book in C.books().items():
        for cell in C.FAMILIES["EN442"]:
            spec = cell["parameters"]
            origin = spec["roll"].split("_TO_")[0]
            by = {t.day: len(Entry.plans(t, Entry.Case("EN442", contract=origin, source="EVENT"))[0]) for t in book}
            counts[f"{u}|{cell['id']}"] = by
    R.atomic(FREEZE, dict(files={"roll40.py": R.sha(HERE/"roll40.py")},
                         parents={p.name: R.sha(p) for p in (Entry.FREEZE, Adaptive.FREEZE)},
                         cells=C.FAMILIES["EN442"], counts=counts, integration=C.FAMILIES["EN445"],
                         gate="Most recent ten reachable parent dates inside prior 60 calendar sessions; minimum five funded dates and ten funded campaigns, positive net under both fills and no unresolved.",
                         roll="One slot, FIFO release, known later sale before new choice, no reuse of quarantined profit."))


def score():
    assert not INDEX.exists()
    frozen = Entry.guard(FREEZE)
    for p, h in frozen["parents"].items():
        assert R.sha(HERE/p) == h
    index = R.read(Entry.INDEX)
    all_gates = {u: parent_gates(u, index) for u in C.books()}
    R.atomic(HERE/"integration-parent-gates.json", all_gates)
    results = {}
    for u, book in C.books().items():
        for cell in C.FAMILIES["EN442"]:
            key = f"{u}|{cell['id']}"
            raw = rolls(book, cell)
            path = HERE/"_local"/("roll-"+digest(key)[:24]+".json.gz")
            R.atomic(path, raw["paths"])
            results[key] = dict(metrics=raw["results"], file=path.name, sha256=R.sha(path))
            print(key, flush=True)
    R.atomic(INDEX, results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    (prepare if parser.parse_args().phase == "prepare" else score)()
