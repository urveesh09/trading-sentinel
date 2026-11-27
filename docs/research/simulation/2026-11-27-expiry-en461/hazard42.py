"""Bounded gain/damage duration models trained on earlier observed option outcomes."""
from collections import Counter
from dataclasses import replace
from functools import lru_cache

import numpy as np
from sklearn.linear_model import LogisticRegression

from common42 import ARMS, CELLS, F, HERE, R, books, freeze, guard, record, tapes
from execution42 import evaluate
from models42 import reference_panel, run, summary

STAGE = "hazard"
AGE = (5,10,20,40)
KINDS = {"TARGET":1,"LOSS":2}


@lru_cache(maxsize=2)
def panel(multiple):
    return {key:[replace(r, action=replace(r.action, take_profit=True,multiple=multiple))
                 for r in rs] for key,rs in reference_panel(40,1).items()}


def age_bin(age):
    return min(int(np.searchsorted(AGE,age,side="left")),len(AGE)-1)


def riskset(t,a,out):
    if out.filled is None:
        return []
    origin = int(t.minute[out.filled])
    last = int(t.minute[out.decision]) if out.decision is not None else min(int(t.minute[-1]),a.flat)
    age = max(1,last-origin+1)
    stop = age_bin(age)
    cause = KINDS.get(out.reason,0)
    result = [(b,0) for b in range(stop)]
    if cause or age == AGE[stop]:
        result.append((stop,cause))
    return result


def matrix(x, age, mode):
    duration = np.asarray(age,dtype=float)/3
    if mode == "AGE_VARYING":
        return np.column_stack((x,duration,duration*x[:,0],duration*x[:,3],duration*x[:,4]))
    if mode == "CONSTANT":
        return np.column_stack((x,duration))
    return duration[:,None]


def binary(x,y,w):
    if len(np.unique(y)) < 2:
        rate=float(np.average(y,weights=w))
        return (lambda xx:np.full(len(xx),rate)), dict(prior=rate)
    m=LogisticRegression(C=10.,max_iter=300).fit(x,y,sample_weight=w)
    return (lambda xx:m.predict_proba(xx)[:,1]),dict(coefficients=m.coef_.tolist(),intercept=m.intercept_.tolist())


def estimate(mode):
    def model(rows, vals, mp, evaluate):
        x0=np.array([r.features for r in rows])
        w=F.train_weights(rows)
        mu,sd=F.standard(x0,w)
        x=(x0-mu)/sd
        forecasts, facts=[],[]
        for armidx,arm in enumerate(ARMS):
            acts=[r.action for r in rows]
            ts=[mp[r.index,r.date] for r in rows]
            outcomes=[evaluate(t,a,arm) for t,a in zip(ts,acts,strict=True)]
            filled=np.array([z.filled is not None for z in outcomes])
            causes=[{r.date for r,z in zip(rows,outcomes,strict=True) if z.reason==cause}
                    for cause in ("TARGET","LOSS")]
            if not filled.any() or min(map(len,causes))<5:
                return None,dict(gain_damage_dates=list(map(len,causes)))
            fill, mf=binary(x,filled.astype(int),w)
            unresolved=np.array([z.reason=="UNRESOLVED" for z in outcomes])
            missing, mm=binary(x[filled],unresolved[filled].astype(int),w[filled])
            bins, events, members, weights = [],[],[],[]
            amounts={}
            for i,(t,a,z) in enumerate(zip(ts,acts,outcomes,strict=True)):
                risk=riskset(t,a,z)
                if not risk:
                    continue
                for b,cause in risk:
                    bins.append(b)
                    events.append(cause)
                    members.append(i)
                    weights.append(w[i]/len(risk))
            assert set(events)=={0,1,2}
            xx=matrix(x[members],bins,mode)
            logit=LogisticRegression(C=10.,max_iter=400).fit(xx,events,sample_weight=weights)
            assert list(logit.classes_)==[0,1,2]
            for label, codes in (("target",("TARGET",)),("loss",("LOSS",)),("terminal",("TIME","FLAT")),
                                  ("unresolved",("UNRESOLVED",))):
                indices=[i for i,z in enumerate(outcomes) if z.reason in codes]
                prior=float(np.average(vals[indices,armidx],weights=w[indices])) if indices else 0.
                estimates=[prior]*4
                for bin_id in range(4):
                    local=[i for i in indices if outcomes[i].decision is not None and
                           age_bin(int(ts[i].minute[outcomes[i].decision]-ts[i].minute[outcomes[i].filled]+1))==bin_id]
                    center=w.mean()*15
                    if local and mode in ("AGE_VARYING","CONSTANT"):
                        estimates[bin_id]=float((w[local]@vals[local,armidx]+center*prior)/(w[local].sum()+center))
                amounts[label]=estimates
            facts.append(dict(gain_damage_dates=list(map(len,causes)),risk_count=len(events),
                              risk_classes=Counter(events),payoffs=amounts,
                              coef=logit.coef_.tolist(),intercept=logit.intercept_.tolist(),fill=mf,
                              unavailable_sell=mm))

            def forecast(xx0, newrows, fill=fill, missing=missing, logit=logit, amounts=amounts):
                survival=np.ones(len(xx0))
                result=np.zeros(len(xx0))
                for age in range(4):
                    proba=logit.predict_proba(matrix(xx0,[age]*len(xx0),mode))
                    active=np.array([min(r.action.horizon,max(1,r.action.flat-r.action.decision_minute))> (0,*AGE)[age]
                                     for r in newrows])
                    result+=survival*active*(proba[:,1]*amounts["target"][age]+proba[:,2]*amounts["loss"][age])
                    survival*=np.where(active,proba[:,0],1.)
                net=result+survival*amounts["terminal"][-1]
                chance=missing(xx0)
                # Conditional censoring risk stays a loss from the earlier paid reserve if
                # a local sample never observed an unresolved tranche.
                damage=amounts["unresolved"][-1] or -np.array([r.action.reserve for r in newrows])
                return fill(xx0)*((1-chance)*net+chance*damage)
            forecasts.append(forecast)

        def predict(newrows):
            if not newrows:
                return np.empty((0,2))
            xx=(np.array([r.features for r in newrows])-mu)/sd
            return np.column_stack([f(xx,newrows) for f in forecasts])
        return predict,dict(center=mu.tolist(),scale=sd.tolist(),arms=facts)
    return model


def roster():
    for cell in CELLS["EN466"]:
        yield dict(id=cell["id"], **cell["parameters"])
    for target in (3,6):
        yield dict(id=f"CTL466_TIME_ONLY_{target}",target_C=target,hazard="TIME_ONLY")
        yield dict(id=f"CTL466_DIRECT_{target}",target_C=target,hazard="DIRECT")


def prepare():
    from types import SimpleNamespace
    t=SimpleNamespace(minute=np.arange(800,855))
    a=SimpleNamespace(flat=914)
    z=SimpleNamespace(filled=10,decision=17,reason="TARGET")
    assert riskset(t,a,z)==[(0,0),(1,1)]
    z.reason="UNRESOLVED"
    assert riskset(t,a,z)==[(0,0)]
    z.filled=None
    assert riskset(t,a,z)==[]
    counts={c:{u:sum(len(r) for (index,d),r in panel(c).items() if index==u) for u in books()} for c in (3,6)}
    freeze(STAGE,("hazard42.py","models42.py","execution42.py","parity42.json"),list(roster()),
           dict(observations=counts,bins=AGE,fixture="gain, censor, and zero-fill risk sets"))


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","score"))
    if p.parse_args().phase=="prepare":
        return prepare()
    guard(STAGE)
    out=HERE/"EN466-index.json"
    assert not out.exists()
    mp=tapes()
    result={}
    for case in roster():
        for u in books():
            model=None if case["hazard"]=="DIRECT" else estimate(case["hazard"])
            scored=run(panel(case["target_C"]),mp,u,"SPLIT",model_fit=model)
            key=f"{u}|{case['id']}"
            result[key]={**record(STAGE,key,scored),**summary(scored)}
            print(key,flush=True)
    R.atomic(out,result)


if __name__=="__main__":
    main()
