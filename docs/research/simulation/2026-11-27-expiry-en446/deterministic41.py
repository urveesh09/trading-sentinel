"""EN447 executable ceilings, EN449 traded-value episodes, and EN455 price-only waiting."""
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from functools import lru_cache

import numpy as np

from common41 import A, ARMS, CELLS, F, HERE, OLD, R, drive, freeze, record, verify
from action41 import C, bind, extended, outcomes, sources, value_episodes
import wallet41 as W
import volume37

STAGE = "deterministic"
STRESSES = ("initial_delay", "sale_delay", "extra_spread", "thin", "missing_exit", "writeoff")


def roster():
    rows = []
    for family in ("EN447", "EN449", "EN455"):
        rows.extend(cell for cell in CELLS[family] if cell["parameters"].get("waiting") != "INFORMATION_VALUE")
    for source in ("B", "ACTIVE", "EN437_CENTRAL"):
        for control in ("FIXED", "RANDOM"):
            rows.append(dict(id=f"CTL447|{source}|{control}", parameters=dict(source=source, oracle=control)))
    for lifetime in (5, 10, 20):
        for control in ("IMMEDIATE", "ACCEPTANCE_REVERSED", "REJECTION_REVERSED",
                        "ACCEPTANCE_RANDOM", "REJECTION_RANDOM"):
            rows.append(dict(id=f"CTL449|{lifetime}|{control}",
                             parameters=dict(episode_minutes=lifetime, transition=control)))
    rows.append(dict(id="CTL455|IMMEDIATE_TWO_ARRIVALS", parameters=dict(waiting="PRICE_ONLY")))
    return rows


@lru_cache(maxsize=1)
def volumes():
    return volume37.volume_books()


def population(t, cell):
    p = cell["parameters"]
    if "oracle" in p:
        name, branch = p["source"], p["oracle"]
        source = {"B": "B_EVENTS", "ACTIVE": "ACTIVE", "EN437_CENTRAL": "EVENT"}[name]
        original = sources(t, name)
        mode = "LEGAL_EXIT" if branch.startswith("LEGAL") else "FIXED"
        contract = "ORIGINAL_OTM" if name == "B" else "ITM1"
        for e in original:
            if branch == "RANDOM":
                e = C.random_side(t, e)
            alternatives = [e] if branch != "LEGAL_SIDE_EXIT" else [e, replace(e, side=-e.side)]
            yield tuple(bind(t, a, source=source if a.side == e.side else "ACTIVE",
                             contract=contract, exit_mode=mode) for a in alternatives)
    elif "transition" in p:
        mode = p["transition"]
        for ep in value_episodes(t, p["episode_minutes"], volumes()[0][t.und, t.day][0]):
            original = mode.split("_")[0]
            clock = ep["origin"] if original == "IMMEDIATE" else ep[original]
            if clock is None:
                continue
            side = -ep["side"] if original == "REJECTION" else ep["side"]
            e = C.Event(clock, side, ep["origin"])
            if mode.endswith("_REVERSED"):
                e = replace(e, side=-e.side)
            if mode.endswith("_RANDOM"):
                e = C.random_side(t, e)
            yield (bind(t, e, source="VALUE_EPISODE"),)
    else:
        for e in sources(t, "ACTIVE"):
            yield (bind(t, e, source="ACTIVE_PRICE_LIMIT", wait=p.get("maximum_wait_minutes")),)


def candidates(t, cell, arm=None):
    counts, options = Counter(), []
    for group in population(t, cell):
        counts["decision_clocks"] += 1
        found = []
        for reason, action in group:
            counts[reason] += 1
            if action:
                counts["fits_initial_primary"] += action.reserve <= 800_000
                found.append(action)
        if found:
            options.append(found)
    if arm is None:
        return options, counts
    flat = []
    for group in options:
        obs = [(a, outcomes(t, a, arm)) for a in group]
        counts.update("STANDALONE_" + o.reason for _, o in obs)
        pick, result = max(obs, key=lambda x: (x[1].net, x[1].filled is not None))
        counts["CHOSEN_" + result.reason] += 1
        flat.append(pick)
    return flat, counts


def parity():
    core = A.P
    index = R.read(core.HERE / "ledger-index34.json")
    archived = R.read(OLD / "entry-index.json")
    exact = {}
    for u, book in C.books().items():
        for name in ("B", "L"):
            case = core.REG[f"REF34:{name}"]
            key = f"{case.id}|MINUTE|{u}|PRIMARY"
            z = index[key]
            path = core.CACHE / z["file"]
            assert z["sha256"] == R.sha(path)
            fresh = R.clean(core.score_one(book, case, "PRIMARY"))
            assert fresh == R.read(path), key
            exact[key] = dict(days=len(book), sha256=z["sha256"], totals={
                arm: {k: row[k] for k in ("P", "wallet", "swept", "liq_dd")} for arm, row in fresh["wallet"].items()})
        for case in F.Entry.registry():
            if case.name not in ("EN436:0004", "EN437:0003"):
                continue
            key = f"{u}|{case.name}"
            note = archived[key]
            path = OLD / "_local" / note["file"]
            assert note["sha256"] == R.sha(path)
            old = R.read(path)
            by = {t.day: F.Entry.plans(t, case)[0] for t in book}
            tags = []
            for label, floor in A.MANDATES.items():
                for arm in ARMS:
                    tag = f"{label}|{arm}"
                    assert R.clean(F.W.path(book, by, arm, floor)) == old[tag], (key, tag)
                    tags.append(tag)
            exact[key] = dict(days=len(book), sha256=note["sha256"], tags=tags)
    return exact


def prepare():
    import test_actions41
    tests = test_actions41.run()
    _, volume_support, volume_hashes = volumes()
    counts = {}
    for u, book in C.books().items():
        for cell in roster():
            masks = {t.day: dict(candidates(t, cell)[1]) for t in book}
            counts[f'{u}|{cell["id"]}'] = masks
    freeze(STAGE, ("action41.py", "wallet41.py", "deterministic41.py", "test_actions41.py"),
           roster(), dict(dates=counts, tests=tests, volume_support=volume_support, volume_hashes=volume_hashes))


def score_one(book, cell):
    primary = cell["id"].startswith("EN")
    paths, count_by_arm, pointwise = {}, {}, {}
    for arm in (*ARMS, *STRESSES) if primary else ARMS:
        decisions = {t.day: candidates(t, cell, arm) for t in book}
        by_date = {d: v[0] for d, v in decisions.items()}
        count_by_arm[arm] = {d: dict(v[1]) for d, v in decisions.items()}
        independent = [outcomes(t, a, arm).net for t in book for a in by_date[t.day]]
        pointwise[arm] = dict(selected_action_sum=sum(independent), actions=len(independent),
                              profitable=sum(x > 0 for x in independent))
        for label, floor in (A.MANDATES.items() if arm in ARMS else [("PRIMARY", A.MANDATES["PRIMARY"])]):
            paths[f"{label}|{arm}"] = W.path(book, by_date, arm, floor, evaluator=outcomes)
    matched = {label: W.matching(paths[f"{label}|ordinary"]["days"], paths[f"{label}|adverse"]["days"])
               for label in A.MANDATES}
    return dict(paths=paths, arm_activity=count_by_arm, overlapping_action_diagnostic=pointwise, matching=matched)


def score():
    index = HERE / "deterministic-index.json"
    assert not index.exists()
    sealed = verify(STAGE, roster())
    assert sealed["counts"]["volume_hashes"] == volumes()[2]
    exact = parity()
    results = {}
    for u, book in C.books().items():
        for cell in roster():
            key = f'{u}|{cell["id"]}'
            result = score_one(book, cell)
            results[key] = {**record(STAGE, key, result),
                            "metrics": {k: v["metrics"] for k, v in result["paths"].items()},
                            "matching": result["matching"],
                            "overlapping_action_diagnostic": result["overlapping_action_diagnostic"]}
            print(key, [results[key]["metrics"][f"PRIMARY|{arm}"]["net"] for arm in ARMS], flush=True)
    R.atomic(index, dict(parity=exact, rows=results))


if __name__ == "__main__":
    drive(prepare, score)
