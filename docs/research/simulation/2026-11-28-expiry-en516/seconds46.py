"""Matched-tape second availability and unchanged-indicator dispatch clocks."""
from collections import Counter
from dataclasses import asdict
from datetime import datetime
import math
from pathlib import Path
import sqlite3
import sys

from common46 import HERE,ROOT,AMENDMENT,PROPOSAL,freeze,guard,read,write
from contracts47 import ElapsedDecisionClock
from review46 import isolated_signal

RESERVED={("SENSEX","2026-11-19"),("NIFTY","2026-11-23")}
OPEN=13*3600
END=15*3600
FLAT=15*3600+13*60
TAIL=15*3600+14*60
PROFILES=(1,10,60)
SETUP=dict(reserved=sorted("|".join(x) for x in RESERVED), availability_lag_s=1, max_endpoint_age_s=5,
           start="session-clock interval start; market bar known after end plus one second",
           widths=list(PROFILES), statement="S trade bars only, no depth, broker latency or money",
           constraints="compare the same tape/subjects; require each end leaf observed within five seconds; strict complete intervals shown separately",
           fixed_features="Production raw minute signal unchanged, 12 consecutive qualified minute bars; dispatch each known cue once at its next phase-zero checkpoint, before new information",
           cross="New causal finer timing uses EN523 completed minute direction/extreme/ATR frozen for 60 seconds; first crossing on a newly completed observation")

def second(text):
    stamp=datetime.fromisoformat(text)
    return stamp.hour*3600+stamp.minute*60+stamp.second

def minute_bars(rows,width):
    bins={}
    leaves=Counter()
    for clock,o,h,l,c in rows:
        end=(clock//width+1)*width
        first=leaves[end]==0
        leaves[end]+=1
        if first:
            bins[end]=[clock,o,h,l,c]
        else:
            row=bins[end]
            row[0]=clock
            row[2]=max(row[2],h)
            row[3]=min(row[3],l)
            row[4]=c
    return bins,leaves

def sql_rows(db,index,day):
    sql="""SELECT kind,expiry,strike,opt,datetime,open,high,low,close FROM candles
       WHERE underlying=? AND datetime>=? AND datetime<? AND interval='1second' ORDER BY datetime"""
    out={}
    with sqlite3.connect(db.resolve().as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        for kind,expiry,strike,side,stamp,o,h,l,c in conn.execute(sql,(index,day,day+" 23:59:59")):
            if kind=="option" and expiry!=day:
                continue
            if not all(v is not None and math.isfinite(v) and v>0 for v in (o,h,l,c)) or not l<=min(o,c)<=max(o,c)<=h:
                continue
            key=(kind,expiry,strike,side)
            row=(second(stamp),o,h,l,c)
            series=out.setdefault(key,[])
            if series and series[-1][0]>=row[0]:
                raise ValueError(f"Duplicate or regressing trade interval {index} {day} {key}")
            series.append(row)
    return out

def usable(bars,end,width):
    return end in bars and 0<end-bars[end][0]<=min(width,5)

def clocks(series,day):
    idx=[v for k,v in series.items() if k[0]=="index"]
    futures=[v for k,v in series.items() if k[0]=="future"]
    options={k:v for k,v in series.items() if k[0]=="option"}
    if len(idx)!=1 or len(futures)!=1 or not options:
        return dict(status="MARKET_OR_OPTION_SERIES_UNAVAILABLE",index_series=len(idx),future_series=len(futures),
                    option_series=len(options))
    x,f=idx[0],futures[0]
    widths={}
    for width in PROFILES:
        xb,xn=minute_bars(x,width)
        fb,fn=minute_bars(f,width)
        obs={k:minute_bars(v,width) for k,v in options.items()}
        ends=range(OPEN,END,width)
        ready=[end for end in ends if usable(xb,end,width) and usable(fb,end,width)]
        matched_by_side={side:sum(any(k[3]==side and usable(b,end,width) for k,(b,_) in obs.items()) for end in ready)
                         for side in ("CE","PE")}
        widths[str(width)]=dict(grid=len(ends), fresh_market=len(ready),
            strict_market=sum(xn[t]==width and fn[t]==width for t in ready),
            market_and_any_side=matched_by_side,
            market_and_both_sides=sum(all(any(k[3]==side and usable(b,t,width) for k,(b,_) in obs.items())
                for side in ("CE","PE")) for t in ready),
            observed_option_intervals=sum(sum(usable(b,t,width) for t in ends) for b,_ in obs.values()),
            strict_option_intervals=sum(sum(n[t]==width for t in ends) for _,n in obs.values()),
            option_with_last_minute_tail=sum(any(FLAT<=v[0]<TAIL for v in values) for values in options.values()))
    xb,_=minute_bars(x,60)
    fb,_=minute_bars(f,60)
    controls=[]
    qualified=0
    signal=isolated_signal()
    from reactive46 import trend_setup
    setups={}
    for end in range(OPEN,END,60):
        period=range(end-660,end+1,60)
        if not all(usable(xb,k,60) and usable(fb,k,60) for k in period):
            continue
        qualified+=1
        records=[dict(end=f"{day}T{k//3600:02}:{k//60%60:02}:00",s=xb[k][1:],f=fb[k][1:]) for k in period]
        z=signal(records)
        if z:
            controls.append(dict(end=end,known=end+1,side=z.direction))
        if (t:=trend_setup(records)) is not None:
            setups[end]=t
    reaction={}
    finer={}
    for width in PROFILES:
        epoch=ElapsedDecisionClock(width,OPEN)
        dispatched=[]
        for due in range(OPEN,END+60,width):
            if epoch.ready(due):
                dispatched.extend(dict(z,dispatch=due,wait=due-z["known"])
                    for z in controls if due-width<z["known"]<=due)
        assert len(dispatched)==len(controls)
        reaction[str(width)]=dispatched
        buckets,_=minute_bars(x,width)
        result=[]
        for end,(side,target) in setups.items():
            # A sample may be acted on only once its interval is completed and available.
            for k in range(end+width,end+61,width):
                if usable(buckets,k,width) and side*(buckets[k][-1]-target)>0:
                    result.append(dict(setup_end=end, trigger_available=k+1,side=side))
                    break
        finer[str(width)]=result
    return dict(status="S_REPLAY_COUNT_ONLY", counts=widths, qualified_twelve_minute_clocks=qualified,
        observed_contracts=[list(k[1:]) for k in options], fixed_feature_dispatch=reaction,
        finer_index_crossings=finer)

def archive():
    from inventory47 import inventory
    current=inventory()
    assert current==read(AMENDMENT/"inventory47.json")
    return current

def evaluate(meta):
    output={}
    for snap in meta["snapshots"]:
        cases={}
        for s in snap["sessions"]:
            index,day=s["index"],s["date"]
            key=f"{index}|{day}"
            if not s["same_day_expiry"]:
                cases[key]=dict(status="NO_SAME_DAY_SERIES",option_expiry=s["option_expiry"])
            elif (index,day) in RESERVED:
                cases[key]=dict(status="RESERVED_METADATA_ONLY")
            else:
                cases[key]=clocks(sql_rows(ROOT/snap["db"],index,day),day)
        output[snap["study"]]=cases
    return output

if __name__=="__main__":
    meta=archive()
    expected=SETUP|dict(snapshots=[dict(manifest=x["manifest_sha256"],database=x["db_sha256"])
                                  for x in meta["snapshots"]])
    if sys.argv[1]=="freeze":
        freeze("seconds",[Path(__file__),HERE/"test_seconds46.py",HERE/"reactive46.py",PROPOSAL/"review46.py",
            AMENDMENT/"inventory47.py",AMENDMENT/"inventory47.json",AMENDMENT/"contracts47.py"],expected)
    else:
        assert guard("seconds")==expected
        values=evaluate(meta)
        write(HERE/"seconds46.json",values)
        print({k:{q:(z["status"],z.get("qualified_twelve_minute_clocks"),
                     {n:len(t) for n,t in z.get("finer_index_crossings",{}).items()})
                  for q,z in v.items()} for k,v in values.items()})
