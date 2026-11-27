"""Register and execute deterministic moderate-move and intrinsic-event lanes."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
from pathlib import Path
import argparse
import platform

import core40 as C
import wallet40 as W
from core40 import A, HERE, PRIOR, PROPOSAL, R
from run39 import digest, git
import receipts39 as PriorReceipts

LOCAL = HERE / "_local"
FREEZE = HERE / "entry-freeze-v2.json"
PREFLIGHT = HERE / "entry-preflight-v2.json"
INDEX = HERE / "entry-index.json"


@dataclass(frozen=True)
class Case:
    name: str
    contract: str = "ITM1"
    policy: str = "INDEX_NOISE"
    reward: int = 6
    source: str = "ACTIVE"
    k: int = 2
    event: str = "CONFIRMED_CHANGE"
    cost: bool = True
    direction: str = "ORIGINAL"
    horizon: int = 20


def registry():
    for row in C.FAMILIES["EN436"]:
        spec = row["parameters"]
        for contract in ("ITM1", "ORIGINAL_OTM"):
            name = row["id"] if contract == "ITM1" else row["id"] + "|OTM_CONTROL"
            yield Case(name, contract, policy=spec["invalidation"], reward=spec["target_friction_multiple"])
    yield Case("CTL436_HALF_PREMIUM", policy="NET_PREMIUM")
    yield Case("CTL436_INDEX_BARRIER", policy="INDEX_BARRIER", horizon=30)
    yield Case("CTL437_H3", source="H3")
    for row in C.FAMILIES["EN437"]:
        spec = row["parameters"]
        case = Case(row["id"], source="EVENT", k=spec["noise_multiple"], event=spec["event"])
        yield case
        for key, change in (("RANDOM", {"direction": "RANDOM"}), ("REVERSE", {"direction": "REVERSE"}),
                            ("NO_COST", {"cost": False})):
            yield replace(case, name=case.name + "|" + key, **change)


def plans(t, case):
    rows = C.event_set(t, case.k, case.cost, case.event) if case.source == "EVENT" else C.source_events(t, case.source)
    actions, counts = [], Counter()
    for ev in rows:
        if case.direction == "RANDOM":
            ev = C.random_side(t, ev)
        if case.direction == "REVERSE":
            ev = replace(ev, side=-ev.side)
        got, action = C.bind(t, ev, case.contract, case.policy, case.reward, case.source, case.horizon)
        counts[got] += 1
        if action:
            actions.append(action)
            if ev.dominance:
                counts["THETA_" + ev.dominance] += 1
            if ev.confirmation is not None:
                counts["MINUTES_ORIGIN_TO_CONFIRM"] += int(t.minute[ev.confirmation]-t.minute[ev.origin])
                counts["MINUTES_CONFIRM_TO_ENTRY_DECISION"] += int(t.minute[ev.bar]-t.minute[ev.confirmation])
    return actions, counts


def prep_case(job):
    u, case = job
    counts, dates, shape = Counter(), [], []
    for t in C.books()[u]:
        actions, state = plans(t, case)
        counts.update(state)
        if actions:
            dates.append(t.day)
        shape.append((t.day, [asdict(a) for a in actions]))
    return f"{u}|{case.name}", dict(counts=counts, dates=dates, fingerprint=digest(shape))


def archive_path(key):
    return LOCAL / ("entry-" + digest(key)[:24] + ".json.gz")


def score_case(job):
    u, case = job
    key = f"{u}|{case.name}"
    output = archive_path(key)
    if output.exists():
        raise FileExistsError(output)
    book = C.books()[u]
    by_date = {t.day: plans(t, case)[0] for t in book}
    arms = C.ARMS if "|" not in case.name and not case.name.startswith("CTL") else ("ordinary", "adverse")
    paths = {f"INDEPENDENT|{arm}": W.path(book, by_date, arm) for arm in arms}
    for mandate, floor in A.MANDATES.items():
        for arm in ("ordinary", "adverse"):
            paths[f"{mandate}|{arm}"] = W.path(book, by_date, arm, floor)
    paths["INDEPENDENT|add_delay"] = paths["INDEPENDENT|adverse"] if "add_delay" not in paths else paths["INDEPENDENT|add_delay"]
    for one, other in (("add_delay", "adverse"), ("all_buy_delay", "initial_delay")):
        f, g = "INDEPENDENT|"+one, "INDEPENDENT|"+other
        if f in paths and g in paths:
            assert paths[f] == paths[g], (key, one, other)
    matches = {scope: W.matching(paths[f"{scope}|ordinary"]["days"], paths[f"{scope}|adverse"]["days"])
               for scope in ("INDEPENDENT", *A.MANDATES)}
    R.atomic(output, {k: v for k, v in paths.items() if k not in ("INDEPENDENT|add_delay", "INDEPENDENT|all_buy_delay")})
    print(key, flush=True)
    return key, dict(file=output.name, sha256=R.sha(output), matches=matches,
                     metrics={k: v["metrics"] for k, v in paths.items()})


def guard(path, dirty=False):
    frozen = R.read(path)
    assert dirty or not git("status", "--porcelain", "--", str(path), *[str(HERE / n) for n in frozen["files"]])
    for name, sha in frozen["files"].items():
        assert R.sha(HERE / name) == sha, name
    return frozen


def baseline_checks():
    accepted = {}
    for parent, prefixes in (("first", ("EN422:0004",)), ("structural", ("EN425:0001", "EN426:0001"))):
        for key, row in PriorReceipts.effective_index(parent).items():
            if key.startswith("NIFTY|") and any(x in key for x in prefixes) and "file" in row:
                raw = PriorReceipts.raw_record(row)
                accepted[key] = dict(sha256=row["sha256"], paths=len(raw))
    for key, row in R.read(PRIOR / "explicit-exit-wallet-index.json").items():
        if isinstance(row, dict) and "file" in row:
            path = PRIOR / "_local/explicit-wallet" / row["file"]
            assert R.sha(path) == row["sha256"]
            accepted[key] = dict(sha256=row["sha256"], paths=len(R.read(path)))
    assert len(accepted) >= 3, accepted
    return accepted


def prepare():
    import test_entry40
    from run39 import guard as ancestor_guard

    assert not FREEZE.exists()
    ancestor_guard(PRIOR / "explicit-exit-freeze.json")
    assert A.run37.evidence() == R.read(A.run37.HERE / "phase0.json")["coverage"]
    proposal = R.read(PROPOSAL / "MANIFEST40.json")["files"]
    assert all(R.sha(PROPOSAL / name) == sha for name, sha in proposal.items())
    assert R.read(HERE / "parity40.json")["status"] == "EXACT_FULL_RECORD"
    checks = test_entry40.run()
    rows = dict(prep_case((u, case)) for case in registry() for u in C.books())
    R.atomic(PREFLIGHT, dict(checks=checks, counts_only=rows, prior_controls=baseline_checks()))
    files = ["core40.py", "wallet40.py", "entry40.py", "test_entry40.py", "parity40.json", PREFLIGHT.name]
    R.atomic(FREEZE, dict(proposal=proposal, files={n: R.sha(HERE / n) for n in files},
                         ancestor_guard=R.sha(PRIOR / "explicit-exit-freeze.json"),
                         tapes={u: {t.day: A.run37.tape_receipt(t)["sha256"] for t in rows}
                                for u, rows in C.books().items()},
                         primary_cells=12, registry=[asdict(c) for c in registry()],
                         python=platform.python_version(), arms=C.ARMS, mandates=A.MANDATES,
                         admission="NORMALIZED_M_EN421_LEGACY_TURNOVER_ONE_SLOT",
                         scheduled_terminal="15:14 IST with final fill at hard-flat open",
                         fill_proxy="next option open and prior completed volume, separate from archived B execution"))


def score(workers):
    from run39 import guard as ancestor_guard

    frozen = guard(FREEZE)
    assert R.sha(PRIOR / "explicit-exit-freeze.json") == frozen["ancestor_guard"]
    ancestor_guard(PRIOR / "explicit-exit-freeze.json")
    assert frozen["registry"] == R.clean([asdict(c) for c in registry()])
    assert A.run37.evidence() == R.read(A.run37.HERE / "phase0.json")["coverage"]
    assert not INDEX.exists()
    cases = [(u, case) for case in registry() for u in C.books()]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        outcomes = dict(pool.map(score_case, cases))
    R.atomic(INDEX, outcomes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare()
    else:
        score(args.workers)
