"""Bind the new exit domains with no inherited B post-decision exit overlay."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from dataclasses import asdict
from unittest.mock import patch
import sys

import action39 as A
import filtered_wallet39 as Filter
import run39 as Run
import stages39 as Stage
import structural_clock39 as Early
from action39 import HERE, R

FREEZE = HERE / "explicit-exit-freeze.json"
INDEX = HERE / "explicit-exit-index.json"
WALLET_INDEX = HERE / "explicit-exit-wallet-index.json"
ARCHIVE = HERE / "_local/explicit-exits"
WALLET_ARCHIVE = HERE / "_local/explicit-wallet"
ORIGINAL = A.callbacks
ALLOWED = {"INDEX_STOP39", "INDEX_TARGET39", "FLAT39", "TIME39", "PREMIUM_STOP39", "NET_TARGET39"}


@contextmanager
def callbacks(case, scenario):
    with ORIGINAL(case, scenario):
        if case.policy == "B_PREMIUM_LEASE":
            yield
        else:
            with patch.object(A.H, "after", lambda t, i, st, group, bids, why, lots: (why, lots)):
                yield


def registry():
    return [c for c in (*A.first_cases(), *Stage.S.specs()) if c.policy != "B_PREMIUM_LEASE"]


def prepare():
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    for freeze in (Run.FREEZE, Stage.FREEZE, Early.FREEZE, Filter.FREEZE):
        Run.guard(freeze)
    key, result = next(iter(Filter.gated().items()))
    case, tapes, events, labels = Filter.materialize(key, result)
    tape = next(t for t in tapes if t.day == "2026-07-30")
    ordinary, _ = A.replay(tape, case, "adverse", A.OPENING, 800000, events[tape.day])
    prior = [o for o in ordinary["orders"] if o.get("reason") == "HOLD_VALUE29"]
    assert prior, "The real discrepancy fixture must exercise the inherited overlay"
    with patch.object(A, "callbacks", callbacks):
        actual, _ = A.replay(tape, case, "adverse", A.OPENING, 800000, events[tape.day])
    assert all(o.get("reason") in ALLOWED for o in actual["orders"] if o["side"] == "SELL")
    checks = 0
    for buy in actual["orders"]:
        if buy["side"] != "BUY":
            continue
        expected = labels[(tape.day, buy["decision_i"], buy["j"])][1]
        sales = [o for o in actual["orders"] if o["side"] == "SELL" and o["pid"] == buy["pid"]]
        assert buy["i"] == expected[2] and buy["price"] == expected[6]
        assert bool(sales) == (expected[3] is not None)
        if sales:
            assert (sales[0]["i"], sales[0]["price"]) == (expected[3], expected[7])
        checks += 1
    assert checks >= 1
    source = HERE / "explicit_exit39.py"
    R.atomic(FREEZE, dict(files={source.name: R.sha(source)}, ancestor=A.run37.ancestor_sources(),
                         freeze_parents={p.name: R.sha(p) for p in (Run.FREEZE, Stage.FREEZE, Early.FREEZE, Filter.FREEZE)},
                         registry=[asdict(c) for c in registry()], tested_archived_paths=checks,
                         allowed_exit_reasons=sorted(ALLOWED), test_day=tape.day))
    print("Restored exact policy domain on the archived mismatch", flush=True)


def replay(job):
    u, c = job
    with patch.object(A, "callbacks", callbacks), patch.object(Run, "ARCHIVE", ARCHIVE):
        if c.family == 422:
            return Run.score_case((u, c))
        if c.family in (425, 426):
            with patch.object(A, "bind", Early.bind):
                return Stage.score_case((u, c))
        return Stage.score_case((u, c))


def score(workers):
    z = Run.guard(FREEZE)
    assert z["registry"] == R.clean([asdict(c) for c in registry()])
    assert all(R.sha(HERE / name) == sha for name, sha in z["freeze_parents"].items())
    if INDEX.exists():
        raise FileExistsError(INDEX)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    jobs = [(u, c) for c in registry() for u in ("NIFTY", "SENSEX")]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        outcomes = dict(pool.map(replay, jobs))
    for row in outcomes.values():
        for result in row.get("metrics", {}).values():
            assert set(result["exits"]) <= ALLOWED, result["exits"]
    R.atomic(INDEX, outcomes)
    print(f"Verified explicit exits in {len(outcomes)} corrected lanes", flush=True)


def wallet():
    Run.guard(FREEZE)
    with (patch.object(A, "callbacks", callbacks), patch.object(Filter, "OUTPUT", WALLET_INDEX),
          patch.object(Filter, "CACHE", WALLET_ARCHIVE)):
        Filter.score()


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "prepare":
        prepare()
    elif mode == "score":
        score(int(sys.argv[2]))
    elif mode == "wallet":
        wallet()
