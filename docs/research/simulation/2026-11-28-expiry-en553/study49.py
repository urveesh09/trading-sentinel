"""Preflight, frozen offline scoring and immutable research receipts."""
from collections import Counter
from dataclasses import asdict, replace
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("2026-11-28-expiry-en516")
PROPOSAL = HERE.with_name("2026-11-28-expiry-next-ten")
sys.path.insert(0,str(PRIOR))
from common46 import ROOT, ROUND45, git, oid, read, write
from quotes46 import DATE, LOT, Tape, receipt
from reactive46 import DELAYS, fee_profile, p21
from dispatch46 import replay as legacy_replay
from sources49 import Thesis, fixed, rolling, structural, warmup, ROOM
from book49 import replay, paired, size

SOURCES = ("EN553","EN522","EN524","EN525","EN527")
EXITS = {
    "EN529":("c0","ltp","bid","spread"),
    "EN536":("c0","midpoint"),
    "EN538":("trail_native","trail_friction","noise"),
    "EN541":("c0","boundary","boundary_confirm"),
}
FEES = ("base","extra_fee")
PROFILES = ("one","full")
OPTIONS = {
    "date":DATE, "opening_paise":3_000_000, "session_risk_paise":1_000_000,
    "lot_units":LOT, "arrival_seconds":DELAYS, "size_profiles":list(PROFILES),
    "families":list(SOURCES), "extra_fixed_paise":500, "exposed":True,
    "locked_thesis":"EN525 rejection for midpoint factorial; EN524 fade/reentry for boundary",
    "position":"FIFO confirmed principal; profits quarantined; 50 percent sweep when flat",
}
KEYS = ("token","packet","decision","units","premium","fees")

def fees():
    base = fee_profile()
    return {"base":base,"extra_fee":replace(base,fixed=base.fixed+500)}

def sources(family,tape,fee,stats):
    if family=="EN553":
        old,repeated = fixed(tape,fee)
        stats["old_repeated_confirmations"] = repeated
        return {"fixed":old, "pair":lambda ready:rolling(tape,fee,1,ready,stats),
                "six":lambda ready:rolling(tape,fee,3,ready,stats)}
    return structural(tape,fee,family,stats)

def reference(tape):
    return [Thesis(x,f"P21:{x.clock}",1 if tape.options[x.token]["type"]=="CE" else -1)
            for x in p21(tape)]

def counts(tape):
    out = {}
    fee = fee_profile()
    for family in SOURCES:
        stats = Counter()
        arms = sources(family,tape,fee,stats)
        rows = {}
        for arm, seq in arms.items():
            events = list(seq(lambda _:ROOM)) if callable(seq) else seq
            records = []
            for t in events:
                c = t.cue
                q = tape.at(c.token,c.clock)
                n = size(q,c.limit,fee,ROOM,"full")
                k = sum(1 for r in tape.events(c.token,c.clock+.25,c.clock+2.25+1e-9)
                        if sum(x for p,x in r.ask if p<=c.limit)>=LOT)
                records.append([t.episode,c.token,c.clock,c.anchor,c.limit,n,k,t.opposite is not None])
            rows[arm] = dict(events=len(events),distinct_tokens=len({t.cue.token for t in events}),
                             possible_one_lot_arrival=sum(r[-2]>0 for r in records),witnesses=records)
        out[family] = dict(stats=dict(stats),arms=rows)
    opening = [k for k in range(556,571) if k in tape.completed_bars(tape.spot)]
    out["opening"]=dict(completed_minutes=opening,needed=15,
                        ready=warmup(tape,570*60,15) is not None)
    return out

def source_books(family,tape,tariff,stress,opposites=True):
    stats = Counter()
    options = sources(family,tape,tariff,stats)
    rows, cohorts = {}, {}
    for arm, seq in options.items():
        # A missing causal mechanism is reported by preflight, not a money cell.
        if isinstance(seq,list) and not seq:
            continue
        if opposites and family!="EN553":
            other = [replace(t,cue=t.opposite,side=-t.side,boundary=None,midpoint=None)
                     for t in seq if t.opposite is not None]
        else:
            other=[]
        lanes = [(arm,seq)] + ([(arm+"_opposite",other)] if other else [])
        for name, stream in lanes:
            for profile in PROFILES:
                for delay_name, delay in DELAYS.items():
                    key = f"{name}|{profile}|{delay_name}|{stress}"
                    result, bought = replay(tape,stream,tariff,delay,profile,family=family)
                    rows[key] = result
                    cohorts[key] = bought
    return rows,cohorts

def archive_check(tape):
    tariff = fee_profile()
    old,_ = fixed(tape,tariff)
    expected = read(PRIOR/"EN521-distinct-Q.json")
    for k,delay in DELAYS.items():
        got = legacy_replay(tape,[t.cue for t in old],tariff,delay)
        if got!=expected["base|"+k]:
            import json
            assert json.loads(json.dumps(got))==expected["base|"+k]
    return dict(legacy_retained=True,raw_cues=len(old))

def source_run(family,tape):
    out={}
    for stress,fee in fees().items():
        books,_=source_books(family,tape,fee,stress)
        out.update(books)
    return out

def groups(family,tape,fee,stress):
    """Held cohorts fixed by source/arm, never selected by payoff."""
    if family=="EN536":
        keys=[("EN525","reject")]
    elif family=="EN541":
        keys=[("EN524","reentry"),("EN525","reject"),("EN527","retest"),("EN522","accepted")]
    else:
        keys=[("EN553","six"),("EN525","reject")]
    for profile in PROFILES:
        for scenario,delay in DELAYS.items():
            label=f"{profile}|{scenario}|{stress}"
            if family!="EN541":
                ref=reference(tape)
                _, bought=replay(tape,ref,fee,delay,profile)
                yield "P21",label,delay,ref,bought
            for source,arm in keys:
                choices=sources(source,tape,fee,Counter())[arm]
                _,bought=replay(tape,choices,fee,delay,profile,family=source)
                yield source,label,delay,choices,bought

def entry_id(order):
    return tuple(order[k] for k in KEYS)

def exits(family,tape,activate):
    out={}
    for stress,fee in fees().items():
        for source,label,delay,seq,bought in groups(family,tape,fee,stress):
            profile=label.split("|")[0]
            modes=EXITS[family]
            if family=="EN536" and source=="P21":
                modes=("c0",)
            source_name=source if source=="EN522" else ""
            if not bought:
                continue
            decisions={mode:[paired(tape,t,fee,delay,mode,False)["exit"] for t in bought] for mode in modes}
            base=modes[0]
            funded = [[t["thesis"].episode,t["fill"][0].packet,t["lots"]] for t in bought]
            info=dict(decisions=decisions,funded=funded)
            distinct = any((d["decided"],d["reason"])!=(a["decided"],a["reason"])
                           for mode in modes[1:] for a,d in zip(decisions[base],decisions[mode],strict=True)
                           if d["decided"] is not None)
            key=f"{source}|{label}"
            if activate:
                out[key]=info
                continue
            if not distinct:
                if family=="EN536" and source=="P21":
                    out[key]=info | {"state":"C0_CONTROL_ARCHIVED_NATIVE_COMPARATOR_SEPARATE",
                                    "paired":{"c0":[paired(tape,t,fee,delay,"c0") for t in bought]},
                                    "full":{}}
                    continue
                out[key]=info | {"state":"NO_DISTINCT_SUPPORTED_EXIT"}
                continue
            paired_books={mode:[paired(tape,t,fee,delay,mode) if decision["decided"] is not None else None
                                for t,decision in zip(bought,decisions[mode],strict=True)] for mode in modes}
            full={}
            for mode in modes:
                if any(r["decided"] is None for r in decisions[mode]):
                    continue
                # EN538 is a fixed-purchase study. No P21-native claim for a changed clock.
                if family=="EN538":
                    continue
                full[mode],_=replay(tape,seq,fee,delay,profile,policy=mode,family=source_name)
            out[key]=info | {"paired":paired_books,"full":full}
    return out

def liquidation(tape,activate):
    out={}
    for stress,fee in fees().items():
        for source,label,delay,seq,bought in groups("EN542",tape,fee,stress):
            if label.startswith("one|") or not bought:
                continue
            results,full={},{}
            for arm,kwargs in {
                "whole":{},"sliced":{"slicing":True},"early":{"slicing":True,"earlier":True},
                "incremental":{"slicing":True,"incremental":True},
            }.items():
                if activate:
                    continue
                results[arm]=[replay(tape,[],fee,delay,"full",purchases=[x],**kwargs)[0] for x in bought]
                full[arm]=replay(tape,seq,fee,delay,"full",**kwargs)[0]
            out[f"{source}|{label}"]=dict(
                cohort=[[t["thesis"].episode,t["fill"][0].packet,t["lots"]] for t in bought],arms=results,full=full)
    return out

def files():
    return [HERE/name for name in ("PLAN.md","RULES.md","sources49.py","book49.py","study49.py","test49.py","audit49.py")] + [
        PROPOSAL/name for name in ("PROPOSAL48-v2.json","FAMILIES48.md","PROTOCOL48.md")]

def freeze(stage,settings,extra):
    refs = files()+extra
    old = read(PRIOR/"reactive-freeze.json")["dependencies"] | read(PRIOR/"distinct-freeze.json")["dependencies"]
    for file in (PRIOR/"delivery46.json",PRIOR/"quotes46.py",PRIOR/"verify46.py",
                 ROOT/"docs/research/simulation/2026-11-26-expiry-en421/capital39.py",
                 ROOT/"docs/research/simulation/2026-11-26-expiry-en421/test_capital39.py",
                 ROUND45/"feasibility45.json",ROUND45/"same-ceiling45.json"):
        old[file.relative_to(ROOT).as_posix()]=oid(file)
    for file in refs:
        old[file.relative_to(ROOT).as_posix()]=oid(file)
    write(HERE/f"{stage}-freeze.json",dict(proposal="12922aa4",python=sys.version,files=old,settings=settings))

def guard(stage,settings):
    path=HERE/f"{stage}-freeze.json"
    frozen=read(path)
    names=frozen["files"] | {path.relative_to(ROOT).as_posix():oid(path)}
    for name, expected in names.items():
        if oid(ROOT/name)!=expected or git("rev-parse",f"HEAD:{name}").decode().strip()!=expected:
            raise ValueError(f"Changed or uncommitted frozen input {name}")
    if frozen["python"]!=sys.version or frozen["settings"]!=settings:
        raise ValueError("Environment or input identity differs")

def main(command,family=None):
    settings=OPTIONS | dict(inputs=receipt(),tariff={k:asdict(v) for k,v in fees().items()})
    if command=="score" and family in SOURCES:
        guard("entry",settings)
    if command in ("activate","freeze-exit"):
        guard("entry",settings)
    if command=="score" and family not in SOURCES:
        guard("exit",settings)
    tape = Tape()
    if command=="freeze-entry":
        out=counts(tape)
        write(HERE/"preflight.json",out)
        freeze("entry",settings,[HERE/"preflight.json"])
        print({k:{a:(r["events"],r["distinct_tokens"],r["possible_one_lot_arrival"])
                  for a,r in v["arms"].items()} if "arms" in v else v for k,v in out.items()})
        return
    if command=="activate":
        act={f:exits(f,tape,True) for f in EXITS}
        act["EN542"]=liquidation(tape,True)
        write(HERE/"activation.json",act)
        print({k:len(v) for k,v in act.items()})
        return
    if command=="freeze-exit":
        freeze("exit",settings,[HERE/x for x in ("activation.json","entry-freeze.json")])
        return
    if command=="score":
        if family in SOURCES:
            out=source_run(family,tape)
            if family=="EN553":
                print(archive_check(tape))
        elif family in EXITS:
            out=exits(family,tape,False)
        elif family=="EN542":
            out=liquidation(tape,False)
        else:
            raise ValueError(family)
        write(HERE/f"{family}-Q.json",out)
        print(family,len(out))
        return
    raise ValueError(command)

if __name__=="__main__":
    main(*sys.argv[1:])
