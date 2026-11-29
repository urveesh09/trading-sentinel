"""EN585 P21 lifecycle and EN587 activation on retained paid campaigns."""
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

import archives as A
import benchmark_report as V
import minute_inputs as M
from docs.research.simulation.expiry_replay.bar_replay import price_proxy
from docs.research.simulation.expiry_replay.bars import BarSession, BarTape, BarView
from docs.research.simulation.expiry_replay.evidence import File
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new

HERE = A.HERE
NATIVE = A.SIM / "2026-11-28-expiry-en564"


def native_tape(index, day, register):
    M.admission(index, day, dated=True)
    key = f"{index}-{day}"
    if key not in register:
        return None, "NO_NATIVE_MANIFEST"
    path = NATIVE / "_local/sessions" / f"{key}.json"
    File(path, register[key]).verify()
    spec = BarSession.read(path)
    if (spec.underlying, spec.date, spec.native_seconds, spec.availability_lag) != (index, day, 1, 1):
        raise ValueError("Native archive identity or clock changed")
    try:
        return BarTape(spec), "SUPPORTED"
    except ValueError as error:
        if not str(error).startswith("Need one index"):
            raise
        return None, "NO_INDEPENDENT_NATIVE_INDEX_OR_OPTIONS"


def observed_open(tape, token, clock):
    if token is None:
        return None
    starts = tape.starts[token]
    i = bisect_left(starts, clock)
    return tape.raw[token][i] if i < len(starts) and starts[i] == clock else None


def token_for(tape, contract):
    strike, side = contract.split("-")[-2:]
    found = [token for token, m in tape.options.items()
             if (m["strike"], m["type"]) == (float(strike), side)]
    if len(found) > 1:
        raise ValueError("Ambiguous physical contract")
    return found[0] if found else None


def intrinsic(spot, strike, direction):
    return max(0, direction * round(spot * 100 - strike * 100))


def lifecycle_net(orders):
    return sum(o["premium"] * (1 if o["side"] == "SELL" else -1) - o["fees"] for o in orders)


def loss_identity(native, minute, orders):
    net = lifecycle_net(orders)
    if native is None:
        return dict(net=net, attribution="UNKNOWN_NATIVE_COVERAGE")
    components = Counter(intrinsic=0, extrinsic=0, fill_friction=0, charges=0)
    for order in orders:
        clock = (int(minute.minute[order["i"]]) - 1) * 60
        token = token_for(native, order["contract"])
        spot, opt = observed_open(native, native.spot, clock), observed_open(native, token, clock)
        archived_open = minute.q[order["i"], minute.symbols.index(order["contract"]), 0]
        if (spot is None or opt is None or not np.isfinite(archived_open)
                or opt.volume is None or not np.isfinite(opt.volume) or opt.volume <= 0
                or abs(opt.open - archived_open) > 1e-7):
            return dict(net=net, attribution="UNKNOWN_EXACT_MODEL_CLOCK_OR_TRADE_OPEN")
        meta = native.meta[token]
        direction = 1 if meta["type"] == "CE" else -1
        sign = -1 if order["side"] == "BUY" else 1
        units = order["units"]
        spot_intrinsic = intrinsic(spot.open, meta["strike"], direction) * units
        observed = round(opt.open * 100) * units
        components["intrinsic"] += sign * spot_intrinsic
        components["extrinsic"] += sign * (observed - spot_intrinsic)
        components["fill_friction"] += sign * (order["premium"] - observed)
        components["charges"] -= order["fees"]
    assert net == sum(components.values())
    if components["intrinsic"] > 0 and components["extrinsic"] < 0:
        label = "INTRINSIC_GAIN_AND_EXTRINSIC_LOSS"
    elif components["intrinsic"] < 0:
        label = "INTRINSIC_LOSS"
    elif components["intrinsic"] + components["extrinsic"] >= 0:
        label = "NONNEGATIVE_TRADE_MOVE_LOST_TO_FRICTION_OR_FEES"
    else:
        label = "EXTRINSIC_LOSS_WITHOUT_INTRINSIC_GAIN"
    return dict(net=net, attribution=label, components=dict(components))


def fresh(view, token, clock):
    bar = view.latest(token)
    return bar if bar is not None and bar.end == clock - 1 else None


def persist(native, minute, spec, orders):
    """Witness only, using the paid M order and causal native close marks."""
    if native is None:
        return dict(status="NO_NATIVE_TAPE")
    if len(orders) != 2 or [o["side"] for o in orders] != ["BUY", "SELL"] or any(
            order["units"] != spec.lot for order in orders):
        return dict(status="NOT_ONE_INITIAL_AND_ONE_LOT_SALE")
    buy, sale = orders
    start = (int(minute.minute[buy["i"]]) - 1) * 60
    through = int(minute.minute[sale["decision_i"]]) * 60
    token = token_for(native, buy["contract"])
    if token is None:
        return dict(status="NO_SAME_CONTRACT")
    anchor = BarView(native, start, 1, True)
    spot, opt = fresh(anchor, native.spot, start), fresh(anchor, token, start)
    if spot is None or opt is None or opt.volume is None or not np.isfinite(opt.volume) or opt.volume <= 0:
        return dict(status="NO_CAUSAL_ENTRY_INTRINSIC_OR_PREMIUM")
    meta = native.meta[token]
    direction = 1 if meta["type"] == "CE" else -1
    strike = meta["strike"]
    anchor_intrinsic = intrinsic(spot.close, strike, direction)
    anchor_extrinsic = round(opt.close * 100) - anchor_intrinsic
    run = known = maximum = 0
    first = {}
    for clock in range(start + 2, through):
        view = BarView(native, clock, 1, True)
        spot, opt = fresh(view, native.spot, clock), fresh(view, token, clock)
        if (spot is None or opt is None or opt.volume is None or not np.isfinite(opt.volume)
                or opt.volume <= 0 or opt.start < start):
            run = 0
            continue
        known += 1
        value = intrinsic(spot.close, strike, direction)
        sell = price_proxy(opt.close, native.spec.tick_paise, 1, False) * spec.lot
        own_fee = round(round(spec.order + sell / 100 * spec.sell_rate, 2) * 100)
        condition = (sell > 0 and (value - anchor_intrinsic) * spec.lot >= buy["fees"] + own_fee
                     and sell - own_fee <= buy["premium"] + buy["fees"]
                     and round(opt.close * 100) - value < anchor_extrinsic)
        run = run + 1 if condition else 0
        maximum = max(maximum, run)
        if run in (30, 60):
            first.setdefault(str(run), clock)
    return dict(status="OBSERVED" if known else "NO_JOINT_FRESH_MARKS", observed_seconds=known,
                longest_persistence=maximum, first_change_clock=first)


def dispatch_plans(tape, spec, exact, records):
    known = tape.base14["S"]
    if tape.und == "NIFTY" and not exact:
        # Recover the frozen EARLY output only as an input to the original
        # dispatcher. Do not infer the recorded sleeve from the wall clock.
        replay = known.copy()
        series = next(iter(tape.S9.values()))
        for event in records.values():
            i = event["bar"]
            if event["minute"] < 870:
                assert tape.e03[i] == event["side"] and np.isfinite(series[i])
                replay[i] = event["side"]
        tape.base14["S"] = replay
    try:
        emitted = M.raw_plans(tape, spec)
    finally:
        tape.base14["S"] = known
    routed = {}
    for i, plan in emitted.items():
        clock = int(tape.minute[i])
        event = records[clock]
        assert event["bar"] == i and event["side"] == plan["d"]
        assert event["source_rule"] == M.E.ENGINE.encode(plan["r"])
        routed[clock] = M.branch(tape, plan)
    assert routed.keys() == records.keys()
    return emitted, routed


def funnel(minute, spec, exact, archived, old):
    sp = spec
    start = 780
    stop = 900
    market = {r["minute"]: r for r in archived["market"].values()}
    for r in market.values():
        if (r["day"], r["index"]) != (minute.day, minute.und):
            raise ValueError("Misbound frozen market event")
    _, active_branches = dispatch_plans(minute, sp, exact, market)
    expressed = {int(minute.minute[int(i)]) for i in archived["exact_clocks"]}
    ref = M.E.ENGINE.L4
    exact_orders = {arm: defaultdict(list) for arm in old}
    for arm, row in old.items():
        V.cash(row, sp.lot, True)
        for o in row["orders"]:
            exact_orders[arm][int(minute.minute[o["decision_i"]])].append(
                (o["side"], o["contract"], int(minute.minute[o["i"]]) - 1, o["pid"]))
    clocks = {}
    for i, raw_clock in enumerate(minute.minute):
        clock = int(raw_clock)
        if not start <= clock < stop:
            continue
        flags = []
        window = slice(i - 11, i + 1)
        seen = np.isfinite(minute.x[window]).all() and np.isfinite(minute.f[window, :4]).all()
        if not seen:
            flags.append("INDEX_OR_FUTURES_WARMUP_GAP")
        if not np.isfinite(minute.q[i, :, 3]).any():
            flags.append("NO_OBSERVED_OPTION")
        event = market.get(clock)
        sleeve = "CROSS" if minute.und == "SENSEX" else "EARLY" if clock < 870 else "LATE"
        if sleeve == "EARLY":
            series = next(iter(minute.S9.values()))
            if not np.isfinite(series[i]):
                flags.append("OI_FEATURE_UNAVAILABLE")
            if not exact:
                flags.append("PROTECTED_PRIOR_OI_STATE_NOT_REBUILT")
            if not minute.e03[i]:
                flags.append("EARLY_BASE_SIGNAL_ABSENT")
            if exact and minute.e03[i] and np.isfinite(series[i]) and (
                    minute.e03[i] * series[i] <= minute.q9["REF"]):
                flags.append("PRIOR_OI_MAGNITUDE_OR_SIDE")
        if sleeve == "LATE" and not minute.base14["N"][i]:
            flags.append("LATE_BASE_SIGNAL_ABSENT")
        if event and sleeve == "LATE":
            d = event["side"]
            future = minute.f[i - 2:i + 1, 3]
            if not np.isfinite(future).all() or d * (future[-1] - future[0]) <= 0:
                flags.append("LATE_FUTURES_PROOF")
            candidates = [j for j, side in enumerate(minute.kinds) if side == d]
            witness = False
            for j in candidates:
                prices = minute.q[i - 2:i + 1, j, 3]
                if np.isfinite(prices).all() and ref.bid_of(prices[-1]) > ref.bid_of(prices[0]):
                    witness = True
                    break
            if not witness:
                flags.append("NO_SAME_SIDE_OPTION_BID_PROGRESS")
        if event and clock not in expressed:
            flags.append("ORIGINAL_EXPRESSION_REFUSED")
        # The old raw file has aggregate refusal counts, not all reason-by-clock
        # combinations. Preserve that unknown rather than distributing them.
        clocks[str(clock)] = dict(branch=active_branches.get(clock), evaluated_window=sleeve,
            data_warm=bool(seen), thesis=event["side"] if event else None,
            original_expression=clock in expressed, known_flags=flags,
            order_events={arm: by_clock[clock] for arm, by_clock in exact_orders.items() if clock in by_clock})
    return clocks


def campaigns(day):
    result = defaultdict(list)
    for order in day["orders"]:
        result[order["gid"]].append(order)
    return result


def report():
    source = read(HERE / "source-counts.json")["indices"]
    native_register = read(NATIVE / "session-index.json")
    result, activations = {}, {}
    for index, data in source.items():
        daily = data["dates"]
        archived = A.archived_theses(index, daily)
        legacy = A.legacy_orders(index, daily)
        matched = A.owner_orders(index, daily, "budget_one_lot")
        reach = A.reachable(index, daily)
        dates = {}
        for t, spec, exact in M.panels(index):
            orders = {arm: legacy[arm][t.day] for arm in legacy}
            if any(x["orders"] for x in orders.values()) or any(matched[a][t.day]["orders"] for a in matched):
                native, evidence = native_tape(index, t.day, native_register)
            else:
                native, evidence = None, "NO_FUNDED_CAMPAIGN"
            clock_rows = funnel(t, spec, exact, archived[t.day], orders)
            loss = {}
            witnesses = {}
            for arm, row in orders.items():
                loss[arm] = {k: loss_identity(native, t, fills) for k, fills in campaigns(row).items()
                             if not row["unresolved"] and lifecycle_net(fills) < 0}
                bank = matched[arm][t.day]
                V.cash(bank, spec.lot, True)
                witnesses[arm] = {k: persist(native, t, spec, fills) for k, fills in campaigns(bank).items()
                                  if not bank["unresolved"]}
            counts = dict(funnel=clock_rows, native=evidence,
                          archive_refusals={a: dict(cause=orders[a]["refusal_counts"],
                              lifecycle=orders[a]["trace_counts"], funded=orders[a]["campaigns"],
                              unresolved=orders[a]["unresolved"]) for a in orders},
                          loss_attribution=loss, reachable_archive={a: reach[a][t.day] for a in reach})
            dates[t.day] = counts
            if any(witnesses[a] for a in witnesses):
                activations[f"{index}/{t.day}"] = witnesses
        result[index] = dates
        print(index, len(dates), "funnel dates; losses",
              dict(Counter(k["attribution"] for day in dates.values()
                           for k in day["loss_attribution"]["ordinary"].values())), flush=True)
    return result, activations


if __name__ == "__main__":
    results, witnesses = report()
    write_new(HERE / "_local/EN585-clock-ledger.json", results)
    write_new(HERE / "EN587-witnesses.json", witnesses)
