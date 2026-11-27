"""Dated expiry-contract resolution and isolated wallet economics sensitivities."""
from collections import Counter
from copy import copy
from dataclasses import replace
import sys
from unittest.mock import patch

import numpy as np

from common43 import A, HERE, LOCAL, PREVIOUS, R, books, freeze, guard, sha, write_once
from evidence43 import P, archived
from engine39 import ENGINE, bridge, old_risk
from test_capital39 import oracle

SOURCES = ("B","L","P21")
BASE_SPEC = R.L4.spec_of
ARMS = ("ordinary","adverse")
FLOORS = A.MANDATES
LANES = (("NORMALIZED","NORMALIZED"),("DATED","NORMALIZED"),
         ("NORMALIZED","DATED_PROXY"),("DATED","DATED_PROXY"))


def nifty_lot(trade, expiry, cycle, introduced=None):
    """Resolve coarse cohorts from circulars. None explicitly means unverified identity."""
    if trade > expiry or trade < "2023-01-01" or expiry > "2026-10-27":
        return None
    if cycle not in ("WEEKLY","MONTHLY","LONG"):
        return None
    if trade >= "2025-12-31":
        return 65
    if introduced is not None and introduced > trade:
        return None
    if introduced is not None and introduced > "2025-10-28" and expiry > "2025-12-30":
        return 65
    if cycle == "LONG":
        if trade > "2024-12-26" or introduced is not None and introduced >= "2024-11-20":
            return 75
    elif expiry >= ("2025-02-27" if cycle=="MONTHLY" else "2025-01-02"):
        return 75
    return 25 if trade >= "2024-04-26" else 50


def lot_for(underlying, date):
    # Restricted to expiring on the archived trade date. The Dec/Jan transition
    # checks exception contracts rather than treating all listed maturities alike.
    if underlying == "NIFTY":
        if "2024-12-19" < date < "2025-02-27":
            cycle = "MONTHLY" if date in ("2024-12-26","2025-01-30") else "WEEKLY"
        else:
            cycle = "WEEKLY"  # Same lot across eligible expiring cohorts outside this boundary.
        return nifty_lot(date,date,cycle)
    if underlying == "SENSEX" and "2025-07-29" <= date <= "2026-10-08":
        return 20
    return None


def volume_to_units(volume, unit, lot):
    if unit == "UNVERIFIED":
        return None
    if unit == "RAW_AS_UNITS":
        return volume
    if unit == "RAW_AS_LOTS":
        return volume*lot
    raise ValueError(unit)


def spec_for(t, lot_basis, tariff_basis):
    old=BASE_SPEC(t)
    lot=old.lot if lot_basis=="NORMALIZED" else lot_for(t.und,t.day)
    if lot is None:
        return None
    spec=replace(old,lot=lot)
    if tariff_basis != "NORMALIZED":
        if t.day < "2024-10-01":
            return None
        # These public rates are an exchange/statutory sensitivity with the legacy
        # flat brokerage, GST, residual components and order rounding unchanged.
        rates=R.L4.E.EP.fee_schedule(old.exchange)["rates"]
        normalized=(rates["exchange_pct"]+rates.get("ipft_pct",0))
        exchange_rate=.0003553 if t.und=="NIFTY" else .0003250
        common=(exchange_rate-normalized)*(1+rates["gst_pct"])
        sale_stt=.0015 if t.day >= "2026-04-01" else .001
        object.__setattr__(spec,"buy_rate",old.buy_rate+common)
        object.__setattr__(spec,"sell_rate",old.sell_rate+common+sale_stt-rates["stt_sell_pct"])
    return spec


def verified_pdfs():
    docs=R.read(HERE/"sources43.json")
    for key, doc in docs.items():
        path=LOCAL/"circulars"/(key+".pdf")
        assert sha(path)==doc["sha256"] and path.stat().st_size==doc["bytes"], key
    return len(docs)


def coverage():
    out={}
    for u, series in books().items():
        out[u]={}
        for t in series:
            lot=lot_for(u,t.day)
            v=t.q[:,:,4]
            nonzero=v[np.isfinite(v)&(v>0)]
            assert all(symbol.startswith(f"{u}-{t.day}-") for symbol in t.symbols)
            old=BASE_SPEC(t)
            tariff=spec_for(t,"DATED","DATED_PROXY")
            samples=int(np.count_nonzero(np.abs(nonzero/lot-np.round(nonzero/lot))>1e-7))
            out[u][t.day]=dict(lot=lot,normalized=old.lot,tick_reference_paise=5,
                instrument_count=len(t.symbols),symbol_hash=A.run37.tape_receipt(t)["sha256"],
                option_positive_volume_bars=len(nonzero), not_multiple_of_dated_lot=samples,
                volume_unit="UNVERIFIED", dated_broker_tariff="UNVERIFIED",
                tariff_component_proxy=None if tariff is None else [tariff.buy_rate,tariff.sell_rate],
                contract_family_rule=("NSE circular expiry cohorts" if u=="NIFTY" else "BSE declared launch lot; post-transition cohort"))
    return out


def freeze_economics():
    cov=coverage()
    refs={f"{u}_{s}":archived(s,u)[1] for u in cov for s in SOURCES}
    write_once(HERE/"economics-coverage43.json",dict(days=cov, reference_index=refs,pdfs=verified_pdfs()))
    freeze("economics",("economics43.py","test_economics43.py","sources43.json",
                        "economics-coverage43.json","evidence43.py"),
           dict(lanes=LANES, sources=SOURCES, arms=ARMS, floors=FLOORS, quantity="whole lots",
                source_phase="regenerated under scoped spec",
                fixed_price_phase="archived ordinary/adverse orders, same exact lot count and price",
                volume_in_primary_sensitivity="RAW_AS_UNITS", physical_volume_unit="UNVERIFIED",
                broker_terms="constant legacy fee, exchange component sensitivity",
                arrival="prior exact archive reference preserved; FIFO replay earlier 15:13 liquidation, <=15:14 sales"),
           (P.HERE/"engine34.py",P.HERE/"sources34.py",P.HERE/"ledger-index34.json",
            PREVIOUS.with_name("2026-11-26-expiry-en421")/"engine39.py"))
    print({u:(len(z),sum(row["lot"]!=row["normalized"] for row in z.values()),
              sum(row["tariff_component_proxy"] is not None for row in z.values()),
              sum(row["not_multiple_of_dated_lot"] for row in z.values()))
           for u,z in cov.items()}, flush=True)


def isolated_tape(t):
    clean=copy(t)
    for key in list(vars(clean)):
        if key.startswith("cache"):
            setattr(clean,key,{})
    # Earlier raw precomputed features stay immutable; cost/selection caches must
    # be private for each replay in which the spec can change.
    return clean


def fixed_prices(t, old, spec):
    before, after = 0, 0
    buys = sells = refused = 0
    fixed=old_risk.paise(spec.order)
    result=[]
    contracts={p["pid"]:p["j"] for g in old["groups"] for p in g["positions"]}
    for order in old["bank"]["events"]:
        n,price=order["lots"],order["price"]
        buying=order["side"]=="BUY"
        gross=old_risk.paise(spec.lot*n*price)
        fee=old_risk.fee(spec,price,n,buying)
        before+=(-order["premium"] if buying else order["premium"])-order["fees"]
        after+=(-gross if buying else gross)-fee
        assert round(price/.05,6).is_integer()
        if buying:
            buys+=1
            refused+=old_risk.reserve(spec,price,n)>250000
        else:
            sells+=1
        result.append(dict(side=order["side"],lots=n,units=n*spec.lot,
            contract=t.symbols[contracts[order["pid"]]], price=price,gross=gross,fee=fee,
            delta_fee=fee-order["fees"], original_gross=order["premium"],
            fixed_component=fixed))
    assert old_risk.paise(old["net"])==before
    return dict(archived_gross_and_fees_net=before,reprice_arithmetic_net=after,buy_orders=buys,
                sell_orders=sells,orders_over_2500_reserve_at_fill=refused,orders=result)


def timed_plans(plans):
    return {i:dict(plan,r=replace(plan["r"],flat=min(plan["r"].flat,913))) for i,plan in plans.items()}


def replay(t, config, setting, planmap, sp, arm, opening, budget):
    # The legacy module owns source/exits; the tested journal owns all money.
    hook=ENGINE.H29
    original_entry=hook.entry
    def entry(tape, i, raw, s, enter, st=None):
        plan=original_entry(tape,i,raw,s,enter,st=st)
        if plan is not None:
            plan["r"]=replace(plan["r"],flat=min(plan["r"].flat,913))
        return plan

    with (patch.object(R.L4,"spec_of",lambda _:sp),P.scope(t,setting,config),
          bridge(t,"FIFO_LOT",1),patch.object(hook,"entry",entry),
          patch.object(hook,"sell_ready",lambda tape,i,state: ENGINE.C24.open_minute(tape,i)<=914)):
        row=ENGINE.run(t,setting,P.F.signature(setting),config.id,arm,opening/100,budget/100,
                       planmap=timed_plans(planmap))

    b=row["bank"]
    ledger=b["ledger39"]
    snap=ledger.snapshot()
    if snap["journal"]:
        assert oracle(snap["config"],snap["journal"])[0]==b["cash"]
    cash=opening
    inventory=Counter()
    counts=Counter()
    orders=[]
    contracts={p["pid"]:p["j"] for g in row["groups"] for p in g["positions"]}
    for o in b["events"]:
        side,n,px=o["side"],o["lots"],o["price"]
        buying=side=="BUY"
        assert o["premium"] == round(px*n*sp.lot*100) and n>0 and round(px/.05,6).is_integer()
        assert o["fees"] == round(round(sp.order+px*n*sp.lot*(sp.buy_rate if buying else sp.sell_rate),2)*100)
        assert o["risk39"] <= b["max_committed"] <= budget
        assert o["decision_i"] < o["i"]
        if not buying:
            assert ENGINE.C24.open_minute(t,o["i"])<=914
        cash+=(-o["premium"] if buying else o["premium"])-o["fees"]
        assert cash==o["cash"]
        pid=o["pid"]
        inventory[pid]+=n if buying else -n
        assert inventory[pid]>=0
        counts["BUY_LOTS" if buying else "SELL_LOTS"]+=n
        orders.append(dict(o,units=n*sp.lot,contract=t.symbols[contracts[pid]]))
    assert cash==b["cash"] and cash-opening==old_risk.paise(row["net"])
    assert sum(n>0 for n in inventory.values())==row["unresolved"]
    realized=old_risk.paise(row["net"])
    marks = row["marks"]
    fees=sum(o["fees"] for o in orders)
    return dict(day=t.day,net=realized,opening=opening,cash=cash,budget=budget,
                pnl_if_all_unresolved_written_down=realized,unresolved=row["unresolved"],
                campaigns=len(row["groups"]),gross=realized+fees,fees=fees,turnover=b["premium"],
                source=len(planmap),counts=dict(counts),orders=orders,risk_peak=b["max_committed"],
                marked_worst=old_risk.paise(row["marked_worst"]),mark_observations=len(marks),
                trace_counts=dict(Counter(z["event"] for z in row["trace"])),
                refusal_counts=dict(Counter(e["reason"] for e in row.get("diag20",[])+row.get("diag22",[])
                                            if e.get("kind")=="ENTRY_SKIP" and "reason" in e)))


def source_map(t, config, setting, sp):
    with patch.object(R.L4,"spec_of",lambda _:sp),P.scope(t,setting,config):
        return P.S.planmap(t,config,setting,2500)


def wallet(day_book, config, setting, arm, floor):
    pnl=sweep=high=dd=0
    cash_peak=A.OPENING
    carry=False
    rows=[]
    for t,sp,pmap in day_book:
        opening=A.OPENING+pnl-sweep
        budget,cash_peak,_=A.allowance(opening,cash_peak,floor)
        if carry:
            budget=0
        z=replay(t,config,setting,pmap,sp,arm,opening,budget)
        dd=max(dd,high-pnl-min(0,z["marked_worst"]))
        pnl+=z["net"]
        high=max(high,pnl)
        sweep=max(sweep,pnl//2,0)
        carry|=bool(z["unresolved"])
        rows.append(z)
    wins=sorted((z["net"] for z in rows if z["net"]>0),reverse=True)
    return dict(rows=rows, summary=dict(dates=len(rows),net=pnl,net_2026=sum(z["net"] for z in rows if z["day"][:4]=="2026"),
        filled_dates=sum(bool(z["campaigns"]) for z in rows),source_dates=sum(bool(z["source"]) for z in rows),
        campaigns=sum(z["campaigns"] for z in rows),orders=sum(len(z["orders"]) for z in rows),
        gross=sum(z["gross"] for z in rows),fees=sum(z["fees"] for z in rows),turnover=sum(z["turnover"] for z in rows),
        unresolved=sum(z["unresolved"] for z in rows),drawdown_from_day_close_high_and_intraday_worst=dd,
        worst=min((z["net"] for z in rows),default=0),max_reserved=max((z["risk_peak"] for z in rows),default=0),
        without_top={k:pnl-sum(wins[:k]) for k in (1,2,5)}, ending_liquid=A.OPENING+pnl-sweep,locked_profits=sweep))


def score(u, source):
    guard("economics")
    verified_pdfs()
    tseries=books()[u]
    c=P.REG["REF34:"+source]
    settings=P.F.settings(c)
    reference,ref=archived(source,u)
    finals={"basis":"M_PROXY_RAW_AS_UNITS","old_reference":ref,"lanes":{}}
    # Identical sampled dates and a fresh beginning of the common tariff window.
    segments={"COMMON_TARIFF_DATES":[t for t in tseries if t.day>="2024-10-01"],
              "FULL_LOT_DATES":tseries}
    for segment,series in segments.items():
        for lot,tariff in LANES:
            if segment=="FULL_LOT_DATES" and (tariff!="NORMALIZED" or len(series)==len(segments["COMMON_TARIFF_DATES"])):
                continue
            tapes=[]
            for tr in series:
                t=isolated_tape(tr)
                sp=spec_for(t,lot,tariff)
                assert sp is not None
                tapes.append((t,sp,source_map(t,c,settings,sp)))
            key=f"{segment}|{lot}|{tariff}"
            paths={}
            for arm in ARMS:
                older={row["day"]:row["result"] for row in reference["wallet"][arm]["days"]}
                fixed=[dict(day=t.day,**fixed_prices(t,older[t.day],sp)) for t,sp,_ in tapes]
                paths[arm]=dict(fixed_archived_prices=fixed,
                    wallets={label:wallet(tapes,c,settings,arm,floor) for label,floor in FLOORS.items()})
            finals["lanes"][key]=paths
    file=LOCAL/f"economics-{u}-{source}.json.gz"
    write_once(file,finals)
    result=dict(reference={a:reference["wallet"][a]["P"] for a in ARMS}, file=file.name,sha256=sha(file),lanes={})
    for key, lanes in finals["lanes"].items():
        result["lanes"][key]={a:dict(fixed_after=sum(z["reprice_arithmetic_net"] for z in sub["fixed_archived_prices"]),
                      fixed_original=sum(z["archived_gross_and_fees_net"] for z in sub["fixed_archived_prices"]),
                      refused_at_archived_price=sum(z["orders_over_2500_reserve_at_fill"] for z in sub["fixed_archived_prices"]),
                      wallets={f:v["summary"] for f,v in sub["wallets"].items()})
                    for a,sub in lanes.items()}
    write_once(HERE/f"economics-{u}-{source}.json",result)
    print(u,source,"reconciled",sum(v["wallets"]["PRIMARY"]["orders"] for z in result["lanes"].values() for v in z.values()),flush=True)


if __name__ == "__main__":
    if sys.argv[1]=="freeze":
        freeze_economics()
    elif sys.argv[1]=="score":
        score(sys.argv[2],sys.argv[3])
    else:
        raise ValueError(sys.argv[1])
