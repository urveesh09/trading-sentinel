"""Point-in-time received alternative contracts at the unchanged P21 cue."""
from dataclasses import asdict
from pathlib import Path
import sys

from common46 import HERE,freeze,guard,read,write
from quotes46 import Tape,ceiling,receipt
from reactive46 import DELAYS,fee_profile,p21
from dispatch46 import Cue,replay

SETUP=dict(policy="Same P21 causal source clock and direction. Original ceiling retained for original OTM. Nearest affordable observed ATM and nearest in-money contract use one-percent later-fill ceilings.",
           arms=["one_lot","full_remaining"], cash=3_000_000, loss=1_000_000,
           management="C0 both contract and quantity comparisons; archived P21 separate from C0",
           fidelity="Single exposed Q expiry, all 82 registered options checked for eligible side quote, no attested commissions or live fills.",
           tie_rule="Nearest among fresh same-expiry quotes capable of one lot at the decision ceiling. Ties by token.",
           quantities="Full funding is a separate comparison. Between-route equal exposure beyond equal lots is unavailable when contract prices differ.")

def prepare():
    tape,fee=Tape(),fee_profile()
    base,=p21(tape)
    right=tape.options[base.token]["type"]
    spot=tape.at(tape.spot,base.clock)
    assert spot is not None
    direction=1 if right=="CE" else -1
    records={"original":asdict(base)}
    for route in ("ATM","ITM"):
        q=tape.choose(direction,base.clock,spot.trade,1_000_000,fee,route)
        records[route.lower()]=None if q is None else asdict(
            Cue(q.token,base.clock,q.packet,base.clock,route,ceiling(q)))
    stats={}
    for k,v in records.items():
        if v is None:
            stats[k]=dict(status="UNAVAILABLE")
            continue
        token,limit=v["token"],v["limit"]
        q=tape.at(token,base.clock)
        stats[k]=dict(status="ELIGIBLE",token=token,strike=tape.options[token]["strike"],
            ask=q.ask[0][0],decision_recv=q.recv,available_units=sum(n for p,n in q.ask if p<=limit),
            right=right,one_lot_reserve=fee.reserve(limit),
            above_old_ticket=fee.reserve(limit)>250_000)
    return tape,fee,records,stats

def main(command):
    tape,fee,cues,stats=prepare()
    settings=SETUP|dict(inputs=receipt(),tariff=asdict(fee),counts=stats)
    if command=="freeze":
        freeze("expression",[Path(__file__),HERE/"reactive-freeze.json",HERE/"EN517-Q.json"],settings)
        print(stats)
        return
    assert guard("expression")==settings
    result={f"{name}|{profile}|{arm}":replay(tape,[Cue(**cue)],fee,delay,profile=profile)
            for name,cue in cues.items() if cue is not None
            for profile in ("one","maximum") for arm,delay in DELAYS.items()}
    write(HERE/"EN548-Q.json",result)
    print({k:(v["closed_campaigns"],v["realized_net"],v["risk_peak"]) for k,v in result.items()})

if __name__=="__main__":
    main(sys.argv[1])
