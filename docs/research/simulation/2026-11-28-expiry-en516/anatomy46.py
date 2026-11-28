"""Independent predicates around the unchanged Production pure signal."""
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import math
import sys

from common46 import HERE, PROPOSAL, PRODUCTION, ROUND44, ROUND45, freeze, guard, read, sha, write, production_head
from review46 import isolated_signal

MARKET=("low_efficiency","stretched","no_pullback","no_resume","future_disagrees")

def predicates(bars):
    if len(bars)<12:
        return ("warmup",)
    sequence=bars[-12:]
    times=[datetime.fromisoformat(bar["end"]) for bar in sequence]
    if any(right-left!=timedelta(minutes=1) for left,right in zip(times,times[1:])):
        return ("bar_gap",)
    if times[0].date()!=times[-1].date():
        return ("session_boundary",)
    for bar in sequence:
        for key in ("s","f"):
            values=bar[key]
            if len(values)!=4 or not all(math.isfinite(x) and x>0 for x in values):
                return ("invalid_bar",)
            o,h,l,c=values
            if not l<=min(o,c)<=max(o,c)<=h:
                return ("invalid_bar",)
    if not 780<=times[-1].hour*60+times[-1].minute<900:
        return ("outside_window",)
    closes=[row["s"][3] for row in sequence]
    path=sum(abs(closes[k]-closes[k-1]) for k in range(2,12))
    if path==0:
        return ("no_move",)
    signed=closes[-1]-closes[1]
    direction=1 if signed>0 else -1
    atr=sum(max(sequence[k]["s"][1],closes[k-1])-min(sequence[k]["s"][2],closes[k-1])
            for k in range(1,11))/10
    return tuple(reason for reason,failed in zip(MARKET,(
        abs(signed/path)<.7,
        atr<=0 or abs(closes[-1]-sum(closes[1:11])/10)>4*atr,
        direction*(closes[-2]-closes[-4])>=0,
        direction*(closes[-1]-closes[-2])<=0,
        direction*(sequence[-1]["f"][3]-sequence[-2]["f"][3])<=0),strict=True) if failed)

def e032(tape, signal):
    bars, passed=[], []
    first, joint, marginal=Counter(),Counter(),Counter()
    for i,clock in enumerate(tape.now):
        bars.append(dict(end=clock.isoformat(), s=tape.x[i].tolist(), f=tape.f[i].tolist()))
        if not 780<=tape.minute[i]<900:
            continue
        diag={}
        verdict=signal(bars,diag)
        actual=next(iter(diag["signal"]))
        reasons=predicates(bars)
        assert (reasons[0] if reasons else "passed")==actual
        first[actual]+=1
        if not reasons:
            passed.append([int(tape.minute[i]),int(verdict.direction)])
        else:
            joint["|".join(reasons)]+=1
            if len(reasons)==1 and reasons[0] in MARKET:
                marginal[reasons[0]]+=1
    episodes=[clock for k,clock in enumerate(passed) if k==0 or
              clock!=[passed[k-1][0]+1,passed[k-1][1]]]
    return dict(first=dict(first),joint=dict(joint),additional_if_one_removed=dict(marginal),
                passed=passed,episodes=episodes)

def settings():
    return dict(production_head=production_head(),sources={f:sha(PRODUCTION/"python-engine"/f)
           for f in ("expiry_e02.py","expiry_paper.py","scheduler_setup.py","config.py")},
           p21_raw={index:sha(ROUND44/"_local"/f"economic-orders-{index}-P21.json")
                    for index in ("NIFTY","SENSEX")})

def evaluate():
    import economics45 as E
    from unittest.mock import patch
    from intent44 import market_plans, gate, CAP
    from collections import defaultdict
    signal=isolated_signal()
    original=read(PROPOSAL/"review46.json")
    report={}
    for index,tapes in E.books().items():
        if index not in E.INDICES:
            continue
        e={tape.day:e032(tape,signal) for tape in tapes}
        baseline=original["production_source_diagnostic"][index]
        assert {d:r["first"] for d,r in e.items()}==baseline["per_date"]
        raw=read(ROUND44/"_local"/f"economic-orders-{index}-P21.json")["lanes"]["RAW_UNITS|BASE"]
        control=read(ROUND45/f"economics-{index}.json")["proxy"]["common"]
        config,setting=E.config_rows()["P21"]
        date_rows={arm:{} for arm in E.ARMS}
        for tape,spec,plans in E.period(index,"common"):
            with patch.object(E.ENGINE.L4,"spec_of",lambda _:spec), E.P.scope(tape,setting,config):
                market=market_plans(tape,"P21",setting)
                late_checks=defaultdict(Counter)
                for i,p in market.items():
                    if p["meta"].get("sleeve15")!="LATE":
                        continue
                    for j in E.ENGINE.G.universe(tape,i,p["d"]):
                        late_checks[i]["observed_route_choices"]+=1
                        late_checks[i]["late_proof_pass"]+=int(gate(tape,i,j,p,"P21",0))
            for arm in E.ARMS:
                if not date_rows[arm]:
                    date_rows[arm]={z["day"]:z for z in raw[arm]["PRIMARY"]["rows"]}
                day=date_rows[arm][tape.day]
                date_rows[arm][tape.day]=dict(status=E.outcome(day,tape,market,plans),
                    market_thesis_clocks=[int(tape.minute[i]) for i in market],
                    original_expression_clocks=[int(tape.minute[i]) for i in plans],
                    late_option_futures_proof={str(int(tape.minute[i])):dict(c) for i,c in late_checks.items()},
                    current_legacy_ticket=CAP, trace=day["trace_counts"],refusals=day["refusal_counts"],
                    funded_campaigns=day["campaigns"],orders=len(day["orders"]), unresolved=day["unresolved"])
        for arm in E.ARMS:
            counts=Counter(row["status"] for row in date_rows[arm].values())
            assert counts==control[arm]["waterfall"], (index,arm,counts)
        summary={key:dict(sum((Counter(row[key]) for row in e.values()),Counter()))
                 for key in ("first","joint","additional_if_one_removed")}
        summary["extra_dates_if_one_removed"]={gate:sum(not row["passed"] and gate in
                row["additional_if_one_removed"] for row in e.values()) for gate in MARKET}
        report[index]=dict(e032=e, e032_summary=summary, p21=date_rows,
            p21_counts={arm:dict(Counter(z["status"] for z in date_rows[arm].values())) for arm in E.ARMS})
    return report

if __name__=="__main__":
    if sys.argv[1]=="freeze":
        freeze("anatomy",[Path(__file__),PROPOSAL/"review46.py",PROPOSAL/"review46.json",
            ROUND45/"economics45.py",ROUND45/"economics-NIFTY.json",ROUND45/"economics-SENSEX.json",
            ROUND44/"intent44.py"],settings())
    else:
        assert guard("anatomy")==settings()
        result=evaluate()
        write(HERE/"anatomy46.json",result)
        print({key:dict(p21=r["p21_counts"], e032=r["e032_summary"]["first"],
                      new_dates=r["e032_summary"]["extra_dates_if_one_removed"]) for key,r in result.items()})
