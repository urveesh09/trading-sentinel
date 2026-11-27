"""EN460 shared-wallet replay on the observed noncompeting source calendar."""
from collections import Counter, defaultdict
from functools import lru_cache
from statistics import mean

from common41 import A, ARMS, CELLS, HERE, OUT, R, drive, freeze, record, sha, verify
from action41 import C, outcomes, sources
from integration41 import earlier_qualification, fixture, FIFO, RESERVE
from learn41 import data_for, roster
from run39 import verify_day
import wallet41 as W

STAGE = "integration-follow"


@lru_cache(maxsize=1)
def supported():
    approved, failed = earlier_qualification()
    assert len(approved) <= 2
    by = defaultdict(dict)
    bind = {}
    learners = {z["id"]: z for z in roster()}
    records = R.read(HERE / "learn-index.json")
    for key in approved:
        u, case = key.split("|")
        assert not by[u], "Multiple simultaneous sources require separate combined dispatch"
        saved = records[key]
        old = OUT / saved["file"]
        assert sha(old) == saved["sha256"]
        obj = R.read(old)
        allowed = {day for w in obj["windows"] if w["gate"] == "ECONOMICALLY_ADMITTED" for day in w["test_dates"]}
        for w in obj["windows"]:
            if w["gate"] == "ECONOMICALLY_ADMITTED":
                assert max(w["calibration_dates"]) < min(w["test_dates"])
        selected = {(p[0], p[1], p[2]): min(p[3]) for p in obj["predictions"] if p[6] and p[8]}
        assert all(day in allowed for day, *_ in selected)
        data = data_for(learners[case])
        counts = {}
        for t in C.books()[u]:
            if t.day not in allowed:
                continue
            b_clocks = len(sources(t, "B"))
            assert b_clocks == 0, (u, t.day, "COMPETING_B_CLOCK_REQUIRES_JOINT_DISPATCH")
            by[u][t.day] = [r.action for r in data[u, t.day] if (r.date, r.action.bar, r.action.side) in selected]
            counts[t.day] = dict(b_clocks=b_clocks, auxiliary_intents=len(by[u][t.day]))
        assert sum(map(len, by[u].values())) == len(selected)
        bind[key] = dict(parent_sha=saved["sha256"], confirmed_outer_clock_counts=counts)
    return by, bind, failed


def reserve_priority(p):
    return RESERVE if p["priority"] == "RESERVED_5000" else 0


def replay(book, arm, floor, p, aux, b_cache):
    peak_cash = A.OPENING
    liquidity_curve_peak = net = vault = dd = 0
    unresolved = False
    rows = []
    base = A.Case("B_FIFO_EN460_MATCH", 421, "B", mode=FIFO, slots=p["slots"],
                  ticket=2500, quantity="FIT", adds=True)
    for t in book:
        cash = A.OPENING + net - vault
        budget, peak_cash, _ = A.allowance(cash, peak_cash, floor)
        if unresolved:
            budget = 0
        if aux.get(t.day):
            # The verified eligible dates contain no B clock. With a single
            # auxiliary offer per clock, B-first and incremental rank coincide.
            assert not sources(t, "B")
            available = max(0, budget-reserve_priority(p))
            b = W.book_day(t, aux[t.day], arm, cash, available, evaluator=outcomes, slots=p["slots"])
            metadata = {z[0]: z[3] for z in b["decisions"] if z[2] == "BUY_INTENT"}
            usage = Counter()
            for o in b["orders"]:
                a = metadata[o["key"]]
                key = o["bar"], a["j"]
                usage[key] += a["lot"]
                assert usage[key] <= int(.20*t.q[o["bar"]-1, a["j"], 4]), (t.day, key)
            marks = [x[1] for x in b["marks"]]
            lane = "AUXILIARY_ON_NONCOMPETING_CLOCKS"
        else:
            key = (t.day, arm, cash, budget, p["slots"])
            if key not in b_cache:
                b, _ = A.replay(t, base, arm, cash, budget)
                verify_day(b, t, arm)
                b_cache[key] = b
            b = b_cache[key]
            marks = [x[1] for x in b["marks"]]
            lane = "B"
        dd = max(dd, liquidity_curve_peak-(net+min([0, b["net"], *marks])))
        net += b["net"]
        liquidity_curve_peak = max(liquidity_curve_peak, net)
        vault = max(vault, net//2)
        unresolved |= bool(b["unresolved"])
        rows.append(dict(b, route=lane, available_total=budget))
    values = [z["net"] for z in rows]
    positive = sorted((z for z in values if z > 0), reverse=True)
    tail = max(1, (len(rows)+9)//10)
    return dict(rows=rows, metrics=dict(net=net, dd=dd, vault=vault, final_cash=A.OPENING+net-vault,
                                       funded_dates=sum(z["campaigns"] > 0 for z in rows),
                                       auxiliary_funded_dates=sum(z["campaigns"] > 0 for z in rows if z["route"] != "B"),
                                       costs=sum(z["expenses"] for z in rows), unresolved=sum(z["unresolved"] for z in rows),
                                       worst_decile=mean(sorted(values)[:tail]),
                                       without_top={str(k): net-sum(positive[:k]) for k in (1, 2, 5)}))


def campaigns(row):
    assert row["route"] == "B"
    gains, keys = Counter(), {}
    for o in row["orders"]:
        if o["side"] == "BUY" and o["gid"] not in keys:
            keys[o["gid"]] = (o["decision_i"], o["contract"])
        gains[o["gid"]] += (o["premium"] if o["side"] == "SELL" else -o["premium"]) - o["fees"]
    return {keys[k]: v for k, v in gains.items()}


def compare(portfolio, standalone):
    counts = Counter()
    changed = []
    for z, b in zip(portfolio["rows"], standalone["rows"], strict=True):
        assert z["day"] == b["day"]
        counts["new_profitable_dates"] += z["net"] > 0 >= b["net"]
        counts["new_losing_dates"] += z["net"] < 0 <= b["net"]
        costs = z["net"]-b["net"]
        counts["net_delta"] += costs
        if z["route"] != "B":
            assert not b["orders"]
            counts["auxiliary_orders"] += len(z["orders"])
            if z["net"]:
                changed.append(dict(day=z["day"], reason="AUXILIARY_NET", delta=costs))
            continue
        left, right = campaigns(z), campaigns(b)
        if left != right:
            disappeared = {k: v for k, v in right.items() if k not in left}
            counts["B_campaigns_missing"] += len(disappeared)
            counts["B_winners_missing"] += sum(v > 0 for v in disappeared.values())
            counts["B_result_changed_dates"] += 1
            changed.append(dict(day=z["day"], reason="LATER_B_CAPITAL_PATH", delta=costs,
                                absent_B_campaigns=[(k, v) for k, v in disappeared.items()],
                                old_B=list(right.items()), new_B=list(left.items())))
    return dict(counts=counts, changed=changed)


def prepare():
    _, bound, rejected = supported()
    freeze(STAGE, ("integration_follow41.py", "integration41.py", "learn41.py", "action41.py", "wallet41.py"),
           CELLS["EN460"], dict(earlier_gated_cohort=bound, negative_or_incomplete=rejected, fixtures=fixture(),
                              stress_index_sha=sha(HERE / "learn-stress-index.json"),
                              scope="Single auxiliary plus B, one sequential wallet, observed no competing B clocks."))


def score():
    path = HERE / "integration-follow-index.json"
    assert not path.exists()
    frozen = verify(STAGE, CELLS["EN460"])
    active, sources_bound, reject = supported()
    assert frozen["counts"]["earlier_gated_cohort"] == sources_bound
    output = {}
    for u, book in C.books().items():
        cache = {}
        base_paths = {}
        for slots in (1, 2):
            p = dict(slots=slots, priority="B_FIRST")
            base_paths[slots] = {f"{tag}|{arm}": replay(book, arm, floor, p, {}, cache)
                                 for tag, floor in A.MANDATES.items() for arm in ARMS}
            name = f"{u}|B_FIFO|{slots}"
            output[name] = {**record(STAGE, name, base_paths[slots]),
                            "metrics": {k: z["metrics"] for k, z in base_paths[slots].items()}}
        for cell in CELLS["EN460"]:
            p = cell["parameters"]
            by = active.get(u, {})
            if not by:
                continue
            paths = {f"{tag}|{arm}": replay(book, arm, floor, p, by, cache)
                     for tag, floor in A.MANDATES.items() for arm in ARMS}
            k = u+"|"+cell["id"]
            matches = {s: compare(v, base_paths[p["slots"]][s]) for s, v in paths.items()}
            output[k] = {**record(STAGE, k, paths),
                         "metrics": {x: z["metrics"] for x, z in paths.items()}, "comparison": matches,
                         "historically_competing_clocks": 0,
                         "accepted_calendar": list(by)}
            print(k, [matches[f"PRIMARY|{a}"]["counts"]["net_delta"] for a in ARMS], flush=True)
    R.atomic(path, dict(new_source_development_control=sources_bound, prior_failed_lanes=reject,
                       slots_and_priority_fixtures=fixture(), rows=output))


if __name__ == "__main__":
    drive(prepare, score)
