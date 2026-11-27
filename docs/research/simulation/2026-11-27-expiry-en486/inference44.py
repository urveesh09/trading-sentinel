"""Known-answer tests for descriptive sign flips and two sequential estimands."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import sys

from common44 import HERE, OLD, ancestors, freeze, guard, read, write

ancestors()
import numpy as np
from pipeline43 import interval

LOSS = 1_000_000  # paise; simulation outcomes explicitly stay above -LOSS
BET = (.01, .03, .10, .30)
LEVEL = .025  # .05 familywise for two predeclared policy identities per method
N = 2048
DRAWS = 399
SEED = 490_486
SCENARIOS = ("SYMMETRIC_NULL", "RIGHT_SKEW_NULL", "LEFT_SKEW_NULL", "CLUSTERED_CONDITIONAL_NULL",
             "REGIME_CONDITIONAL_NULL", "UNCONDITIONAL_ONLY", "MODERATE_ALT", "RARE_ALT")
SETUP = dict(days=200, panels=N, seed=SEED, sign_draws=DRAWS, cash_loss_bound_paise=LOSS,
             methods=["DESCRIPTIVE_SIGN_FLIP", "CONDITIONAL_CASH_E", "CONDITIONAL_UTILITY_E"],
             bets=BET, per_policy_alpha=LEVEL, two_policy_family_alpha=2 * LEVEL,
             inference_methods_separate_estimands=True, scenarios=SCENARIOS,
             sign_flip_look="terminal only", e_look="every elapsed session, time-uniform max",
             cadence="exact ordinary archive funded-date masks, 1 outcome per funded date",
             forward_market_hypotheses_registered=0)


def e_logs(x):
    x = np.asarray(x, dtype=np.float64)
    if not np.isfinite(x).all() or np.any(x < -1):
        raise ValueError("The claimed loss bound does not cover these observations")
    fractions = np.asarray(BET)
    # log(1 + fraction*x) without an intermediate gross-cash overflow.
    factors = np.log1p(x[..., None] * fractions)
    return np.logaddexp.reduce(np.cumsum(factors, axis=-2), axis=-1) - np.log(len(BET))


def utility(x):
    x = np.asarray(x, dtype=np.float64)
    if not np.isfinite(x).all() or np.any(x < -1):
        raise ValueError("Utility input exceeds its admitted loss bound")
    result = x.copy()
    keep = x >= 0
    result[keep] = 1 - 1 / (1 + x[keep])
    return result


@lru_cache(maxsize=None)
def signs(days):
    if days <= 10:
        return np.array(list(product((-1., 1.), repeat=days))).T, True
    return np.random.default_rng(SEED + days).choice((-1., 1.), (days, DRAWS)), False


def sign_p(paths):
    n = paths.shape[-1]
    flips, exact = signs(n)
    flat = paths.reshape(-1, n)
    value = (flat @ flips >= flat.sum(axis=1, keepdims=True) - 1e-12).sum(axis=1)
    p = value / flips.shape[1] if exact else (1 + value) / (1 + flips.shape[1])
    return p.reshape(paths.shape[:-1])


def payoff(rng, scenario, shape):
    if scenario == "SYMMETRIC_NULL":
        return rng.choice((-.05, .05), shape)
    if scenario == "UNCONDITIONAL_ONLY":
        # An unobserved panel-level regime changes the conditional expectation
        # once any of its outcomes has been observed.
        return np.broadcast_to(rng.choice((-.06, .06), (*shape[:-1], 1)), shape).copy()
    p = np.full(shape, .05)
    scale = np.full(shape, .015)
    if scenario == "LEFT_SKEW_NULL":
        p.fill(.95)
        scale.fill(.04)
    if scenario == "REGIME_CONDITIONAL_NULL":
        p[..., 50:100] = .1
        p[..., 150:] = .3
        scale[..., 50:150] = .025
    draws = rng.random(shape)
    if scenario == "CLUSTERED_CONDITIONAL_NULL":
        for k in range(1, shape[-1]):
            # After a loss the probability of another loss rises. Conditional
            # centering changes the rare positive magnitude by the same state.
            p[..., k] = np.where(draws[..., k-1] < p[..., k-1], .25, .04)
    value = scale * (draws < p) / p - scale
    if scenario == "MODERATE_ALT":
        return rng.choice((-.015, .065), shape)
    if scenario == "RARE_ALT":
        return np.where(draws < .1, .40, -.010)
    return value


def rate(hits):
    k = int(np.count_nonzero(hits))
    return dict(rejections=k, trials=len(hits), exact_95=interval(k, len(hits)))


def measure(x, incumbent, mask):
    x, incumbent = x[..., mask], incumbent[..., mask]
    pp = sign_p(x)
    e = e_logs(x)
    pair_e = e_logs((utility(x) - utility(incumbent)) / 2)
    threshold = -np.log(LEVEL)
    decisions = {
        "sign_flip_terminal": pp <= LEVEL,
        "cash_e_ever": e.max(axis=-1) >= threshold,
        "utility_e_ever": pair_e.max(axis=-1) >= threshold,
    }
    return dict(
        observations=x.shape[-1],
        results={method: dict(each=[rate(hits[:, j]) for j in range(hits.shape[1])],
                              any_policy=rate(hits.any(axis=1))) for method, hits in decisions.items()},
        candidate_mean_cash_all_observed_paise=float(x.mean() * LOSS),
        paired_mean_utility=float((utility(x)-utility(incumbent)).mean()),
        hindsight_positive_only_bet_crossings=rate(
            np.log1p(.30*np.maximum(x, 0)).sum(axis=-1).max(axis=-1) >= threshold))


def historical():
    from evidence43 import archived
    rows = {}
    for index, source in product(("NIFTY", "SENSEX"), ("B", "L", "P21")):
        doc, ref = archived(source, index)
        book = {}
        for arm, arm_rows in doc["wallet"].items():
            days = arm_rows["days"]
            raw = np.asarray([int(round(d["result"]["net"]*100)) for d in days], dtype=np.int64)
            log_e = e_logs(raw / LOSS)
            book[arm] = dict(net_paise=int(raw.sum()), worst_paise=int(raw.min()), dates=len(raw),
                             log_e_terminal=float(log_e[-1]), log_e_max=float(log_e.max()),
                             sign_flip_terminal_descriptive=float(sign_p(raw[None, :].astype(float))[0]))
        rows[f"{index}|{source}"] = dict(source_hash=ref["sha256"], books=book)
    return rows


def prepare():
    # Small-support oracle: the conditional expected product is exactly one
    # under skewed mean zero even though ordinary sign invariance fails.
    support = np.array([-.025, .475])
    probabilities = np.array([.95, .05])
    path = np.array(list(product(support, repeat=3)))
    weights = np.array([np.prod([probabilities[int(w > 0)] for w in row]) for row in path])
    exact = float(weights @ np.exp(e_logs(path)[:, -1]))
    assert abs(exact - 1) < 1e-12
    freeze("inference-v2", [Path(__file__), OLD / "pipeline43.py", OLD / "cadence43.json"],
           SETUP | dict(exact_skewed_three_step_expected_e=exact))


def run():
    guard("inference-v2")
    data = read(OLD / "cadence43.json")
    masks = {"DENSE": np.ones(200, dtype=bool)}
    for key, row in data.items():
        masks[key] = np.pad(np.asarray(row["funded"]) > 0, (0, 200-len(row["funded"])))
    results = {}
    for idx, world in enumerate(SCENARIOS):
        rng = np.random.default_rng(np.random.SeedSequence([SEED, idx]))
        x = payoff(rng, world, (N, 2, 200))
        incumbent_world = "RIGHT_SKEW_NULL" if world.endswith("_ALT") else world
        y = payoff(rng, incumbent_world, x.shape)
        results[world] = {name: measure(x, y, mask) for name, mask in masks.items()}
    write(HERE / "inference44.json", dict(setup=SETUP, synthetic=results, historical=historical(),
        history_role="selected exposed history, descriptive only",
        qualification="no registered prospective real observations"))
    print({world: [k["any_policy"]["rejections"] for k in panels["DENSE"]["results"].values()]
           for world, panels in results.items()}, flush=True)


if __name__ == "__main__":
    {"freeze": prepare, "score": run}[sys.argv[1]]()
