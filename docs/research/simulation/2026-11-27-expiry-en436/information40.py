"""Transfer exact archived NIFTY option-implied and broad OI features."""
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch
import argparse
import subprocess
import sys

import numpy as np

import core40 as C
import entry40 as Entry
import forecast40 as F
import wallet40 as W
from core40 import A, HERE, R
from run39 import digest

ROUND8 = HERE.with_name("2026-11-18-expiry-en86")
ROUND9 = HERE.with_name("2026-11-18-expiry-en96")
FREEZE = HERE / "information-freeze.json"
INDEX = HERE / "information-index.json"
EXTRA = {"OPTION_IMPLIED_LEVEL": (0,), "BROAD_OI_CHANGE": (1,), "BOTH": (0, 1),
         "OI_REMOVE_SELECTED_STRIKE": (2,)}
COLUMNS = F.columns


def archive():
    sys.path.insert(0, str(ROUND9))
    sys.path.insert(0, str(ROUND8))
    import signals8
    import signals9
    import data8
    import prep7

    known = R.read(ROUND8 / "freeze8.json")["data"]["files"]
    for p in set(prep7.SEALED.values()):
        assert p.is_file() and R.sha(p) == known[str(p.resolve())], p.name
    return signals8, signals9, data8, prep7, known


def archived_features(data):
    s8, s9, d8, prep7, hashes = archive()
    counts, prepared, coverage = Counter(), {}, {}
    for t in C.books()["NIFTY"]:
        path = prep7.SEALED[t.day[:4]]
        t.oi8 = d8.read_panel(t, d8.Source(path, True, hashes[str(path.resolve())]))
        _, parity = s8.parity_innovation(t)
        oi = {}
        by_date = []
        day_values = Counter()
        for r in data["NIFTY", t.day]:
            if r.action.contract != "ITM1" or len(r.full_x) < 11:
                continue
            i, j = r.action.bar, r.action.j
            if i not in oi:
                value = s9.ref_score(t, i, 15)
                classic = d8.components(t, i)[0]
                assert (np.isnan(value) and np.isnan(classic)) or abs(value-classic) < 1e-15
                oi[i] = value
            pairs = [q for q in d8.basket(t, i) if j not in q]
            omit = s9.ref_score(t, i, 15, pairs)
            side = r.action.side
            pair = np.asarray([side*parity[i]/R.L4.spec_of(t).step, side*oi[i], side*omit])
            values = tuple(float(v) for v in pair)
            by_date.append((r, values))
            for k, columns in EXTRA.items():
                day_values[k] += bool(np.isfinite(pair[list(columns)]).all())
        prepared["NIFTY", t.day] = by_date
        coverage[t.day] = dict(day_values)
        counts.update(day_values)
    return prepared, dict(coverage=coverage, totals=counts, database_hashes=hashes,
                           sources={str(p): R.sha(p) for p in (ROUND8/"signals8.py", ROUND8/"data8.py", ROUND9/"signals9.py")})


def data_by(raw, kind, neutral=False):
    indices = EXTRA[kind]
    return {k: [replace(r, full_x=(*r.full_x, *(0. if neutral else z[j] for j in indices))) for r, z in group
                if all(np.isfinite(z[j]) for j in indices)] for k, group in raw.items()}


def config(cell):
    p = cell["parameters"]
    return dict(id=cell["id"], model="DIRECT_NET_RIDGE", features="INDEX_OPTION_RESPONSE",
                history="LAST_60", sharing="SEPARATE_INDEX", normalized=False, contract="ITM1",
                domain="EVENT", extra=len(EXTRA[p["information"]]))


def selection(rows, values, baseline, method, random_veto=False):
    grouped = defaultdict(list)
    for i, r in enumerate(rows):
        grouped[r.date, r.action.bar].append(i)
    out = []
    for items in grouped.values():
        if method == "QUALITY_ONLY":
            items = [i for i in items if rows[i].action.side == rows[i].trigger_side]
        elif len({rows[i].action.side for i in items}) < 2:
            continue
        if items:
            i = max(items, key=lambda i: min(values[i]))
            if not np.all(values[i] > 0) or not np.all(values[i] >= baseline[i]):
                continue
            if random_veto and int(digest([rows[i].date, rows[i].action.bar])[0], 16) < 8:
                continue
            out.append(i)
    return out


def score_cell(raw, tapes, cell):
    kind, method = (cell["parameters"][k] for k in ("information", "use"))
    conf = config(cell)
    data = data_by(raw, kind)
    raw_base = dict(conf, extra=0)
    route = defaultdict(list)
    windows = []
    for state, train, cal, test in F.folds(data, "NIFTY", conf):
        audit = dict(state)
        windows.append(audit)
        if not state["supported"]:
            audit["gate"] = "UNREACHABLE_PRIOR_SUPPORT"
            continue
        fit = [F.train_model(train, conf, tapes, arm)[0] for arm in F.ARMS]
        controls = [F.train_model(train, raw_base, tapes, arm)[0] for arm in F.ARMS]
        if not all((*fit, *controls)):
            audit["gate"] = "CLASS_SUPPORT"
            continue
        fit_x = lambda sample: np.column_stack([m[0](sample) for m in fit])
        control_x = lambda sample: np.column_stack([m[0](sample) for m in controls])
        cx, cb = fit_x(cal), control_x(cal)
        off = F.calibrate(cal, cx, tapes)
        base_off = F.calibrate(cal, cb, tapes)
        idx = selection(cal, cx+off, cb+base_off, method)
        bx = selection(cal, cb+base_off, cb+base_off, method)
        cal_a, cal_b = F.group_actions(cal, idx, "CAL_INFO"), F.group_actions(cal, bx, "CAL_PRICE")
        period = [tapes["NIFTY", date] for date in state["calibration_dates"]]
        pa = [W.path(period, cal_a, arm, A.MANDATES["PRIMARY"])["metrics"] for arm in F.ARMS]
        pb = [W.path(period, cal_b, arm, A.MANDATES["PRIMARY"])["metrics"] for arm in F.ARMS]
        audit["calibration"], audit["control"] = pa, pb
        audit["fits"] = [p[1] for p in fit]
        passed = all(v["funded_dates"] >= 5 and v["campaigns"] >= 10 and not v["unresolved"]
                     and v["net"] > 0 and v["net"] > b["net"] for v, b in zip(pa, pb))
        audit["gate"] = "PASS" if passed else "ECONOMIC_CALIBRATION"
        if not test:
            continue
        val, base = fit_x(test)+off, control_x(test)+base_off
        selected = selection(test, val, base, method)
        audit["test_info"] = [F.realized_diagnostic(test, selected, arm, tapes) for arm in F.ARMS]
        audit["test_price"] = [F.realized_diagnostic(test, selection(test, base, base, method), arm, tapes) for arm in F.ARMS]
        audit["test_random_veto"] = [F.realized_diagnostic(test, selection(test, base, base, method, True), arm, tapes)
                                    for arm in F.ARMS]
        if passed:
            for date, actions in F.group_actions(test, selected, str(state["test_dates"][0])).items():
                route[date].extend(actions)
    paths = {f"{mandate}|{arm}": W.path(C.books()["NIFTY"], route, arm, floor)
             for mandate, floor in A.MANDATES.items() for arm in F.ARMS} if route else {}
    path = HERE/"_local"/("information-"+digest(cell["id"])[:24]+".json.gz")
    R.atomic(path, dict(folds=windows, paths=paths))
    return dict(file=path.name, sha256=R.sha(path), gates=Counter(w["gate"] for w in windows),
                selected_dates=len(route), metrics={k: v["metrics"] for k, v in paths.items()})


def cells():
    yield from C.FAMILIES["EN443"]
    yield dict(id="CTL443_WITHOUT_SELECTED_STRIKE", parameters=dict(information="OI_REMOVE_SELECTED_STRIKE", use="QUALITY_ONLY"))


def prepare():
    assert not FREEZE.exists()
    Entry.guard(F.FREEZE)
    s8, s9, d8, prep7, hashes = archive()
    fixture = subprocess.run([sys.executable, "-B", "-m", "unittest", "test8.Mechanics"],
                             cwd=ROUND8, text=True, capture_output=True, check=True)
    print(fixture.stderr, flush=True)
    data, audit = archived_features(F.panel())
    with patch.object(F, "columns", lambda case: COLUMNS(case)+case.get("extra", 0)):
        counts = {cell["id"]: [st for st, *_ in F.folds(data_by(data, cell["parameters"]["information"]),
                                                       "NIFTY", config(cell))] for cell in cells()}
    R.atomic(FREEZE, dict(files={"information40.py": R.sha(HERE/"information40.py")},
                         forecast=R.sha(F.FREEZE), source=audit, tests=fixture.stderr,
                         counts=counts, registry=list(cells()),
                         evidence="NIFTY normalized minute close/OI vintages; no observed OI publication second; SENSEX unavailable"))


def score():
    assert not INDEX.exists()
    frozen = Entry.guard(FREEZE)
    assert R.sha(F.FREEZE) == frozen["forecast"]
    data, audit = archived_features(F.panel())
    assert R.clean(audit) == frozen["source"]
    tapes = {(t.und, t.day): t for t in C.books()["NIFTY"]}
    with patch.object(F, "columns", lambda case: COLUMNS(case)+case.get("extra", 0)):
        result = {}
        for cell in cells():
            result[cell["id"]] = score_cell(data, tapes, cell)
            print(cell["id"], result[cell["id"]]["gates"], flush=True)
    R.atomic(INDEX, result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    (prepare if parser.parse_args().phase == "prepare" else score)()
