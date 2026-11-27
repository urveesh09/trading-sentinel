"""Feasibility receipts and a same-intention native-bar execution case."""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import sqlite3
from statistics import NormalDist

import numpy as np

from common42 import ARMS, CELLS, HERE, OLD, R, books, freeze, guard, prior_lead, tapes
from action41 import outcomes as minute_legacy
from audit40 import cost, half, tick
from models42 import reference_panel
from quote41 import inventory as received_inventory

STAGE="evidence"
NATIVE=HERE.with_name("2026-11-25-expiry-en329-plan")
SOURCE=NATIVE/"_local"/"candles-1second.sqlite"
DATE="2026-10-27"
INDEX="NIFTY"


def minute_support():
    p=reference_panel(40,0)
    raw=prior_lead(INDEX,40)["predictions"]
    chosen={(r[1],r[2]) for r in raw if r[0]==DATE and r[6] and not r[8]}
    matched=[r.action for r in p[INDEX,DATE] if (r.action.bar,r.action.side) in chosen]
    assert len(matched)==1 and len(chosen)==1
    return matched[0]


def native_input(a,t, prices):
    k=t.strikes[a.j]
    right="CE" if a.side==1 else "PE"
    opt, idx=np.full((22500,5),np.nan),np.full((22500,4),np.nan)
    columns="datetime,open,high,low,close,volume" if prices else "datetime"
    with sqlite3.connect(SOURCE.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        param=(a.index,a.date,a.date+" 23:59:59")
        i=db.execute(f"""SELECT {columns} FROM candles WHERE underlying=? AND datetime>=?
                     AND datetime<? AND kind='index' AND interval='1second'""",param).fetchall()
        o=db.execute(f"""SELECT {columns} FROM candles WHERE underlying=? AND datetime>=?
                     AND datetime<? AND kind='option' AND interval='1second' AND expiry=? AND strike=? AND opt=?""",
                     (*param,a.date,float(k),right)).fetchall()
    if prices:
        for rows, data, n in ((i,idx,4),(o,opt,5)):
            for time,*v in rows:
                sec=int(time[11:13])*3600+int(time[14:16])*60+int(time[17:19])-33300
                if 0<=sec<len(data):
                    data[sec]=v[:n]
        return idx,opt
    return dict(strike=float(k),right=right,index_rows=len(i),option_rows=len(o),
                first_option=min((v[0] for v in o),default=None),last_option=max((v[0] for v in o),default=None))


def completion(t, opt, idx, a, step, review, arm):
    """Sealed minute intention stays fixed; observed second opens and management path change."""
    sp=R.L4.spec_of(t)
    seconds=lambda m:m*60-33300
    deadline=seconds(914)
    start=seconds(a.decision_minute)
    until=seconds(a.buy_through+1)-1
    flat=seconds(913)
    budget=.20
    volumes=np.r_[0.,np.nancumsum(opt[:,4])]

    def order_price(k,buy):
        raw=opt[k,0]
        available=volumes[k]-volumes[max(0,k-60)]
        if not np.isfinite(raw) or raw<=0 or int(available*budget)<sp.lot:
            return None
        slip=half(raw)
        if arm!="ordinary":
            slip=2*slip+max(.05,raw*.01)
        px=tick(raw+slip if buy else raw-slip,buy)
        return px if px>0 else None

    entered=None
    for k in range(start+step,until+1,step):
        x=idx[k,0]
        if not np.isfinite(x):
            continue
        if a.side*(x-a.stop)<=0:
            break
        px=order_price(k,True)
        if px is not None and px<=a.limit:
            entered,buy=k,px
            break
    if entered is None:
        return dict(reason="NONFILL",filled=None,sold=None,net=0)
    g,f=cost(sp,buy,True)
    debit=g+f
    closed=None
    previous=entered
    time_due=entered+a.horizon*60
    for m in range(entered+review,deadline+1,review):
        available=idx[previous:m,2 if a.side==1 else 1]
        damage=np.any(np.isfinite(available) & (a.side*(available-a.stop)<=0))
        previous=m
        trigger="FLAT" if m>=flat else "LOSS" if damage else "TIME" if m>=time_due else None
        if trigger:
            closed=m
            break
    if closed is not None:
        for k in range(closed+step,deadline+1,step):
            sell=order_price(k,False)
            if sell is not None:
                g,f=cost(sp,sell,False)
                return dict(filled=entered+33300,buy=buy,sold=k+33300,sell=sell,
                            decided=closed+33300,reason=trigger,net=g-f-debit)
    return dict(filled=entered+33300,buy=buy,sold=None,net=-debit,reason="UNRESOLVED",
                decided=closed+33300 if closed is not None else None)


def sample_size():
    z=NormalDist()
    alpha=.025
    power=.80
    sd=1000
    delta=250
    n=int(np.ceil(((z.inv_cdf(1-alpha)+z.inv_cdf(power))*sd/delta)**2))
    return dict(per_horizon_alpha=alpha,power=power,assumed_sd_rupees=sd,minimum_effect_rupees=delta,
                independent_funded_dates=n,correlation_and_sparse_funding="may increase elapsed dates",
                endpoint="same-day paired net including modeled fees and full paid debit on unresolved",
                eligibility="Verified expiry, recording complete enough to identify eligible intended and abstained actions.",
                state="PENDING_FUTURE_EVIDENCE; zero observations collected")


def prepare():
    a=minute_support()
    t=tapes()[INDEX,DATE]
    n=R.read(NATIVE/"archive32.json")
    expected=n["member_hashes"]["candles-1second.sqlite"]
    assert R.sha(SOURCE)==expected
    assert min(n["sessions"],key=lambda s:s["date"])["date"] == DATE
    quote=R.read(OLD/"quote-feasibility.json")
    packets=received_inventory()
    assert packets==quote["packet_arrays"]
    overlap=sorted(set(t.day for t in books()["NIFTY"]) & {t.day for t in books()["SENSEX"]})
    inputs={"native_sha256":expected,"native_case":native_input(a,t,False),"native_match":asdict(a),
            "synchronized_panel_dates":overlap,"received":packets,
            "received_D20_D40_matching_dates":[],
            "basket_or_received_release_join":"No eligible timestamped joined archive located in plan/previous inventories",
            "prospective_design":sample_size()}
    freeze(STAGE,("evidence42.py","models42.py","execution42.py","parity42.json"),
           {k:CELLS[k] for k in ("EN468","EN469","EN470","EN471","EN472","EN474")},inputs)


def score():
    config=guard(STAGE)["counts"]
    assert R.sha(SOURCE)==config["native_sha256"]
    a=minute_support()
    t=tapes()[INDEX,DATE]
    idx,opt=native_input(a,t,True)
    assert asdict(a)==config["native_match"]
    out={}
    for c in CELLS["EN472"]:
        p=c["parameters"]
        out[c["id"]]={arm:completion(t,opt,idx,a,p["decision_seconds"],p["polling_seconds"],arm) for arm in ARMS}
    assert all(row["sold"] is None or row["sold"]>row["decided"]
               for c in out.values() for row in c.values())
    R.atomic(HERE/"native42.json",dict(variants=out,minute={a0:asdict(minute_legacy(t,a,a0)) for a0 in ARMS},
                source="single gate-off exact D40 intention; matching strike; partial native option request",
                quantities="one normalized lot, synthetic spread and lagged one-minute recorded volume",
                received_quotes=False,paired_sample_dates=1))


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","score"))
    (prepare if p.parse_args().phase=="prepare" else score)()


if __name__=="__main__":
    main()
