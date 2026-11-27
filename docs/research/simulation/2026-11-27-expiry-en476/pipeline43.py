"""Known-answer quote, pricing, selection and funded-wallet challenge."""
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import sys

import numpy as np
from scipy.stats import beta

from common43 import HERE, LOCAL, PREVIOUS, R, freeze, guard, write_once
from capital39 import Ledger
from models42 import weighted_fit
from repair41 import gate_reason, select
from test_capital39 import oracle

WORLDS = ("NULL", "MODERATE", "RARE", "CONTEMPORANEOUS")
LOT, TICK, FIXED = 65, 5, 2360
OPENING, FLOOR, MAX_RISK = 3_000_000, 2_200_000, 1_000_000
CLOCKS = (46800, 48120, 49440, 50760, 52080)
CAP, LAST_SALE = 5700, 54840
DELAYS = (0, 1)
CONTRACTS = ("PLANTED-PE", "PLANTED-CE")
SPECS = dict(panels=1000, days=200, sensitivity_days=197, seed=476_477,
             worlds=WORLDS, comparison_features=["planted", "sham1", "sham2", "sham3"],
             offset_days=5, calibration_days=10, outer_days=5, min_dates=30, min_actions=300,
             fit_cap=60, day_weight=1, penalty=.1, clocks=CLOCKS, arms=DELAYS,
             paired_test="max across 4 ridge feature alternatives of min ordinary/adverse date t",
             null_draws=399, alpha=.05, power_min=.8,
             moderate_high_side="+250 +/-180 rupees before discrete tick and delay",
             rare_high_side="10% +4000, else -100 rupees before discrete tick and delay",
             cash=OPENING, floor=FLOOR, cap=MAX_RISK)


@dataclass(frozen=True)
class Quote:
    event: int
    receipt: int
    bid: int
    ask: int
    bid_units: int = LOT * 2
    ask_units: int = LOT * 2


@dataclass(frozen=True)
class Episode:
    decision: int
    contract: str
    identifier: str
    quotes: tuple
    underlying: tuple
    horizon: int = 1200
    last_sale: int = LAST_SALE
    limit: int = CAP


@dataclass(frozen=True)
class Fill:
    status: str
    buy: Quote | None = None
    sell: Quote | None = None
    lots: int = 1

    @property
    def net(self):
        bought = 0 if self.buy is None else gross(self.buy.ask, self.lots) + fee(self.buy.ask, True, self.lots)
        sold = 0 if self.sell is None else gross(self.sell.bid, self.lots) - fee(self.sell.bid, False, self.lots)
        return sold - bought


def gross(price, lots=1):
    return int(price) * LOT * lots


def fee(price, buying, lots=1):
    # Declared synthetic integer schedule: 0.05% buy, 0.18% sell.
    return FIXED + (gross(price, lots) * (5 if buying else 18) + 5000) // 10000


def round_to_tick(value):
    return TICK * ((value + TICK // 2) // TICK)


@lru_cache(maxsize=256)
def episode(clock, side, entry, target, valid=True, has_exit=True):
    debit = gross(entry) + fee(entry, True)
    bid = round_to_tick(round((target + debit + FIXED) / (LOT * .9982)))
    assert bid > TICK
    quotes = [Quote(clock-1, clock, entry-2*TICK, entry),
              Quote(clock, clock+1, entry-2*TICK, entry, ask_units=LOT*2 if valid else 0),
              Quote(clock+1, clock+2, entry-TICK, entry+TICK, ask_units=LOT*2 if valid else 0),
              Quote(clock+1199, clock+1200, bid+TICK, bid+3*TICK)]
    if has_exit:
        quotes += [Quote(clock+1200, clock+1201, bid, bid+2*TICK),
                   Quote(clock+1201, clock+1202, bid-TICK, bid+TICK)]
    # Synthetic underlying path in the same direction as the option revaluation.
    underlying = ((clock-10, 23000.0), (clock, 23000.0 + side*(entry-5000)/50), (clock+1200, 23000.0 + side*(bid-5000)/50))
    return Episode(clock, CONTRACTS[side == 1], f"{clock}/{side}/{entry}/{target}/{valid}/{has_exit}",
                   tuple(quotes), underlying)


@lru_cache(maxsize=512)
def outcome(ep, delay, lots=1):
    assert all(q.event <= q.receipt for q in ep.quotes)
    assert all(a.receipt < b.receipt for a,b in zip(ep.quotes,ep.quotes[1:]))
    if lots <= 0:
        raise ValueError("quantity must be at least one lot")
    buy = next((q for q in ep.quotes if ep.decision+delay < q.receipt <= ep.decision+2
                and q.ask_units >= LOT*lots and 0 < q.ask <= ep.limit), None)
    if buy is None:
        return Fill("NONFILL")
    sell = next((q for q in ep.quotes if ep.decision+ep.horizon+delay < q.receipt <= ep.last_sale
                 and q.bid_units >= LOT*lots and q.bid > 0), None)
    return Fill("SOLD" if sell is not None else "UNRESOLVED", buy, sell, lots)


def dispatch(choices, delay, opening, budget, *, audit=False):
    ledger = Ledger(opening, budget, "FIFO_LOT", 1, FIXED, "SYNTHETIC43", "NFO")
    result = [0, 0, 0]
    for i, ep in enumerate(choices):
        if ep is None:
            continue
        key = str(i)
        cost = gross(ep.limit)+fee(ep.limit,True)
        if not ledger.can_buy(key,1,cost):
            continue
        ledger.record("buy_intent","B"+key,key,1,cost)
        out = outcome(ep, delay)
        if out.buy is None:
            ledger.record("cancel","B"+key)
            continue
        ledger.record("buy_fill","B"+key,1,gross(out.buy.ask),fee(out.buy.ask,True))
        result[1] += 1
        if out.sell is not None:
            ledger.record("sell_intent","S"+key,key,1)
            ledger.record("sell_fill","S"+key,1,gross(out.sell.bid),fee(out.sell.bid,False)-FIXED,FIXED)
        else:
            result[2] += 1
        result[0] += out.net
        assert ledger.amounts()["used"] <= budget
    assert result[0] == ledger.cash-opening
    if audit and ledger.snapshot()["journal"]:
        snap = ledger.snapshot()
        assert oracle(snap["config"], snap["journal"])[0] == ledger.cash
    return tuple(result)


def sim_data(rng, world, days):
    sign = rng.choice((-1,1), (days,5,4))
    side = np.array([-1,1])
    x = sign[:,:,None,:] * side[None,None,:,None]
    preferred = x[:,:,:,0] == 1
    noise = rng.choice((-1,1),(days,5,2))
    if world == "MODERATE":
        target = np.where(preferred,25000,-25000) + 18000*noise
    elif world == "RARE":
        target = np.where(preferred,np.where(rng.random((days,5,2)) < .1,400000,-10000),
                          -25000+18000*noise)
    else:
        target = 40000*noise
    # Contemporaneous-only field explains a move already present in the entry quote.
    quotes = np.where(preferred,5500,4500) if world == "CONTEMPORANEOUS" else np.full_like(target,5000)
    result = np.zeros((*target.shape,2),dtype=np.int64)
    variants = {}
    for premium, goal in set(zip(quotes.ravel(), target.ravel())):
        # Prices are the same across clocks and contract sides in these templates.
        e = episode(CLOCKS[0], -1, int(premium), int(goal))
        variants[premium,goal] = tuple(outcome(e,delay).net for delay in DELAYS)
        condition = (quotes==premium)&(target==goal)
        result[condition] = variants[premium,goal]
    return x, quotes, target, result


def picks(est, ctrl=None):
    # Cross-check this array operation against the predecessor selector in tests.
    # The side on index 1 wins exact ties.
    mins = est.min(axis=-1)
    chosen = (mins[...,1] >= mins[...,0]).astype(np.int8)
    comparison = (est > 0).all(axis=-1)
    if ctrl is not None:
        comparison &= (est > ctrl).all(axis=-1)
    eligible = np.take_along_axis(comparison, chosen[...,None], axis=-1)[...,0]
    return np.where(eligible, chosen, -1)


def book(orders, quote, goals, cache=None, *, audit=False):
    output = np.zeros((len(orders),2,3),dtype=np.int64)
    for arm, delay in enumerate(DELAYS):
        pnl, vault = 0,0
        unresolved = False
        for day, choices in enumerate(orders):
            if unresolved or np.all(choices<0):
                continue
            es = tuple(None if side < 0 else episode(CLOCKS[k], 2*int(side)-1,
                       int(quote[day,k,side]),int(goals[day,k,side]))
                       for k,side in enumerate(choices))
            opening = OPENING+pnl-vault
            budget = max(0,min(MAX_RISK,opening-FLOOR))
            key = (es, delay, opening, budget)
            if cache is None or key not in cache:
                result = dispatch(es,delay,opening,budget,audit=audit)
                if cache is not None:
                    cache[key] = result
            else:
                result = cache[key]
            output[day,arm] = result
            pnl += result[0]
            vault = max(vault,pnl//2,0)
            unresolved = bool(result[2])
    return output


def summary(book_result):
    return [dict(net=int(rows[:,0].sum()), funded_dates=int(np.count_nonzero(rows[:,1])),
                 campaigns=int(rows[:,1].sum()), unresolved=int(rows[:,2].sum()))
            for rows in book_result.transpose(1,0,2)]


def predict(x, y, support, start, feature):
    fit_end = start-15
    span = np.flatnonzero(support[:fit_end])[-60:]
    if len(span) < 30 or len(span)*10 < 300:
        return None
    assert span[-1] < start-15 < start-10 < start
    train = x[span,:,:,feature].reshape(-1,1)
    train_y = y[span].reshape(-1,2)
    center, scale, coef = weighted_fit(train,train_y,np.full(len(train),.1),None)
    fitted = coef[0] + (x[start-15:min(len(x),start+5),:,:,feature,None]-center)/scale @ coef[1:]
    # One time/contract bin per clock pair, with prior shrinkage equivalent
    # to 15 action weights, as in the accepted time baseline.
    prior = train_y.mean(axis=0)
    clock = y[span].sum(axis=(0,2))
    base = (clock+15*prior)/(2*len(span)+15)
    control = np.broadcast_to(base[None,:,None,:], fitted.shape).copy()
    seed = support[fit_end:start-10]
    if seed.any():
        actual = y[fit_end:start-10][seed]
        fitted += (actual-fitted[:5][seed]).mean(axis=(0,1,2))
        control += (actual-control[:5][seed]).mean(axis=(0,1,2))
    return fitted[5:],control[5:]


def evaluate_panel(x, quotes, goals, y, support, signs):
    count = len(x)
    filled = np.zeros((4,count,2,3),dtype=np.int64)
    baselines = np.zeros_like(filled)
    gate_tallies = np.zeros((4,3),dtype=int)
    gate_reasons = {}
    choices_outer = np.full((4,count,5),-1,dtype=np.int8)
    control_outer = choices_outer.copy()
    for start in range(45,count,5):
        section = slice(start-10,min(count,start+5))
        for feature in range(4):
            prediction = predict(x,y,support,start,feature)
            if prediction is None:
                gate_tallies[feature,0] += 1
                continue
            yhat, baseline = prediction
            choices = picks(yhat,baseline)
            compare = picks(baseline)
            choices[~support[section]], compare[~support[section]] = -1,-1
            cache = {}
            actual = book(choices[:10],quotes[section][:10],goals[section][:10],cache)
            control = book(compare[:10],quotes[section][:10],goals[section][:10],cache)
            state,_ = gate_reason(summary(actual),summary(control),int((choices[:10]>=0).sum()))
            gate_reasons[state] = gate_reasons.get(state,0)+1
            eligible = state == "ECONOMICALLY_ADMITTED"
            gate_tallies[feature,1+int(eligible)] += 1
            stop = min(count,start+5)
            if eligible:
                choices_outer[feature,start:stop] = choices[10:]
            control_outer[feature,start:stop] = compare[10:]
    for feature in range(4):
        cache = {}
        filled[feature] = book(choices_outer[feature], quotes, goals, cache)
        baselines[feature] = book(control_outer[feature], quotes, goals, cache)
    d = (filled[:,45:,:,0] - baselines[:,45:,:,0]).astype(float)
    denominator = np.sqrt((d*d).sum(axis=1))
    denominator[denominator==0] = 1.
    t = d.sum(axis=1)/denominator
    statistics = t.min(axis=1)
    best = int(np.argmax(statistics))
    draws = np.einsum("nd,kda->nka",signs[:,:count-45],d,optimize=True)/denominator
    maxima = draws.min(axis=2).max(axis=1)
    p = (1+int(np.count_nonzero(maxima>=statistics[best])))/(1+len(maxima))
    economic = (filled[best,:,:,0].sum(axis=0)>0).all()
    return dict(detected=bool(economic and p <= .05), selected=best, p=p, gates=gate_tallies.tolist(),
                reasons=gate_reasons, best_stats=statistics[best], evaluated_days=count-45,
                candidate=summary(filled[best]), baseline=summary(baselines[best]))


def interval(k,n):
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,
            float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]


def report(rows):
    n=len(rows)
    k=sum(r["detected"] for r in rows)
    reasons={}
    for row in rows:
        for key,value in row["reasons"].items():
            reasons[key]=reasons.get(key,0)+value
    return dict(panels=n, detections=k, proportion=k/n, exact_95=interval(k,n),
                selected=[sum(r["selected"]==i for r in rows) for i in range(4)],
                mean_gates=np.array([r["gates"] for r in rows]).mean(axis=0).tolist(),
                gate_reasons=reasons,
                median_best_net_paise=np.median([[e["net"] for e in r["candidate"]] for r in rows],axis=0).tolist())


def score(world, lo, hi, sensitivity=False):
    guard("pipeline")
    assert world in WORLDS and 0 <= lo < hi <= 1000
    names=[]
    for j in range(lo,hi):
        rng=np.random.default_rng(np.random.SeedSequence([SPECS["seed"],WORLDS.index(world),j]))
        x,quote,goals,y=sim_data(rng,world,200)
        signs=rng.choice((-1.,1.),(SPECS["null_draws"],155))
        outputs={"DENSE":evaluate_panel(x,quote,goals,y,np.ones(200,dtype=bool),signs)}
        if sensitivity:
            # Actual measured B/L funded cadence is represented by deterministic
            # B and L historical date masks. Fit only sees supported dates.
            from evidence43 import cadence_masks
            for name,mask in cadence_masks().items():
                n=len(mask)
                outputs[name]=evaluate_panel(x[:n],quote[:n],goals[:n],y[:n],mask,signs)
        names.append(outputs)
    path=LOCAL/f"pipeline-{world}-{lo:04}-{hi:04}.json"
    write_once(path,names)
    print(world,lo,hi,{name:report([r[name] for r in names])["detections"] for name in names[0]},flush=True)


def aggregate():
    guard("pipeline")
    full={}
    for world in WORLDS:
        rows=[]
        for lo in range(0,1000,250):
            rows += R.read(LOCAL/f"pipeline-{world}-{lo:04}-{lo+250:04}.json")
        assert len(rows)==1000 and all("DENSE" in r for r in rows)
        full[world]={name:report([r[name] for r in rows if name in r]) for name in rows[0]}
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(LOCAL.glob("pipeline-*.json"))}
    write_once(HERE/"pipeline43.json",dict(results=full, receipts=manifest, specification=SPECS))
    print({w:{k:v["detections"] for k,v in d.items()} for w,d in full.items()})


if __name__ == "__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":
        freeze("pipeline",("pipeline43.py","test43.py","evidence43.py","cadence43.json"),SPECS,
               (PREVIOUS/"models42.py", PREVIOUS.with_name("2026-11-27-expiry-en446")/"repair41.py",
                PREVIOUS.with_name("2026-11-26-expiry-en421")/"capital39.py"))
    elif cmd=="aggregate":
        aggregate()
    elif cmd=="score":
        score(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),len(sys.argv)>5)
    else:
        raise ValueError(cmd)
