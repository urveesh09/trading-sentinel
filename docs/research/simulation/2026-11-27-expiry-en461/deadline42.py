"""Immutable EN461 intervention and EN462/EN464 chronological model comparisons."""
from collections import Counter, defaultdict
from dataclasses import replace
from hashlib import sha256

import numpy as np

from common42 import A, ARMS, CELLS, HERE, R, archive_check, books, freeze, guard, prior_lead, record, tapes
from action41 import outcomes as legacy
from deterministic41 import parity
from execution42 import ARRIVAL_CUTOFF, action_for, evaluate
from models42 import reference_panel, run, score_paths, summary, timeline
from wallet41 import path

ARMS_STRESS = (*ARMS, "sale_delay", "missing_exit", "writeoff")
STAGE = "priority"


def cases():
    for family in ("EN461", "EN462", "EN464"):
        for cell in CELLS[family]:
            yield dict(id=cell["id"], family=family, **cell["parameters"])
    for h in (20, 40):
        for m in ("SAME_TEN", "ZERO"):
            yield dict(id=f"CTL462_{m}_{h}", family="EN462", horizon_minutes=h, offset_gate=m)
        for side in (CELLS["EN464"] if h == 20 else ()):
            yield dict(id="TRANSFER_"+side["id"], family="EN464", horizon_minutes=20, **side["parameters"])
        for v in ("SYMMETRIC", "SHUFFLE", "NOISE", "UNSHRUNK"):
            yield dict(id=f"CTL464_{v}_{h}", family="EN464", horizon_minutes=h, features=v,
                       pooling=v if v == "UNSHRUNK" else None)


def side_panel(panel, name, pooling):
    output = {}
    for key, rows in panel.items():
        extra = []
        for row in rows:
            a = row.action
            x = row.features
            sign = a.side
            block = f"{a.index}|{a.date}|{a.bar}".encode()
            if name == "SYMMETRIC":
                v = x
            elif name == "NOISE":
                bits = sha256(block + str(sign).encode()).digest()
                v = (*x, *(b/127.5-1 for b in bits[:7]))
            else:
                if name == "SHUFFLE":
                    sign *= 1 if sha256(block).digest()[0] < 128 else -1
                x = (*x, *(sign*x[i] for i in (4, 5, 6))) if name in ("SIDE_AND_UNFOLDED_RETURNS", "SHUFFLE", "UNSHRUNK") else x
                # Side-only pooled heads identify side through signed deviations.
                v = (*x, sign, sign*x[0], sign*x[4], sign*x[5]) if pooling == "SHARED_INTERACTIONS" or name == "SHUFFLE" else x
            extra.append(replace(row, features=v))
        output[key] = extra
    return output


def prior_actions(u, horizon, panel):
    p = prior_lead(u, horizon)
    selected = {(r[0], r[1], r[2]) for r in p["predictions"] if r[6] and r[8]}
    actions = defaultdict(list)
    for t in books()[u]:
        for r in panel[u, t.day]:
            a = r.action
            if (t.day, a.bar, a.side) in selected:
                actions[t.day].append(a)
    assert sum(map(len, actions.values())) == len(selected)
    return p, actions


def reference_check():
    old_exact = parity()
    result = {}
    for h in (20, 40):
        panel = reference_panel(h, 0)
        for u, book in books().items():
            p, actions = prior_actions(u, h, panel)
            actual = score_paths(book, actions, legacy)
            for label, pair in actual.items():
                assert list(R.clean(pair).values()) == p["paths"]["ADMITTED|"+label]["arms"]
            for arm in ARMS:
                assert R.clean(path(book, actions, arm, A.MANDATES["PRIMARY"], evaluator=evaluate)) == R.clean(actual["PRIMARY"][arm])
            result[f"{u}|D{h}"] = dict(paths=4, selected=sum(map(len, actions.values())),
                                      totals={m: {a: v["metrics"]["net"] for a,v in pair.items()}
                                              for m,pair in actual.items()})
    return dict(B_L_and_entries=old_exact, direct=result)


def counts():
    evidence = {}
    for h in (20, 40):
        p = reference_panel(h, 0)
        for u, book in books().items():
            evidence[f"{u}|D{h}"] = dict(days=len(book),
                clock_rows={t.day: dict(first=int(t.minute[0]), last=int(t.minute[-1]),
                                        bars=t.n, grid=sum(r.grid for r in p[u,t.day]),
                                        event=sum(r.event for r in p[u,t.day]),
                                        affordable=sum(r.event and r.action.reserve <= 800_000 for r in p[u,t.day]))
                            for t in book},
                folds=[dict(fit=len(f), actions=len(x), seed=o, gate=g, outer=b)
                       for f,o,g,b,x in timeline(p,u)])
    return evidence


def prepare():
    from test42 import run_tests
    archive = archive_check()
    num = run_tests()
    for ts in books().values():
        for t in ts:
            assert [v.hour*60+v.minute for v in t.now] == t.minute.tolist()
            assert all(b-a == 1 for a,b in zip(t.minute,t.minute[1:]))
    freeze(STAGE, ("deadline42.py", "execution42.py", "models42.py", "test42.py", "PLAN.md"),
           list(cases()), dict(tests=num, inputs=archive, counts=counts(), last_sale_arrival=ARRIVAL_CUTOFF,
                               first_arrival="opening timestamp; next row after completed decision",
                               calibration_reference="one-minute reserve; forty-minute primary side target"))


def scored(case, u, mp):
    h = case["horizon_minutes"] if "horizon_minutes" in case else 40
    fam = case["family"]
    if fam == "EN461":
        _, intents = prior_actions(u, h, reference_panel(h, 0))
        fixed = {d:[action_for(a, case["reserve_minutes"]) for a in rows] for d,rows in intents.items()}
        control = score_paths(books()[u], intents, legacy, arms=ARMS_STRESS)
        isolated = score_paths(books()[u], fixed, evaluate, arms=ARMS_STRESS)
        refit = run(reference_panel(h, case["reserve_minutes"]), mp, u, "SPLIT")
        return dict(fixed_intents=isolated, legacy_intents=control, refit=refit)
    p = reference_panel(h, 1)
    if fam == "EN462":
        return run(p, mp, u, case["offset_gate"])
    return run(side_panel(p, case["features"], case["pooling"]), mp, u, "SPLIT", pooling=case["pooling"])


def summarise(case, result):
    if case["family"] != "EN461":
        return summary(result)
    totals = {k: {m:{a:p["metrics"] for a,p in v.items()} for m,v in result[k].items()}
              for k in ("fixed_intents", "legacy_intents")}
    return dict(**totals, refit=summary(result["refit"]))


def score():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare","parity","EN461","EN462","EN464"))
    phase = parser.parse_args().phase
    if phase == "prepare":
        return prepare()
    config = guard(STAGE)
    assert config["spec"] == list(cases())
    if phase == "parity":
        dest = HERE / "parity42.json"
        assert not dest.exists()
        R.atomic(dest, reference_check())
        return
    assert (HERE / "parity42.json").exists()
    dest = HERE / (phase + "-index.json")
    assert not dest.exists()
    result = {}
    mp = tapes()
    for case in cases():
        if case["family"] != phase:
            continue
        for u in books():
            key = f"{u}|{case['id']}"
            doc = scored(case, u, mp)
            result[key] = {**record(STAGE, key, doc), **summarise(case, doc)}
            print(key, flush=True)
    R.atomic(dest, result)


if __name__ == "__main__":
    score()
