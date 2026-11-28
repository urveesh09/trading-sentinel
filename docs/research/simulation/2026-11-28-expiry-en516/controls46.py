"""Matched controls and explicit fee sensitivity for the one-expiry lead."""
from dataclasses import asdict, replace
from math import isfinite
from pathlib import Path
from random import Random
import sys

from common46 import HERE, freeze, guard, read, write
from dispatch46 import Cue, replay
from quotes46 import END, TICK, LOT, ceiling
from reactive46 import DELAYS, inputs, ready_pair, friction, reactive

SETUP=dict(scope="exposed outcome sensitivity after principal pilot; no threshold or policy selection",
           comparisons=["LTP", "ASK", "same_clock_side_shuffle", "plus_5_fixed_per_order"],
           marker_controls="two round-trip frictions of displacement, sustained on a later distinct exchange-stamped event at least one second apart, exact same C0 execution/exit",
           valuation="trade or offer used only as cue, every purchase and exit uses later displayed depth",
           fixed_fee_extra_paise=500, seed=20261128)

def marker(tape,start,watches,fee,kind):
    out=[]
    for q0 in watches.values():
        trough=None
        previous=None
        first=None
        for q in tape.events(q0.token,start,END):
            if not q.bid or not q.ask or q.bid[0][1]<LOT:
                trough=previous=first=None
                continue
            px=q.trade*100 if kind=="LTP" else q.ask[0][0]
            if not isfinite(px) or px<=0:
                continue
            if previous is None or q.recv-previous>5 or trough is None or px<trough[0]:
                trough=px,q.recv
                first=None
            previous=q.recv
            if px-trough[0]<max(TICK,2*friction(q,fee)):
                first=None
                continue
            if first is None:
                first=q
            if q.recv-first.recv>=1 and q.exch>first.exch:
                out.append(Cue(q.token,q.recv,q.packet,trough[1],kind,ceiling(q)))
                trough=px,q.recv
                first=None
    return sorted(out,key=lambda z:(z.clock,z.token))

def same_clock(tape,watches,cues):
    choices=sorted(q.token for q in watches.values())
    rng=Random(SETUP["seed"])
    marks=[]
    for c in cues:
        token=rng.choice(choices)
        q=tape.at(token,c.clock)
        if q and q.ask and q.bid:
            marks.append(Cue(token,c.clock,q.packet,c.anchor,"same_clock_side_shuffle",ceiling(q)))
    return marks

def main(command):
    old=guard("reactive")
    tape,fee,cues,counts=inputs()
    assert counts==read(HERE/"reactive-counts.json")
    start,watches=ready_pair(tape,fee)
    controls={kind:marker(tape,start,watches,fee,kind) for kind in ("LTP","ASK")}
    controls["same_clock_side_shuffle"]=same_clock(tape,watches,cues["sustained"])
    stress=replace(fee,fixed=fee.fixed+500)
    for mode in ("friction","sustained"):
        controls["fee_stress_"+mode]=reactive(tape,start,watches,stress,mode)
    settings=SETUP|dict(tariff=asdict(fee),inputs=old["inputs"],
                       cue_counts={kind:len(z) for kind,z in controls.items()})
    if command=="freeze":
        freeze("controls",[Path(__file__),HERE/"reactive-freeze.json",HERE/"EN518-Q.json",
                           HERE/"EN521-Q.json"],settings)
        print(settings["cue_counts"])
        return
    assert guard("controls")==settings
    result={f"{kind}|{arm}":replay(tape,rows,stress if kind.startswith("fee_stress_") else fee,delay,
                                 policy="dip" if kind=="fee_stress_friction" else "c0")
            for kind,rows in controls.items() for arm,delay in DELAYS.items()}
    write(HERE/"controls46.json",result)
    print({k:(v["closed_campaigns"],v["realized_net"],v["gross_premium_flow"],v["total_fees"])
           for k,v in result.items()})

if __name__=="__main__":
    main(sys.argv[1])
