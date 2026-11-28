"""Frozen fast-entry hypotheses using only the received prefix."""
from collections import Counter
from datetime import datetime
import math
from pathlib import Path
import sys

from common46 import HERE, PROPOSAL, ROUND44, ROUND45, freeze, guard, read, write
from dispatch46 import Cue, Depth, Fee, first_fill, replay
from quotes46 import DATE, OPEN, END, FLAT, LAST, LOT, TICK, Tape, ceiling, receipt
from review46 import isolated_signal

DELAYS={"ordinary":.25,"adverse":3.}
MODES=("tick","two_spreads","friction","bid_event","sustained","aligned",
       "e032","cross","cross_confirm","p21")
SETUP=dict(date=DATE, modes=list(MODES), delays=DELAYS, opening=3_000_000, all_in_loss=1_000_000,
           fixed_lot="matched one-lot control; two and fixed-fee-efficient contrasts use shared budget",
           seal="market input includes received NIFTY index/future and 82 registered same-day options; exposed",
           selection="at earliest causal ready receipt in first minute; freeze nearest affordable OTM watch per side; dynamic chooser for EN523",
           matching="same one-percent decision ceiling, later arrival, two-second TTL, 60-second cooldown and six actual admissions",
           management="first fresh dip from running bid high or C0 round-trip +50% / -35%, max 480 seconds, flat request 15:13 and final bid by 15:14",
           capacity="each arm has a depth debit per token/side/price across unchanged price/size; full whole-lot execution or wait; no passive queue",
           quote_age="up to two seconds since exchange stamped event, with registration before receipt",
           marks="C0 uses supported full-size bid walk, modeled fees and actual paid premium",
           reference="P21 original clock/contract/ceiling from EN505; named C0 control plus archived exact P21 no-add Q",
           claims="single exposed receipt date, scenario delays, proxy fees, no broker fill or cross-expiry qualification")

def fee_profile():
    from economic44 import BASE_SPEC
    from types import SimpleNamespace
    spec=BASE_SPEC(SimpleNamespace(und="NIFTY"))
    return Fee(round(spec.order*100),spec.buy_rate,spec.sell_rate)

def friction(q,fee):
    bid,ask=q.bid[0][0],q.ask[0][0]
    costs=fee.all(ask*LOT,True)+fee.all(bid*LOT,False)
    return ask-bid+(costs+LOT-1)//LOT

def ready_pair(tape,fee):
    for spot in tape.events(tape.spot,OPEN,OPEN+60):
        result={d:tape.choose(d,spot.recv,spot.trade,1_000_000,fee) for d in (1,-1)}
        if all(result.values()):
            return spot.recv,result
    raise ValueError("No same-clock eligible CE/PE watch")

def candidate(q,anchor,reason,dip=1):
    return Cue(q.token,q.recv,q.packet,anchor,reason,ceiling(q),dip)

def reactive(tape,start,watches,fee,mode):
    cues=[]
    for direction,watch in watches.items():
        previous=None
        trough=None
        prior_confirmation=None
        active=False
        for q in tape.events(watch.token,start,END):
            if not q.bid or not q.ask or q.bid[0][1]<LOT:
                previous=trough=prior_confirmation=None
                active=False
                continue
            bid,ask=q.bid[0][0],q.ask[0][0]
            if previous and q.recv-previous.recv>5:
                previous=trough=prior_confirmation=None
                active=False
            if mode in ("tick","two_spreads","friction"):
                threshold=(TICK if mode=="tick" else max(TICK,2*(ask-bid)) if mode=="two_spreads"
                           else max(TICK,friction(q,fee)))
                if previous and bid-previous.bid[0][0]>=threshold:
                    cues.append(candidate(q,previous.recv,mode,threshold if mode=="friction" else TICK))
            else:
                if trough is None or bid<trough.bid[0][0]:
                    trough=q
                    active=False
                    prior_confirmation=None
                displaced=bid-trough.bid[0][0]>=2*friction(q,fee)
                if not displaced:
                    active=False
                    prior_confirmation=None
                elif not active:
                    if mode=="sustained":
                        if prior_confirmation is None:
                            prior_confirmation=q
                        good=q.recv-prior_confirmation.recv>=1 and q.exch>prior_confirmation.exch
                    elif mode=="aligned":
                        a,b=tape.at(tape.spot,trough.recv),tape.at(tape.spot,q.recv)
                        good=a is not None and b is not None and direction*(b.trade-a.trade)>0
                    else:
                        good=True
                    if good:
                        cues.append(candidate(q,trough.recv,mode))
                        active=True
                        trough=q
                        prior_confirmation=None
            previous=q
    return sorted(cues,key=lambda z:(z.clock,z.token,z.packet))

def trend_setup(bars):
    closes=[row["s"][3] for row in bars]
    path=sum(abs(b-a) for a,b in zip(closes[-11:],closes[-10:]))
    change=closes[-1]-closes[-11]
    if not path or abs(change)/path<.7:
        return None
    ranges=[max(row["s"][1],prev)-min(row["s"][2],prev)
            for row,prev in zip(bars[-10:],closes[-11:-1],strict=True)]
    direction=1 if change>0 else -1
    extreme=bars[-1]["s"][1 if direction==1 else 2]
    return direction,extreme+direction*sum(ranges)/40

def trend(tape,fee):
    signal=isolated_signal()
    x=tape.completed_bars(tape.spot)
    f=tape.completed_bars(tape.future)
    menus=Counter()
    out={k:[] for k in ("e032","cross","cross_confirm")}
    for minute in range(780,900):
        hist=range(minute-11,minute+1)
        if any(k not in x or k not in f for k in hist):
            menus["INCOMPLETE_12_MINUTE_WARMUP"]+=1
            continue
        bars=[dict(end=f"{DATE}T{k//60:02}:{k%60:02}:00",s=x[k],f=f[k]) for k in hist]
        now=minute*60
        raw=signal(bars)
        if raw:
            q=tape.choose(raw.direction,now,x[minute][3],1_000_000,fee)
            if q:
                out["e032"].append(Cue(q.token,now,q.packet,now,"raw_e032",ceiling(q)))
            else:
                menus["RAW_SIGNAL_MENU_REFUSAL"]+=1
        setup=trend_setup(bars)
        if setup is None:
            continue
        side,threshold=setup
        watch=tape.choose(side,now,x[minute][3],1_000_000,fee)
        if watch is None:
            menus["TREND_MENU_REFUSAL"]+=1
            continue
        crossed=False
        confirmed=False
        for spot in tape.events(tape.spot,now,now+60):
            past=side*(spot.trade-threshold)>0
            if not past:
                continue
            q=tape.at(watch.token,spot.recv)
            if q is None or not q.bid or not q.ask:
                continue
            if not crossed:
                out["cross"].append(Cue(q.token,spot.recv,q.packet,now,"cross",ceiling(q)))
                crossed=True
            if q.bid[0][0]-watch.bid[0][0]>=2*friction(watch,fee):
                out["cross_confirm"].append(Cue(q.token,spot.recv,q.packet,now,"cross_confirm",ceiling(q)))
                confirmed=True
                break
        menus["CROSS"]+=crossed
        menus["CONFIRMED"]+=confirmed
    return out,dict(menus)

def p21(tape):
    records=read(ROUND45/"feasibility45.json")["p21_clock"]
    out=[]
    for z in records:
        _,_,strike,side=z["contract"].split(":")
        token,=[k for k,m in tape.options.items() if m["strike"]==float(strike)
                and m["type"]==("CE" if side=="1" else "PE")]
        q=tape.at(token,z["clock"])
        if q:
            out.append(Cue(token,z["clock"],q.packet,z["clock"],"P21",round(z["ceiling"]*100)))
        else:
            # The original source was sealed before dispatch, with no dependency on a decision quote.
            packet=-1
            out.append(Cue(token,z["clock"],packet,z["clock"],"P21",round(z["ceiling"]*100)))
    return out

def inputs():
    tape=Tape()
    fee=fee_profile()
    start,pair=ready_pair(tape,fee)
    out={mode:reactive(tape,start,pair,fee,mode) for mode in MODES[:6]}
    trend_cues,trend_counts=trend(tape,fee)
    out.update(trend_cues)
    out["p21"]=p21(tape)
    counts=dict(watch_known=start, watch={str(k):tape.options[v.token]["tradingsymbol"]
                 if "tradingsymbol" in tape.options[v.token] else v.token for k,v in pair.items()},
                 watch_tokens={str(k):v.token for k,v in pair.items()},
                 cue_counts={key:len(rows) for key,rows in out.items()}, trend=trend_counts,
                 receipt_contract_count=len(tape.options), source_clock_count=len(out["p21"]))
    return tape,fee,out,counts

def lifetime(tape,fee,cues):
    # Label nonoverlapping causal eight-minute episodes per stream and side.
    picked=[]
    till={}
    for cue in cues:
        if cue.clock<till.get(cue.token,0):
            continue
        till[cue.token]=cue.clock+480
        picked.append(cue)
    rows=[]
    for cue in picked:
        arms={}
        for name,when in (("immediate",cue.clock),("ten_seconds",cue.clock+10),
                          ("next_minute",(cue.clock//60+1)*60)):
            if when>=END:
                arms[name]={"status":"AFTER_ENTRY_WINDOW"}
                continue
            filled=first_fill(tape,cue,when,.25,LOT,cue.limit,Depth())
            if filled is None:
                arms[name]={"status":"ENTRY_NONFILL"}
                continue
            entry,legs=filled
            gross=sum(p*n for p,n in legs)
            buy=fee.all(gross,True)
            best=None
            hit=damage=last=None
            snapshots=0
            tail=min(cue.clock+480,LAST)
            for q in tape.events(cue.token,entry.recv+.25,tail):
                fill=Depth().walk(q,False,LOT)
                if not fill:
                    continue
                sale=sum(p*n for p,n in fill)
                net=sale-fee.all(sale,False)-gross-buy
                snapshots+=1
                last=q.recv
                if best is None or net>best[0]:
                    best=[net,q.recv,q.packet]
                if hit is None and net*5>=gross:
                    hit=q.recv
                if damage is None and net*100<=-35*gross:
                    damage=q.recv
            arms[name]=dict(status="LATER_BID" if best is not None else "NO_SUPPORTED_EXIT",
                            buy_packet=entry.packet,buy_recv=entry.recv,price_ceiling=cue.limit,
                            executable_snapshots=snapshots,first_target=hit,first_damage=damage,
                            last_supported_recv=last,tail_gap_seconds=None if last is None else tail-last,
                            hindsight_best=best)
        rows.append(dict(token=cue.token,clock=cue.clock,arms=arms))
    return rows

def closest_context(cues,p21_cues):
    return [c for c in cues if any(z.token==c.token and z.clock<=c.clock<z.clock+480 for z in p21_cues)]

def score(family,tape,fee,cues):
    def runs(modes,profiles=("one",),window=None):
        return {f"{mode}|{profile}|{arm}":replay(tape,window if window is not None else cues[mode],fee,delay,
                    "dip" if mode in ("tick","two_spreads","friction") else "c0",profile)
                for mode in modes for profile in profiles for arm,delay in DELAYS.items()}

    if family=="EN517":
        import math
        source=cues["p21"]
        schedules={"collection_10s":lambda t:math.ceil(t/10)*10,
                   "poll_1s":math.ceil, "fresh_received":lambda t:t}
        return {f"{name}|{arm}":replay(tape,source,fee,delay,buy_delay=due)
                for name,due in schedules.items() for arm,delay in DELAYS.items()}
    if family=="EN537":
        return {f"{mode}|{arm}":replay(tape,cues["p21"],fee,delay,stop_mode=mode)
                for mode in ("minute","event","confirm") for arm,delay in DELAYS.items()}
    if family=="EN518":
        main=runs(MODES[:3])
        main.update({"p21_context|"+k:v for k,v in runs(("tick",),window=closest_context(cues["tick"],cues["p21"])).items()})
        main.update({f"same_cue_c0|{arm}":replay(tape,cues["tick"],fee,delay)
                     for arm,delay in DELAYS.items()})
        return main
    if family=="EN519":
        return runs(("tick",),("one","two","efficient"))
    if family=="EN520":
        import random
        rng=random.Random(20261128)
        shuffled=[]
        tokens=sorted({z.token for z in cues["tick"]})
        for cue in cues["tick"]:
            token=rng.choice(tokens)
            q=tape.at(token,cue.clock)
            if q is not None and q.bid and q.ask:
                shuffled.append(Cue(token,cue.clock,q.packet,cue.anchor,"side_shuffle",ceiling(q)))
        return dict(tick=lifetime(tape,fee,cues["tick"]),p21=lifetime(tape,fee,cues["p21"]),
                    fixed_clock_side_shuffle=lifetime(tape,fee,shuffled))
    if family=="EN521":
        return runs(MODES[3:6]+("p21",))
    if family=="EN523":
        return runs(MODES[6:10])
    raise ValueError(family)

def key_setup(fee):
    from dataclasses import asdict
    from anatomy46 import settings
    return SETUP|dict(inputs=receipt(),tariff=asdict(fee), signal_sha=settings()["sources"]["expiry_e02.py"])

def main(command,family=None):
    if command=="verify":
        assert guard("reactive")==key_setup(fee_profile())
        return
    if command=="score":
        assert guard("reactive")==key_setup(fee_profile())
    tape,fee,cues,counts=inputs()
    if command=="freeze":
        write(HERE/"reactive-counts.json",counts)
        freeze("reactive",[Path(__file__),HERE/"quotes46.py",HERE/"dispatch46.py",HERE/"test_reactive46.py",
               HERE/"reactive-counts.json",HERE/"anatomy46.py",PROPOSAL/"review46.py",ROUND45/"feasibility45.json",
               HERE.with_name("2026-11-26-expiry-en421")/"capital39.py"],key_setup(fee))
        print(counts)
    elif command=="score":
        assert read(HERE/"reactive-counts.json")==counts
        rows=score(family,tape,fee,cues)
        write(HERE/f"{family}-Q.json",rows)
        print({k:(v["attempts_total"],v["closed_campaigns"],v["realized_net"],v["open_lots"])
               if isinstance(v,dict) and "realized_net" in v else len(v) for k,v in rows.items()})

if __name__=="__main__":
    main(*sys.argv[1:])
