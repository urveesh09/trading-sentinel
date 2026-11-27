"""Compare observed option contracts on matched entry clocks."""
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache

import numpy as np

from common42 import CELLS, HERE, R, books, freeze, guard, record, tapes
from action41 import C, bind
from execution42 import action_for
from models42 import fit, reference_panel, run, summary
from learn41 import premium

STAGE = "menu"
MENU = ("ATM","ITM1","ITM2")
MAX_INITIAL = 800_000


@lru_cache(maxsize=2)
def menu_panel(h):
    reference = reference_panel(h,1)
    output, masks = {}, {}
    for u, book in books().items():
        for t in book:
            rows = []
            count = Counter()
            for r in reference[u,t.day]:
                a = r.action
                for contract in MENU:
                    why, item = bind(t, C.Event(a.bar,a.side,a.episode), source=a.source, contract=contract,
                                     horizon=h, take_profit=False)
                    count[(contract,why)] += 1
                    if item is None:
                        continue
                    if item.reserve > MAX_INITIAL:
                        count[(contract,"UNAFFORDABLE_PRIMARY_INITIAL")] += 1
                        continue
                    step = R.L4.spec_of(t).step
                    money = item.side*(t.close[a.bar]-t.strikes[item.j])/step
                    x = list(r.features)
                    x[1:4] = money,item.reserve/C.CAP,item.cost/item.reserve
                    # Replace ITM-specific option information with this contract's own terms.
                    own = premium(t,item)
                    if not own:
                        count[(contract,"MISSING_PREMIUM_FEATURES")] += 1
                        continue
                    x[8:12] = own
                    rows.append(replace(r, action=action_for(item,1),
                                        features=(*x, float(contract=="ATM"), float(contract=="ITM2"))))
                    count[(contract,"KNOWN")] += 1
            output[u,t.day] = rows
            masks[f"{u}|{t.day}"] = {"|".join(k):v for k,v in count.items()}
    return output,masks


def matched(rows, fixed):
    if fixed:
        rows = [r for r in rows if r.action.contract == fixed]
    clocks = defaultdict(set)
    for r in rows:
        clocks[r.date,r.action.bar].add(r.action.side)
    return [r for r in rows if clocks[r.date,r.action.bar]=={-1,1}]


def runner(mode):
    risk = {}

    def model(train,y,mp,evaluator):
        risk.clear()
        forecast, meta = fit(train,y)
        for index in (0,1):
            pool = []
            for contract in MENU:
                loss = sorted(y[i,index] for i,r in enumerate(train) if r.action.contract == contract)
                if loss:
                    k = max(1,int(np.ceil(len(loss)/5)))
                    tail = max(0.,-float(np.mean(loss[:k])))
                    mean = max(0.,-float(np.mean(loss)))
                    pool.append(tail)
                    risk[contract,index] = (k*tail+20*mean)/(k+20)
            for contract in MENU:
                risk.setdefault((contract,index),max(pool,default=0.))
        meta["fit_tail_loss"] = {f"{c}|{a}":value for (c,a),value in risk.items()}
        return forecast,meta

    def picker(rows,v,b):
        groups = defaultdict(list)
        for i,row in enumerate(rows):
            groups[row.date,row.action.bar].append(i)
        chosen = []
        for inds in groups.values():
            if {rows[i].action.side for i in inds} != {-1,1}:
                continue
            def utility(i):
                a = rows[i].action
                key = float(min(v[i]))
                if mode == "NET_PER_PREDICTED_DOWNSIDE":
                    d = [risk[a.contract,j] for j in (0,1)]
                    key = min(v[i]/d) if min(d)>0 else -np.inf
                elif mode == "FRICTION_CONTROL":
                    key = -a.cost
                return key, -a.reserve, a.side, -a.j
            viable = [i for i in inds if np.all(v[i]>0) and np.all(v[i]>b[i]) and np.isfinite(utility(i)[0])]
            if viable:
                chosen.append(max(viable,key=utility))
        return chosen
    return model,picker


def roster():
    for cell in CELLS["EN465"]:
        yield dict(id=cell["id"], **cell["parameters"])
    for h in (20,40):
        for c in MENU:
            yield dict(id=f"CTL465_FIXED_{c}_{h}",horizon_minutes=h,score="EXPECTED_NET",fixed=c)
        yield dict(id=f"CTL465_FRICTION_{h}",horizon_minutes=h,score="FRICTION_CONTROL")


def prepare():
    fixture = np.array([[150,90],[110,100]])
    reserve = np.array([[300,250],[50,60]])
    assert np.argmax(fixture.min(axis=1)) == 1
    assert np.argmax((fixture/reserve).min(axis=1)) == 1
    freeze(STAGE,("expression42.py","models42.py","execution42.py","parity42.json"),list(roster()),
           {h:menu_panel(h)[1] for h in (20,40)})


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","score"))
    if p.parse_args().phase == "prepare":
        return prepare()
    guard(STAGE)
    mp = tapes()
    out = HERE / "EN465-index.json"
    assert not out.exists()
    report = {}
    for case in roster():
        raw = menu_panel(case["horizon_minutes"])[0]
        panel = {key:matched(rows,case.get("fixed")) for key,rows in raw.items()}
        for u in books():
            fn, pick = runner(case["score"])
            result = run(panel,mp,u,"SPLIT",model_fit=fn,picker=pick)
            key = f"{u}|{case['id']}"
            report[key] = {**record(STAGE,key,result),**summary(result)}
            print(key,flush=True)
    R.atomic(out,report)


if __name__ == "__main__":
    main()
