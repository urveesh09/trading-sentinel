"""EN459 broader mandate, causal event clocks, and dated coverage."""
from collections import Counter
from functools import lru_cache

import numpy as np

from action41 import C, bind, outcomes
from common41 import A, ARMS, CELLS, HERE, R, drive, freeze, record, tapes, verify
from deterministic41 import volumes
from learn41 import lead_rows, run_case, folds, summary
import morning37
import wallet41 as W

STAGE = "session"
CLOCKS = {"0930_1130": (570, 689), "1130_1300": (690, 779), "1300_1505": (780, 905)}
FLAT = 924


def episodes(t, first, last):
    """An EN437-style causal episode, restarted at the beginning of this research window."""
    state = None
    found = []
    for i in np.flatnonzero((t.minute >= first) & (t.minute <= last)):
        i = int(i)
        minute, price = int(t.minute[i]), t.close[i]
        if not i or t.minute[i]-t.minute[i-1] != 1 or not np.isfinite(price):
            state = None
            continue
        new_episode = state is None or minute - int(t.minute[state["origin"]]) >= 20
        if new_episode:
            bound = C.episode_thresholds(t, i, 2, True)
            state = dict(origin=i, bound=bound, hi=price, lo=price, side=0, runner=0.) if bound else None
            continue
        side = state["side"]
        bound = state["bound"]
        if side:
            state["runner"] = max(state["runner"], side*price)
            next_side = -side if state["runner"]-side*price >= bound[-side][0] else 0
        else:
            next_side = 1 if price-state["lo"] >= bound[1][0] else -1 if state["hi"]-price >= bound[-1][0] else 0
            state["hi"], state["lo"] = max(state["hi"], price), min(state["lo"], price)
        if next_side:
            width, origin = bound[next_side][0], state["origin"]
            found.append(C.Event(i, next_side, origin, i, width, bound[next_side][1]))
            new = C.episode_thresholds(t, i, 2, True)
            state = dict(origin=i, bound=new, hi=price, lo=price, side=next_side, runner=next_side*price) if new else None
    return tuple(found)


def coverage(t, name, flat):
    first, last = CLOCKS[name]
    start = max(556, first-25)
    sel = (t.minute >= start) & (t.minute <= last)
    index = np.isfinite(t.x[sel]).all(axis=1)
    future = np.isfinite(t.f[sel, :4]).all(axis=1)
    quotes = t.q[sel, :, 3]
    both = np.isfinite(quotes[:, t.kinds == 1]).any(axis=1) & np.isfinite(quotes[:, t.kinds == -1]).any(axis=1)
    after_flat = np.flatnonzero(t.minute == flat+1)
    at_close = bool(len(after_flat) and np.isfinite(t.x[after_flat, 0]).all() and
                    np.isfinite(t.q[after_flat, :, 0]).any())
    volume_evidence = volumes()[1][t.und][t.day] if first < 780 else {}
    morning_supported = first >= 780 or morning37.coverage(t, volumes()[0][t.und, t.day][0])["eligible"]
    # Require the dated morning cohort and the full specified window.
    eligible = bool(len(index) == last-start+1 and index.all() and future.all() and both.all()
                    and morning_supported and at_close)
    return dict(eligible=eligible, clocks=len(index), expected=last-start+1, index=int(index.sum()),
                futures=int(future.sum()), two_sides=int(both.sum()), morning_supported=morning_supported,
                terminal_underlying_and_option_open=at_close, volume_status=volume_evidence.get("status"))


def roster():
    for cell in CELLS["EN459"]:
        p = cell["parameters"]
        common = dict(model="HURDLE_NONLINEAR", features="ORDERED", lookback=12,
                      target=True, source="EN459_WINDOW", window=p["entry_window"], horizon=p["hold_minutes"])
        yield dict(common, id=cell["id"], flat=FLAT)
        yield dict(common, id="CTL459_1514|"+cell["id"], flat=C.FLAT)


@lru_cache(maxsize=16)
def inputs(name, flat, horizon):
    cases = {(z["window"], z["flat"], z["horizon"]): z for z in roster()}
    case = cases[name, flat, horizon]
    first, last = CLOCKS[name]
    panel, counts, controls = {}, {}, {}
    for u, book in C.books().items():
        for t in book:
            cover = coverage(t, name, flat)
            ev = episodes(t, first, last) if cover["eligible"] else ()
            dense = {int(i) for i in np.flatnonzero((t.minute >= first) & (t.minute <= last) &
                                                    ((t.minute-first) % 3 == 0))} if cover["eligible"] else set()
            rows = lead_rows(t, case, {e.bar: e.origin for e in ev}, dense, flat)
            panel[u, t.day] = rows
            counts[u, t.day] = dict(cover, events=len(ev), grid=len(dense),
                                     fit_actions=sum(r.grid for r in rows), event_actions=sum(r.event for r in rows),
                                     post_1445=sum(t.minute[e.bar] > 885 for e in ev))
            controls[u, t.day] = ev
    return panel, counts, controls


def fixed_paths(u, events, case):
    paths = {}
    for branch in ("FIXED_DIRECTION", "RANDOM_SIDE"):
        by = {}
        for t in C.books()[u]:
            rows = []
            for e in events[u, t.day]:
                use = e if branch == "FIXED_DIRECTION" else C.random_side(t, e)
                _, a = bind(t, use, source="EN459_WINDOW", horizon=case["horizon"], flat=case["flat"])
                if a:
                    rows.append(a)
            by[t.day] = rows
        for label, floor in A.MANDATES.items():
            paths[branch+"|"+label] = [W.path(C.books()[u], by, arm, floor, evaluator=outcomes) for arm in ARMS]
    return paths


def self_check():
    checked = 0
    for u, book in C.books().items():
        for t in book:
            matching = episodes(t, 780, 899)
            assert matching == C.event_set(t), (u, t.day)
            checked += 1
    return checked


def prepare():
    compared = self_check()
    pre = {}
    for case in roster():
        data, dates, _ = inputs(case["window"], case["flat"], case["horizon"])
        for u in C.books():
            pre[u+"|"+case["id"]] = dict(folds=[s for s, _, _, _ in folds(data, u, case)],
                                         dates={d: v for (un, d), v in dates.items() if un == u})
    freeze(STAGE, ("session41.py", "learn41.py", "action41.py", "wallet41.py",
                   "deterministic41.py", "repair41.py"), list(roster()),
           dict(per_case=pre, same_clock_event_parity_dates=compared, dated_volume_inputs=volumes()[2]))


def score():
    path = HERE / "session-index.json"
    assert not path.exists()
    f = verify(STAGE, list(roster()))
    assert f["counts"]["dated_volume_inputs"] == volumes()[2]
    all_tapes = tapes()
    index = {}
    for case in roster():
        data, dates, controls = inputs(case["window"], case["flat"], case["horizon"])
        for u in C.books():
            result = run_case(data, all_tapes, u, case)
            result["fixed_paths"] = fixed_paths(u, controls, case)
            matching = {d: v for (un, d), v in dates.items() if un == u}
            key = u+"|"+case["id"]
            coverage_sum = Counter()
            for x in matching.values():
                coverage_sum.update({k: int(x[k]) for k in ("eligible", "events", "grid", "post_1445", "event_actions")})
            index[key] = {**record(STAGE, key, result), **summary(result),
                          "coverage": coverage_sum, "fixed": {
                              tag: [p["metrics"] for p in pair] for tag, pair in result["fixed_paths"].items()}}
            print(key, index[key]["gates"], coverage_sum, flush=True)
    R.atomic(path, index)


if __name__ == "__main__":
    drive(prepare, score)
