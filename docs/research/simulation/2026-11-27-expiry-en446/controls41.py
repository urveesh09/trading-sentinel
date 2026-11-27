"""Supplementary ATM payoff controls and exact archived EN438 reproduction."""
from functools import lru_cache

import numpy as np

from common41 import F, HERE, OLD, OUT, R, drive, freeze, record, sha, tapes, verify
from action41 import C, bind, sources
from learn41 import Row, features, folds, roster, run_case, summary
import recovery40 as Prior

STAGE = "components"


def cases():
    return [dict(c, id="ATM_"+c["id"], contract="ATM") for c in roster()
            if c["id"].startswith("EN450") or c["id"].startswith("CTL450_DIRECT")]


@lru_cache(maxsize=3)
def panel(horizon):
    data = {}
    for u, book in C.books().items():
        for t in book:
            clocks = {e.bar: e.origin for e in sources(t, "EN437_CENTRAL")}
            dense = {int(i) for i in np.flatnonzero((t.minute >= 780) & (t.minute <= 885) & ((t.minute-780) % 3 == 0))}
            rows = []
            for i in sorted(dense | clocks.keys()):
                pair = []
                for side in (1, -1):
                    _, a = bind(t, C.Event(i, side, clocks.get(i, i)), source="EN437_CENTRAL_ATM_CONTROL",
                                contract="ATM", horizon=horizon, take_profit=False)
                    if a:
                        x = features(t, a, "DECOMPOSITION", 12)
                        if x:
                            pair.append(Row(a, x, i in dense, i in clocks))
                if len(pair) == 2:
                    rows.extend(pair)
            data[u, t.day] = rows
    return data


def prepare():
    sums = {}
    for c in cases():
        data = panel(c["horizon"])
        for u in C.books():
            sums[u+"|"+c["id"]] = [s for s, _, _, _ in folds(data, u, c)]
    frozen_prior = F.Entry.guard(Prior.FREEZE)
    freeze(STAGE, ("controls41.py", "learn41.py", "action41.py", "wallet41.py", "repair41.py"),
           cases(), dict(same_entry_features= "Same central clocks and label geometry, ATM expression.",
                         counts=sums, predecessor_receipt=sha(Prior.INDEX),
                         predecessor_recovery=sha(Prior.FREEZE), predecessor_source=frozen_prior["files"]))


def old_parity():
    archive = R.read(Prior.INDEX)
    checks = {}
    for u, book in C.books().items():
        for c in C.FAMILIES["EN438"]:
            detail = c["parameters"]
            payload, aggregates = Prior.score_cell(
                book, c, Prior.partition(book, detail["expression"] == "JOINT_ATM_PAIR", detail["residual_minutes"]))
            key = u+"|"+c["id"]
            row = archive[key]
            archived = OLD/"_local"/row["file"]
            assert sha(archived) == row["sha256"]
            assert R.clean(aggregates) == row["economics"], key
            assert R.clean(payload) == R.read(archived), key
            checks[key] = dict(exact_full_record=True, original_sha=row["sha256"], aggregates=aggregates)
    return checks


def score():
    out = HERE / "components-index.json"
    assert not out.exists()
    seal = verify(STAGE, cases())
    assert seal["counts"]["predecessor_receipt"] == sha(Prior.INDEX)
    assert seal["counts"]["predecessor_recovery"] == sha(Prior.FREEZE)
    F.Entry.guard(Prior.FREEZE)
    tp = tapes()
    contents = {}
    for c in cases():
        d = panel(c["horizon"])
        for u in C.books():
            k = u+"|"+c["id"]
            result = run_case(d, tp, u, c)
            contents[k] = {**record(STAGE, k, result), **summary(result)}
            print(k, contents[k]["gates"], flush=True)
    R.atomic(out, dict(rows=contents, prior_residual_recovery=old_parity()))


if __name__ == "__main__":
    drive(prepare, score)
