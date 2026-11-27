"""Fixed-registry minute replay, immutable input checks and per-campaign receipts."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import platform
import shutil
import statistics
import subprocess
import sys

import action39 as A
from action39 import HERE, P, R
from test_capital39 import oracle


ROOT = HERE.parents[3]
LOCAL = HERE / "_local"
ARCHIVE = LOCAL / "ledgers-v2"
INDEX = HERE / "first-index.json"
FREEZE = HERE / "first-freeze-v2.json"
FILES = ("capital39.py", "test_capital39.py", "engine39.py", "action39.py", "run39.py", "test_action39.py")


def digest(value):
    payload = json.dumps(R.clean(value), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()


def git(*args):
    return subprocess.check_output(("git", *args), cwd=ROOT, text=True).strip()


def unique_path(key):
    return ARCHIVE / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".json.gz")


def reference(u):
    index = R.read(P.HERE / "ledger-index34.json")
    key = f"REF34:B|MINUTE|{u}|PRIMARY"
    path = P.CACHE / index[key]["file"]
    if R.sha(path) != index[key]["sha256"]:
        raise ValueError("Reference B archive hash mismatch")
    return R.read(path)


def proposal_hashes():
    out = {}
    for run, manifest in ((A.PROPOSAL, "MANIFEST39.json"),
                          (A.PROPOSAL.with_name("2026-11-26-expiry-en411"), "FINAL_MANIFEST.json")):
        index = R.read(run / manifest)["files"]
        for name, sha in index.items():
            if R.sha(run / name) != sha:
                raise ValueError(f"Frozen ancestor changed: {run.name}/{name}")
        out[run.name] = len(index)
    return out


def verify_day(day, t, arm):
    ledger = day["journal"]
    if ledger["journal"]:
        cash, _, used, gross_loss, profits = oracle(ledger["config"], ledger["journal"])
        assert cash == day["cash"] and used <= day["risk_peak"] <= day["budget"]
        assert (gross_loss, profits) == (day["gross_loss"], day["quarantine"])
    else:
        assert day["cash"] == day["opening"] and not day["orders"]
    assert day["cash"] == day["opening"] + day["net"]
    assert sum(o["fees"] for o in day["orders"]) == day["expenses"]
    assert sum(o["premium"] for o in day["orders"] if o["side"] == "BUY") == day["turnover"]
    cash, inventory = day["opening"], Counter()
    scenario, opts = A.ARMS[arm]
    sp = R.L4.spec_of(t)
    for order in day["orders"]:
        i, j, n = order["i"], order["j"], order["lots"]
        buy = order["side"] == "BUY"
        assert t.symbols[j] == order["contract"] and order["decision_i"] < i
        assert int(t.minute[i]) < 931 and n <= int(t.q[i, j, 4] * opts.get("participation_override", .2)) // sp.lot
        assert order["premium"] == round(order["price"] * n * sp.lot * 100)
        fixed = round(sp.order * 100)
        variable = sp.buy_rate if buy else sp.sell_rate
        assert order["fees"] == round(round(sp.order + order["price"] * n * sp.lot * variable, 2) * 100)
        assert order["fixed_fee"] == fixed
        assert order["risk39"] <= day["risk_peak"] <= day["budget"]
        cash += (-order["premium"] if buy else order["premium"]) - order["fees"]
        inventory[order["pid"]] += n if buy else -n
        assert inventory[order["pid"]] >= 0 and cash == order["cash"]
        if buy and order["action"] is not None:
            a = order["action"]
            assert a["decision_minute"] == int(t.minute[order["decision_i"]])
            assert a["first_open_minute"] <= int(t.minute[i]) - 1 <= a["last_open_minute"]
            assert order["price"] <= a["order_limit"] and a["symbol"] == order["contract"]
            assert a["maximum_lots"] is None or n <= a["maximum_lots"]
    assert cash == day["cash"] and sum(n > 0 for n in inventory.values()) == day["unresolved"]


def summarize(days):
    net = [r["net"] for r in days]
    wins = sorted((n for n in net if n > 0), reverse=True)
    losses = sorted(n for n in net if n < 0)
    fills = Counter(o.get("reason") for r in days for o in r["orders"] if o["side"] == "SELL")
    return dict(net=sum(net), net_2026=sum(r["net"] for r in days if r["day"][:4] == "2026"),
                without_top={k: sum(net) - sum(wins[:k]) for k in (1, 2, 5)},
                funded_dates=sum(r["campaigns"] > 0 for r in days), win_dates=len(wins), loss_dates=len(losses),
                zero_dates=len(days) - len(wins) - len(losses), campaigns=sum(r["campaigns"] for r in days),
                unresolved=sum(r["unresolved"] for r in days), worst=min(net, default=0),
                worst_decile=round(statistics.mean(sorted(net)[:max(1, (len(net) + 9) // 10)])) if net else None,
                expenses=sum(r["expenses"] for r in days), turnover=sum(r["turnover"] for r in days),
                gross_lot_loss=sum(r["gross_loss"] for r in days), peak_exposure=max((r["exposure_peak"] for r in days), default=0),
                peak_risk=max((r["risk_peak"] for r in days), default=0), exits=fills)


def path(book, case, arm, floor=None, events=None):
    pnl = sweep = high = dd = 0
    peak = A.OPENING
    carry = False
    rows = []
    for t in book:
        opening = A.OPENING if floor is None else A.OPENING + pnl - sweep
        if floor is None:
            budget = 1_000_000
        else:
            budget, peak, protected = A.allowance(opening, peak, floor)
            if carry:
                budget = 0
        candidates = None if events is None else events[t.day]
        row, _ = A.replay(t, case, arm, opening, budget, candidates)
        verify_day(row, t, arm)
        if floor is not None:
            row.update(vault_before=sweep, P_before=pnl, protected=protected, carry_block=carry)
            dd = max(dd, high - pnl - min(0, row["marked_worst"]))
            pnl += row["net"]
            high = max(high, pnl)
            sweep = max(sweep, max(pnl, 0) // 2)
            carry |= row["unresolved"] > 0
        rows.append(row)
    result = summarize(rows)
    if floor is not None:
        assert pnl == result["net"] and A.OPENING + pnl - sweep >= 0
        result.update(vault=sweep, ending_liquid=A.OPENING + pnl - sweep, marked_dd=dd,
                      halted=sum(row["budget"] == 0 for row in rows))
    return dict(rows=rows, metrics=result)


def reference_case(u, case=None):
    book = A.run37.books()[u]
    arch = reference(u)
    b_set = P.F.settings(A.B)
    checked = 0
    for arm in ("ordinary", "adverse"):
        for t, old in zip(book, arch["days"][arm], strict=True):
            z = P.engine_run(t, A.B, b_set, arm)
            assert R.clean(R.OLD29.P18.trim(z)) == old, (u, t.day, arm)
            checked += 1
    return {"full_record_days": checked, "wallets_from_prior_replay": {
        arm: {k: arch["wallet"][arm][k] for k in ("P", "wallet", "swept", "liq_dd")}
        for arm in ("ordinary", "adverse")}}


def prepare():
    from test_action39 import run_tests

    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    test = run_tests()
    proposal = proposal_hashes()
    evidence = A.run37.evidence()
    prior = R.read(A.run37.HERE / "phase0.json")["coverage"]
    assert evidence == prior
    assert shutil.disk_usage(HERE).free >= 10 * 2 ** 30
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    assert git("check-ignore", str(unique_path("fixture")))
    covered = {}
    registry = list(A.first_cases())
    for u, book in A.run37.books().items():
        covered[u] = {}
        for c in registry:
            setting = A.settings(c)
            counts = Counter()
            actions = []
            for t in book:
                with P.scope(t, setting, A.B):
                    _, k, f = A.plans(t, c, setting)
                counts.update(k)
                actions.append((t.day, f))
            covered[u][c.id] = dict(counts=counts, fingerprint=digest(actions))
    parity = {u: reference_case(u) for u in evidence}
    R.atomic(HERE / "first-preflight-v2.json", dict(tests=test, proposal_hashes=proposal, B_parity=parity,
                                              actions=covered, tape_days={u: len(days) for u, days in evidence.items()}))
    R.atomic(FREEZE, dict(base=git("rev-parse", "HEAD"),
                         files={n: R.sha(HERE / n) for n in (*FILES, "first-preflight-v2.json")},
                         ancestor=A.run37.ancestor_sources(), evidence=evidence, python=platform.python_version(),
                         registry=[asdict(c) for c in registry], arms=A.ARMS,
                         mandates=A.MANDATES, cash_paise=A.OPENING, security="Existing offline no-network guard"))
    print("EN421/422 preflight complete", flush=True)


def guard(freeze=FREEZE):
    manifest = R.read(freeze)
    for n, h in manifest["files"].items():
        assert R.sha(freeze.parent / n) == h, n
    for n, h in manifest["ancestor"].items():
        assert R.sha(ROOT / n) == h, n
    assert not git("status", "--porcelain", "--", str(freeze), *(str(freeze.parent / n) for n in manifest["files"]))
    return manifest


def score_case(job):
    u, case = job
    key = f"{u}|{case.id}"
    dest = unique_path(key)
    if dest.exists():
        row = R.read(dest)
        return key, dict(metrics={k: w["metrics"] for k, w in row.items()}, file=dest.name, sha256=R.sha(dest))
    book = A.run37.books()[u]
    run = {f"INDEPENDENT|{arm}": path(book, case, arm) for arm in A.ARMS}
    for mandate, floor in A.MANDATES.items():
        for arm in ("ordinary", "adverse"):
            run[f"{mandate}|{arm}"] = path(book, case, arm, floor)
    R.atomic(dest, run)
    print(key, flush=True)
    return key, dict(metrics={k: w["metrics"] for k, w in run.items()}, file=dest.name, sha256=R.sha(dest))


def score(workers):
    manifest = guard()
    if INDEX.exists():
        raise FileExistsError(INDEX)
    registry = {c.id: c for c in A.first_cases()}
    assert manifest["registry"] == R.clean([asdict(c) for c in registry.values()])
    jobs = [(u, c) for u in manifest["evidence"] for c in registry.values()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = dict(pool.map(score_case, jobs))
    R.atomic(INDEX, rows)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] == "score":
        score(int(sys.argv[2]))
    else:
        raise SystemExit("Use prepare or score <processes>")
