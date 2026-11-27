"""Causal structural events for EN424–EN427 on completed minute observations."""
from dataclasses import replace
from functools import lru_cache

import numpy as np

import action39 as A
from action39 import Event
import morning37
import plans23
import volume37


@lru_cache(maxsize=1)
def volume_data():
    return volume37.volume_books()


def volume_for(t):
    return volume_data()[0][t.und, t.day][0]


def window(t, start, end):
    indices = np.flatnonzero((t.minute >= start) & (t.minute <= end))
    return indices if len(indices) == end - start + 1 else np.array([], dtype=int)


def bounds(t, start, end):
    rows = window(t, start, end)
    if len(rows) and np.isfinite(t.x[rows]).all():
        return float(t.x[rows, 2].min()), float(t.x[rows, 1].max())
    return None


def vwap(t, volume, start, end):
    rows = window(t, start, end)
    if not len(rows) or not np.isfinite(t.f[rows]).all() or not np.isfinite(volume[rows]).all():
        return None
    weight = volume[rows]
    price = t.f[rows][:, [1, 2, 3]].mean(axis=1)
    return float(price @ weight / weight.sum()) if weight.sum() > 0 else None


def range_recovery(t, width, pattern):
    interval = bounds(t, 780 - width + 1, 780)
    if interval is None:
        return []
    low, high = interval
    midpoint = (low + high) / 2
    sigma = A.noise20(t, int(np.searchsorted(t.minute, 781)))
    if sigma is None or low >= high:
        return []
    volume = volume_for(t) if pattern == "VWAP_REENTRY" else None
    out = []
    for outward, boundary in ((-1, low), (1, high)):
        active = {"run": 0, "episode": None, "first": None, "rearm": True}
        for i in window(t, 781, 885):
            x, old = t.close[i], t.close[i - 1]
            if not np.isfinite([x, old]).all():
                active.update(run=0, episode=None, first=None, rearm=False)
                continue
            displacement = outward * (x - boundary)
            prior = outward * (old - boundary)
            side = -outward
            event = None
            if pattern == "FAILED_RECLAIM":
                if displacement > 0:
                    active["run"] += 1
                    active["first"] = None
                    if active["run"] >= 2:
                        active["episode"] = i
                elif active["episode"] is not None:
                    elapsed = i - active["episode"]
                    if elapsed <= 3 and active["first"] is None:
                        active["first"] = i
                    elif active["first"] == i - 1 and displacement < prior:
                        event = active["episode"]
                        active.update(episode=None, first=None)
                    elif elapsed > 3 or active["first"] is not None:
                        active.update(episode=None, first=None)
                    active["run"] = 0
            elif pattern == "REPEATED_REJECTION":
                if displacement > 0:
                    active.update(first=None, rearm=False)
                elif displacement < -sigma:
                    active["rearm"] = True
                elif displacement < prior and prior <= 0 and active["rearm"]:
                    if active["first"] is None:
                        active["first"] = i
                    elif i - active["first"] >= 3:
                        event = active["first"]
                        active["first"] = None
                    active["rearm"] = False
            elif pattern == "VWAP_REENTRY":
                if displacement > 0 and prior <= 0:
                    anchor = vwap(t, volume, 556, int(t.minute[i]))
                    active["episode"] = (i, anchor) if anchor is not None else None
                if active["episode"] is not None and low <= x <= high:
                    at, anchor = active["episode"]
                    before, after = t.f[i - 1:i + 1, 3]
                    if outward * (before - anchor) >= 0 and outward * (after - anchor) < 0:
                        event = at
                        active["episode"] = None
            else:
                raise ValueError(pattern)
            if event is not None and low <= x <= high:
                padding = A.noise20(t, i)
                if padding is not None:
                    out.append(Event(i, side, event, boundary + outward * padding, midpoint, 20))
    return sorted(out, key=lambda e: (e.bar, e.side))


def opening_auction(t, width, pattern):
    result = bounds(t, 556, 555 + width)
    if result is None:
        return []
    low, high = result
    end = 555 + width
    mid = (high + low) / 2
    v = volume_for(t) if pattern == "FAILED_DRIVE" else None
    anchor = vwap(t, v, 556, end) if v is not None else None
    if pattern == "FAILED_DRIVE" and anchor is None:
        return []
    out = []
    for outward, boundary in ((-1, low), (1, high)):
        episode = None
        confirming = 0
        spent = False
        for i in window(t, max(571, end + 1), 690):
            x, old = t.close[i], t.close[i - 1]
            f, prev_f = t.f[i, 3], t.f[i - 1, 3]
            sigma = A.noise20(t, i)
            if not np.isfinite([x, old, f, prev_f]).all():
                episode, confirming, spent = None, 0, False
                continue
            outside = outward * (x - boundary) > 0
            if outside and episode is None:
                episode, confirming, spent = i, 0, False
            if episode is None:
                continue
            if pattern == "ACCEPTED_ESCAPE":
                if not outside:
                    episode, confirming, spent = None, 0, False
                    continue
                confirming = confirming + 1 if outward * (f - prev_f) > 0 else 0
                if confirming >= 2 and sigma is not None and not spent:
                    out.append(Event(i, outward, episode, boundary - outward * sigma,
                                     boundary + outward * (high - low), 30))
                    spent = True
            elif pattern == "FAILED_DRIVE":
                inward = not outside and outward * (f - anchor) < 0
                confirming = confirming + 1 if inward and outward * (x - old) < 0 else 0
                if confirming >= 2 and sigma is not None and not spent:
                    out.append(Event(i, -outward, episode, boundary + outward * sigma, mid, 30))
                    spent = True
                if outside and spent:
                    episode, confirming, spent = i, 0, False
    return sorted(out, key=lambda e: (e.bar, e.side))


def midday(t, ref_end, thesis, control=None):
    result = bounds(t, 556, ref_end)
    anchor = vwap(t, volume_for(t), 556, ref_end)
    if result is None or anchor is None:
        return []
    low, high = result
    morning = window(t, 556, ref_end)
    delta = t.close[morning[-1]] - t.x[morning[0], 0]
    side = (1 if delta > 0 else -1) * (1 if thesis == "RESUME" else -1)
    if delta == 0:
        return []
    if control == "NO_VWAP":
        anchor = float(t.f[morning, 3].mean())
    idx_anchor = anchor - float(t.f[morning[-1], 3] - t.close[morning[-1]])
    target = high if side == 1 else low
    episode = None
    recorded = False
    out = []
    for i in window(t, 765, 855):
        x = t.close[i]
        f = t.f[i, 3]
        sigma = A.noise20(t, i)
        if not np.isfinite([x, f, t.close[i - 1], t.f[i - 1, 3]]).all():
            episode, recorded = None, False
            continue
        position = side * (f - anchor)
        if position <= 0:
            episode, recorded = i, False
            continue
        if episode is None or i - episode < 2 or recorded or sigma is None:
            continue
        agreeing = all(side * p > 0 for p in (f - t.f[i - 1, 3], x - t.close[i - 1],
                                                t.f[i - 1, 3] - anchor, t.close[i - 1] - idx_anchor))
        if agreeing:
            out.append(Event(i, side, episode, idx_anchor - side * sigma, target, 30))
            recorded = True
    return out


def trend_legs(t, trigger, proof):
    orig = plans23.trend_events(t, .60)
    states = plans23.G.router_states(t, .60, .10)
    out = []
    ep = None
    for i in window(t, 780, 898):
        x, old = t.close[i], t.close[i - 1]
        if not np.isfinite([x, old]).all():
            ep = None
            continue
        if i in orig and (ep is None or orig[i] != ep["side"]):
            ep = dict(origin=i, anchor=x, best=x, pivot=None, bad=0, fail=0, ready=None, side=orig[i])
            continue
        if ep is None:
            continue
        side = ep["side"]
        ep["bad"] = ep["bad"] + 1 if states.get(i) != "TREND" else 0
        if ep["bad"] >= 2 or i - ep["origin"] > 40:
            ep = None
            continue
        if proof == "JOINT":
            f_future = t.f[i - 1:i + 1, 3]
            agrees = np.isfinite(f_future).all() and side * np.diff(f_future)[0] > 0
        else:
            agrees = True
        origin, pivot = ep["origin"], ep["pivot"]
        if trigger == "HELD_PULLBACK":
            full = side * (ep["best"] - ep["anchor"])
            adverse = side * (ep["best"] - x)
            if .25 * full <= adverse <= .50 * full and full > 0 and (pivot is None or side * (x - pivot) < 0):
                ep["pivot"] = x
            if adverse > .50 * full:
                ep["pivot"] = None
            hit = pivot is not None and adverse <= .50 * full and side * (x - old) > 0
        elif trigger == "FAILED_OPPOSITE_PUSH":
            adversary = (i >= 3 and np.isfinite(t.close[i - 3:i + 1]).all()
                         and side * (x - t.close[i - 3]) < 0)
            if adversary and pivot is None:
                ep["pivot"], ep["ready"], ep["fail"] = x, old, 0
            elif pivot is not None:
                if side * (x - pivot) < 0:
                    ep["pivot"], ep["fail"] = x, 0
                else:
                    ep["fail"] += 1
            hit = pivot is not None and ep["fail"] >= 2 and side * (x - ep["ready"]) > 0
        else:
            raise ValueError(trigger)
        if hit and agrees and side * (x - pivot) > 0:
            out.append(Event(i, side, origin, float(pivot), float(x + 2 * (x - pivot)), 20))
            ep.update(anchor=x, best=x, pivot=None, ready=None, fail=0)
        elif side * (x - ep["best"]) > 0:
            ep["best"] = x
    return out


def specs():
    main = {
        424: ("range_minutes", "pattern"),
        425: ("opening_minutes", "pattern"),
        426: ("reference_end_minutes", "thesis"),
        427: ("leg", "confirmation"),
    }
    for n in main:
        for c in A.families()[n]["cells"]:
            params = tuple(c["parameters"].items())
            base = A.Case(c["id"], n, "STRUCTURE", "ITM1", "STRUCTURAL", params=params)
            yield base
            yield replace(base, id=base.id + "|OTM", contract="ORIGINAL_OTM")
            yield replace(base, id=base.id + "|PREMIUM", policy="B_PREMIUM_LEASE")
            yield replace(base, id=base.id + "|OTM_PREMIUM", contract="ORIGINAL_OTM", policy="B_PREMIUM_LEASE")
            if n == 426:
                yield replace(base, id=base.id + "|NO_VWAP", source="NO_VWAP")
                yield replace(base, id=base.id + "|RANDOM_SIDE", source="RANDOM_SIDE")
            if n == 427:
                yield replace(base, id=base.id + "|FIFO_LOT", mode="FIFO_LOT")


def eligibility(t, case):
    if case.family in (425, 426):
        return bool(morning37.usable()[1][t.und][t.day]["eligible"])
    if case.family == 424 and "VWAP" in str(case.params):
        return volume_data()[1][t.und][t.day]["status"] == "USABLE"
    return True


def event_map(t, case):
    p = dict(case.params)
    values = tuple(p.values())
    if case.family == 424:
        return range_recovery(t, *values)
    if case.family == 425:
        return opening_auction(t, *values)
    if case.family == 426:
        start = {"11:30": 690, "12:15": 735}[p["reference_end"]]
        result = midday(t, start, p["thesis"], control=case.source)
        if case.source == "RANDOM_SIDE":
            return [replace(e, side=d, stop=t.close[e.bar] - d * abs(t.close[e.bar] - e.stop),
                            target=t.close[e.bar] + d * abs(e.target - t.close[e.bar]))
                    for e in result for d in (1 if plans23.G.coin("EN426", t.day, e.bar) < .5 else -1,)]
        return result
    if case.family == 427:
        return trend_legs(t, *values)
    raise ValueError(case.family)
