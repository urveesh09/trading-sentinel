"""Build compact shared action labels; the same market observations feed every model."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import astuple
import sys

import numpy as np

import action39 as A
import labels39 as L
import run39 as Run
from action39 import HERE, R

LABELS = HERE / "_local/forecast-labels"
FORMS = ("ATM_STRADDLE", "OTM1_STRANGLE")
CONTRACTS = ("ORIGINAL_OTM", "ATM", "ITM1")
CATEGORIES = ("TARGET", "LOSS", "TIME", "NONFILL", "UNRESOLVED", "UNBALANCED")


def small(exit_result):
    return astuple(exit_result)


def model_grid():
    for n in (423, 428, 430, 431):
        for cell in A.families()[n]["cells"]:
            yield n, cell["id"], cell["parameters"]


def target_keys():
    for cell in A.families()[423]["cells"]:
        params = cell["parameters"]
        yield cell["id"], params["net_target_R"], "NET_PREMIUM" if params["loss_domain"] == "PREMIUM35" else "NET_INDEX"


def move_shape(t, i):
    f = t.f[:, 3]
    short = t.close[i - 20:i + 1]
    future = f[i - 20:i + 1]
    delta = np.diff(short)
    future_delta = np.diff(future)
    scale = float(np.sqrt(np.mean(delta * delta)))
    if scale <= 0:
        return [0.] * 8
    return [float(np.sum(delta[a:a + 5]) / scale) for a in (0, 5, 10, 15)] + [
        float(np.sum(future_delta[a:a + 5]) / scale) for a in (0, 5, 10, 15)
    ]


def labels_for(t):
    tape = dict(kind="MINUTE", underlying=t.und, date=t.day, actions=[], pairs=[], counts=Counter())
    shocks, memories = L.shock_bins(t)
    active = A.raw(t, "ACTIVE", A.settings(A.Case("LABEL", 422, "ACTIVE")))
    clocks = (set(np.flatnonzero((t.minute >= 780) & (t.minute <= 885) & ((t.minute - 780) % 3 == 0)))
              | set(active))
    for i in sorted(clocks):
        if i < 31 or i + 20 >= t.n or not np.isfinite(t.x[i - 30:i + 1]).all():
            continue
        fixed_grid = (int(t.minute[i]) - 780) % 3 == 0 and t.minute[i] <= 885
        future = t.x[i:i + 21, 3]
        observed = np.isfinite(future).all()
        forward = shocks[i + 1:i + 21]
        first = np.flatnonzero(forward)
        shock = int(forward[first[0]]) if len(first) and observed else 0 if observed else None
        if observed:
            changes = np.diff(future)
            variance = float(changes @ changes)
        else:
            variance = None
        for side in (1, -1):
            for contract in CONTRACTS:
                case = A.Case("TRAINING_ACTION", 423, "TIME_GRID", contract, "INDEX_BARRIER")
                status, bound = A.bind(t, A.Event(i, side, i), case)
                tape["counts"][f"{contract}:{status}"] += 1
                if bound is None:
                    continue
                j = int(bound["j"])
                a = bound["meta"]["action39"]
                x = L.features(t, i, j, a)
                if x is None:
                    tape["counts"]["MISSING_FEATURES"] += 1
                    continue
                assert a["side"] == side and a["symbol"] == t.symbols[j]
                row = dict(i=int(i), j=j, minute=int(t.minute[i]), side=side, contract=contract, grid=fixed_grid,
                           source=i in active, x=x, path=move_shape(t, i), sensitivity=a["sensitivity"],
                           shock=shock, variance=variance,
                           memory=[tuple(memories[w][i] if side == 1 else memories[w][i][::-1]) for w in (1, 5, 20)],
                           action=a, outcomes={})
                if fixed_grid and contract != "ATM":
                    for key, target, policy in target_keys():
                        binding = dict(a, exit_policy=policy, horizon=20)
                        row["outcomes"][key] = [small(L.policy_exit(t, i, j, binding, arm, target)) for arm in L.ARMS]
                for horizon in (20, 40):
                    binding = dict(a, horizon=horizon)
                    row["outcomes"][f"H{horizon}"] = [small(L.policy_exit(t, i, j, binding, arm)) for arm in L.ARMS]
                tape["actions"].append(row)
        if not fixed_grid:
            continue
        for form in FORMS:
            legs = L.pair_contract(t, i, form)
            tape["counts"][f"{form}:BOUND" if legs is not None else f"{form}:INELIGIBLE"] += 1
            if legs is None:
                continue
            j = legs[0][0]
            a = dict(atr=A.atr20(t, i), side=1, sensitivity=A.sensitivity(t, i, j, 1))
            x = L.features(t, i, j, a)
            if x is None:
                continue
            tape["pairs"].append(dict(i=int(i), minute=int(t.minute[i]), side=0, contract=form, j=j, legs=legs,
                x=x, path=move_shape(t, i), memory=[tuple(memories[w][i]) for w in (1, 5, 20)],
                shock=shock, variance=variance, outcomes={form: [L.pair_exit(t, i, legs, arm) for arm in L.ARMS]}))
    return tape


def tape_job(job):
    u, date = job
    dest = LABELS / f"{u}-{date}.json.gz"
    if not dest.exists():
        t = next(t for t in A.run37.books()[u] if t.day == date)
        data = labels_for(t)
        R.atomic(dest, data)
    else:
        data = R.read(dest)
    return f"{u}|{date}", dict(sha256=R.sha(dest), name=dest.name, actions=len(data["actions"]),
                               pairs=len(data["pairs"]), availability=data["counts"])


def build(workers):
    manifest = Run.guard(HERE / "forecast-freeze.json")
    index = HERE / "forecast-label-index.json"
    if index.exists():
        raise FileExistsError(index)
    LABELS.mkdir(parents=True, exist_ok=True)
    assert Run.git("check-ignore", str(LABELS / "test.json.gz"))
    jobs = [(u, date) for u, tapes in manifest["evidence"].items() for date in tapes]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        result = dict(pool.map(tape_job, jobs, chunksize=2))
    R.atomic(index, result)
    print(f"Prepared {len(result)} shared label files", flush=True)


if __name__ == "__main__":
    build(int(sys.argv[1]))
