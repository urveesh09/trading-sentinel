"""Reconstruct every admitted payoff book and apply independent execution stresses."""
from common41 import A, ARMS, F, HERE, OUT, R, drive, freeze, record, sha, verify
from action41 import C, outcomes
from deterministic41 import STRESSES
from learn41 import data_for, roster
import wallet41 as W

STAGE = "learn-stress"


def target_cases():
    cases = {c["id"]: c for c in roster()}
    prior = R.read(HERE / "learn-index.json")
    return [dict(case=cases[k.split("|", 1)[1]], index=k.split("|", 1)[0], key=k)
            for k, rec in prior.items() if rec["gates"].get("ECONOMICALLY_ADMITTED")]


def prepare():
    input_index = HERE / "learn-index.json"
    targets = target_cases()
    freeze(STAGE, ("stress41.py", "learn41.py", "action41.py", "wallet41.py", "learn-freeze.json"),
           targets, dict(input_index_sha=sha(input_index), stressed=STRESSES,
                         selection="All admitted folds, retaining their exact earlier selected actions."))


def score():
    dest = HERE / "learn-stress-index.json"
    assert not dest.exists()
    targets = target_cases()
    frozen = verify(STAGE, targets)
    assert frozen["counts"]["input_index_sha"] == sha(HERE / "learn-index.json")
    inputs = R.read(HERE / "learn-index.json")
    index = {}
    for z in targets:
        u, case, key = z["index"], z["case"], z["key"]
        row = inputs[key]
        old_file = OUT / row["file"]
        assert sha(old_file) == row["sha256"], key
        old = R.read(old_file)
        selected = {(p[0], p[1], p[2]) for p in old["predictions"] if p[6] and p[8]}
        data = data_for(case)
        acts = {t.day: [r.action for r in data[u, t.day] if (r.date, r.action.bar, r.action.side) in selected]
                for t in C.books()[u]}
        assert sum(map(len, acts.values())) == len(selected)
        baseline = old["paths"]["ADMITTED|PRIMARY"]["arms"]
        for arm, expected in zip(ARMS, baseline, strict=True):
            assert R.clean(W.path(C.books()[u], acts, arm, A.MANDATES["PRIMARY"], evaluator=outcomes)) == expected
        stressed = {arm: W.path(C.books()[u], acts, arm, A.MANDATES["PRIMARY"], evaluator=outcomes)
                    for arm in STRESSES}
        index[key] = {**record(STAGE, key, stressed), "metrics": {arm: v["metrics"] for arm, v in stressed.items()},
                      "base_reproduced": True, "applications": len(selected)}
        print(key, [stressed[arm]["metrics"]["net"] for arm in STRESSES[:2]], flush=True)
    R.atomic(dest, index)


if __name__ == "__main__":
    drive(prepare, score)
