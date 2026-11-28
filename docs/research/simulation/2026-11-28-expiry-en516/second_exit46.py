"""Causal trade-second exit sensitivity on one fixed P21 purchase."""
from math import floor
from pathlib import Path
import sqlite3
import sys

from common46 import HERE,ROOT,ROUND44,freeze,guard,read,write,sha
from quotes46 import LOT,FLAT,LAST
from reactive46 import fee_profile

PROFILES=("minute","second","confirmed_second")
BASIS=("raw_units","raw_lots")
SETUP=dict(controls=list(PROFILES),volume_units=list(BASIS),
           trade_session="P21 25500 CE November 17; exactly first paid EN487 purchase per arm; no adds by design",
           available="Entry is known at completion of archived fill minute. Trade-second close usable at interval end plus one second.",
           clock="One elapsed boundary per minute or completed second, minute mark from the last observed second within five seconds of interval end; 480s since purchase known, no later than 15:13",
           stop="C0 net stop at -35% paid premium; when net reaches +40% retain 60% of running net peak using the lane's measured marks. Second stop/trail needs second breach >=1 second later.",
           fills="Earliest observed later interval with 20% recorded capacity for whole original units. Ordinary open minus archive half-spread. Adverse low minus twice half-spread and one-percent/one-tick slippage. No quote depth or intrasecond order asserted.",
           causal="No same-interval fill. Minute and one-second arms sample only completed received-as-modeled trades. Missing recent values cannot create a fill.",
           upper_bound="No broker attestation. Distinct volume scenarios. Missing tail is unresolved, not a synthetic price."
)

def data():
    from recorded44 import data24
    DB=data24.DB
    expected=read(data24.META)["member_hashes"][DB.name]
    assert sha(DB)==expected
    raw=read(ROUND44/"recorded44.json")["recomputed"]["2026-11-17|NIFTY|P21"]["arms"]
    orders={k:next(o for o in v["orders"] if o["side"]=="BUY") for k,v in raw.items()}
    assert all(o["contract"]=="NIFTY:2026-11-17:25500.0:1" for o in orders.values())
    first=min((556+o["i"])*60 for o in orders.values())
    from seconds46 import second
    sql="""SELECT datetime,open,low,close,volume FROM candles
         WHERE underlying='NIFTY' AND expiry='2026-11-17' AND kind='option'
         AND strike=25500 AND opt='CE' AND interval='1second' ORDER BY datetime"""
    rows=[]
    with sqlite3.connect(DB.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as con:
        for stamp,o,l,c,v in con.execute(sql):
            if stamp[:10]=="2026-11-17" and first-2<=second(stamp)<=LAST:
                if all(n is not None and n>0 for n in (o,l,c,v)):
                    rows.append([second(stamp),o,l,c,v])
    assert all(a[0]<b[0] for a,b in zip(rows,rows[1:]))
    return expected,orders,rows

def path(rows,order,profile,arm,basis,fee,half):
    entry_known=(556+order["i"])*60
    hard=min(entry_known+480,FLAT)
    premium=order["premium"]
    units=order["units"]
    peak=0
    confirmation=None
    seen=0
    decision=hard
    reason="TIME"
    if profile=="minute":
        terminal={}
        for stamp,_,_,close,_ in rows:
            end=(stamp//60+1)*60
            if end-stamp<=5:
                terminal[end+1]=close
        observations=terminal.items()
    else:
        observations=((stamp+2,close) for stamp,_,_,close,_ in rows)
    for known,close in observations:
        if known<=entry_known or known>=hard:
            continue
        seen+=1
        gross=max(0,floor((close-half(close))*20+1e-9)*5)*units
        net=gross-fee.all(gross,False)-premium-order["fees"]
        peak=max(net,peak)
        hard_stop=net*100<=-35*premium
        trail=peak*100>=40*premium and net*100<=60*peak
        if not (hard_stop or trail):
            confirmation=None
            continue
        if profile=="confirmed_second":
            if confirmation is None or known-confirmation>2:
                confirmation=known
                continue
        decision,reason=known,"NET_STOP" if hard_stop else "NET_TRAIL"
        break
    for stamp,opening,low,_,volume in rows:
        if not decision<stamp or stamp+2>LAST:
            continue
        capacity=int(volume*(LOT if basis=="raw_lots" else 1)*.2)
        if capacity<units:
            continue
        price=opening-half(opening) if arm=="ordinary" else low-2*half(low)-max(.05,.01*low)
        paise=int(price*20+1e-9)*5
        if paise<=0:
            continue
        gross=paise*units
        costs=fee.all(gross,False)
        return dict(entry=dict(order),entry_known=entry_known,decision=decision,reason=reason,seen_marks=seen,
                    exit=dict(interval_start=stamp,recognized=stamp+2,price_paise=paise,
                              units=units,capacity=capacity,gross=gross,fees=costs),
                    net=gross-costs-premium-order["fees"],unresolved=False)
    return dict(entry=dict(order),entry_known=entry_known,decision=decision,reason=reason,seen_marks=seen,
                exit=None,net=None,unresolved=True)

def main(command):
    import economic44  # Resolve the archived engine module before importing it.
    from economics43 import ENGINE
    digest,orders,rows=data()
    fee=fee_profile()
    settings=SETUP|dict(input_sha256=digest,opening_units={a:o["units"] for a,o in orders.items()},
                        observed_rows=len(rows))
    if command=="freeze":
        freeze("second-exit",[Path(__file__),HERE/"seconds46.py",HERE/"test_second_exit46.py",
                             ROUND44/"recorded44.json",HERE/"reactive-freeze.json"],settings)
        print(settings["observed_rows"],settings["opening_units"])
        return
    assert guard("second-exit")==settings
    output={f"{arm}|{basis}|{profile}":path(rows,order,profile,arm,basis,fee,ENGINE.L4.E.half)
            for arm,order in orders.items() for basis in BASIS for profile in PROFILES}
    write(HERE/"EN550-S.json",output)
    print({k:(v["reason"],v["decision"],v["net"],v["seen_marks"]) for k,v in output.items()})

if __name__=="__main__":
    main(sys.argv[1])
