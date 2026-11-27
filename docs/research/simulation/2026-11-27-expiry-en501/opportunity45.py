"""Single-route hindsight opportunity bounds on frozen minute and received evidence."""
from collections import Counter, defaultdict
import math
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

from common45 import HERE, ROUND44, freeze, guard, read, sha, write
from economic44 import ARMS, config_rows, input_binding
from economics43 import ENGINE, old_risk, spec_for
from economics45 import INDICES, period
from evidence43 import P
from intent44 import market_plans
from quote44 import CUTOFF, DELAYS, ReceivedAdapter, inputs as quote_inputs, minute_intents
from recorded44 import locked_inputs

START, END, FLAT = 780, 900, 914
CAP = 250_000
TARGETS = (20,50,100)
STRESS_MINUTE = 1
SEED = 450503
SETUP = dict(opening_paise=3_000_000, initial_budget_paise=800_000, one_lot_inclusive_cap_paise=CAP,
             targets_pct=TARGETS, clocks_ist_minutes=[START,END,FLAT],
             route="Nearest observed affordable strictly OTM within original strike distance; one contract per side/clock, same-volume/tick/fee checks",
             minute_delay_stress=STRESS_MINUTE, received_delay_seconds=DELAYS,
             control_seed=SEED, received_source_availability_lag_seconds=1,
             minute_price="Observed different bar opens, reference M spread/volume proxy. No same-bar high or low.",
             received_price="First fresh observed depth after order arrival within two seconds; one lot, no passive or queue assumptions.",
             upper_bound="Hindsight best observed feasible entry/later sale under this route and tape only. Unobserved contracts/depth are unresolved.",
             episodes="Overlap of decision-to-first-target intervals, same direction/date/threshold only.")

def bounds_at_clock(t, sp, i, side):
    if not np.isfinite(t.close[i]):
        return None, "MISSING_INDEX"
    distance = side*(t.strikes-t.close[i])
    mask = (t.kinds == side) & (distance > 0) & (distance <= sp.cap)
    indices = np.flatnonzero(mask)
    if not len(indices):
        return None, "MISSING_STRIKE_MENU"
    seen = False
    for j in sorted(indices, key=lambda j:(distance[j],t.strikes[j])):
        row = t.q[i,j]
        if not np.isfinite(row[:4]).all() or row[3] <= 0:
            continue
        seen = True
        ask = ENGINE.L4.ask_of(row[3])
        if old_risk.reserve(sp,ask,1) <= CAP:
            return (int(j), float(ask)), "ROUTED"
    return None, ("PRICE_OR_RESERVE_REFUSAL" if seen else "MISSING_CONTRACT_PRICES")


def buy_limit(sp, ask):
    """Maximum tick at or below a 1% cushion and the one-lot reserve."""
    lim = ENGINE.L4.E.down(ask*1.01)
    while lim >= ask and old_risk.reserve(sp,lim,1) > CAP:
        lim = ENGINE.L4.E.down(lim-.05)
    return lim


def profiles(t, spec, arm):
    valid = np.isfinite(t.q).all(axis=2) & (t.q[:,:,0] > 0) & (t.q[:,:,4]*.2 >= spec.lot)
    buy = np.full(valid.shape,np.nan)
    sell = np.full(valid.shape,np.nan)
    for i,j in zip(*np.where(valid)):
        raw = float(t.q[i,j,0])
        half = ENGINE.L4.E.half(raw)
        slip = half if arm == "ordinary" else 2*half+max(.05,raw*.01)
        buy[i,j] = ENGINE.L4.E.up(raw+slip)
        bid = ENGINE.L4.E.down(raw-slip)
        if bid > 0:
            sell[i,j] = bid
    return buy,sell


def targets(sp, clock, purchased, px, later, limit):
    if px is None or not math.isfinite(px):
        return None, "NO_ENTRY_PRICE_OR_CAPACITY"
    if px > limit + 1e-8 or old_risk.reserve(sp,px,1) > CAP:
        return None, "ENTRY_LIMIT_OR_RESERVE"
    premium = round(px*sp.lot*100)
    cost = premium + old_risk.fee(sp,px,1,True)
    hit = {}
    sale_count = 0
    best_net = None
    for when,bid in later:
        if bid is None or not math.isfinite(bid) or when <= purchased:
            continue
        sale_count += 1
        pnl = round(bid*sp.lot*100) - old_risk.fee(sp,bid,1,False) - cost
        best_net = pnl if best_net is None else max(pnl,best_net)
        for threshold in TARGETS:
            if threshold not in hit and 100*pnl >= threshold*premium:
                hit[threshold] = dict(decision=clock, buy=purchased, sale=when, buy_paise=premium,
                                      sell_paise=round(bid*sp.lot*100), fees_paise=cost-premium+old_risk.fee(sp,bid,1,False),
                                      net_paise=pnl)
    if not sale_count:
        return None, "UNRESOLVED_NO_LATER_SALE"
    return dict(target=hit, sales=sale_count, best_paise=best_net), "RESOLVED"


def merge_rows(rows):
    episodes = []
    for row in sorted(rows,key=lambda r:(r["decision"],r["sale"])):
        if episodes and row["decision"] <= episodes[-1]["through"]:
            episodes[-1]["through"] = max(episodes[-1]["through"],row["sale"])
            episodes[-1]["entries"].append(row)
        else:
            episodes.append(dict(first=row["decision"],through=row["sale"],entries=[row]))
    return episodes


def classify(entries, side, thesis, plans, order_rows):
    start, last = entries[0]["decision"], entries[-1]["decision"]
    interval_theses = {c:d for c,d in thesis.items() if start <= c <= last}
    if not interval_theses:
        return "LATE_THESIS" if any(last < c <= last+2 and d == side for c,d in thesis.items()) else "ABSENT_SOURCE"
    if side not in interval_theses.values():
        return "WRONG_SIDE"
    source_at = {r["decision"] for r in entries if plans.get(r["decision"]) == side}
    if not source_at:
        if any(thesis.get(r["decision"]) == side for r in entries):
            return "THESIS_EXPRESSED_DIFFERENTLY_OR_REFUSED"
        return "SOURCE_OUTSIDE_QUALIFYING_CLOCKS"
    orders = [o for o in order_rows if o["side"] == "BUY" and o["decision"] in source_at]
    if not orders:
        return "NATIVE_ENTRY_REFUSED_OR_UNFILLED"
    # Native economics are classified only against the matching contract.
    # A different route is neither a missed exit nor matched execution.
    pairs = [(r,o) for r in entries for o in orders
             if o["decision"] == r["decision"] and o["contract"] == r["contract"]]
    if not pairs:
        return "EXPRESSION_OR_SIZE"
    comparable = False
    premature = False
    for r,o in pairs:
        sales = [x for x in order_rows if x["side"] == "SELL" and x["pid"] == o["pid"]]
        sold = sum(x["lots"] for x in sales)
        if sold != o["lots"]:
            continue
        pnl = sum(x["premium"]-x["fees"] for x in sales) - o["premium"]-o["fees"]
        if 100*pnl >= r["threshold"]*o["premium"]:
            return "CAPTURED_ON_NATIVE_TRANCHE"
        if o["lots"] == 1 and o["arrival"] == r["buy"] and o["premium"] == r["buy_paise"]:
            comparable = True
            premature |= max(x["arrival"] for x in sales) < r["sale"]
    if premature:
        return "CLOSED_BEFORE_OBSERVED_TARGET"
    if comparable:
        return "LATER_EXIT_DID_NOT_CAPTURE_TARGET"
    return "ENTRY_CLOCK_PRICE_OR_SIZE_DIFFERENT"


def mark(packets, j, arrival, deadline, side, limit=math.inf):
    first = packets.first(j,arrival,deadline)
    if first is None:
        return None,None
    token,k = first
    row = packets.arrays[token]
    n, px = packets.walk(row,k,side,1,limit,{})
    return (float(row["recv"][k]),float(px)) if n else (float(row["recv"][k]), None)


def minute_day(t, sp, planmap, arm, delays, original):
    config, setting = config_rows()["P21"]
    with patch.object(ENGINE.L4,"spec_of",lambda _:sp), P.scope(t,setting,config):
        raw_thesis = market_plans(t,"P21",setting)
    thesis = {int(t.minute[i]):int(p["d"]) for i,p in raw_thesis.items()}
    plans = {int(t.minute[i]):int(p["d"]) for i,p in planmap.items()}
    original = [dict(o,decision=int(t.minute[o["decision_i"]]),arrival=int(t.minute[o["i"]])-1) for o in original]
    buys,sells = profiles(t,sp,arm)
    output = {}
    routes = {(i,side): bounds_at_clock(t,sp,i,side) for i,m in enumerate(t.minute)
              if START <= m < END for side in (-1,1)}
    random = np.random.default_rng(SEED + int(t.day.replace("-","")))
    all_clocks = sorted({int(t.minute[i]) for i,_ in routes})
    randomized = dict(zip(random.choice(all_clocks,min(len(plans),len(all_clocks)),replace=False).tolist(),
                          random.permutation(list(plans.values())).tolist()))
    side_only = dict(zip(sorted(plans),random.permutation(list(plans.values())).tolist()))
    for delay in delays:
        statuses = Counter()
        intervals = defaultdict(list)
        for (i,side),(route, label) in routes.items():
            decision = int(t.minute[i])
            if route is None:
                statuses[label] += 1
                continue
            j,ask = route
            k = i+1+delay
            arrive = int(t.minute[k])-1
            assert arrive >= decision
            if arrive >= END:
                statuses["ENTRY_DEADLINE"] += 1
                continue
            end = int(np.searchsorted(t.minute,FLAT+1,side="right"))
            sale_slots = range(k+1+delay,end)
            later = ((int(t.minute[l])-1,sells[l,j]) for l in sale_slots)
            result, state = targets(sp,decision,arrive,buys[k,j],later,buy_limit(sp,ask))
            if result is not None and result["sales"] != len(sale_slots):
                statuses["RESOLVED_WITH_PARTIAL_SALE_PANEL"] += 1
            statuses[state] += 1
            if result:
                for threshold, row in result["target"].items():
                    intervals[threshold,side].append(dict(row, contract=t.symbols[j], threshold=threshold))
        per_threshold = {}
        for threshold in TARGETS:
            by_side = [(side,ep) for side in (-1,1) for ep in merge_rows(intervals[threshold,side])]
            category = Counter()
            for side,ep in by_side:
                category[classify(ep["entries"],side,thesis,plans,original)] += 1
            def reached(m):
                return sum(any(m.get(r["decision"]) == side for r in ep["entries"]) for side,ep in by_side)
            per_threshold[threshold] = dict(episodes=len(by_side), source_clock_side=reached(plans),
                    randomized_clock_side=reached(randomized), side_permutation=reached(side_only),
                    miss_categories=dict(category),
                    episode_receipts=[dict(side=side,first=ep["first"],through=ep["through"],entries=len(ep["entries"]), witness=ep["entries"][0])
                                      for side,ep in by_side])
        output[str(delay)] = dict(coverage=dict(statuses), thresholds=per_threshold,
                                  policy_intents=len(plans), market_theses=len(thesis))
    return output


def quote_day():
    n, arrays, mapping = quote_inputs()
    t = n.minute_tape24
    sp = ENGINE.L4.spec_of(t)
    _,_,source,_ = minute_intents(n,"P21")
    selected = {(clock-1)//60:int(plan["d"]) for clock,plan in source}
    out = {}
    for arm,delay in DELAYS.items():
        packets = ReceivedAdapter(n,arrays,mapping,delay,"SOURCE_LIMIT")
        sales = {}
        counts = Counter()
        hits = defaultdict(list)
        # Each opportunity is a standalone counterfactual one-lot action.
        # Snapshot reuse across mutually exclusive candidates is not wallet P&L.
        for i,m in enumerate(t.minute):
            if not START <= m < END:
                continue
            for side in (-1,1):
                route,label = bounds_at_clock(t,sp,i,side)
                if route is None:
                    counts[label] += 1
                    continue
                j,ask = route
                limit = buy_limit(sp,ask)
                arr = int(m)*60+1+delay
                if arr >= END*60:
                    counts["ENTRY_DEADLINE"] += 1
                    continue
                got,px = mark(packets,j,arr,min(END*60-1e-8,arr+2),"BUY",limit)
                if got is None:
                    counts["NO_FIRST_FRESH_DEPTH"] += 1
                    continue
                if j not in sales:
                    sales[j] = [mark(packets,j,s+delay,min(CUTOFF,s+delay+2),"SELL")
                                for s in range(START*60,int(CUTOFF)) if s+delay <= CUTOFF]
                first_future_decision = math.floor(got)+1
                later = ((when,bid) for when,bid in sales[j][first_future_decision-START*60:] if when is not None)
                candidate,status = targets(sp,int(m)*60+1,got,px,later,limit)
                counts[status] += 1
                if candidate:
                    for threshold, row in candidate["target"].items():
                        hits[threshold,side].append(dict(row,contract=t.symbols[j]))
        summary = {}
        for threshold in TARGETS:
            episodes = [(side,e) for side in (-1,1) for e in merge_rows(hits[threshold,side])]
            summary[threshold] = dict(episodes=len(episodes),
                source_clock_side=sum(any(selected.get(r["decision"]//60) == side for r in e["entries"]) for side,e in episodes),
                episode_receipts=[dict(side=side,first=e["first"],through=e["through"],entries=len(e["entries"]), witness=e["entries"][0]) for side,e in episodes])
        out[arm] = dict(coverage=dict(counts),thresholds=summary)
    return out


def setup():
    from common43 import books
    return SETUP | dict(received_inputs=locked_inputs(), tapes={u:input_binding(books()[u]) for u in INDICES})


def main(cmd,index=None):
    if cmd == "freeze":
        freeze("opportunity-v2",[Path(__file__),HERE/"test_opportunity45.py",HERE/"economics-v2-freeze.json",
            ROUND44/"recorded44.py",ROUND44/"quote44.py",ROUND44/"verification44.json"],setup())
        return
    import json
    assert guard("opportunity-v2") == json.loads(json.dumps(setup()))
    if index=="Q":
        write(HERE/"opportunity-Q.json", quote_day())
        return
    control = read(ROUND44/"_local"/f"economic-orders-{index}-P21.json")
    from economics45 import frozen_controls
    frozen_controls()
    rows = {}
    for arm in ARMS:
        days = control["lanes"]["RAW_UNITS|BASE"][arm]["PRIMARY"]["rows"]
        rows[arm] = {t.day:minute_day(t,sp,pmap,arm,(0,STRESS_MINUTE),row["orders"])
                     for (t,sp,pmap),row in zip(period(index,"common"),days,strict=True) if t.day == row["day"]}
        assert len(rows[arm]) == len(days)
    write(HERE/"_local"/("opportunity-"+index+".json"),rows)
    datafile = HERE/"_local"/("opportunity-"+index+".json")
    summaries = {}
    for arm, dates in rows.items():
        summaries[arm] = {}
        for delay in ("0",str(STRESS_MINUTE)):
            items = [d[delay] for d in dates.values()]
            flags = Counter()
            for d in items:
                flags.update(d["coverage"])
            thresholds = {}
            for level in TARGETS:
                sample = [d["thresholds"][level] for d in items]
                misses = Counter()
                for day in sample:
                    misses.update(day["miss_categories"])
                thresholds[level] = dict(episodes=sum(d["episodes"] for d in sample),
                    eligible_date_prevalence_identification_interval=[sum(d["episodes"]>0 for d in sample),len(sample)],
                    source_clock_side=sum(d["source_clock_side"] for d in sample),
                    randomized_clock_side=sum(d["randomized_clock_side"] for d in sample),
                    side_permutation=sum(d["side_permutation"] for d in sample), miss_categories=dict(misses))
            summaries[arm][delay] = dict(coverage=dict(flags), thresholds=thresholds)
    write(HERE/("opportunity-"+index+".json"),dict(summary=summaries, datafile=datafile.name, sha256=sha(datafile),
        dates=list(rows["ordinary"]), date_interval="Observed model-hit date count to all dates, because unobserved contracts/depth remain unknown."))
    print(index,len(rows["ordinary"]), "expiry opportunities by delay and threshold",flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
