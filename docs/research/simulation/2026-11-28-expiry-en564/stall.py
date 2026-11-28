"""EN571 funded-position action census and matched/whole-book overlays."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import replace
import json

from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import (
    BarRules, FilledBarPosition, marked_sale, matched_bar_purchase, simulate)
from docs.research.simulation.expiry_replay.bars import BarTape, BarView
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

from roster import HERE, LOCAL, eligible
from study import SCENARIOS, ENGINE, observations, phase_marks
from summarize import records, summarize

MODES = ("STALL", "PAID_STALL")


def factory(episode_k, paid_only):
    def filled(view, position):
        sign = position.intent.direction
        extreme = improved_at = None
        entry_bar = view.latest(view.spot,1)
        if entry_bar is not None and view.clock-entry_bar.end<=5:
            extreme, improved_at = sign*entry_bar.close, position.entered

        def decision(view, sale):
            nonlocal extreme, improved_at
            spot = view.latest(view.spot,1)
            if spot is None or view.clock-spot.end>5:
                return None
            price, stamp = sign*spot.close, spot.end+1
            if extreme is None or price>extreme:
                extreme, improved_at = price, stamp
                return None
            option = view.latest(position.intent.token,1)
            if (option is None or view.clock-option.end>5 or sale is None
                    or view.clock-improved_at<60 or extreme-price<episode_k[position.intent.anchor]):
                return None
            if paid_only and sale<=position.cost:
                return None
            return "PAID_STALL" if paid_only else "STALL"
        return decision
    return filled


def sources(tape,row,mode):
    sig, eps, _ = observations(tape,row,mode,"F",("return",))
    cues = {o["clock"]:o["intent"] for o in sig["return"]}
    threshold = {clock:e["k"] for clock,e in eps["afternoon"].items()}
    return cues, threshold


def count():
    ref = records("F")
    cov = read(HERE/"coverage.json")
    daily = {}
    for key,row,spec in eligible():
        if key not in ref:
            continue
        tape = BarTape(spec)
        rules = BarRules(1,1)
        mode = cov["selected_mode"][row["index"]]
        candidates, threshold = sources(tape,row,mode)
        day = daily[key] = {name:{} for name in MODES}
        for lane in ("0.25s/1tick/0paise","3s/1tick/0paise"):
            base = ref[key][f"return|{lane}"]
            buy = {o["key"]:o for o in base["orders"] if o["side"]=="BUY"}
            for r in base["trace"]:
                fill = buy.get(r["key"])
                if not fill:
                    continue
                intent = candidates[fill["decision"]]
                pos = FilledBarPosition(intent,fill["proxy_open"],fill["units"],fill["premium"],fill["fees"])
                for name in MODES:
                    cb = factory(threshold,name=="PAID_STALL")(BarView(tape,pos.entered,1,True),pos)
                    for t in range(pos.entered+1,int(r["exit"]["decided"])):
                        view=BarView(tape,t,1,True)
                        valued=marked_sale(view,intent.token,pos.units,spec.tariff,rules)
                        if cb(view,valued):
                            day[name].setdefault(lane,[]).append([intent.anchor,t,pos.entered,
                                                                fill["decision"],r["exit"]["decided"]])
                            break
    support={}
    for index in ("NIFTY","SENSEX"):
        support[index]={}
        for name in MODES:
            dates=[(d,v[name]) for d,v in daily.items() if d.startswith(index+"-") and v[name]]
            unique={(d,a[0]) for d,p in dates for pairs in p.values() for a in pairs}
            support[index][name]=dict(dates=len(dates),episodes=len(unique),
                                     stage="READY" if len(dates)>=3 and len(unique)>=10 else "UNDERPOWERED")
    return dict(daily=daily,support=support)


def freeze():
    paths = [HERE/f for f in ("stall.py","study.py","summarize.py","retest.py","roster.py",
                             "session-index.json","roster.json","coverage.json","counts-571.json",
                             "ledgers-F.json","freeze-F.json")]
    paths.extend(ENGINE.glob("*.py"))
    return dict(files={p.relative_to(HERE.parent).as_posix():digest(p) for p in paths},
                scenarios=list(SCENARIOS), reference="Frozen F session books")


def execute():
    f=HERE/"freeze-571.json"
    committed(f)
    if read(f)!=freeze():
        raise ValueError("EN571 frozen artifacts changed")
    ref = records("F")
    old_manifest=read(HERE/"ledgers-F.json")["files"]
    for key, sha in old_manifest.items():
        if digest(LOCAL/f"books-F/{key}.json") != sha:
            raise ValueError("Reference bytes changed")
    cov=read(HERE/"coverage.json")
    gate=read(HERE/"counts-571.json")
    dest=LOCAL/"books-571"
    dest.mkdir(exist_ok=True)
    for key,row,spec in eligible():
        if key not in ref:
            continue
        names=[n for n in MODES if gate["support"][row["index"]][n]["stage"]=="READY"]
        if not names:
            continue
        tape=BarTape(spec)
        output={}
        for extra in (0,500):
            tape.spec=replace(spec,tariff=replace(spec.tariff,fixed=spec.tariff.fixed+extra))
            cues,threshold=sources(tape,row,cov["selected_mode"][row["index"]])
            for case,(delay,ticks,stress) in SCENARIOS.items():
                if stress!=extra:
                    continue
                settings,rules=Settings(delay),BarRules(1,ticks)
                original=ref[key][f"return|{case}"]
                buy={x["key"]:x for x in original["orders"] if x["side"]=="BUY"}
                for n in names:
                    exit_factory=factory(threshold,n=="PAID_STALL")
                    matched=[]
                    for attempt in original["trace"]:
                        if attempt["key"] not in buy:
                            continue
                        b=buy[attempt["key"]]
                        arm=matched_bar_purchase(tape,settings,rules,b["decision"],cues[b["decision"]],
                                                 b,filled_exit_policy=exit_factory)
                        audit_bars(tape,settings,rules,arm)
                        matched.append(dict(reference_key=attempt["key"],model=arm))
                    whole=simulate(tape,settings,rules,lambda view:cues.get(view.clock),
                                   period=1,filled_exit_policy=exit_factory)
                    audit_bars(tape,settings,rules,whole)
                    whole.update(phase_marks(tape,whole,rules))
                    output[f"{n}|{case}"]=dict(whole=whole,matched=matched)
        write_new(dest/f"{key}.json",dict(freeze=digest(f),books=output))


def report():
    ref=records("F")
    path=LOCAL/"books-571"
    gate=read(HERE/"counts-571.json")
    out, digest_rows = defaultdict(dict), {}
    groups=defaultdict(dict)
    expected = {key for key in ref if any(r["stage"]=="READY"
                for r in gate["support"][key.split("-")[0]].values())}
    actual = {p.stem for p in path.glob("*.json")}
    if expected != actual:
        raise ValueError("Missing EXIT experiment ledger")
    for key in expected:
        p=path/f"{key}.json"
        digest_rows[key]=digest(p)
        payload=read(p)
        if payload["freeze"]!=digest(HERE/"freeze-571.json"):
            raise ValueError("Bad score identity")
        for cell,value in payload["books"].items():
            groups[(key.split("-")[0],cell)][key]=value
    for (index,cell), rows in groups.items():
        base_cell="return|"+cell.split("|")[1]
        by_day=Counter()
        matched=changed=unknown=0
        for day,row in rows.items():
            control=ref[day][base_cell]
            original=defaultdict(list)
            for order in control["orders"]:
                original[order["key"]].append(order)
            for x in row["matched"]:
                matched+=1
                fills=original[x["reference_key"]]
                model=x["model"]
                if len(fills)!=2 or len(model["orders"])!=2:
                    unknown+=1
                    continue
                old=(fills[1]["premium"]-fills[0]["premium"]
                     -fills[0]["fees"]-fills[1]["fees"])
                by_day[day]+=model["realized_net"]-old
                changed+=model["orders"][1]["proxy_open"]!=fills[1]["proxy_open"]
        net=sum(by_day.values())
        totals=summarize({d:v["whole"] for d,v in rows.items()})
        totals.update(matched=matched, changed=changed, matched_unknown=unknown, matched_delta=net,
                      matched_day_delta=dict(by_day), whole_delta=totals["realized"]-
                      sum(ref[d][base_cell]["realized_net"] for d in rows))
        out[index][cell]=totals
    write_new(HERE/"EN571-results.json",dict(family="EN571",batch="H",support=gate["support"],
              results=dict(out),ledgers=digest_rows,fidelity="TRADE_BAR_PROXY"))
    print({i:{n:(v["matched_delta"]/100,v["whole_delta"]/100,v["matched"],v["changed"]) for n,v in r.items()
              if n.endswith("/1tick/0paise")} for i,r in out.items()})


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("count","freeze","score","report"))
    stage=p.parse_args().stage
    if stage=="count":
        data=count()
        write_new(HERE/"counts-571.json",data)
        print(data["support"])
    elif stage=="freeze":
        write_new(HERE/"freeze-571.json",freeze())
    elif stage=="score":
        execute()
    else:
        report()
