"""Reconstruct the dated P21 comparator and audit physical evidence coverage."""
from collections import Counter
from copy import copy
from gzip import open as gzip_open
import json
import math
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np

from common45 import HERE, LOCAL, ROUND44, freeze, guard, read, sha, write
from economic44 import ARMS, OLD, config_rows, input_binding, matched
from economics43 import A, ENGINE, old_risk, isolated_tape, source_map, spec_for, verified_pdfs, wallet
from common43 import books
from evidence43 import P
from intent44 import market_plans
from recorded44 import metadata

INDICES = ("NIFTY", "SENSEX")
FLOOR = A.MANDATES["PRIMARY"]
EXTRA = 5
LANES = {"common": "DATED_PROXY", "full": "NORMALIZED", "common_fee_stress": "DATED_PROXY"}
SETUP = dict(source="REF34:P21", floor=FLOOR, arms=ARMS, lots="dated expiry cohorts",
             volume="M trade-minute proxy, raw-as-units; unit is unverified",
             lanes=LANES, friction_stress_rupees_per_order=EXTRA,
             flat_latest_minute=914, opening_paise=3_000_000, strict_total_loss_bound_paise=1_000_000,
             uncertainty="Same-order stress and whole-policy stress are scenarios. Conditional outer loss bound requires an enforced reservation. No finite cash upper bound is inferred.",
             evidence_attested="Require dated instrument identity, volume or quote capacity, arrival and later executable bid, and actual tariff.")

def full_receipt(index):
    receipt = read(OLD/f"economics-{index}-P21.json")
    path = OLD/"_local"/receipt["file"]
    assert sha(path) == receipt["sha256"]
    with gzip_open(path,"rt",encoding="utf-8") as handle:
        return json.load(handle), receipt["sha256"]


def frozen_controls():
    previous = read(ROUND44/"verification44.json")
    raw = {}
    for index in INDICES:
        name = f"economic-orders-{index}-P21.json"
        path = ROUND44/"_local"/name
        assert sha(path) == previous["raw_members"][name]
        raw[index] = dict(common_raw=sha(path), full_raw=full_receipt(index)[1])
    return raw


def period(index, lane):
    config, setting = config_rows()["P21"]
    out = []
    for base in books()[index]:
        tape = isolated_tape(base)
        sp = spec_for(tape,"DATED",LANES[lane])
        if sp is None:
            continue
        if lane == "common_fee_stress":
            sp = copy(sp)
            object.__setattr__(sp,"order",sp.order+EXTRA)
        out.append((tape,sp,source_map(tape,config,setting,sp)))
    return out


def thesis_count(tape, sp, config, setting):
    with patch.object(ENGINE.L4,"spec_of",lambda _:sp), P.scope(tape,setting,config):
        return len(market_plans(tape,"P21",setting))


def scan():
    out = {}
    for index in INDICES:
        out[index] = {}
        for lane in LANES:
            rows = period(index,lane)
            out[index][lane] = dict(dates=len(rows), source_days=sum(bool(p) for _,_,p in rows),
                                    source_intents=sum(len(p) for _,_,p in rows),
                                    market_theses=sum(thesis_count(t,sp,*config_rows()["P21"]) for t,sp,_ in rows))
    return out


def setup():
    config, settings = config_rows()["P21"]
    return SETUP | dict(effective=settings, mapped_lineage=P.F.REF["P21"],
                        signature=P.F.signature(settings), pdfs=verified_pdfs(),
                        controls=frozen_controls(), tapes={index:input_binding(books()[index]) for index in INDICES})


def cash_check(day, lot, spec, max_budget):
    cash = day["opening"]
    inventory = Counter()
    gross = fees = 0
    for order in day["orders"]:
        side, price, count = (order[key] for key in ("side","price","lots"))
        assert side in ("BUY","SELL") and count > 0 and order["decision_i"] < order["i"]
        assert round(price*20,6).is_integer() and price > 0
        units = lot*count
        assert order["units"] == units
        premium = round(price*units*100)
        rate = spec.buy_rate if side == "BUY" else spec.sell_rate
        fee = round(round(spec.order+price*units*rate,2)*100)
        assert (premium,fee) == (order["premium"],order["fees"])
        direction = 1 if side == "BUY" else -1
        inventory[order["pid"]] += direction*count
        assert inventory[order["pid"]] >= 0
        cash += -direction*premium-fee
        assert cash == order["cash"] and 0 <= order["risk39"] <= day["risk_peak"] <= max_budget
        gross -= direction*premium
        fees += fee
    assert sum(lots>0 for lots in inventory.values()) == day["unresolved"]
    assert cash == day["cash"] and gross == day["gross"] and fees == day["fees"]
    assert gross-fees == cash-day["opening"] == day["net"]
    return len(day["orders"])


def outcome(day, tape, thesis, plans):
    if day["unresolved"]:
        return "UNRESOLVED"
    if day["campaigns"]:
        return "FUNDED"
    if plans and any(day["trace_counts"].get(key,0) for key in ("BUY_REJECT","BUY_NO_QUOTE31")):
        return "LIMIT_OR_CAPACITY_NONFILL"
    if plans:
        refused = day["refusal_counts"]
        if refused.get("UNAFFORDABLE") or refused.get("NO_BUDGET"):
            return "CASH_OR_RESERVE_REFUSAL"
        return "OTHER_ACCOUNT_OR_EXECUTION_REFUSAL"
    if thesis:
        return "THESIS_WITHOUT_ORIGINAL_EXPRESSION"
    mask = (tape.minute >= 780) & (tape.minute < 900)
    market_ok = np.isfinite(tape.x[mask,:4]).all() and np.isfinite(tape.f[mask,:4]).all()
    return "NO_OBSERVED_THESIS" if market_ok else "INCOMPLETE_MARKET_INPUT"


def inspect_tranche(t, sp, order, plan, arm):
    i, j = order["i"], t.symbols.index(order["contract"])
    k = order["decision_i"]
    source = t.q[k,j]
    fill = t.q[i,j]
    room = order["premium"] + order["fees"]
    assert np.isfinite(fill).all() and t.minute[i]-1 <= 914
    details = dict(side=order["side"], contract=order["contract"], lots=order["lots"], lot=sp.lot,
                   price=order["price"], fees=order["fees"], fill_paise=room,
                   decision_bar=int(t.minute[k]), fill_open_minute=int(t.minute[i]-1),
                   decision_close=None if not np.isfinite(source[3]) else float(source[3]),
                   decision_volume=None if not np.isfinite(source[4]) else float(source[4]),
                   arrival_bar_ohlcv=fill.tolist(), tick_paise=5,
                   unit_capacity=int(fill[4]*.2)//sp.lot,
                   dated_contract_basis="expiry-cohort rules and symbol; no historical token match")
    initial = order["side"] == "BUY" and order["pid"].endswith(":0")
    if initial and plan is not None and "j" in plan:
        details["source_original_contract"] = t.symbols[plan["j"]]
        details["source_limit"] = plan["limit"]
        details["source_ceiling_reserve_paise"] = old_risk.reserve(sp,plan["limit"],order["lots"])
        assert details["source_original_contract"] == order["contract"]
        assert order["price"] <= plan["limit"]
    if order["side"] == "BUY":
        details["buy_fill_reserve_paise"] = old_risk.reserve(sp,order["price"],order["lots"])
        assert details["buy_fill_reserve_paise"] <= min(250_000,order["cash"]+room)
    price = float(fill[0])
    half = ENGINE.L4.E.half(price)
    slip = half if arm == "ordinary" else 2*half+max(.05,.01*price)
    expected = ENGINE.L4.E.up(price+slip) if order["side"] == "BUY" else ENGINE.L4.E.down(price-slip)
    assert expected == order["price"]
    assert details["unit_capacity"] >= order["lots"]
    return details


def verify_wallet(rows, series, arm, top_dates, config, setting, inspect):
    counts = Counter()
    top = {}
    checks = 0
    pnl = swept = 0
    for day,(t,sp,pmap) in zip(rows,series,strict=True):
        assert day["day"] == t.day and day["opening"] == 3_000_000+pnl-swept
        checks += cash_check(day,sp.lot,sp,day["budget"])
        assert 0 <= day["budget"] <= 1_000_000
        pnl += day["net"]
        swept = max(swept,pnl//2)
        if inspect:
            status = outcome(day,t,thesis_count(t,sp,config,setting),pmap)
            counts[status] += 1
        if t.day in top_dates:
            top[t.day] = dict(net=day["net"], lot=sp.lot, opening=day["opening"], budget=day["budget"],
                              orders=[inspect_tranche(t,sp,o,pmap.get(o["decision_i"]),arm) for o in day["orders"]])
    return dict(cash_steps=checks, waterfall=dict(counts), top_dates=top)


def build(index):
    config, setting = config_rows()["P21"]
    common_raw = read(ROUND44/"_local"/f"economic-orders-{index}-P21.json")
    full, _ = full_receipt(index)
    rows = {}
    raw = {}
    for lane in LANES:
        raw[lane] = {}
        rows[lane] = {}
        series = period(index,lane)
        for arm in ARMS:
            control = None
            if lane != "full":
                control = common_raw["lanes"]["RAW_UNITS|" + ("STRESS" if lane.endswith("stress") else "BASE")][arm]["PRIMARY"]
            else:
                entry = full["lanes"].get("FULL_LOT_DATES|DATED|NORMALIZED")
                entry = entry or full["lanes"]["COMMON_TARIFF_DATES|DATED|NORMALIZED"]
                control = entry[arm]["wallets"]["PRIMARY"]
            current = wallet(series,config,setting,arm,FLOOR)
            assert json.loads(json.dumps(current)) == control, (index,lane,arm)
            best = sorted(current["rows"],key=lambda d:d["net"],reverse=True)[:3] if lane != "common_fee_stress" else []
            audit = verify_wallet(current["rows"],series,arm,{d["day"] for d in best},config,setting,lane!="common_fee_stress")
            raw[lane][arm] = current
            rows[lane][arm] = dict(summary=current["summary"], **audit)
    for arm in ARMS:
        first = raw["common"][arm]["rows"]
        second = raw["common_fee_stress"][arm]["rows"]
        row = rows["common"][arm]
        row["fee_uncertainty"] = dict(
            fixed_orders_add_5_paise=sum(d["net"]-500*len(d["orders"]) for d in first),
            regenerated_add_5_paise=sum(d["net"] for d in second), comparison=matched(first,second))
    return rows


def main(command,index=None):
    if command == "freeze":
        write(HERE/"economics-v2-counts.json",scan())
        deps = [ROUND44/"common44.py", ROUND44/"economic44.py", ROUND44/"intent44.py",
                ROUND44/"economics-freeze.json", ROUND44/"verification44.json",
                OLD/"economics43.py", OLD/"economics-freeze.json", OLD/"sources43.json",
                *(OLD/f"economics-{n}-P21.json" for n in INDICES), P.HERE/"engine34.py", P.HERE/"sources34.py"]
        freeze("economics-v2",[Path(__file__),HERE/"test_economics45.py",HERE/"economics-v2-counts.json",*deps],setup())
        return
    seal = guard("economics-v2")
    assert seal == json.loads(json.dumps(setup())), "Frozen economics inputs changed"
    rows = build(index)
    # Both native expiry identity and physical lot/tick exist on the November
    # sample. No broker tariff evidence, so the all-attested lane is unavailable.
    native = metadata("2026-11-17")
    dated_count = sum(r["underlying"] == index and r["expiry"] == "2026-11-17"
                      and r["type"] in ("CE","PE") for r in native)
    common = rows["common"]["ordinary"]["summary"]["dates"]
    write(HERE/f"economics-{index}.json", dict(proxy=rows, attested_cash_paise=None,
          dated_received_contracts_nov17=dated_count,
          common_lower_cash_outer_bound_paise=-common*1_000_000, common_upper_cash_outer_bound_paise=None,
          bound_condition="Fixed per-date full-premium and fee reservation, as a policy contract; not broker attestation.",
          actual_tariff_attested=False, m_archive_volume_attested=False, full_chooser_attested=False,
          current_production_comparator="Unavailable in this research; B and L are named predecessor controls."))
    print(index, {arm:rows["common"][arm]["summary"]["net"] for arm in ARMS}, flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
