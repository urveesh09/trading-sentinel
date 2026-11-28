"""Independent retest prefix, actual entry depth, and old P21 buy joins."""
from collections import Counter
from math import isfinite
import sys

from study49 import HERE, ROUND45, DELAYS, fees, read, write
from quotes46 import Tape, LOT
from compare49 import campaigns, monetary_identity

def prefix(tape, end, length):
    raw=tape.raw[tape.spot]
    times=raw["recv"]
    bars=[]
    for close in range(end-(length-1)*60,end+1,60):
        a,b=times.searchsorted([close-60,close])
        batch=[(float(times[i]),float(raw["ltp"][i])) for i in range(a,b)
               if raw["valid"][i] and isfinite(raw["ltp"][i]) and raw["ltp"][i]>0]
        assert len(batch)>=2
        stamps=[close-60,*[x[0] for x in batch],close]
        assert max(y-x for x,y in zip(stamps,stamps[1:]))<=5
        prices=[x[1] for x in batch]
        bars.append((max(prices),min(prices),prices[-1]))
    return bars

def entry_witnesses():
    tape=Tape()
    results=Counter()
    rows=read(HERE/"EN527-Q.json")
    for label,row in rows.items():
        arm,profile,scenario,stress=label.split("|")
        if arm not in ("break","retest","retest_bid"):
            continue
        delay=DELAYS[scenario]
        charges=fees()[stress]
        buys={x["key"]:x for x in row["orders"] if x["side"]=="BUY"}
        for z in row["trace"]:
            _,direction,start,packet,selected=z["episode"].split(":")
            side,now,ix,token=map(int,(direction,start,packet,selected))
            assert token==z["cue"]["token"] and side==z["side"]
            assert tape.options[token]["type"]==("CE" if side==1 else "PE")
            prev=prefix(tape,now,11)
            barrier=max(r[0] for r in prev[-5:]) if side==1 else min(r[1] for r in prev[-5:])
            atr=sum(max(hi,prior[-1])-min(lo,prior[-1])
                    for prior,(hi,lo,_) in zip(prev,prev[1:]))/10
            cross=tape.row(tape.spot,ix)
            assert now<=cross.recv<now+60 and cross.recv==z["cross"]
            assert side*(cross.trade-barrier)>max(.05,.25*atr)
            opening_quote=tape.at(token,cross.recv)
            assert z["limit"]==((opening_quote.ask[0][0]*101//100)//5)*5
            before=tape.at(token,now,strict=True)
            assert before and before.recv<cross.recv
            retest=None
            for y in tape.events(tape.spot,cross.recv+1e-9,min(cross.recv+120,54000)):
                if y.exch>cross.exch and y.trade!=cross.trade and side*(y.trade-barrier)<=0:
                    retest=y
                    break
            if arm=="break":
                assert z["decision"]==cross.recv and z["boundary"]==barrier
            elif arm=="retest":
                assert retest and z["decision"]==retest.recv and z["boundary"]==retest.trade
            else:
                assert retest and retest.recv<z["decision"]<cross.recv+120
                prior=tape.at(token,retest.recv)
                assert prior and prior.bid and prior.ask
                bid,ask=opening_quote.bid[0][0],opening_quote.ask[0][0]
                friction=ask-bid+(charges.all(ask*LOT,True)+charges.all(bid*LOT,False)+LOT-1)//LOT
                floor=bid-friction
                assert prior.bid[0][0]>=floor
                old=prior.bid[0][0]
                confirmation=None
                for q in tape.events(token,retest.recv+1e-9,min(cross.recv+120,54000)):
                    if not q.bid or not q.ask or q.exch<=opening_quote.exch or tape.at(tape.spot,q.recv) is None:
                        continue
                    new=q.bid[0][0]
                    assert new>=floor
                    if new>old:
                        confirmation=q
                        break
                    old=new
                assert confirmation and confirmation.recv==z["decision"]
            first=None
            for q in tape.events(token,z["decision"]+delay,z["decision"]+delay+2+1e-9):
                if q.packet<=z["cue"]["packet"]:
                    continue
                remaining=z["lots"]*LOT
                for p,n in q.ask:
                    if p<=z["limit"]:
                        remaining-=n
                if remaining<=0:
                    first=q
                    break
            # The market spends each received packet at most once. Older fills
            # can only matter on identical prices and quantities, not just a
            # repeated best price. This assertion checks the first visible
            # eligible book on the actual frozen sample.
            if first is not None:
                assert z["key"] in buys and buys[z["key"]]["packet"]==first.packet
            else:
                assert z["key"] not in buys
            results[arm]+=1
    return dict(results)

def p21():
    new=read(HERE/"EN536-Q.json")
    archive=read(ROUND45/"same-ceiling45.json")
    out={}
    for scenario in DELAYS:
        old=archive[scenario]["SOURCE_LIMIT"]
        p=next(o for o in old["packet_fills"] if o["side"]=="BUY")
        ledger=next(o for o in old["orders"] if o["side"]=="BUY")
        row=new[f"P21|one|{scenario}|base"]["paired"]["c0"][0]
        n=next(o for o in row["orders"] if o["side"]=="BUY")
        assert (p["token"],p["packet"],p["recv"],ledger["premium"],ledger["fees"])==(
            n["token"],n["packet"],n["recv"],n["premium"],n["fees"])
        assert p["lots"]*LOT==n["units"]
        out[scenario]={"buy_packet":n["packet"],"buy_premium":n["premium"],
                       "native_net":old["net_paise"],"c0_net":row["realized_net"]}
    return out

def aliases():
    out={}
    for family,left,right in (("EN529","bid","spread"),("EN538","trail_friction","noise"),
                               ("EN542","whole","sliced"),("EN542","whole","early"),
                               ("EN542","whole","incremental")):
        seen=different=0
        for node in read(HERE/f"{family}-Q.json").values():
            group=node.get("paired",node.get("arms",{}))
            if not group:
                continue
            for a,b in zip(group[left],group[right],strict=True):
                if a is None or b is None:
                    continue
                seen+=1
                different+=monetary_identity(a)!=monetary_identity(b)
        out[f"{family}:{left}:{right}"]={"paired":seen,"different":different}
    return out

if __name__=="__main__":
    out=dict(retest_entry_witnesses=entry_witnesses(),p21_matched_control=p21(),alias=aliases())
    if "--save" in sys.argv:
        write(HERE/"witness.json",out)
    print(out)
