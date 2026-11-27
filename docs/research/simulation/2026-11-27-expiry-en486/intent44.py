"""Preserve the legacy source while separating market thesis and option expression."""
from collections import Counter
from copy import deepcopy
from dataclasses import asdict, dataclass, replace
from pathlib import Path
import sys
from unittest.mock import patch

from common44 import ARMS, HERE, OLD, freeze, guard, read, sha, write
from economic44 import config_rows, input_binding, matched, physical, series
from economics43 import ENGINE, FLOORS, wallet, source_map
from evidence43 import P

import numpy as np
import data18 as parent
import plans23
import signals22 as G
from signals29 import forecast

CAP = 2500
ROUTES = ("ORIGINAL", "NEAREST_AFFORDABLE_ATM", "FRICTION_PER_RESPONSE")
SETUP = dict(cap_rupees=CAP, lot="DATED", tariff="DATED_PROXY", physical_volume="RAW_UNITS",
             b_rule="original physical trend; apply original 1.5x one-lot response hurdle per contract",
             p21_rule="original source directional/thesis; keep late own-bid progress and futures test per contract",
             thesis_expiry="same completed market decision; no deferred admission or expanded window",
             menu="observed same-expiry contracts within four strike steps of ATM",
             separation_route="nearest affordable to ATM under same source gates",
             route_test="P21 primary, B and L frozen transfer; one initial lot; adds off across all routes",
             elasticity="median of sign-aligned response over 20 earlier changes; >=15 nonzero returns and >=60% sign agreement",
             fallback="original chooser only if sensitivity route cannot measure an eligible contract",
             clock="after completed bar, later modeled execution, 15:13 flat intent / 15:14 last arrival")


@dataclass(frozen=True)
class ThesisIntent:
    source: str
    day: str
    index: str
    bar: int
    minute: int
    side: int
    origin_index: float
    observed_at: str
    expires_at: str
    flat_minute: int
    atr: float
    source_rule: str
    provenance: str


@dataclass(frozen=True)
class ExpressionRequest:
    contract: str
    contract_index: int
    side: int
    lot: int
    limit_paise: int
    minimum_reserve_paise: int
    cost_one_lot_rupees: float
    route: str
    unit_assumption: str


def market_plans(t, source, settings):
    if source in ("B", "L"):
        signals = plans23.trend_events(t, settings["entry22"]["b"])
        # G.new_plan conflates option coverage and market readiness. Move only
        # its option availability check to expression; retain warmup and ATR.
        with patch.object(G.L4, "_avail", return_value=True):
            return plans23.build(t, signals, "EN241", "LEASE")
    parent_config = parent.config("LEASE", t)
    state = parent.A.E.initial()
    plans = {}
    for i in range(t.n-1):
        if not 780 <= t.minute[i] < 900:
            continue
        decision = parent.A.P.decision(t, i, parent_config, state, CAP)
        if decision is None:
            continue
        side, rule, meta, tag = decision
        if not rule.start <= t.minute[i] < rule.end or not np.isfinite(t.close[i]):
            continue
        mult = rule.put_mult if side < 0 else rule.call_mult
        rule = replace(rule, max_lots=1 if rule.max_lots == 1 else min(3, round(rule.max_lots * mult * rule.size_k)))
        atr = float(t.features[rule.look][i, 4])
        if np.isfinite(atr) and atr > 0:
            plans[i] = dict(i=i, d=int(side), r=rule, meta=deepcopy(meta), tag=tag, atr=atr,
                            parent="LEASE", mult=mult)
    return plans


def thesis(t, i, raw, source, provenance):
    stamp = t.now[i].isoformat()
    return ThesisIntent(source, t.day, t.und, i, int(t.minute[i]), int(raw["d"]), float(t.close[i]),
                        stamp, stamp, int(raw["r"].flat), float(raw["atr"]),
                        ENGINE.encode(raw["r"]), provenance)


def gate(t, i, j, raw, source, friction):
    direction = raw["d"]
    if source == "B":
        price_edge = forecast(t, i, j, direction)
        return price_edge is not None and price_edge >= 1.5 * friction
    if source == "P21" and raw["meta"].get("sleeve15") == "LATE":
        prices, future = t.q[i-2:i+1, j, 3], t.f[i-2:i+1, 3]
        return (len(prices) == 3 and np.isfinite(prices).all() and np.isfinite(future).all()
                and G.L4.bid_of(prices[-1]) > G.L4.bid_of(prices[0])
                and direction * (future[-1]-future[0]) > 0)
    return True


def response(t, i, j, direction):
    if i < 21 or not G.contiguous(t, i-21, i-1):
        return None
    dx = np.diff(t.close[i-21:i])
    dp = np.diff(t.q[i-21:i, j, 3])
    valid = np.isfinite(dp) & np.isfinite(dx) & (np.abs(dx) > 1e-8)
    if valid.sum() < 15:
        return None
    values = direction * dp[valid] / dx[valid]
    sign_agreement = np.mean(values > 0)
    beta = float(np.median(values))
    return beta if sign_agreement >= .60 and beta > 0 else None


def choose(t, i, raw, source, route, sp):
    original = G.pick_original(t, i, raw, CAP, 30_000) if route != "NEAREST_AFFORDABLE_ATM" else None
    room = min(CAP, CAP / raw["r"].slots * raw["mult"] * raw["r"].size_k)
    if route == "ORIGINAL" and original is None:
        return None, "ORIGINAL_PICK_REFUSED"
    indices = [original["j"]] if route == "ORIGINAL" else G.universe(t, i, raw["d"])
    candidates = []
    rejected = Counter()
    for j in indices:
        if not G.L4._avail(t, i, raw["d"]) or parent.bid(t, i, j) is None:
            rejected["UNAVAILABLE_CONTRACT"] += 1
            continue
        ask, _, limit, friction = G.quote(t, i, j, raw["r"])
        if original is not None and (route == "ORIGINAL" or j == original["j"]):
            limit = original["limit"]
        if source in ("B", "L"):
            limit = min(limit, G.L4.E.down(ask * 1.01))
        reserve = G.L4.reserve(sp, limit, 1)
        if limit < ask or reserve > room + .005:
            rejected["UNAFFORDABLE"] += 1
            continue
        if not gate(t, i, j, raw, source, friction):
            rejected["SOURCE_CONTRACT_HURDLE"] += 1
            continue
        atm = round(t.close[i] / sp.step)*sp.step
        distance = abs(t.strikes[j]-atm)
        beta = response(t, i, j, raw["d"]) if route == "FRICTION_PER_RESPONSE" else None
        expr = ExpressionRequest(str(t.symbols[j]), int(j), int(raw["d"]), int(sp.lot),
                                 round(limit*100), round(reserve*100), float(friction*sp.lot),
                                 route, "M_RAW_AS_UNITS_OR_LOTS")
        if route == "FRICTION_PER_RESPONSE" and beta is None:
            rejected["UNSTABLE_RESPONSE"] += 1
            continue
        candidates.append(((friction/beta if beta is not None else distance, distance, friction, float(t.strikes[j])),
                           expr))
    if not candidates and route == "FRICTION_PER_RESPONSE":
        fallback, reason = choose(t, i, raw, source, "ORIGINAL", sp)
        if fallback is not None:
            return replace(fallback, route="ORIGINAL_FALLBACK"), "EXPRESSION"
        return None, "FALLBACK_" + reason
    if not candidates:
        return None, rejected.most_common(1)[0][0] if rejected else "EMPTY_OBSERVED_MENU"
    return min(candidates, key=lambda row: row[0])[1], "EXPRESSION"


def seed_plan(raw, expression):
    plan = dict(raw, j=expression.contract_index, limit=expression.limit_paise/100,
                raw22=False, expression44=asdict(expression))
    return plan


def map_intents(t, source, config, settings, sp, paths):
    with patch.object(G.L4, "spec_of", lambda _: sp), P.scope(t, settings, config):
        plans = market_plans(t, source, settings)
        provenance = P.F.signature(settings)
        receipts = {i: thesis(t, i, raw, source, provenance) for i, raw in plans.items()}
        routes = {}
        notes = {}
        for route in paths:
            out, log = {}, {}
            for i, raw in plans.items():
                expression, why = choose(t, i, raw, source, route, sp)
                log[i] = {"reason": why, "expression": asdict(expression) if expression else None}
                if expression is not None:
                    out[i] = seed_plan(raw, expression)
            notes[route] = log
            routes[route] = out
    return receipts, routes, notes


def settings_for_route(s):
    result = deepcopy(s)
    result["initial_lots20"] = "ONE"
    result["add"] = False
    result.pop("r25", None)
    result.get("r29", {}).pop("add29", None)
    return result


def build(index, stage, counts_only=False, single_source=None):
    configs = config_rows()
    date_rows = series(index)
    paths = ROUTES if stage == "route" else ("NEAREST_AFFORDABLE_ATM",)
    result = {}
    for source, (config, settings) in configs.items():
        if single_source is not None and single_source != source:
            continue
        if source == "L" and stage == "intent":
            continue
        replay_settings = settings_for_route(settings) if stage == "route" else settings
        bundles = {route: [] for route in (*paths, "EXACT")}
        details = {}
        for base, sp in date_rows:
            t = physical(base, sp.lot, "RAW_UNITS")
            intent, maps, reasons = map_intents(t, source, config, settings, sp, paths)
            control = source_map(t, config, settings, sp)
            bundles["EXACT"].append((t, sp, control))
            for route, decisions in maps.items():
                bundles[route].append((t, sp, decisions))
            if counts_only and intent:
                units_lot = physical(base, sp.lot, "RAW_LOTS")
                same, _, _ = map_intents(units_lot, source, config, settings, sp, ())
                if intent != same:
                    raise ValueError(f"Volume units changed purely market intent: {t.day}")
            details[t.day] = {"market": {i: asdict(z) for i, z in intent.items()},
                              "exact_clocks": sorted(control), "routes": reasons}
        summary = dict(dates=len(date_rows), market_intents=sum(len(d["market"]) for d in details.values()),
                       exact_plans=sum(len(d["exact_clocks"]) for d in details.values()),
                       routes={route: dict(plans=sum(len(pm) for _,_,pm in bundle),
                                          dates=sum(bool(pm) for _,_,pm in bundle),
                                          failures=dict(Counter(note["reason"] for d in details.values()
                                                                for note in d["routes"].get(route, {}).values()
                                                                if note["reason"] != "EXPRESSION")))
                               for route, bundle in bundles.items()})
        if counts_only:
            result[source] = summary
            continue
        receipt = {"coverage": summary, "intent_detail": details, "lanes": {}, "matched": {}}
        for route, data in bundles.items():
            receipt["lanes"][route] = {arm: wallet(data, config, replay_settings, arm, FLOORS["PRIMARY"])
                                       for arm in ARMS}
        old = receipt["lanes"]["EXACT"]
        for route, lane in receipt["lanes"].items():
            receipt["matched"][route] = {arm: matched(old[arm]["rows"], lane[arm]["rows"]) for arm in ARMS}
        raw = HERE / "_local" / f"{stage}-orders-{index}-{source}.json"
        write(raw, receipt)
        del receipt["intent_detail"]
        receipt["raw_sha256"] = sha(raw)
        receipt["lanes"] = {route: {arm: z["summary"] for arm,z in arms.items()} for route,arms in receipt["lanes"].items()}
        write(HERE/f"{stage}-{index}-{source}.json", receipt)
        print(stage, index, source, {route: [lane[a]["net"] for a in ARMS] for route,lane in receipt["lanes"].items()}, flush=True)
    return result


def prepare():
    for stage in ("intent", "route"):
        counts = {index: build(index, stage, counts_only=True) for index in ("NIFTY", "SENSEX")}
        write(HERE / f"{stage}-counts44.json", counts)
        deps = [Path(__file__), HERE / "economic44.py", HERE / "economics-freeze.json", Path(parent.__file__),
                Path(plans23.__file__), Path(G.__file__), P.HERE/"engine34.py", HERE/f"{stage}-counts44.json"]
        freeze(stage, deps, SETUP | dict(tapes={index: input_binding([t for t, _ in series(index)]) for index in counts},
                                         shape=counts))


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        prepare()
    else:
        stage, index, source = sys.argv[2:]
        state = guard(stage)
        assert state["tapes"][index] == input_binding([t for t, _ in series(index)])
        build(index, stage, single_source=source)
