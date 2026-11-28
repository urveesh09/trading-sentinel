"""Independent fill arithmetic, packet witnesses and delivery integrity."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path
import sys

from common46 import HERE, AMENDMENT, ROUND45, git, guard, read, sha, write, production_head
from quotes46 import Tape, LOT, LAST, receipt
from dispatch46 import Fee
from test_capital39 import oracle

Q=("EN517","EN518","EN519","EN520","EN521","EN523","EN537","EN548")

def fee_independent(premium,rate,fixed):
    return fixed+int((Decimal(premium)*Decimal(str(rate))).quantize(Decimal(1),rounding=ROUND_HALF_EVEN))

def audit_q(tape,profile,row):
    cash=row["opening"]
    counts=Counter()
    consumed=set()
    directions={}
    costs={}
    trace={entry["key"]:entry for entry in row["trace"]}
    for o in row["orders"]:
        token,qid=o["token"],o["packet"]
        q=tape.row(token,qid)
        assert q is not None and 0<=o["recv"]-o["exch"]<=2
        assert q.recv==o["recv"] and q.exch==o["exch"]
        assert (token,qid,o["side"]) not in consumed
        consumed.add((token,qid,o["side"]))
        assert o["decision"]<q.recv<=LAST and o["decision"]<o["arrival"]<=q.recv
        buying=o["side"]=="BUY"
        levels=dict(q.ask if buying else q.bid)
        premium=sum(p*u for p,u in o["levels"])
        assert o["premium"]==premium and o["units"]>0 and o["units"]%LOT==0
        assert o["units"]==sum(u for _,u in o["levels"])
        assert all(0<u<=levels[p] for p,u in o["levels"])
        rate=profile.buy_rate if buying else profile.sell_rate
        fees=fee_independent(premium,rate,profile.fixed)
        assert fees==o["fees"]
        key=o["key"]
        intent=trace[key]
        if buying:
            assert o["recv"]<=intent["ttl"] and o["decision"]==intent["decision"]
            assert all(p<=intent["limit"] for p,_ in o["levels"])
            assert q.packet>intent["cue"]["packet"] and o["token"]==intent["cue"]["token"]
            assert intent["lots"]*LOT==o["units"]
            directions[key]=token
            costs[key]=premium+fees
            counts[key]+=o["units"]
            cash-=premium+fees
        else:
            assert counts[key]>=o["units"] and token==directions[key]
            assert intent["exit"]["decided"]==o["decision"] and intent["exit"]["reason"]==o["reason"]
            counts[key]-=o["units"]
            costs[key]+=-(premium-fees)
            cash+=premium-fees
        assert cash==o["cash"] and 0<=o["risk"]<=row["risk_peak"]<=1_000_000
    net=-sum(v for k,v in costs.items() if not counts[k])
    assert net==row["realized_net"]
    assert sum(counts.values())==LOT*row["open_lots"]
    assert cash==row["cash"]==row["opening"]+row["confirmed_cash_delta"]
    assert cash-row["opening"]==row["gross_premium_flow"]-row["total_fees"]
    snap=row["journal"]
    if snap["journal"]:
        recon=oracle(snap["config"],snap["journal"])
        assert tuple(recon[:4])==(cash,row["final_risk"]["free"],row["final_risk"]["used"],row["final_risk"]["loss"])
    return len(row["orders"])

def audit_lifetime(tape,profile,paths):
    witnesses=0
    for episodes in paths.values():
        for episode in episodes:
            for arm in episode["arms"].values():
                if arm["status"]!="LATER_BID":
                    continue
                src,at=tape.row(episode["token"],arm["buy_packet"]),arm["buy_recv"]
                assert src.recv==at>episode["clock"] and sum(u for p,u in src.ask if p<=arm["price_ceiling"])>=LOT
                def one_lot(levels):
                    left=LOT
                    gross=0
                    for price,units in levels:
                        used=min(left,units)
                        gross+=price*used
                        left-=used
                        if not left:
                            return gross
                    raise ValueError("Incomplete lot")
                buy=one_lot(src.ask)
                result,stamp,packet=arm["hindsight_best"]
                dst=tape.row(episode["token"],packet)
                assert dst.recv==stamp and at+.25<=stamp<=min(episode["clock"]+480,LAST)
                sell=one_lot(dst.bid)
                assert result==sell-buy-fee_independent(buy,profile.buy_rate,profile.fixed)-fee_independent(sell,profile.sell_rate,profile.fixed)
                witnesses+=1
    return witnesses

def verify_quotes():
    config=guard("reactive")
    assert config["inputs"]==receipt()
    fee=Fee(**config["tariff"])
    tape=Tape()
    output={}
    for family in Q:
        result=read(HERE/f"{family}-Q.json")
        if family=="EN520":
            output[family]=audit_lifetime(tape,fee,result)
        else:
            output[family]=sum(audit_q(tape,fee,row) for row in result.values())
    controls=guard("controls")
    stress=Fee(fee.fixed+controls["fixed_fee_extra_paise"],fee.buy_rate,fee.sell_rate)
    output["retro_controls"]=sum(audit_q(tape,stress if k.startswith("fee_stress_") else fee,row)
        for k,row in read(HERE/"controls46.json").items())
    distinct=guard("distinct")
    assert distinct["inputs"]==receipt()
    output["EN521_distinct"]=sum(audit_q(tape,Fee(**distinct["tariff"][k.split("|")[0]]),row)
        for k,row in read(HERE/"EN521-distinct-Q.json").items())
    assert guard("expression")["inputs"]==receipt()
    return output

def verify_second_exit():
    setup=guard("second-exit")
    from second_exit46 import data
    digest,orders,rows=data()
    assert digest==setup["input_sha256"] and len(rows)==setup["observed_rows"]
    by_time={row[0]:row for row in rows}
    tariff=Fee(**guard("reactive")["tariff"])
    accepted=read(HERE/"EN550-S.json")
    checked=0
    for key,r in accepted.items():
        arm,basis,_=key.split("|")
        assert r["entry"]==orders[arm]
        o=r["exit"]
        if o is None:
            assert r["unresolved"] and r["net"] is None
            continue
        q=by_time[o["interval_start"]]
        assert r["entry_known"]<r["decision"]<o["interval_start"]<o["recognized"]<=LAST
        assert o["units"]==orders[arm]["units"]<=o["capacity"]==int(q[-1]*.2*(LOT if basis=="raw_lots" else 1))
        assert o["gross"]==o["units"]*o["price_paise"] and o["price_paise"]%5==0
        assert o["fees"]==fee_independent(o["gross"],tariff.sell_rate,tariff.fixed)
        assert r["net"]==o["gross"]-o["fees"]-orders[arm]["premium"]-orders[arm]["fees"]
        checked+=1
    return checked

def verify_budget():
    guard("budget-v3")
    from economics45 import period, cash_check
    results={}
    for index in ("NIFTY","SENSEX"):
        specs={t.day:sp for t,sp,_ in period(index,"common")}
        summary=read(HERE/f"budget-{index}-summary.json")
        path=HERE/"_local"/f"budget-{index}.json"
        assert summary["raw_sha256"]==sha(path)
        raw=read(path)
        orders=0
        for arm,profiles in raw.items():
            for profile,data in profiles.items():
                cash=3_000_000
                pnl=sweep=0
                for r in data["rows"]:
                    assert cash==r["opening"]
                    orders+=cash_check(r,specs[r["day"]].lot,specs[r["day"]],r["budget"])
                    j=r["journal"]
                    if j["journal"]:
                        assert oracle(j["config"],j["journal"])[0]==r["cash"]
                    pnl+=r["net"]
                    sweep=max(sweep,pnl//2)
                    cash=3_000_000+pnl-sweep
                assert data["summary"]==summary["results"][arm][profile]
                assert (pnl,cash,sweep)==tuple(data["summary"][k] for k in ("net","ending_retained","sweep"))
        results[index]=orders
    return results

def verification():
    assert production_head()==guard("anatomy")["production_head"]
    guard("seconds")
    return dict(Q_packet_or_lifetime_witnesses=verify_quotes(),M_order_records=verify_budget(), S_bound_witnesses=verify_second_exit())

if __name__=="__main__":
    command=sys.argv[1]
    if command=="quote":
        print(verify_quotes())
    elif command=="verify":
        result=verification()
        assert result==read(HERE/"verification46.json")
        print(result)
    elif command=="record":
        result=verification()
        write(HERE/"verification46.json",result)
        print(result)
    else:
        raise ValueError(command)
