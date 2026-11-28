"""EN521 correction: a new stamp on an identical book is not confirmation."""
from dataclasses import asdict, replace
from pathlib import Path
import sys

from common46 import HERE, freeze, guard, read, write
from dispatch46 import replay
from quotes46 import END, LOT
from reactive46 import DELAYS, candidate, fee_profile, friction, ready_pair
from quotes46 import Tape, receipt

SETUP=dict(profile="Sustained bid displacement. Exactly the prior threshold, source clock, exits and risk; confirmation requires changed displayed book.",
           analysis="Correction on the original exposed expiry after the primary result; preserve old market scores.",
           fees="Normalized baseline and distinct +5/order regenerated fee sensitivity.")

def changed_book(prior,current):
    return (prior.bid,prior.ask)!=(current.bid,current.ask)

def confirmed(tape,start,watches,fee):
    cues=[]
    repeated=0
    for watch in watches.values():
        previous=trough=first=None
        active=False
        for q in tape.events(watch.token,start,END):
            if not q.bid or not q.ask or q.bid[0][1]<LOT:
                previous=trough=first=None
                active=False
                continue
            if previous and q.recv-previous.recv>5:
                previous=trough=first=None
                active=False
            if trough is None or q.bid[0][0]<trough.bid[0][0]:
                trough=q
                active=False
                first=None
            displaced=q.bid[0][0]-trough.bid[0][0]>=2*friction(q,fee)
            if not displaced:
                active=False
                first=None
            elif not active:
                if first is None:
                    first=q
                if q.recv-first.recv>=1 and q.exch>first.exch:
                    if changed_book(first,q):
                        cues.append(candidate(q,trough.recv,"sustained_distinct"))
                        active=True
                        trough=q
                        first=None
                    else:
                        repeated+=1
            previous=q
    return sorted(cues,key=lambda c:(c.clock,c.token,c.packet)),repeated

def main(command):
    resolved=guard("reactive")
    assert resolved["inputs"]==receipt()
    tape,base=Tape(),fee_profile()
    start,watches=ready_pair(tape,base)
    results={}
    counts={}
    fee_configs={"base":base,"fee_stress":replace(base,fixed=base.fixed+500)}
    for stress,fee in fee_configs.items():
        cues,repeated=confirmed(tape,start,watches,fee)
        results[stress]=cues
        counts[stress]={"cues":len(cues),"unchanged_confirmation_observations":repeated}
    settings=SETUP|dict(tariff={k:asdict(v) for k,v in fee_configs.items()},counts=counts,inputs=receipt())
    if command=="freeze":
        freeze("distinct",[Path(__file__),HERE/"test_distinct46.py",HERE/"reactive-freeze.json",
                           HERE/"EN521-Q.json",HERE/"controls-freeze.json"],settings)
        print(counts)
        return
    assert guard("distinct")==settings
    output={f"{how}|{arm}":replay(tape,cues,fee_configs[how],delay)
        for how,cues in results.items() for arm,delay in DELAYS.items()}
    write(HERE/"EN521-distinct-Q.json",output)
    print({k:(v["closed_campaigns"],v["realized_net"]) for k,v in output.items()})

if __name__=="__main__":
    main(sys.argv[1])
