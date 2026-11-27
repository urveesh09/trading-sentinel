"""Causal one-leg action binding and matched replay with the archived B policy."""
from collections import Counter
from contextlib import ExitStack, contextmanager
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np

from engine39 import B, E, ENGINE, HERE, P, R, bridge, old_risk
import plans23
import run37

H = E.H29
PROPOSAL = HERE.with_name(HERE.name + "-plan")
ARMS = {
    "ordinary": ("ordinary", {}),
    "adverse": ("adverse", {}),
    "catastrophe": ("catastrophe", {}),
    "initial_delay": ("adverse", {"entry_delay": 1, "add_delay": 0}),
    "add_delay": ("adverse", {"entry_delay": 0, "add_delay": 1}),
    "all_buy_delay": ("adverse", {"entry_delay": 1, "add_delay": 1}),
    "sale_delay": ("adverse", {"sell_delay": 1}),
    "extra_spread": ("adverse", {"spread": 2}),
    "thin": ("adverse", {"participation_override": .05}),
}
OPENING = 3_000_000
MANDATES = {"PRIMARY": 2_200_000, "FLOOR20000": 2_000_000}


@dataclass(frozen=True)
class Case:
    id: str
    family: int
    source: str
    contract: str = "ORIGINAL_OTM"
    policy: str = "B_PREMIUM_LEASE"
    mode: str = "LEGACY_TURNOVER"
    slots: int = 1
    ticket: int = 10000
    quantity: str = "ONE"
    adds: bool = False
    params: tuple = ()


@dataclass(frozen=True)
class Event:
    bar: int
    side: int
    origin: int
    stop: float | None = None
    target: float | None = None
    horizon: int = 30


@dataclass(frozen=True)
class ActionSpec:
    source: str
    episode: str
    underlying: str
    expiry: str
    symbol: str
    strike: float
    side: int
    decision_minute: int
    first_open_minute: int
    last_open_minute: int
    order_limit: float
    maximum_lots: int | None
    lot_size: int
    one_lot_reserve_paise: int
    reserve_cap_paise: int
    exit_policy: str
    controller: str
    stop: float | None
    target: float | None
    horizon: int
    atr: float | None
    sensitivity: float | None
    fee_id: str = "NORMALIZED_ARCHIVED_ORDERS"
    credit_id: str = "CONFIRMED_PRINCIPAL_ONLY_SAME_SEGMENT"
    data_tier: str = "M"
    model_vintage: str = "DETERMINISTIC"


@lru_cache(maxsize=1)
def families():
    return {int(f["id"][2:]): f for f in R.read(PROPOSAL / "grid39.json")["families"]}


def first_cases():
    for cell in families()[421]["cells"]:
        params = cell["parameters"]
        for source in ("B", "ACTIVE"):
            yield Case(cell["id"] + "|" + source, 421, source, mode=params["release"],
                       slots=params["concurrency"], ticket=2500, quantity="FIT", adds=True)
    for cell in families()[422]["cells"]:
        params = cell["parameters"]
        for source in ("B", "ACTIVE"):
            yield Case(cell["id"] + "|" + source, 422, source, params["contract"], params["exit"])
    for source in ("B", "ACTIVE"):
        yield Case("CONTROL_422_EQUAL_CAP|" + source, 422, source, quantity="FIT")


def atr20(t, i):
    if i < 21 or t.minute[i] - t.minute[i - 21] != 21:
        return None
    values = t.x[i - 20:i]
    previous = t.close[i - 21:i - 1]
    if not np.isfinite(values).all() or not np.isfinite(previous).all():
        return None
    result = float(np.maximum(values[:, 1] - values[:, 2],
                              np.maximum(abs(values[:, 1] - previous), abs(values[:, 2] - previous))).mean())
    return result if result > 0 else None


def noise20(t, i):
    if i < 21 or t.minute[i] - t.minute[i - 21] != 21:
        return None
    x = np.diff(t.close[i - 21:i])
    if not np.isfinite(x).all():
        return None
    result = float(np.sqrt(np.mean(x * x)))
    return result if result > 0 else None


def sensitivity(t, i, j, side):
    if i < 20:
        return None
    x = side * np.diff(t.close[i - 20:i + 1])
    y = np.diff(t.q[i - 20:i + 1, j, 3])
    mask = np.isfinite(x) & np.isfinite(y)
    x, y = x[mask], y[mask]
    denominator = x @ x
    if len(x) < 16 or denominator <= 0:
        return None
    beta = float(x @ y / denominator)
    return beta if 0 < beta <= 1.5 else None


def raw(t, source, setting):
    if source == "B":
        return P.S.planmap(t, B, setting, 2500)
    if source == "ACTIVE":
        return plans23.build(t, plans23.trend_events(t, .60), "ACTIVE39", "LEASE")
    raise ValueError(source)


def bind(t, event, case, plan=None):
    i, side = event.bar, event.side
    if not 0 <= i < t.n - 1 or not np.isfinite(t.close[i]):
        return "MISSING_INDEX", None
    if plan is None:
        plan = plans23.plan(t, i, side, case.source, "LEASE")
        if plan is not None:
            plan["r"] = replace(plan["r"], start=min(plan["r"].start, int(t.minute[i])),
                                end=max(plan["r"].end, int(t.minute[i]) + 3))
    if plan is None:
        return "MISSING_PLAN", None
    atr = atr20(t, i)
    if case.policy in ("INDEX_BARRIER", "NET_INDEX") and atr is None:
        return "MISSING_ATR20", None
    sp = R.L4.spec_of(t)
    if case.contract == "ORIGINAL_OTM":
        existing = plan if "j" in plan else E.G.pick(t, i, plan, "ORIGINAL", 2500, 30000)
        if existing is None:
            return "NO_ORIGINAL_PICK", None
        j = int(existing["j"])
    else:
        known = [index for index, kind in enumerate(t.kinds) if kind == side]
        if case.contract == "ITM1":
            known = [index for index in known if side * (t.close[i] - t.strikes[index]) >= sp.step]
        elif case.contract != "ATM":
            raise ValueError(case.contract)
        if not known:
            return "NO_DATED_STRIKE", None
        j = min(known, key=lambda index: (abs(t.strikes[index] - t.close[i]), index))
    bar = t.q[i, j]
    if not np.isfinite(bar).all() or bar[3] <= 0:
        return "MISSING_CURRENT_BAR", None
    if int(bar[4] * .2) < sp.lot:
        return "CURRENT_CAPACITY", None
    ask = R.L4.ask_of(float(bar[3]))
    limit = R.L4.E.down(ask * 1.01)
    one = old_risk.reserve(sp, limit, 1)
    if limit < ask or one > case.ticket * 100:
        return "TICKET_LIMIT", None
    beta = sensitivity(t, i, j, side)
    if case.policy == "STRUCTURAL":
        if event.stop is None or event.target is None:
            return "NO_GEOMETRY", None
        distance = side * (event.target - t.close[i])
        danger = side * (t.close[i] - event.stop)
        fees = R.EC.prices(t, i, j)["cost"]
        if distance <= 0 or danger <= 0:
            return "PAST_BARRIER", None
        if beta is not None and distance * beta * sp.lot < 3 * fees:
            return "UNECONOMIC_GEOMETRY", None
        if beta is None:
            return "UNKNOWN_SENSITIVITY_GEOMETRY", None
    minute = int(t.minute[i])
    action = ActionSpec(case.source, f"{t.day}:{int(t.minute[event.origin])}:{i}:{side}",
                        t.und, t.day, t.symbols[j], float(t.strikes[j]), side, minute, minute, minute + 1,
                        limit, 1 if case.quantity == "ONE" else None, sp.lot, one, case.ticket * 100,
                        case.policy, case.mode, event.stop, event.target, event.horizon, atr, beta)
    return "BOUND", dict(plan, j=j, limit=limit, meta=dict(plan["meta"], action39=asdict(action)))


def settings(case, spread=0):
    s = P.F.settings(B)
    s.update(initial_cap=case.ticket, initial_lots20=case.quantity, campaign_limit24=6, spread27=spread)
    if not case.adds:
        s.update(add=False)
        s.pop("r25", None)
        for name in ("add29", "sat29"):
            s["r29"].pop(name, None)
    if case.family != 421:
        s.update(guard_fraction=0, cooldown24=0)
    return s


def plans(t, case, setting, events=None):
    if case.family == 421:
        pm = raw(t, case.source, setting)
        return pm, Counter(B_SOURCE=len(pm)), [(int(i), int(p["d"])) for i, p in pm.items()]
    if events is None:
        items = raw(t, case.source, setting)
        pairs = [(Event(i, int(p["d"]), i), p) for i, p in items.items()]
    else:
        pairs = [(event, None) for event in events]
    by, counts, fingerprints = {}, Counter(), []
    for event, orig in pairs:
        status, bound = bind(t, event, case, orig)
        counts[status] += 1
        fingerprints.append((event.bar, event.side, status, None if bound is None else
                             bound["meta"]["action39"]))
        if bound is not None:
            if event.bar in by:
                counts["COLLIDING_EVENT"] += 1
            else:
                by[event.bar] = bound
    return by, counts, fingerprints


def barrier(t, i, group, bids, target_r=None):
    lots = sum(p["open"] for p in group["positions"])
    anchor = group["anchor"]
    a = anchor["meta14"]["action39"]
    minute = int(t.minute[i])
    age = minute - group["entry_minute"]
    policy = a["exit_policy"]
    if minute >= 914:
        return "FLAT39", lots
    underlying = t.close[i]
    side = a["side"]
    if policy == "STRUCTURAL":
        if np.isfinite(underlying):
            if side * (underlying - a["stop"]) <= 0:
                return "INDEX_STOP39", lots
            if side * (underlying - a["target"]) >= 0:
                return "INDEX_TARGET39", lots
        return ("TIME39", lots) if age >= a["horizon"] else (None, lots)
    entry_index = t.x[anchor["entry_i"], 0]
    if not np.isfinite(entry_index):
        return ("TIME39", lots) if age >= a["horizon"] else (None, lots)
    move = side * (underlying - entry_index)
    if policy == "INDEX_BARRIER":
        if move <= -a["atr"]:
            return "INDEX_STOP39", lots
        if move >= 2 * a["atr"]:
            return "INDEX_TARGET39", lots
        return ("TIME39", lots) if age >= 30 else (None, lots)
    if policy == "NET_INDEX" and move <= -a["atr"]:
        return "INDEX_STOP39", lots
    if policy == "NET_PREMIUM":
        low = t.q[i, anchor["j"], 2]
        if np.isfinite(low) and R.L4.bid_of(float(low)) <= .65 * anchor["entry"]:
            return "PREMIUM_STOP39", lots
    if policy in ("NET_INDEX", "NET_PREMIUM") and anchor["j"] in bids:
        if E.I.net(R.L4.spec_of(t), group, bids) >= target_r * group["R"]:
            return "NET_TARGET39", lots
    return ("TIME39", lots) if age >= 20 else (None, lots)


@contextmanager
def callbacks(case, scenario):
    old_entry, old_decide, old_ready = H.entry, H.native_decide, H.buy_ready

    def entry(t, i, plan, s, entry_plan, st=None):
        out = old_entry(t, i, plan, s, entry_plan, st=st)
        if out is not None and case.family != 421:
            out["j"], out["limit"] = plan["j"], plan["limit"]
        return out

    def closed_gate(t, i, st, active, blocked, plan_map, submit):
        return blocked or st["bank"]["budget"] <= 0 or len(st["bank"]["ledger39"].active()) >= case.slots

    def buy_ready(t, i, st, order):
        status = old_ready(t, i, st, order)
        if case.family == 421 or status != "READY":
            return status
        a = order["plan"]["meta"]["action39"]
        if int(t.minute[i]) - 1 > a["last_open_minute"]:
            return "DROP"
        if i == order["decided"] + 1:
            n, price = E.I.execute(t, i, order["plan"]["j"], "BUY", scenario, order["qty"], {},
                                   st["settings"].get("participation", .2), st["ticks"])
            if not n or price > order["plan"]["limit"]:
                return "WAIT"
        return "READY"

    def decide(t, i, st, g, bids, default):
        if case.policy == "B_PREMIUM_LEASE":
            return old_decide(t, i, st, g, bids, default)
        return barrier(t, i, g, bids, dict(case.params).get("target"))

    def sell_ready(t, i, st):
        return E.C24.open_minute(t, i) < 915

    def cooling(t, i, st, plan):
        if case.family == 427:
            return any(g["closed_i"] is not None and g["closed_i"] >= i for g in st["groups"])
        return t.minute[i] < st["cooldown"]

    with ExitStack() as stack:
        for name, fn in (("entry", entry), ("closed_gate", closed_gate), ("buy_ready", buy_ready),
                         ("native_decide", decide), ("cooling", cooling)):
            stack.enter_context(patch.object(H, name, fn))
        if case.family != 421 and case.policy != "B_PREMIUM_LEASE":
            stack.enter_context(patch.object(H, "sell_ready", sell_ready))
        yield


def replay(t, case, arm, cash, budget, events=None, override=None):
    scenario, opts = ARMS[arm]
    opts = dict(opts)
    setting = settings(case, opts.pop("spread", 0))
    with P.scope(t, setting, B), bridge(t, case.mode, case.slots), callbacks(case, scenario):
        pm, count, fingerprint = plans(t, case, setting, events) if override is None else override
        day = ENGINE.run(t, setting, P.F.signature(setting), case.id, scenario, cash / 100, budget / 100,
                         planmap=pm, **opts)
    bank = day["bank"]
    ledger = bank["ledger39"]
    totals = ledger.amounts()
    rows = []
    by = {p["pid"]: p for g in day["groups"] for p in g["positions"]}
    for order in bank["events"]:
        position = by[order["pid"]]
        rows.append(dict(order, contract=t.symbols[position["j"]], j=int(position["j"]),
                         action=None if case.family == 421 else position["meta14"]["action39"]))
    assert bank["cash"] - cash == old_risk.paise(day["net"])
    return dict(day=t.day, opening=cash, budget=budget, cash=bank["cash"], net=bank["cash"] - cash,
                expenses=bank["buy_fees"] + bank["sell_fixed"] + bank["sell_variable"],
                turnover=bank["premium"], marked_worst=old_risk.paise(day["marked_worst"]),
                campaigns=len(day["groups"]), unresolved=day["unresolved"], writeoff=old_risk.paise(day["assumed_writeoff"]),
                risk_peak=bank["max_committed"], exposure_peak=bank["peak_open39"],
                gross_loss=totals["gross_lot_loss"], quarantine=ledger.quarantine,
                orders=rows, actions=dict(count), trace=day["trace"], journal=ledger.snapshot(),
                marks=[(m["i"], m["low"], m["close"]) for m in day["marks"]]), fingerprint


def allowance(cash, prior_peak, floor):
    peak = max(cash, prior_peak)
    protected = floor + max(0, peak - OPENING) // 4
    return max(0, min(1_000_000, cash // 3, cash - protected)), peak, protected
