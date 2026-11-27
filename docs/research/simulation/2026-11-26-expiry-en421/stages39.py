"""Seal and replay EN424–427 with strict evidence cohorts and matched controls."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from functools import lru_cache
import sys

import action39 as A
import run39 as Run
import structural39 as S
from action39 import HERE, R


FREEZE = HERE / "structural-freeze.json"
INDEX = HERE / "structural-index.json"


@lru_cache(maxsize=10000)
def cached_events(underlying, day, family, source, params):
    t = tapes(underlying)[day]
    case = A.Case("EVENTS", family, source, params=params)
    return tuple(S.event_map(t, case))


@lru_cache(maxsize=2)
def tapes(underlying):
    return {t.day: t for t in A.run37.books()[underlying]}


def population(u, c):
    full = tapes(u)
    selected = [t for t in full.values() if S.eligibility(t, c)]
    events = {t.day: cached_events(u, t.day, c.family, c.source, c.params) for t in selected}
    return selected, events


def prepare():
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    prior = Run.guard()
    assert S.volume_data()[2] == R.read(A.run37.HERE / "volume-freeze.json")["hashes"]
    flags = {}
    cases = list(S.specs())
    for c in cases:
        for u in prior["evidence"]:
            book, events = population(u, c)
            actions = []
            counts = Counter()
            s = A.settings(c)
            for t in book:
                with A.P.scope(t, s, A.B):
                    pm, step, trace = A.plans(t, c, s, events[t.day])
                counts.update(step)
                assert set(pm) <= {e.bar for e in events[t.day]}
                assert all(e.origin <= e.bar for e in events[t.day])
                actions.append((t.day, trace))
            if counts["BOUND"]:
                t = next(t for t, (_, trace) in zip(book, actions)
                         if any(row[2] == "BOUND" for row in trace))
                row, _ = A.replay(t, c, "ordinary", A.OPENING, 1000000, events[t.day])
                Run.verify_day(row, t, "ordinary")
            flags[f"{u}|{c.id}"] = dict(eligible=[t.day for t in book], counts=counts,
                                         action_hash=Run.digest(actions), no_pnl_recorded=True)
    R.atomic(HERE / "structural-preflight.json", flags)
    names = ("structural39.py", "stages39.py", "structural-preflight.json")
    R.atomic(FREEZE, dict(files={n: R.sha(HERE / n) for n in names},
                         ancestor=A.run37.ancestor_sources(), registry=[asdict(c) for c in cases],
                         evidence=prior["evidence"], previous=R.sha(Run.FREEZE)))
    print(f"Structural activation complete for {len(cases)} lanes", flush=True)


def score_case(job):
    u, c = job
    key = f"{u}|{c.id}"
    book, events = population(u, c)
    if not book:
        return key, dict(status="BLOCKED_DATA", eligible_days=0)
    dest = Run.unique_path(key)
    if dest.exists():
        result = R.read(dest)
    else:
        arms = ("ordinary", "adverse", "catastrophe", "initial_delay", "sale_delay", "extra_spread", "thin")
        result = {f"INDEPENDENT|{arm}": Run.path(book, c, arm, events=events) for arm in arms}
        for mandate, floor in A.MANDATES.items():
            for arm in ("ordinary", "adverse"):
                result[f"{mandate}|{arm}"] = Run.path(book, c, arm, floor, events=events)
        R.atomic(dest, result)
    return key, dict(status="REPLAYED", eligible_days=len(book), file=dest.name, sha256=R.sha(dest),
                     metrics={k: v["metrics"] for k, v in result.items()})


def score(workers):
    manifest = Run.guard(FREEZE)
    assert manifest["previous"] == R.sha(Run.FREEZE)
    if INDEX.exists():
        raise FileExistsError(INDEX)
    cases = list(S.specs())
    assert manifest["registry"] == R.clean([asdict(c) for c in cases])
    jobs = [(u, c) for c in cases for u in manifest["evidence"]]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = dict(pool.map(score_case, jobs))
    R.atomic(INDEX, rows)
    print(f"Structural scoring complete for {len(rows)} index/case lanes", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] == "score":
        score(int(sys.argv[2]))
    else:
        raise SystemExit("Use prepare or score <processes>")
