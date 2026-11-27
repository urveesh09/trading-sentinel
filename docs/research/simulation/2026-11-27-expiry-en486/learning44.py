"""Vary observation support while preserving the sparse funded opportunity mask."""
from collections import Counter
from pathlib import Path
import sys

from common44 import HERE, OLD, ancestors, freeze, guard, read, write

ancestors()
import numpy as np
from pipeline43 import book, interval, picks, sim_data, summary
from models42 import weighted_fit
from repair41 import gate_reason

ROLES = ("FUNDED_ONLY", "THESIS_INTENTS", "MATCHED_OPPORTUNITIES")
WORLDS = ("NULL", "MODERATE", "RARE", "SHIFTED_MODERATE")
TRIALS = 256
SEED = 494_486
SETUP = dict(seed=SEED, panels=TRIALS, days=200, worlds=WORLDS, masks=ROLES, feature=0,
             fit_dates=[30,60], minimum_action_rows=300, offset_dates=5, gate_dates=10, outer_dates=5,
             trade_opportunity="exact archived date cadence and one fixed clock per supported date; immutable across masks",
             observation="each date with admitted labels supports five synthetic clocks and two sides",
             thesis="funded dates plus deterministic pre-outcome hash selection of 35% of other dates",
             source_weight="1 for source-domain dates, 0.25 otherwise; uniform actions within each date",
             gate="same funded-campaign requirements and paid comparisons as EN477",
             shifted="reverse payoff-side association only on non-source dates; never change traded domain",
             support_diagnostic="also record ungated outer side choices and paid net separately from accepted gate",
             market_transfer="conditional, off")


def masks(timing):
    date = np.arange(len(timing), dtype=np.int64)
    domain = timing | ((date * 277 + 119) % 997 < 349)
    return domain, {"FUNDED_ONLY": timing, "THESIS_INTENTS": domain,
                    "MATCHED_OPPORTUNITIES": np.ones(len(timing), dtype=bool)}


def prior_prediction(x, y, selected, domain, end, role):
    fit_end = end - 15
    dates = np.flatnonzero(selected[:fit_end])[-60:]
    if len(dates) < 30 or len(dates)*10 < 300:
        return None
    assert dates.max() < fit_end
    weights = np.ones(len(dates)) if role != "MATCHED_OPPORTUNITIES" else np.where(domain[dates], 1., .25)
    train = x[dates, :, :, 0].reshape(-1, 1)
    targets = y[dates].reshape(-1, 2)
    center, scale, coef = weighted_fit(train, targets, np.repeat(weights*.1, 10), None)
    horizon = x[fit_end:end+5, :, :, 0, None]
    fitted = coef[0] + (horizon-center)/scale @ coef[1:]
    prior = np.average(y[dates].mean(axis=(1,2)), axis=0, weights=weights)
    clock = np.einsum("d,dcsa->ca", weights, y[dates])
    baseline = np.broadcast_to(((clock+15*prior)/(2*sum(weights)+15))[None,:,None,:], fitted.shape).copy()
    calibration = selected[fit_end:fit_end+5]
    if calibration.any():
        realized = y[fit_end:fit_end+5][calibration]
        fitted += (realized-fitted[:5][calibration]).mean(axis=(0,1,2))
        baseline += (realized-baseline[:5][calibration]).mean(axis=(0,1,2))
    return fitted[5:], baseline[5:]


def panel(x, quotes, goal, y, timing, domain, support, role, cache):
    counts = Counter()
    candidates = np.full((len(timing), 5), -1, dtype=np.int8)
    ungated = candidates.copy()
    predicted_side = candidates.copy()
    controls = candidates.copy()
    for start in range(45,len(timing),5):
        batch = prior_prediction(x, y, support, domain, start, role)
        if batch is None:
            counts["FIT_UNSUPPORTED"] += 1
            continue
        counts["FIT_SUPPORTED"] += 1
        end = min(len(timing), start+5)
        section = slice(start-10,end)
        yh, base = batch
        available = timing[section]
        pred = picks(yh, base)
        baseline = picks(base)
        intended_side = yh.min(axis=-1).argmax(axis=-1)
        for choice in (pred, baseline, intended_side):
            choice[~available] = -1
            choice[:,1:] = -1
        ungated[start:end] = pred[10:]
        predicted_side[start:end] = intended_side[10:]
        controls[start:end] = baseline[10:]
        verify = slice(start-10,start)
        paid = book(pred[:10], quotes[verify], goal[verify], cache)
        ctl = book(baseline[:10], quotes[verify], goal[verify], cache)
        status, _ = gate_reason(summary(paid), summary(ctl), int(np.count_nonzero(pred[:10] >= 0)))
        counts[status] += 1
        if status == "ECONOMICALLY_ADMITTED":
            candidates[start:end] = pred[10:]
    trade, diag, base = (book(v, quotes, goal, cache) for v in (candidates, ungated, controls))
    valid = predicted_side[:,0] >= 0
    correct = (predicted_side[:,0] == (x[:,0,:,0] > 0).argmax(axis=1)) & valid
    return counts, dict(gated=trade[:, :, 0].sum(axis=0), ungated=diag[:, :, 0].sum(axis=0),
                        control=base[:, :, 0].sum(axis=0),
                        gated_dates=(trade[:, :, 1] > 0).sum(axis=0),
                        ungated_dates=(diag[:, :, 1] > 0).sum(axis=0),
                        diagnostic_correct=int(correct.sum()), diagnostic_possible=int(valid.sum()))


def run():
    guard("learning")
    cadence = read(OLD / "cadence43.json")
    regimes = {}
    for name in ("NIFTY_B", "NIFTY_L", "NIFTY_P21", "SENSEX_B", "SENSEX_P21", "DENSE"):
        if name == "DENSE":
            regimes[name] = np.ones(200, dtype=bool)
        else:
            regimes[name] = np.asarray(cadence[name]["funded"]) > 0
    out = {}
    for wid, world in enumerate(WORLDS):
        out[world] = {}
        for name, timing in regimes.items():
            domain, observed = masks(timing)
            m = {}
            for role in ROLES:
                m[role] = {"counts":Counter(), "net": [], "captured": [], "actions": Counter()}
            for trial in range(TRIALS):
                rng = np.random.default_rng(np.random.SeedSequence([SEED,wid,trial]))
                x, q, goals, y = sim_data(rng,"MODERATE" if world == "SHIFTED_MODERATE" else world,len(timing))
                if world == "SHIFTED_MODERATE":
                    q[~domain] = q[~domain, :, ::-1]
                    goals[~domain] = goals[~domain, :, ::-1]
                    y[~domain] = y[~domain, :, ::-1]
                cache = {}
                for role in ROLES:
                    counts, z = panel(x,q,goals,y,timing,domain,observed[role],role,cache)
                    results = m[role]
                    results["counts"].update(counts)
                    results["net"].append([z[k].tolist() for k in ("gated","ungated","control")])
                    results["captured"].append(bool((z["gated"]>0).all() and (z["gated"]>z["control"]).all()))
                    results["actions"].update({k: int(z[k]) for k in ("diagnostic_correct","diagnostic_possible")})
                    for k in ("gated_dates","ungated_dates"):
                        for arm,value in enumerate(z[k]):
                            results["actions"][f"{k}_{arm}"] += int(value)
            out[world][name] = {}
            for role, results in m.items():
                cases = int(sum(results["captured"]))
                out[world][name][role] = dict(
                    observed_dates=int(observed[role].sum()), trading_mask_dates=int(timing.sum()),
                    total_gate_outcomes=dict(results["counts"]), totals=dict(results["actions"]),
                    avg_net_paise=dict(zip(("gated","ungated","control"),
                                            np.mean(results["net"],axis=0).tolist(), strict=True)),
                    positive_advancing_panels=cases, panel_count=TRIALS,
                    positive_advancing_exact_95=interval(cases,TRIALS))
        print(world,"complete",flush=True)
    write(HERE/"learning44.json", dict(setup=SETUP, results=out,
          statistical_scope="Fraction with paid historical-style gate and positive improvement, not a hypothesis test",
          transfer="No market training without independent received inputs."))


def prepare():
    freeze("learning", [Path(__file__), OLD/"pipeline43.py", OLD/"cadence43.json", HERE/"inference-v2-freeze.json"], SETUP)


if __name__ == "__main__":
    {"freeze":prepare,"score":run}[sys.argv[1]]()
