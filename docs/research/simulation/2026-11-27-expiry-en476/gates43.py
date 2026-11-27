"""Same-source calibration support, independent from a new forecast."""
from collections import Counter
from functools import lru_cache
from itertools import product
import sys

import numpy as np

from common43 import HERE, LOCAL, PREVIOUS, R, freeze, guard, sha, write_once
from evidence43 import archived, cadence_masks
from pipeline43 import DELAYS, SPECS, WORLDS, interval, sim_data

CASES=("CALENDAR_10","CALENDAR_60","EVENT_5","EVENT_10")
SETUP=dict(cases=CASES, calendar=(10,60), event_counts=(5,10), calendar_cap=120,
    test="paired date-sign rank of shorter-arm statistic, one-sided descriptive local alpha .05",
    study_test="399 date-sign draws across all four outer gate results, family maximum, alpha .05",
    fixed_source="frozen two-fill deterministic outcomes; a veto screen, no historical cash reschedule",
    campaign_legacy=10, common_funded_legacy=5, outer_step=5, panels_per_world=1000,
    holdout_research=False)


@lru_cache(maxsize=64)
def flips(n):
    if n <= 10:
        return np.array(list(product((-1,1), repeat=n))), True
    return np.random.default_rng(479_000+n).choice((-1,1),(399,n)),False


def p_pair(outcomes):
    outcomes=np.asarray(outcomes,dtype=np.float64)
    assert outcomes.shape[1] == 2
    normalizer=np.sqrt((outcomes**2).sum(axis=0))
    if (normalizer==0).any():
        return 1.
    sign,exact=flips(len(outcomes))
    actual=np.min(outcomes.sum(axis=0)/normalizer)
    sim=np.min((sign@outcomes)/normalizer,axis=1)
    higher=np.count_nonzero(sim>=actual)
    return float(higher/len(sim) if exact else (1+higher)/(1+len(sim)))


def gate(case, date, net, funded, campaigns, unresolved, assess=True):
    event=case.startswith("EVENT")
    n=int(case.rsplit("_",1)[1])
    cap=120 if event else n
    lo=max(0,date-cap)
    joint=funded[lo:date].all(axis=1)
    where=np.flatnonzero(joint)+lo
    size=n if event else 5
    if len(where)<size or (not event and date<n):
        return dict(reason="INSUFFICIENT_SUPPORT", funded=len(where), elapsed=date-lo)
    start=lo
    end=int(where[n-1])+1 if event else date
    selected=net[start:end]
    sums=selected.sum(axis=0)
    status=dict(funded=int(funded[start:end].all(axis=1).sum()),elapsed=end-start,
                first=start,last=end-1,sums=[int(x) for x in sums],
                campaigns=campaigns[start:end].sum(axis=0).tolist())
    if not event and (campaigns[start:end].sum(axis=0)<10).any():
        return dict(status,reason="INSUFFICIENT_CAMPAIGNS")
    if unresolved[start:end].any():
        return dict(status,reason="UNRESOLVED")
    if (sums<=0).any():
        return dict(status,reason="ECONOMIC_REJECT")
    if event:
        p=p_pair(net[where[:n]])  # the first n independent jointly funded dates
        if p>.05 or not assess:
            return dict(status,reason="POSITIVE_INSUFFICIENT_EVIDENCE",p=p)
        status["p"]=p
    return dict(status,reason="ELIGIBLE")


def path(net, funded, campaigns, unresolved, first=60, assess=True):
    assert net.shape==funded.shape==campaigns.shape==unresolved.shape
    n=len(net)
    cases={}
    for rule in CASES:
        mask=np.zeros(n,dtype=bool)
        windows={}
        for start in range(first,n,5):
            note=gate(rule,start,net,funded,campaigns,unresolved,assess=assess)
            assert note.get("last",-1)<start
            windows[start]=note
            mask[start:start+5] = note["reason"]=="ELIGIBLE"
        days=np.flatnonzero(mask & funded.any(axis=1))
        cases[rule]=dict(mask=mask, reasons=dict(Counter(note["reason"] for note in windows.values())),
                         windows=windows, first_funded=int(days[0]) if len(days) else None)
    return cases


def selected_test(outcomes, rng):
    # Sign flips preserve cross-fill and cross-gate dependence on each day.
    outcomes=np.asarray(outcomes,dtype=np.float64)
    expected=np.sqrt((outcomes**2).sum(axis=1))
    expected[expected==0]=1.
    observed=(outcomes.sum(axis=1)/expected).min(axis=1)
    draw=rng.choice((-1.,1.),(399,outcomes.shape[1]))
    law=np.einsum("nd,kda->nka",draw,outcomes,optimize=True)/expected
    maxes=law.min(axis=2).max(axis=1)
    best=int(np.argmax(observed))
    p=(1+int(np.count_nonzero(maxes>=observed[best])))/400
    return bool(p<=.05 and (outcomes[best].sum(axis=0)>0).all()), best


def simulate(world, lo, hi):
    guard("gates")
    masks=cadence_masks()
    samples={name:[] for name in ("DENSE",*masks)}
    for i in range(lo,hi):
        rng=np.random.default_rng(np.random.SeedSequence([479_476,WORLDS.index(world),i]))
        x,_,_,y=sim_data(rng,world,200)
        # Known eligible side is fixed by the visible cue, prior to outcomes.
        choice=(x[:,:,:,0]>0).argmax(axis=-1)
        paired=np.take_along_axis(y,choice[:,:,None,None],axis=2).squeeze(2)
        for name,days in {"DENSE":np.ones(200,dtype=bool),**masks}.items():
            n=len(days)
            dense=name=="DENSE"
            # Use one campaign per supported sparse date. Dense is five, with
            # shared daily clusters for both the gate and the final statistic.
            net=(paired[:n].sum(axis=1) if dense else paired[:n,0,:])*days[:,None]
            campaigns=np.broadcast_to(days[:,None]*(5 if dense else 1),net.shape)
            info=path(net,campaigns>0,campaigns,np.zeros_like(net,dtype=bool))
            series=np.array([net*case["mask"][:,None] for case in info.values()])
            passed,winner=selected_test(series[:,60:],rng)
            samples[name].append(dict(experiment_qualified=passed,selected=winner,
                reasons={k:v["reasons"] for k,v in info.items()},
                funded=[int((v["mask"]&days).sum()) for v in info.values()],
                observed_net=series.sum(axis=1).tolist()))
    write_once(LOCAL/f"gates-{world}-{lo:04}-{hi:04}.json",samples)
    print(world,lo,hi,flush=True)


def synth_receipt():
    guard("gates")
    reports={}
    for world in WORLDS:
        docs=[R.read(LOCAL/f"gates-{world}-{lo:04}-{lo+250:04}.json") for lo in range(0,1000,250)]
        reports[world]={}
        for name in docs[0]:
            rows=[r for f in docs for r in f[name]]
            results=Counter()
            for row in rows:
                for case, states in row["reasons"].items():
                    for reason,count in states.items(): results[case+"|"+reason]+=count
            k=sum(row["experiment_qualified"] for row in rows)
            reports[world][name]=dict(qualified=k,panels=len(rows),exact_95=interval(k,len(rows)),
                mean_funded=np.mean([r["funded"] for r in rows],axis=0).tolist(),gate_states=dict(results))
    files={p.name:sha(p) for p in sorted(LOCAL.glob("gates-*.json"))}
    write_once(HERE/"gate-power43.json",dict(results=reports,receipts=files,setup=SETUP))
    return reports


def historical():
    guard("gates")
    pipeline=R.read(HERE/"pipeline43.json")["results"]
    experiment=R.read(HERE/"gate-power43.json")["results"]
    # Descriptive event gates are permitted irrespective of the significance
    # result. No formal market qualification is conferred by this audit.
    validated=(pipeline["MODERATE"]["DENSE"]["exact_95"][0]>=.8
        and all(pipeline[w]["DENSE"]["exact_95"][1]<=.05 for w in ("NULL","CONTEMPORANEOUS"))
        and experiment["MODERATE"]["DENSE"]["exact_95"][0]>=.8
        and all(experiment[w]["DENSE"]["exact_95"][1]<=.05 for w in ("NULL","CONTEMPORANEOUS")))
    reports={}
    rng=np.random.default_rng(47_900)
    for underlying in ("NIFTY","SENSEX"):
        for source in ("B","L"):
            doc,binding=archived(source,underlying)
            history=[doc["days"][arm] for arm in ("ordinary","adverse")]
            dates=[r["day"] for r in history[0]]
            assert dates==[r["day"] for r in history[1]]
            net=np.array([[round(r["net"]*100) for r in path] for path in history],dtype=np.int64).T
            campaigns=np.array([[len(r["groups"]) for r in path] for path in history]).T
            unresolved=np.array([[r["unresolved"] for r in path] for path in history]).T
            fired=path(net,campaigns>0,campaigns,unresolved)
            masks={}
            for case,info in fired.items():
                mask=info.pop("mask")
                status=net.copy()
                status[~mask]=0
                eligible_dates=np.arange(60,len(dates))
                controls=[]
                n=int(mask.sum())
                for _ in range(100):
                    artificial=rng.choice(eligible_dates,n,replace=False)
                    controls.append(net[artificial].sum(axis=0))
                masks[case]=dict(info, net=status.sum(axis=0).tolist(),
                    eligible_dates=[d for d,on in zip(dates,mask) if on],
                    matched_random_net_quantiles=np.quantile(controls,[.05,.5,.95],axis=0).tolist())
            reports[underlying+"_"+source]=dict(dates=dates,reference=binding,
                unscreened_net=net[60:].sum(axis=0).tolist(), per_day_net=net.tolist(),
                per_day_campaigns=campaigns.tolist(),per_day_unresolved=unresolved.tolist(),results=masks)
    write_once(HERE/"gate-history43.json",dict(validation_on_dense_plants=validated,
                 scope="FIXED_DAILY_OPPORTUNITY_VETO; no continuous funding or qualification claims",reports=reports))
    print({k:{j:v["reasons"] for j,v in r["results"].items()} for k,r in reports.items()},flush=True)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":
        freeze("gates",("gates43.py","test_gates43.py","cadence43.json","pipeline43.py","evidence43.py"),
               SETUP,(PREVIOUS.with_name("2026-11-25-expiry-en344")/"ledger-index34.json",))
    elif cmd=="simulate":
        simulate(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
    else:
        {"aggregate":synth_receipt,"historical":historical}[cmd]()
