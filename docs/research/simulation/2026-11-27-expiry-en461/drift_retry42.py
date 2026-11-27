"""Resume EN463 after the registered AR likelihood hit its iteration limit."""
from collections import defaultdict

import numpy as np
from scipy.optimize import minimize

from common42 import HERE, OUT, R, books, digest, freeze, guard, record, sha, tapes
from information42 import returns, registry, state_filter, update_transform
from models42 import fit, reference_panel, run, summary

STAGE="drift-retry"


def stable_estimate(series, half):
    mean, scale=float(np.nanmean(series)),max(float(np.nanvar(series)),.01)
    bounds=[(-20,20),*((-12,12),)*3,(0,.99)]
    count=np.isfinite(series).sum()

    def unpack(params):
        return (float(params[0]),*map(float,np.exp(params[1:4]))),float(params[4])

    def objective(p):
        theta,phi=unpack(p)
        return state_filter(series,theta,half,phi)/count

    initial=np.r_[mean,np.log([scale/10,scale/100,scale]),.6]
    result=minimize(objective,initial,bounds=bounds,method="L-BFGS-B",
                    options=dict(maxiter=220,ftol=1e-7,gtol=1e-5))
    if not result.success:
        result=minimize(objective,result.x,bounds=bounds,method="L-BFGS-B",
                        options=dict(maxiter=220,ftol=1e-7,gtol=1e-5))
    if not result.success or not np.isfinite(result.fun):
        return None,dict(reason=str(result.message),value=float(result.fun))
    theta,phi=unpack(result.x)
    return (theta,phi,float(result.fun)),dict(steps=int(result.nit),nfev=int(result.nfev))


def ar_transform(mp,u,half):
    from dataclasses import replace
    cache={}
    block={}

    def transform(fit_days,*groups):
        key=tuple(fit_days)
        if key not in cache:
            series=np.array([returns(mp[u,d]) for d in fit_days])
            cache[key]=stable_estimate(series,half)
        state, diagnostics=cache[key]
        block.clear()
        block.update(diagnostics)
        if state is None:
            block["failed"]=True
            return (*groups,dict(fit_dates=fit_days,half=half,method="AR1",fit_support=False,
                                 diagnostics=diagnostics))
        theta,phi,v=state
        history={}

        def linked(row):
            if row.date not in history:
                obs=returns(mp[u,row.date])
                history[row.date]=state_filter(obs[None,:],theta,half,phi,True)[:,0,:]
            drift,sd,innovation=history[row.date][row.action.bar]
            sign=row.action.side
            return replace(row,features=(*row.features,sign*drift,sd,sign*innovation))
        return (*([linked(x) for x in g] for g in groups),
                dict(fit_dates=fit_days,theta=theta,phi=phi,likelihood=v,
                     half=half,method="AR1",diagnostics=diagnostics))

    def model(rows,y,mp0,eval0):
        if block.get("failed"):
            return None,dict(block)
        return fit(rows,y)
    return transform,model


def old_receipts():
    found={}
    for c in registry():
        if c["family"]!="EN463" or c["mode"]!="RANDOM_WALK":
            continue
        for u in ("NIFTY","SENSEX"):
            key=f"{u}|{c['id']}"
            path=OUT/f"information-{digest(key)[:24]}.json.gz"
            found[key]=dict(file=path.name,sha256=sha(path))
    return found


def make_partition(p):
    return [c for c in registry() if c["family"]=="EN463" and
            (p=="CONTROL" and c["mode"] in ("EWMA","ZERO") or
             p==str(c["half"]) and c["mode"]=="AR1")]


def prepare():
    parent=old_receipts()
    assert len(parent)==8
    freeze(STAGE,("drift_retry42.py","information42.py","information-freeze.json","models42.py","execution42.py"),
           dict(partitions={p:make_partition(p) for p in ("5","15","CONTROL")},finished_rw=parent,
                optimizer=dict(method="L-BFGS-B",ftol=1e-7,gtol=1e-5,maxiter=220,optional_same_objective_restart=True)),
           dict(original_failure="AR1 optimizer iteration limit; no score accepted for that fit; retained prior RW evidence."))


def score(p):
    frozen=guard(STAGE)
    configs=make_partition(p)
    assert configs==frozen["spec"]["partitions"][p]
    mp=tapes()
    transform_cache={}
    result={}
    for c in configs:
        for u in books():
            mode,half=c["mode"],c["half"]
            key=f"{u}|{c['id']}"
            if mode=="AR1":
                lookup=u,half
                if lookup not in transform_cache:
                    transform_cache[lookup]=ar_transform(mp,u,half)
                transform,model=transform_cache[lookup]
            else:
                transform,model=update_transform(mp,u,half,mode),None
            doc=run(reference_panel(c["horizon"],1),mp,u,"SPLIT",transform=transform,model_fit=model)
            result[key]={**record(STAGE,key,doc),**summary(doc)}
            print(key,flush=True)
    R.atomic(HERE/f"drift-part-{p}.json",result)


def consolidate():
    frozen=guard(STAGE)
    assert old_receipts()==frozen["spec"]["finished_rw"]
    result={}
    for key,value in old_receipts().items():
        result[key]=value|summary(R.read(OUT/value["file"]))
    for p in ("5","15","CONTROL"):
        result.update(R.read(HERE/f"drift-part-{p}.json"))
    assert len(result)==len([c for c in registry() if c["family"]=="EN463"])*len(books())
    R.atomic(HERE/"EN463-index.json",result)


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","5","15","CONTROL","join"))
    q=p.parse_args().phase
    if q=="prepare":
        return prepare()
    if q=="join":
        return consolidate()
    score(q)


if __name__=="__main__":
    main()
