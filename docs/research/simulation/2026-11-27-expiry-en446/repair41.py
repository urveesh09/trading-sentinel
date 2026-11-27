"""EN446 corrected positive time control and chronological funding waterfall."""
from collections import Counter, defaultdict
from functools import lru_cache

import numpy as np

from common41 import A, ARMS, CELLS, F, HERE, OLD, R, drive, freeze, record, tapes, verify

STAGE = "repair"
W = F.W
ISOLATION = "CTL446_EXACT_OLD"
FIFO = "FIFO_LOT"


def roster():
    by_id = {case["id"]: case for case in F.roster()}
    primary = [dict(by_id[cell["parameters"]["parent"]], id=cell["id"],
                    parent=cell["parameters"]["parent"], history="EXPANDING",
                    calibration=cell["parameters"]["calibration_expiries"],
                    ledger=FIFO) for cell in CELLS["EN446"]]
    return primary + [dict(by_id[parent], id=f"{ISOLATION}|{parent}", parent=parent,
                           calibration=10, ledger="LEGACY_TURNOVER")
                      for parent in ("EN439:0003", "EN444:0004")]


def select(rows, estimates, control=None):
    """Both arms must pay; the benchmark has its own positive-versus-cash rule."""
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row.index, row.date, row.action.bar].append(i)
    picked = []
    for indices in groups.values():
        if {rows[i].action.side for i in indices} != {-1, 1}:
            continue
        i = max(indices, key=lambda i: (min(estimates[i]), rows[i].action.side))
        if (np.isfinite(estimates[i]).all() and np.all(estimates[i] > 0)
                and (control is None or np.all(estimates[i] > control[i]))):
            picked.append(i)
    return picked


def gate_reason(candidate, baseline, positive_count):
    reasons = [dict(positive=v["net"] > 0, above_baseline=v["net"] > b["net"],
                    funded_dates=v["funded_dates"] >= 5, campaigns=v["campaigns"] >= 10,
                    resolved=v["unresolved"] == 0)
               for v, b in zip(candidate, baseline, strict=True)]
    if not positive_count:
        status = "PREDICTED_NEGATIVE"
    elif not all(v["positive"] for v in reasons):
        status = "SELECTED_BUT_NEGATIVE"
    elif not all(v["funded_dates"] and v["campaigns"] for v in reasons):
        status = "POSITIVE_BUT_SPARSE"
    elif not all(v["resolved"] for v in reasons):
        status = "UNRESOLVED"
    elif not all(v["above_baseline"] for v in reasons):
        status = "BELOW_CORRECTED_BASELINE"
    else:
        status = "ECONOMICALLY_ADMITTED"
    return status, reasons


def splits(data, u, case):
    if case["id"].startswith(ISOLATION):
        yield from F.folds(data, u, case)
        return
    yield from chronological(data, u, case, lambda rows, role: F.subset(rows, case, role))


def chronological(data, u, case, subset):
    own = sorted(d for un, d in data if u == un)
    fit = {key: subset(rows, "FIT") for key, rows in data.items()}
    applied = {d: subset(data[u, d], "APPLY") for d in own}
    for start in range(40, len(own), 5):
        limit = case["calibration"]
        ca_dates, test_dates = own[start-limit:start], own[start:start+5]
        boundary = ca_dates[0]
        initial = [d for d in own[:start-limit] if fit[u, d]]
        cap = case.get("fit_cap", 10_000)
        fit_dates = initial[-cap:]
        own_fit = [r for d in fit_dates for r in fit[u, d]]
        model_fit = list(own_fit)
        if case.get("sharing") == "SHARED_WITH_INDEX_INTERACTIONS":
            model_fit.extend(r for (un, d), rows in fit.items()
                             if un != u and d < boundary for r in rows)
        ca, te = ([r for d in days for r in applied[d]] for days in (ca_dates, test_dates))
        state = dict(fit_dates=fit_dates, joined_fit_dates=sorted({r.date for r in model_fit}),
                     calibration_dates=ca_dates, test_dates=test_dates, fit_actions=len(own_fit),
                     source_cal_dates=sorted({r.date for r in ca}), source_cal_actions=len(ca),
                     source_test_dates=sorted({r.date for r in te}), source_test_actions=len(te))
        state["supported"] = (len(fit_dates) >= case.get("fit_min", 30) and len(own_fit) >= 300
                              and len(state["source_cal_dates"]) >= 10)
        assert not model_fit or max(r.date for r in model_fit) < boundary < test_dates[0]
        yield state, model_fit, ca, te


def predictions(models, rows):
    return np.column_stack([f(rows) for f in models])


def ledger_period(u, timeline, by_date, tape_map, mode):
    return [W.path([tape_map[u, d] for d in timeline], by_date, arm, A.MANDATES["PRIMARY"], mode)
            for arm in ARMS]


def metrics(books):
    return [z["metrics"] for z in books]


def independent_ridge(rows, fit_rows, case, tape_map, arm):
    """Unpenalized-intercept augmented least squares, independently of the normal equations."""
    x = F.design(fit_rows, case)
    w = F.train_weights(fit_rows)
    avg = (w @ x) / w.sum()
    scale = np.sqrt(w @ ((x-avg)**2) / w.sum())
    scale[scale < 1e-10] = 1
    z = np.column_stack((np.ones(len(x)), (x-avg)/scale))
    y = np.array([F.outcome(tape_map, r, arm).net for r in fit_rows], dtype=float)
    if case["normalized"]:
        y /= [r.action.reserve for r in fit_rows]
    regularize = np.eye(z.shape[1])[1:] * np.sqrt(.1)
    params = np.linalg.lstsq(np.vstack([np.sqrt(w)[:, None]*z, regularize]),
                             np.r_[np.sqrt(w)*y, np.zeros(regularize.shape[0])], rcond=None)[0]
    actual = params[0] + (F.design(rows, case)-avg)/scale @ params[1:]
    return actual * [r.action.reserve for r in rows] if case["normalized"] else actual


@lru_cache(maxsize=1)
def panel():
    return F.panel()


def run_case(data, tape_map, u, case):
    baseline_case = dict(case, features="TIME_COST", model="TIME_CONTRACT_MEAN")
    records, details, outer_predictions = [], [], []
    admitted, ungated, baseline_outer, legacy_admitted = (defaultdict(list) for _ in range(4))
    independent = 0
    orig = None
    if case["id"].startswith(ISOLATION):
        index = R.read(OLD / "forecast-index.json")
        archived = index[u + "|" + case["parent"]]
        path = OLD / "_local" / archived["file"]
        assert archived["sha256"] == R.sha(path)
        orig = R.read(path)
    for i, (state, fit, cal, test) in enumerate(splits(data, u, case)):
        note = dict(state)
        records.append(note)
        if not state["supported"]:
            note["gate"] = "INCONCLUSIVE_SUPPORT"
            if orig:
                assert orig["windows"][i]["gate"] == "UNREACHABLE_PRIOR_SUPPORT"
            continue
        models, baselines, support, model_hashes = [], [], [], []
        for arm in ARMS:
            fit_model, class_dates = F.train_model(fit, case, tape_map, arm)
            base_model, _ = F.train_model(fit, baseline_case, tape_map, arm)
            support.append(class_dates)
            if fit_model is None or base_model is None:
                break
            models.append(fit_model[0])
            baselines.append(base_model[0])
            model_hashes.append(fit_model[1])
        note["fit_class_date_support"] = support
        if len(models) != 2:
            note["gate"] = "INCONCLUSIVE_CLASS_SUPPORT"
            if orig:
                assert orig["windows"][i]["gate"] == "CLASS_SUPPORT"
            continue
        if cal and (i % 5 == 0 or not independent):
            sample = cal[:min(len(cal), 14)]
            for arm, model in zip(ARMS, models, strict=True):
                np.testing.assert_allclose(model(sample), independent_ridge(sample, fit, case, tape_map, arm),
                                           rtol=2e-11, atol=2e-8)
                independent += len(sample)
        cal_y, cal_b = predictions(models, cal), predictions(baselines, cal)
        off, b_off = F.calibrate(cal, cal_y, tape_map), F.calibrate(cal, cal_b, tape_map)
        cal_y, cal_b = cal_y + off, cal_b + b_off
        picks, base_picks = select(cal, cal_y, cal_b), select(cal, cal_b)
        old_base, _ = F.best_actions(cal, cal_b, cal_b)
        assert not old_base
        assert picks == F.best_actions(cal, cal_y, cal_b)[0]
        cpath = ledger_period(u, state["calibration_dates"], F.group_actions(cal, picks, "CAL"),
                              tape_map, case["ledger"])
        bpath = ledger_period(u, state["calibration_dates"], F.group_actions(cal, base_picks, "CAL_BASE"),
                              tape_map, case["ledger"])
        cp, bp = metrics(cpath), metrics(bpath)
        gate, reasons = gate_reason(cp, bp, len(picks))
        passed = gate == "ECONOMICALLY_ADMITTED"
        note.update(gate=gate, gate_reasons=reasons, calibration=cp, calibration_baseline=bp,
                    calibration_offsets=off.tolist(), baseline_offsets=b_off.tolist(), fit_hashes=model_hashes,
                    selected_attempts=len(picks), baseline_attempts=len(base_picks),
                    fit_date_weight_sum=float(F.train_weights(fit).sum()))
        legacy_gate = all(x["positive"] and x["funded_dates"] and x["campaigns"] and x["resolved"] for x in reasons)
        if orig:
            old = orig["windows"][i]
            assert old["fit_hashes"] == model_hashes and old["calibration"] == R.clean(cp), (u, case["id"], i)
            assert old["calibration_offsets"] == off.tolist()
            assert (old["gate"] == "PASS") == legacy_gate
            note["defective_gate"] = legacy_gate
        details.append(dict(test_start=state["test_dates"][0], candidate=cpath, baseline=bpath))
        if not test:
            continue
        val, ctrl = predictions(models, test)+off, predictions(baselines, test)+b_off
        cand, corrected = select(test, val, ctrl), select(test, ctrl)
        if orig:
            old_rows = [z for z in orig["predictions"] if z[0] in state["test_dates"]]
            assert len(old_rows) == len(test)
            for j, (r, old) in enumerate(zip(test, old_rows, strict=True)):
                assert [r.date, r.action.bar, r.action.side, r.action.contract] == old[:4]
                assert val[j].tolist() == old[4] and ctrl[j].tolist() == old[5]
                assert (j in cand, legacy_gate) == tuple(old[6:])
        for dst, selected, opened in ((admitted, cand, passed), (ungated, cand, True),
                                      (baseline_outer, corrected, True), (legacy_admitted, cand, orig and legacy_gate)):
            if opened:
                for d, actions in F.group_actions(test, selected, state["test_dates"][0]).items():
                    dst[d].extend(actions)
        outer_predictions.extend((r.date, r.action.bar, r.action.side, val[j].tolist(), ctrl[j].tolist(),
                                  j in cand, j in corrected, passed) for j, r in enumerate(test))
    paths = {}
    for label, by in (("ADMITTED", admitted), ("UNGATED_CONTROL", ungated), ("POSITIVE_TIME_CONTROL", baseline_outer),
                      ("DEFECTIVE_GATE_CONTROL", legacy_admitted)):
        if label == "DEFECTIVE_GATE_CONTROL" and not orig:
            continue
        for mandate, floor in A.MANDATES.items():
            path_arms = [W.path(F.C.books()[u], by, arm, floor, case["ledger"]) for arm in ARMS]
            paths[label+"|"+mandate] = dict(by_arm=path_arms, matching=W.matching(*(p["days"] for p in path_arms)))
    return dict(windows=records, calibration_books=details, predictions=outer_predictions, outer=paths,
                independent_prediction_values=independent, original_candidate_reproduced=bool(orig))


def prepare():
    import test_repair41
    checks = test_repair41.run()
    data = panel()
    counts = {f'{u}|{case["id"]}': [s for s, _, _, _ in splits(data, u, case)]
              for u in F.C.books() for case in roster()}
    freeze(STAGE, ("repair41.py", "test_repair41.py"), roster(), dict(folds=counts, fixtures=checks))


def score():
    index = HERE / "repair-index.json"
    assert not index.exists()
    verify(STAGE, roster())
    data, tape_map = panel(), tapes()
    records = {}
    for u in F.C.books():
        for case in roster():
            key = f'{u}|{case["id"]}'
            result = run_case(data, tape_map, u, case)
            windows = result["windows"]
            vital = dict(gates=Counter(z["gate"] for z in windows), baseline_calibration_trades=sum(
                         z.get("baseline_attempts", 0) for z in windows),
                         first_supported=next((z["test_dates"][0] for z in windows if "calibration" in z), None),
                         independent_prediction_values=result["independent_prediction_values"],
                         original_candidate_reproduced=result["original_candidate_reproduced"],
                         outer={k: dict(metrics=metrics(v["by_arm"]), matching=v["matching"])
                                for k, v in result["outer"].items()})
            records[key] = {**record(STAGE, key, result), **vital}
            print(key, vital["gates"], vital["baseline_calibration_trades"], flush=True)
    R.atomic(index, records)


if __name__ == "__main__":
    drive(prepare, score)
