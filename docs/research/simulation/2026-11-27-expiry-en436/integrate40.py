"""Carry the verified FIFO wallet through the eligible, noncompeting parent path."""
from collections import Counter
from statistics import mean
import argparse

import core40 as C
import entry40 as Entry
import forecast40 as F
import roll40 as Roll
import wallet40 as W
from core40 import A, HERE, R
from run39 import digest, reference, verify_day

FREEZE = HERE/"integration-freeze.json"
INDEX = HERE/"integration-index.json"


def time_gates():
    idx = R.read(Entry.INDEX)
    return {u: Roll.parent_gates(u, idx) for u in C.books()}


def support(gates):
    options = {u: {src: {r["date"] for r in data if r["allow"]} for src, data in per.items()}
               for u, per in gates.items()}
    out = {}
    for u, sets in options.items():
        enabled = set.union(*sets.values())
        rows = []
        for t in C.books()[u]:
            if t.day in enabled:
                rows.append(dict(date=t.day, parent_b_clocks=len(C.source_events(t, "B_EVENTS")),
                                 eligible=[src for src in sets if t.day in sets[src]]))
        out[u] = rows
    return out


def baseline(t, arm, cash, budget):
    case = A.Case("B_FIFO_EN445_CONTROL", 421, "B", mode="FIFO_LOT",
                  slots=2, ticket=2500, quantity="FIT", adds=True)
    tape, _ = A.replay(t, case, arm, cash, budget)
    verify_day(tape, t, arm)
    return tape


def path(book, arm, gates, headroom, allocation, floor, parent_cache):
    net = high = dd = vault = 0
    peak = A.OPENING
    blocked = False
    rows = []
    for t in book:
        cash = A.OPENING + net - vault
        budget, peak, protected = A.allowance(cash, peak, floor)
        budget = 0 if blocked else budget
        active = gates.get(t.day, ())
        # This archive exposes no competing source clock on a qualified date.
        # A later conflicting cohort requires a full simultaneous dispatcher.
        # Refuse that cohort here instead of trading a branch omitted from the exercise.
        if active and allocation != "MARGINAL_NET_RANK":
            assert not C.source_events(t, "B_EVENTS"), (t.und, t.day, "COMPETING_CLOCKS_NEED_DISPATCHER")
            by = {}
            for source in active:
                case = Entry.Case(source, source="ACTIVE" if source == "EN436" else "EVENT")
                for a in Entry.plans(t, case)[0]:
                    key = (a.bar, a.side, a.j)
                    by.setdefault(key, a)
            # B_FIRST keeps headroom. The idle arm may release after five observed
            # minutes from 13:00 when there is no known B pending/owned campaign.
            choices = sorted(by.values(), key=lambda a: a.bar)
            if allocation == "B_FIRST":
                choices = [a for a in choices if a.reserve <= max(0, budget-headroom)]
            else:
                choices = [a for a in choices if a.decision_minute >= 785 or a.reserve <= max(0, budget-headroom)]
            # For one auxiliary slot, gross realized losses can consume released
            # headroom between sequential attempts. Apply the reserve to ledger room.
            aux_budget = max(0, budget-headroom) if allocation == "B_FIRST" or (
                any(a.decision_minute < 785 for a in choices)) else budget
            row = W.book_day(t, choices, arm, cash, aux_budget, "FIFO_LOT", 1)
            row["system_budget"] = budget
            row["route"] = "AUX_ELIGIBLE_NO_B_CLOCKS"
        else:
            key = (t.day, cash, budget, arm)
            if key not in parent_cache:
                parent_cache[key] = baseline(t, arm, cash, budget)
            row = dict(parent_cache[key], route="B_FIFO")
        intra = min([0, row["net"], *[m[1] for m in row["marks"]]])
        dd = max(dd, high-net-intra)
        net += row["net"]
        high = max(high, net)
        vault = max(vault, net//2)
        blocked |= bool(row["unresolved"])
        rows.append(row)
    day_nets = [r["net"] for r in rows]
    wins = sorted((x for x in day_nets if x > 0), reverse=True)
    count = len(rows)
    return dict(rows=rows, metrics=dict(net=net, ending_liquid=A.OPENING+net-vault, vault=vault, marked_dd=dd,
                                       funded_dates=sum(r["campaigns"] > 0 for r in rows),
                                       cost=sum(r["expenses"] for r in rows),
                                       unresolved=sum(r["unresolved"] for r in rows),
                                       worst_decile=mean(sorted(day_nets)[:max(1, (count+9)//10)]),
                                       without_top={k: net-sum(wins[:k]) for k in (1, 2, 5)}))


def changes(path, control):
    counts = Counter()
    for row, prior in zip(path["rows"], control["rows"], strict=True):
        assert row["day"] == prior["day"]
        counts["cash_delta"] += row["net"]-prior["net"]
        counts["changed_net_dates"] += row["net"] != prior["net"]
        counts["positive_dates_added"] += row["net"] > 0 >= prior["net"]
        counts["negative_dates_added"] += row["net"] < 0 <= prior["net"]
        counts["positive_dates_removed"] += prior["net"] > 0 >= row["net"]
        counts["B_campaigns_displaced"] += max(0, prior["campaigns"]-row["campaigns"])
    return counts


def prepare():
    assert not FREEZE.exists()
    Entry.guard(Roll.FREEZE)
    frozen = support(time_gates())
    R.atomic(FREEZE, dict(files={"integrate40.py": R.sha(HERE/"integrate40.py")},
                         ancestors={p.name: R.sha(p) for p in (Entry.FREEZE, F.FREEZE, Roll.FREEZE, Entry.INDEX, F.INDEX)},
                         eligible_parent_clock_counts=frozen, cases=C.FAMILIES["EN445"],
                         scope="Observed eligible cohort has no B clocks. Competing-clock mechanics remain gated. MARGINAL_NET_RANK requires a prior economically admitted value head."))


def score():
    assert not INDEX.exists()
    frozen = Entry.guard(FREEZE)
    for p, h in frozen["ancestors"].items():
        assert R.sha(HERE/p) == h
    status = R.read(HERE/"information-index.json")
    oi_quality = status["EN443:0004"]
    assert oi_quality["selected_dates"] == 0, "OI parent passed its own gate; bind it before scoring"
    f = R.read(F.INDEX)
    assert not any(r["selected_dates"] for k, r in f.items() if "|EN439:" in k or "|EN444:" in k)
    gates = time_gates()
    assert support(gates) == frozen["eligible_parent_clock_counts"]
    scorebook = {}
    for u, book in C.books().items():
        dates = {r["date"]: r["eligible"] for r in frozen["eligible_parent_clock_counts"][u]}
        parent_cache = {}
        b = {(name, arm): path(book, arm, {}, 0, "B_FIRST", floor, parent_cache)
             for name, floor in A.MANDATES.items() for arm in F.ARMS}
        old = reference(u)
        control = {"|".join(k): v["metrics"] for k, v in b.items()}
        exact = {arm: {k: old["wallet"][arm][k] for k in ("P", "liq_dd", "wallet")} for arm in F.ARMS}
        for cell in C.FAMILIES["EN445"]:
            headroom = cell["parameters"]["B_reserved_headroom_rupees"]*100
            allocation = cell["parameters"]["allocation"]
            key = f"{u}|{cell['id']}"
            raw, paths = {}, {}
            for name, floor in A.MANDATES.items():
                for arm in F.ARMS:
                    tag = name+"|"+arm
                    experiment = (path(book, arm, dates, headroom, allocation, floor, parent_cache)
                                  if dates and allocation != "MARGINAL_NET_RANK" else b[name, arm])
                    raw[tag] = experiment
                    paths[tag] = dict(experiment["metrics"], delta=changes(experiment, b[name, arm]))
            file = HERE/"_local"/("integration-"+digest(key)[:24]+".json.gz")
            R.atomic(file, raw)
            scorebook[key] = dict(metrics=paths, controls=control, exact_b=exact, file=file.name,
                                  sha256=R.sha(file), eligible_dates=list(dates),
                                  genuine_two_source_days=0, ranked_actions=0)
            print(key, flush=True)
    R.atomic(INDEX, scorebook)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    (prepare if parser.parse_args().phase == "prepare" else score)()
