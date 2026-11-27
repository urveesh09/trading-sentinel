"""Supplemental exact controls and stress replays, isolated from accepted primary scores."""
from collections import defaultdict

import numpy as np

from common42 import A, ARMS, HERE, OUT, F, R, books, freeze, guard, record, sha, tapes
from deadline42 import side_panel
from execution42 import evaluate
from models42 import reference_panel, run, score_paths, summary, weighted_fit
from wallet40 import matching

STAGE="extra"
ARMS_STRESS=(*ARMS,"initial_delay","sale_delay","missing_exit","extra_spread","thin","writeoff")


def separate_fit(train,y,mp,evaluator):
    models={}
    w=F.train_weights(train)
    for side in (-1,1):
        ids=[i for i,r in enumerate(train) if r.action.side==side]
        if len({train[i].date for i in ids})<30:
            return None,dict(reason="THIRTY_FIT_DATES_PER_SIDE")
        x=np.array([train[i].features for i in ids])
        mu,sd,beta=weighted_fit(x,y[ids],w[ids],None)
        models[side]=(mu,sd,beta)

    def predict(rows):
        out=[]
        for r in rows:
            mu,sd,beta=models[r.action.side]
            out.append(beta[0]+((r.features-mu)/sd)@beta[1:])
        return np.array(out).reshape(-1,2)
    return predict,dict(independent_augmented_solve=True,models={
                side:dict(center=mu.tolist(),scale=sd.tolist(),coefficients=beta.tolist())
                for side,(mu,sd,beta) in models.items()})


def prepare():
    freeze(STAGE,("extra42.py","deadline42.py","models42.py","execution42.py","parity42.json",
                  "EN461-index.json","EN462-index.json","EN464-index.json"),
           dict(stress=ARMS_STRESS,side_control="separate side intercepts, separate transforms and penalties"),
           dict(primary_frozen_before_monetary_results=True, supplementary_spec_fixed_by_plan=True))


def from_receipt(item):
    p=OUT/item["file"]
    assert sha(p)==item["sha256"]
    return R.read(p)


def score():
    guard(STAGE)
    mp=tapes()
    result={}
    base=R.read(HERE/"EN461-index.json")
    for n in range(1,5):
        cell=f"EN461:{n:04d}"
        horizon=20 if n<3 else 40
        reserve=1 if n%2 else 2
        p=reference_panel(horizon,reserve)
        for u, book in books().items():
            key=f"{u}|{cell}"
            prior=from_receipt(base[key])
            eligible={(x[0],x[1],x[2]) for x in prior["refit"]["predictions"] if x[7] and x[9]}
            acts=defaultdict(list)
            for t in book:
                for row in p[u,t.day]:
                    a=row.action
                    if (a.date,a.bar,a.side) in eligible:
                        acts[a.date].append(a)
            assert sum(map(len,acts.values()))==len(eligible)
            stress=score_paths(book,acts,evaluate,arms=ARMS_STRESS)
            assert all(R.clean(stress[m][a])==prior["refit"]["paths"]["ADMITTED"][m][a] for m in stress for a in ARMS)
            matched={}
            for m in stress:
                matched[m]={a:matching(prior["legacy_intents"][m][a]["days"],prior["fixed_intents"][m][a]["days"])
                            for a in ("ordinary","adverse","sale_delay","missing_exit")}
            out=dict(stress=stress,matched=matched)
            result[key]={**record(STAGE,key,out),"metrics":{
                            m:{a:v["metrics"] for a,v in paths.items()} for m,paths in stress.items()},
                         "paired_fixed":matched}
            print(key,flush=True)
    for h in (20,40):
        p=side_panel(reference_panel(h,1),"SIDE_AND_UNFOLDED_RETURNS","UNSHRUNK")
        for u in books():
            key=f"{u}|CTL464_TRUE_SEPARATE_{h}"
            out=run(p,mp,u,"SPLIT",model_fit=separate_fit)
            result[key]={**record(STAGE,key,out),**summary(out)}
            print(key,flush=True)
    R.atomic(HERE/"extra-index.json",result)


def main():
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument("phase",choices=("prepare","score"))
    (prepare if p.parse_args().phase=="prepare" else score)()


if __name__=="__main__":
    main()
