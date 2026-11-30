"""EN636 random batting: seeded draws from the engine-priced ticket table, tables and the control test.

    python -B score636.py <tickets636.json> <out.json>

Arms (PROPOSAL EN636): R-CHEAP and R-ATM. Run r = one ticket per expiry per arm: a (clock, side) pair drawn
uniformly among the pairs that have a fillable ticket (AMENDMENT A2.6), then a ticket uniformly inside it.
2,000 runs per arm, seeds below. All money here is rupees, net of buy fees and exercise (or sale) costs.
"""
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

N_RUNS, BOOT, PLAYERS = 2000, 10_000, 1_000_000
SEEDS = dict(R_CHEAP=636_001, R_ATM=636_002, players=636_003, bootstrap=636_004)
VARIANTS = [f"{m}/{x}" for m in ("1x", "2x", "4x") for x in ("hold", "two_x")]
BANDS = {"15:00-15:09": range(0, 10), "15:10-15:19": range(10, 20), "15:20-15:25": range(20, 26)}


def load(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    flat = []
    for di, day in enumerate(data["dates"]):
        for t in day["tickets"]:
            flat.append((di, day, t))
    return data, flat


def arrays(flat):
    n = len(flat)
    A = {v: dict(filled=np.zeros(n, bool), net=np.zeros(n), outlay=np.zeros(n), proceeds=np.zeros(n),
                 worthless=np.zeros(n, bool), itm=np.zeros(n, bool), sold=np.zeros(n, bool)) for v in VARIANTS}
    meta = dict(date=np.array([d["date"] for _, d, _ in flat]), t=np.array([t["t"] for _, _, t in flat]),
                lot=np.array([d["lot"] for _, d, _ in flat]), cheap=np.array([t["cheap"] for _, _, t in flat]),
                atm=np.array([t["atm"] for _, _, t in flat]), right=np.array([t["right"] for _, _, t in flat]),
                fv=np.array([t.get("fv", np.nan) for _, _, t in flat]),
                paid=np.zeros(n), di=np.array([di for di, _, _ in flat]))
    for i, (_, day, t) in enumerate(flat):
        for v in VARIANTS:
            r = t["runs"][v]
            if not r["filled"]:
                continue
            a = A[v]
            a["filled"][i] = True
            outlay = r["premium"] + r["buy_fee"]
            a["outlay"][i] = outlay / 100
            a["proceeds"][i] = (r["out_gross"] - r["out_fee"]) / 100
            a["net"][i] = r["net"] / 100
            a["worthless"][i] = r["out"] == "SETTLE" and r["out_gross"] == 0
            a["itm"][i] = r["out"] == "SETTLE" and r["out_gross"] > 0
            a["sold"][i] = r["out"] == "SELL"
            if v == "1x/hold":
                meta["paid"][i] = r["premium"] / day["lot"] / 100
        # identical rounding for any variant: net equals proceeds minus outlay
    for v in VARIANTS:
        a = A[v]
        assert np.allclose(a["net"][a["filled"]], (a["proceeds"] - a["outlay"])[a["filled"]], atol=1e-6), v
    return A, meta


def pools(meta, flat, arm, fillable):
    """Per date: list of index arrays, one per (clock, side) pair with at least one fillable ticket.

    Fillable = filled at the standard marks with the hold exit (AMENDMENT A2.6). The first version of this
    function (freeze hash 7582a7c8) forgot the fillable condition; see results636-v1-rejected.json.
    """
    ok = (meta["cheap"] if arm == "R-CHEAP" else meta["atm"]) & fillable
    out = {}
    for i in np.flatnonzero(ok):
        key = (meta["di"][i], meta["t"][i], meta["right"][i])
        out.setdefault(key, []).append(i)
    by_date = {}
    for (di, t, side), idx in sorted(out.items()):
        by_date.setdefault(di, []).append(np.array(idx))
    return by_date


def draw(by_date, n_dates, seed):
    """(N_RUNS, n_dates) ticket indices, -1 where the date has no eligible pair."""
    rng = np.random.default_rng(seed)
    result = np.full((N_RUNS, n_dates), -1, dtype=np.int64)
    for di in range(n_dates):
        pairs = by_date.get(di)
        if not pairs:
            continue
        which = rng.integers(0, len(pairs), size=N_RUNS)
        u = rng.random(N_RUNS)
        for p in range(len(pairs)):
            sel = np.flatnonzero(which == p)
            result[sel, di] = pairs[p][(u[sel] * len(pairs[p])).astype(int)]
    return result


def stats(idx, a):
    """Per-ticket distribution of a flat index array (filled tickets only)."""
    idx = idx[a["filled"][idx]]
    net, out, pro = a["net"][idx], a["outlay"][idx], a["proceeds"][idx]
    mult = pro / out
    return dict(tickets=int(len(idx)), mean_net=round(float(net.mean()), 2), median_net=round(float(np.median(net)), 2),
                pct_worthless=round(100 * float(a["worthless"][idx].mean()), 2),
                pct_sold_early=round(100 * float(a["sold"][idx].mean()), 2),
                pct_2x=round(100 * float((mult >= 2).mean()), 2), pct_5x=round(100 * float((mult >= 5).mean()), 2),
                pct_10x=round(100 * float((mult >= 10).mean()), 2), mean_outlay=round(float(out.mean()), 2),
                mean_proceeds=round(float(pro.mean()), 2))


def per_run(draws, a):
    ok = draws >= 0
    net = np.where(ok & a["filled"][np.where(ok, draws, 0)], a["net"][np.where(ok, draws, 0)], 0.0)
    total = net.sum(axis=1)
    return dict(total_5=round(float(np.percentile(total, 5)), 0), total_50=round(float(np.percentile(total, 50)), 0),
                total_95=round(float(np.percentile(total, 95)), 0), p_total_positive=round(float((total > 0).mean()), 4),
                mean_total=round(float(total.mean()), 0))


def date_bootstrap(draws, a, seed):
    """One-sided: mean net per ticket < 0. Unit = date; statistic = mean of the dates' mean net."""
    ok = draws >= 0
    safe = np.where(ok, draws, 0)
    net = np.where(ok & a["filled"][safe], a["net"][safe], np.nan)
    date_mean = np.nanmean(net, axis=0)
    date_mean = date_mean[~np.isnan(date_mean)]
    rng = np.random.default_rng(seed)
    boots = date_mean[rng.integers(0, len(date_mean), size=(BOOT, len(date_mean)))].mean(axis=1)
    return dict(dates=int(len(date_mean)), mean=round(float(date_mean.mean()), 3),
                ci95=[round(float(np.percentile(boots, 2.5)), 3), round(float(np.percentile(boots, 97.5)), 3)],
                p_mean_ge_0=round(float((boots >= 0).mean()), 4), loses_at_05=bool((boots >= 0).mean() < .05))


def breakdowns(idx, a, meta):
    out = dict(by_year={}, by_clock={}, by_settlement={})
    for year in ("2024", "2025", "2026"):
        sel = idx[np.char.startswith(meta["date"][idx], year)]
        if len(sel):
            out["by_year"][year] = stats(sel, a)
    for name, rng_ in BANDS.items():
        sel = idx[np.isin(meta["t"][idx], list(rng_))]
        if len(sel):
            out["by_clock"][name] = stats(sel, a)
    f = idx[a["filled"][idx]]
    for name, mask in (("in_the_money", a["itm"][f]), ("worthless_or_otm", ~a["itm"][f] & ~a["sold"][f]),
                       ("sold_early", a["sold"][f])):
        if mask.any():
            out["by_settlement"][name] = stats(f[mask], a)
    return out


def players(draws, a, meta, seed):
    """Resample 4 tickets per player from each calendar month's drawn tickets (hold, 1x marks)."""
    rng = np.random.default_rng(seed)
    flat = draws[draws >= 0]
    flat = flat[a["filled"][flat]]
    month = np.array([d[:7] for d in meta["date"][flat]])
    rows, tot = [], dict(players=0, ahead=0, doubled=0, lost_all=0)
    for m in sorted(set(month)):
        pool = flat[month == m]
        pick = pool[rng.integers(0, len(pool), size=(PLAYERS, 4))]
        stake, back = a["outlay"][pick].sum(axis=1), a["proceeds"][pick].sum(axis=1)
        ahead = int((back > stake).sum())
        doubled = int((back >= 2 * stake).sum())
        lost = int(a["worthless"][pick].all(axis=1).sum())
        rows.append(dict(month=m, tickets_in_pool=int(len(pool)), ahead=ahead, doubled=doubled, lost_everything=lost,
                         mean_stake=round(float(stake.mean()), 0), mean_net=round(float((back - stake).mean()), 0)))
        for k, v in (("players", PLAYERS), ("ahead", ahead), ("doubled", doubled), ("lost_all", lost)):
            tot[k] += v
    tot.update(pct_ahead=round(100 * tot["ahead"] / tot["players"], 2), pct_doubled=round(100 * tot["doubled"] / tot["players"], 3),
               pct_lost_everything=round(100 * tot["lost_all"] / tot["players"], 2))
    return dict(players_per_month=PLAYERS, tickets_per_player=4, total=tot, months=rows)


def fv_guard(draws, a, meta):
    """Evaluation dates only (2025-26): tickets bought at or below the EN637 fair value against above it."""
    flat = draws[draws >= 0]
    flat = flat[a["filled"][flat] & ~np.isnan(meta["fv"][flat]) & ~np.char.startswith(meta["date"][flat], "2024")]
    if not len(flat):
        return dict(evaluation_tickets=0)
    below = meta["paid"][flat] <= meta["fv"][flat]
    out = {}
    for name, sel in (("at_or_below_fair_value", below), ("above_fair_value", ~below)):
        idx = flat[sel]
        out[name] = dict(tickets=int(len(idx)), share_pct=round(100 * float(sel.mean()), 2)) | (
            dict(mean_net=round(float(a["net"][idx].mean()), 2), pct_worthless=round(100 * float(a["worthless"][idx].mean()), 2))
            if len(idx) else {})
    return out


def main(tickets_path, out_path):
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(out_path)
    data, flat = load(tickets_path)
    A, meta = arrays(flat)
    n_dates = len(data["dates"])
    result = dict(n_runs=N_RUNS, seeds=SEEDS, dates=n_dates, tickets_in_table=len(flat), arms={})
    for arm, seed in (("R-CHEAP", SEEDS["R_CHEAP"]), ("R-ATM", SEEDS["R_ATM"])):
        by_date = pools(meta, flat, arm, A["1x/hold"]["filled"])
        draws = draw(by_date, n_dates, seed)
        filled_pool = int(sum(len(p) for pairs in by_date.values() for p in pairs))
        block = dict(dates_with_a_ticket=len(by_date), eligible_tickets=filled_pool,
                     pairs_per_date=dict(mean=round(float(np.mean([len(v) for v in by_date.values()])), 1),
                                         min=int(min(len(v) for v in by_date.values())),
                                         max=int(max(len(v) for v in by_date.values()))), variants={})
        for v in VARIANTS:
            a = A[v]
            idx = draws[draws >= 0]
            entry = dict(per_ticket=stats(idx, a), per_run=per_run(draws, a),
                         not_filled_pct=round(100 * float((~a["filled"][idx]).mean()), 3))
            if v in ("1x/hold", "1x/two_x"):
                entry |= breakdowns(idx, a, meta) | dict(test=date_bootstrap(draws, a, SEEDS["bootstrap"]))
            block["variants"][v] = entry
        a = A["1x/hold"]
        block["players"] = players(draws, a, meta, SEEDS["players"])
        block["fv_guard"] = fv_guard(draws, a, meta)
        result["arms"][arm] = block
    out_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    for arm, block in result["arms"].items():
        h = block["variants"]["1x/hold"]
        print(arm, h["per_ticket"], h["test"]["p_mean_ge_0"], h["per_run"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
