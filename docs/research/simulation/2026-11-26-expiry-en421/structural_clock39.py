"""Correct the inherited afternoon-only template gate for EN425 and EN426."""
from collections import Counter
from copy import copy
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, replace
from unittest.mock import patch
import sys

import numpy as np

import action39 as A
import run39 as Run
import stages39 as First
import structural39 as S
from action39 import HERE, R


FREEZE = HERE / "structural-clock-freeze.json"
INDEX = HERE / "structural-clock-index.json"
PREFLIGHT = HERE / "structural-clock-preflight.json"
ARCHIVE = HERE / "_local/structural-clock"
BASE_BIND = A.bind


def bind(t, event, case, plan=None):
    i, side = event.bar, event.side
    if plan is None and case.family in (425, 426):
        start, end = (570, 693) if case.family == 425 else (765, 858)
        minute = int(t.minute[i])
        if not start <= minute <= end - 3:
            return "OUTSIDE_REGISTERED_CLOCK", None
        if not A.R.L4._avail(t, i, side):
            return "NO_OBSERVED_SIDE", None
        template = A.plans23.LATE[t.und]
        rule = replace(template["rule"], start=start, end=end)
        atr = float(t.features[rule.look][i, 4])
        if not np.isfinite(atr) or atr <= 0:
            return "MISSING_TEMPLATE_ATR", None
        plan = dict(i=i, d=side, r=rule, meta=dict(template["meta"], entry22=case.source),
                    tag=template["tag"], atr=atr, parent="LEASE", mult=1., raw22=True)
    return BASE_BIND(t, event, case, plan)


def cases():
    return [c for c in S.specs() if c.family in (425, 426)]


def prepare():
    if FREEZE.exists():
        raise FileExistsError(FREEZE)
    prior = Run.guard(First.FREEZE)
    accepted = {}
    for c in cases():
        for u in prior["evidence"]:
            book, events = First.population(u, c)
            s = A.settings(c)
            distribution, examples = Counter(), []
            for t in book:
                with (A.P.scope(t, s, A.B), patch.object(A, "bind", bind)):
                    _, counts, actions = A.plans(t, c, s, events[t.day])
                distribution.update(counts)
                examples.append((t.day, actions))
            if book:
                assert distribution["MISSING_PLAN"] == 0
                assert distribution["BOUND"] > 0, (c, distribution)
                # A funded real early candidate through the actual plan and serializers.
                early = [t for t, (_, actions) in zip(book, examples)
                         if any(a[2] == "BOUND" and a[3]["decision_minute"] < 780 for a in actions)]
                if c.family == 425 and c.policy == "STRUCTURAL" and c.contract == "ITM1":
                    assert early, (c, distribution)
                    funded = False
                    for t in early:
                        with patch.object(A, "bind", bind):
                            day, _ = A.replay(t, c, "ordinary", A.OPENING, 1_000_000, events[t.day])
                        Run.verify_day(day, t, "ordinary")
                        if day["campaigns"]:
                            funded = True
                            break
                    if not funded:
                        # Market capacity or the unchanged limit can prevent a real fill.
                        # Mutate a copy to verify this exact early scoring path in isolation.
                        original = early[0]
                        t = copy(original)
                        t.q = np.array(original.q, copy=True)
                        with patch.object(A, "bind", bind):
                            pm, count, fingerprint = A.plans(t, c, s, events[t.day])
                            i, action = next(iter(pm.items()))
                            j = action["j"]
                            price = float(t.q[i, j, 3]) * .95
                            t.q[i + 1, j] = [price, price, price, price, 100000.]
                            day, _ = A.replay(t, c, "ordinary", A.OPENING, 1_000_000,
                                              override=({i: action}, count, fingerprint))
                        Run.verify_day(day, t, "ordinary")
                        assert day["campaigns"] == 1, (c, day["trace"])
            accepted[f"{u}|{c.id}"] = dict(eligible=[t.day for t in book], counts=distribution,
                                            fingerprint=Run.digest(examples))
    R.atomic(PREFLIGHT, accepted)
    R.atomic(FREEZE, dict(files={p.name: R.sha(p) for p in (PREFLIGHT, HERE / "structural_clock39.py")},
                         ancestor=A.run37.ancestor_sources(), evidence=prior["evidence"],
                         parent=R.sha(First.FREEZE), registry=[asdict(c) for c in cases()]))
    print("EN425 and EN426 restored eligibility fixtures passed", flush=True)


def score_case(job):
    with patch.object(A, "bind", bind), patch.object(Run, "ARCHIVE", ARCHIVE):
        return First.score_case(job)


def run(workers):
    freeze = Run.guard(FREEZE)
    assert freeze["parent"] == R.sha(First.FREEZE)
    assert freeze["registry"] == R.clean([asdict(c) for c in cases()])
    if INDEX.exists():
        raise FileExistsError(INDEX)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    jobs = [(u, c) for c in cases() for u in freeze["evidence"]]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        result = dict(pool.map(score_case, jobs))
    R.atomic(INDEX, result)
    print(f"Corrected structural replay completed for {len(result)} index lanes", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] == "score":
        run(int(sys.argv[2]))
