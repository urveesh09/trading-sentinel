"""Earlier fixed-strike choice and the matched full B initial-quantity control."""
from collections import Counter,defaultdict
from unittest.mock import patch

from common42 import A, ARMS, HERE, OUT, R, books, freeze, guard, record, sha, tapes
from execution42 import evaluate
from expression42 import matched, menu_panel
from models42 import score_paths
from run39 import path as old_b_wallet

STAGE="matched"


def bind_b_size(original,lots):
    def resize(t,i,st,plan,n,settings,g):
        allowed=original(t,i,st,plan,n,settings,g)
        if g is not None:
            return allowed
        return lots if allowed>=lots else 0
    return resize


def earlier_strike(u,h):
    index=R.read(HERE/"EN465-index.json")
    profiles={}
    for c in ("ATM","ITM1","ITM2"):
        note=index[f"{u}|CTL465_FIXED_{c}_{h}"]
        p=OUT/note["file"]
        assert sha(p)==note["sha256"]
        profiles[c]=R.read(p)
    raw=menu_panel(h)[0]
    choices,selected={},defaultdict(list)
    windows=profiles["ITM1"]["windows"]
    for w in windows:
        d=w["outer_dates"][0]
        eligible={}
        for c,p in profiles.items():
            candidate=next(x for x in p["windows"] if x["outer_dates"][0]==d)
            if candidate["gate"]!="ECONOMICALLY_ADMITTED":
                continue
            paths=candidate["gate_wallets"]
            eligible[c]=min(paths[i]["metrics"]["net"] for i in (0,2))
        if not eligible:
            continue
        choose=max(eligible,key=lambda c:(eligible[c],c=="ITM1",c))
        choices[d]=dict(contract=choose,earlier_min_net=eligible,only_prior_gate_dates=w["gate_dates"])
        picked={(r[0],r[1],r[2]) for r in profiles[choose]["predictions"]
                if r[0] in w["outer_dates"] and r[7] and r[9]}
        for day in w["outer_dates"]:
            selected[day]=[r.action for r in matched(raw[u,day],choose)
                           if (day,r.action.bar,r.action.side) in picked]
        assert sum(len(selected[day]) for day in w["outer_dates"])==len(picked)
    return choices,selected


def prepare():
    old=lambda *args:args[4]
    x=bind_b_size(old,2)
    assert x(None,0,None,None,1,None,None)==0
    assert x(None,0,None,None,3,None,None)==2
    assert x(None,0,None,None,3,None,{})==3
    freeze(STAGE,("matched42.py","expression42.py","models42.py","execution42.py",
                  "parity42.json","EN465-index.json","EN473-index.json"),
           dict(fixed_prior_choice="maximum smaller earlier paired net among eligible fixed contracts, ITM1 tie",
                B_sizing="same archived source and exit with FIFO cash and requested initial lots capped at one/two"),
           dict(fixtures=3,tariff="normalized M; B can partially fill after a fixed-size intent"))


def score():
    guard(STAGE)
    details={}
    for u, book in books().items():
        for h in (20,40):
            choice, rows=earlier_strike(u,h)
            paths=score_paths(book,rows,evaluate)
            key=f"{u}|EARLIER_FIXED_{h}"
            details[key]={**record(STAGE,key,dict(paths=paths,earlier_choices=choice)),
                           "earlier_choices":choice,
                           "metrics":{m:{arm:p["metrics"] for arm,p in z.items()} for m,z in paths.items()}}
        for n in (1,2):
            key=f"{u}|B_FIXED_{n}"
            case=A.Case(key,421,"B",mode="FIFO_LOT",slots=1,ticket=2500,quantity="FIT",adds=True)
            owner=A.ENGINE.H25
            with patch.object(owner,"quote_resize",bind_b_size(owner.quote_resize,n)):
                results={m:{a:old_b_wallet(book,case,a,f) for a in ARMS} for m,f in A.MANDATES.items()}
            request=Counter(o["lots"] for v in results.values() for p in v.values() for d in p["rows"]
                            for o in d["trace"] if o["event"]=="BUY_INTENT" and not o["add"])
            assert set(request)<={n}, request
            details[key]={**record(STAGE,key,results),"requested_initial_lots":request,
                           "metrics":{m:{arm:p["metrics"] for arm,p in z.items()} for m,z in results.items()}}
        print(u,flush=True)
    R.atomic(HERE/"matched-index.json",details)


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","score"))
    (prepare if p.parse_args().phase=="prepare" else score)()


if __name__=="__main__":
    main()
