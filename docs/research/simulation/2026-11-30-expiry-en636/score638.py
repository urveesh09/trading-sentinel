"""EN638 scoring from the engine run: criteria, random-candidate control and the anatomy tables.

    python -B score638.py <results638.json> <gate637.json> <out.json>

Refuses unless the EN637 gate passed. Evaluation dates are 2025-26; the 2024 fit dates are reported apart.
Criteria (PROPOSAL EN638, evaluation dates only): 1 support >= 20 trades on >= 15 dates (else SUPPORT_BLOCKED);
2 net > 0 at the standard marks; 3 net > 0 without its two best dates; 4 one-sided date-level bootstrap p < .05;
5 above the 95th percentile of the random-candidate control; 6 net > 0 at 2x marks.
PASS = all six; LEAD = 2 and 3 pass but 4 or 5 fails; FAIL otherwise.
Money is rupees, net of buy fees and exercise costs. Seeds: control 638_001, bootstrap 638_002.
"""
from pathlib import Path
import json
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data636 as D  # noqa: E402
import est636 as E  # noqa: E402
import policy638 as P  # noqa: E402
import tickets636 as T  # noqa: E402
from docs.research.simulation.expiry_replay.bars import BarTape, BarView  # noqa: E402

DRAWS, BOOT = 1000, 10_000
SEEDS = dict(control=638_001, bootstrap=638_002)
LABEL = re.compile(r"EN638 t=(\d+) K=([\d.]+) (CE|PE) edge=(-?\d+) fv=(-?[\d.]+) ref=(\d+)")
BANDS = {"15:15-15:19": range(15, 20), "15:20-15:24": range(20, 25), "15:25-15:28": range(25, 29)}


def trades(books, arm):
    """One record per filled position of `arm`, plus attempt bookkeeping, keyed by date."""
    out, attempts = [], dict(dates=0, dates_with_cue=0, cues=0, funded=0, nonfill=0)
    for key, book in books.items():
        _, date, name = key.split("|")
        if name != arm:
            continue
        attempts["dates"] += 1
        attempts["cues"] += len(book["trace"])
        attempts["dates_with_cue"] += bool(book["trace"])
        attempts["funded"] += sum(a["result"] == "FUNDED" for a in book["trace"])
        attempts["nonfill"] += sum(a["result"] == "NONFILL" for a in book["trace"])
        for a in book["trace"]:
            if a["result"] != "FUNDED":
                continue
            buy, out_order = book["orders"][0], book["orders"][-1]
            m = LABEL.match(a["label"])
            t, strike, right, edge, fv, ref = int(m[1]), float(m[2]), m[3], int(m[4]), float(m[5]), int(m[6])
            outlay = buy["premium"] + buy["fees"]
            out.append(dict(date=date, t=t, fill_t=(buy["proxy_open"] - 54000) // 60, strike=strike, right=right,
                            edge=edge / 100, fv=fv, ref=ref / 100, paid=buy["premium"] / buy["units"] / 100,
                            outlay=outlay / 100, gross=out_order["premium"] / 100, out_fee=out_order["fees"] / 100,
                            net=book["realized_net"] / 100, itm=out_order["premium"] > 0,
                            risk_peak=book["risk_peak"] / 100, token=a["token"], brokerage_if_itm=2360 / 100))
    return out, attempts


def is_eval(date):
    return date[:4] in ("2025", "2026")


def date_net(rows):
    by = {}
    for r in rows:
        by[r["date"]] = by.get(r["date"], 0.0) + r["net"]
    return by


def summary(rows):
    if not rows:
        return dict(trades=0)
    net = np.array([r["net"] for r in rows])
    return dict(trades=len(rows), dates=len({r["date"] for r in rows}), net=round(float(net.sum()), 2),
                mean=round(float(net.mean()), 2), median=round(float(np.median(net)), 2),
                win_pct=round(100 * float((net > 0).mean()), 1), best=round(float(net.max()), 2),
                worst=round(float(net.min()), 2), itm_pct=round(100 * float(np.mean([r["itm"] for r in rows])), 1),
                mean_paid=round(float(np.mean([r["paid"] for r in rows])), 2))


def without_two_best(rows):
    by = date_net(rows)
    best = sorted(by, key=by.get, reverse=True)[:2]
    return round(sum(v for d, v in by.items() if d not in best), 2), best


def bootstrap(rows, seed):
    by = np.array(list(date_net(rows).values()))
    rng = np.random.default_rng(seed)
    boots = by[rng.integers(0, len(by), size=(BOOT, len(by)))].mean(axis=1)
    return dict(dates=len(by), mean_per_date=round(float(by.mean()), 2),
                ci95=[round(float(np.percentile(boots, 2.5)), 2), round(float(np.percentile(boots, 97.5)), 2)],
                p_mean_le_0=round(float((boots <= 0).mean()), 4))


def control(rows, params, model, seed):
    """Random candidate at EN638's own decision minute: members of the same eligible set, fillable, same fill."""
    rng = np.random.default_rng(seed)
    pools, own = [], []
    for r in rows:
        spec = D.session(r["date"])
        tape = BarTape(spec)
        ceiling = P.ceiling(spec)
        clock = 54000 + 60 * r["t"]
        cands = [c for c in P.members(BarView(tape, clock, 60, True), model, params) if c["affordable"]]
        nets = []
        for c in cands:
            row = T.run_ticket(tape, clock, c["token"], 6, "hold", ceiling)
            if row["orders"]:
                nets.append(row["realized_net"] / 100)
        chosen = [c for c in cands if c["token"] == r["token"]]
        assert chosen and len(nets) >= 1, (r["date"], r["t"])
        pools.append(np.array(nets))
        own.append(r["net"])
    totals = np.zeros(DRAWS)
    for pool in pools:
        totals += pool[rng.integers(0, len(pool), size=DRAWS)]
    return dict(draws=DRAWS, trades=len(pools), eligible_members=dict(mean=round(float(np.mean([len(p) for p in pools])), 1),
                min=int(min(len(p) for p in pools)), max=int(max(len(p) for p in pools))),
                control_mean_per_trade=round(float(np.mean([p.mean() for p in pools])), 2),
                control_total=dict(p5=round(float(np.percentile(totals, 5)), 0), p50=round(float(np.percentile(totals, 50)), 0),
                                   p95=round(float(np.percentile(totals, 95)), 0), mean=round(float(totals.mean()), 0)),
                en638_total=round(float(sum(own)), 0), en638_percentile=round(float((totals < sum(own)).mean() * 100), 1)), \
        float(np.percentile(totals, 95))


def decile_table(rows):
    rows = sorted(rows, key=lambda r: r["edge"])
    out = []
    for i, part in enumerate(np.array_split(np.arange(len(rows)), min(10, len(rows)))):
        sel = [rows[j] for j in part]
        out.append(dict(decile=i + 1, trades=len(sel), mean_predicted_edge=round(float(np.mean([r["edge"] for r in sel])), 2),
                        mean_realised_net=round(float(np.mean([r["net"] for r in sel])), 2)))
    return out


def anatomy(rows):
    out = dict(by_year={y: summary([r for r in rows if r["date"].startswith(y)]) for y in ("2025", "2026")},
               by_clock={n: summary([r for r in rows if r["t"] in rg]) for n, rg in BANDS.items()},
               by_settlement=dict(in_the_money=summary([r for r in rows if r["itm"]]),
                                  worthless=summary([r for r in rows if not r["itm"]])),
               by_side={s: summary([r for r in rows if r["right"] == s]) for s in ("CE", "PE")},
               edge_deciles=decile_table(rows))
    by = date_net(rows)
    ranked = sorted(by.items(), key=lambda kv: kv[1])
    out["worst_dates"] = [dict(date=d, net=round(v, 2)) for d, v in ranked[:3]]
    out["best_dates"] = [dict(date=d, net=round(v, 2)) for d, v in ranked[-3:]]
    total_win = sum(v for v in by.values() if v > 0)
    out["share_of_gross_wins_from_top_date"] = round(max(by.values()) / total_win, 3) if total_win > 0 else None
    return out


def main(results_path, gate_path, out_path):
    out_path = Path(out_path)
    if out_path.exists():
        raise FileExistsError(out_path)
    gate = json.loads(Path(gate_path).read_text(encoding="utf-8"))
    if not gate["gate"]["pass_"]:
        raise SystemExit("EN637 gate failed: EN638 is NOT_OPENED")
    run = json.loads(Path(results_path).read_text(encoding="utf-8"))
    books = run["books"]
    fit = json.loads((HERE / "fit636.json").read_text(encoding="utf-8"))
    model = E.Model(**fit["model"])
    study = json.loads((HERE / "study638.json").read_text(encoding="utf-8"))
    params = study["arms"]["main"]["parameters"]
    res = dict(freeze=run["freeze"], freeze_sha256=run["freeze_sha256"], arms={})
    allrows = {}
    for arm in study["arms"]:
        rows, att = trades(books, arm)
        allrows[arm] = rows
        ev = [r for r in rows if is_eval(r["date"])]
        fi = [r for r in rows if not is_eval(r["date"])]
        ev_att = trades({k: v for k, v in books.items() if is_eval(k.split("|")[1])}, arm)[1]
        res["arms"][arm] = dict(evaluation=summary(ev), fit_dates=summary(fi), evaluation_attempts=ev_att,
                                all_attempts=att,
                                brokerage_zero_payoff_adjustment=round(sum(r["brokerage_if_itm"] for r in ev if r["itm"]), 2))
    main_ev = [r for r in allrows["main"] if is_eval(r["date"])]
    verdict = dict(criteria={})
    verdict["criteria"]["1_support"] = dict(trades=len(main_ev), dates=len({r["date"] for r in main_ev}),
                                            ok=len(main_ev) >= 20 and len({r["date"] for r in main_ev}) >= 15)
    if verdict["criteria"]["1_support"]["ok"]:
        c2 = sum(r["net"] for r in main_ev)
        c3, best = without_two_best(main_ev)
        boot = bootstrap(main_ev, SEEDS["bootstrap"])
        ctl, p95 = control(main_ev, params, model, SEEDS["control"])
        mark2 = [r for r in allrows["mark2x"] if is_eval(r["date"])]
        c6 = sum(r["net"] for r in mark2)
        verdict["criteria"].update({
            "2_net_positive": dict(net=round(c2, 2), ok=c2 > 0),
            "3_without_two_best": dict(net=c3, removed=best, ok=c3 > 0),
            "4_bootstrap_p": dict(boot, ok=boot["p_mean_le_0"] < .05),
            "5_above_control_p95": dict(en638_total=round(c2, 2), control_p95=round(p95, 2), ok=c2 > p95),
            "6_net_positive_at_2x_marks": dict(net=round(c6, 2), trades=len(mark2), ok=c6 > 0)})
        ok = {k: v["ok"] for k, v in verdict["criteria"].items()}
        verdict["label"] = ("PASS" if all(ok.values()) else
                            "LEAD" if ok["2_net_positive"] and ok["3_without_two_best"] and not (
                                ok["4_bootstrap_p"] and ok["5_above_control_p95"]) else "FAIL")
        verdict["control"] = ctl
        res["anatomy_main_evaluation"] = anatomy(main_ev)
    else:
        verdict["label"] = "SUPPORT_BLOCKED"
    res["verdict"] = verdict
    res["fit_dates_main_and_thr75"] = dict(main=summary([r for r in allrows["main"] if not is_eval(r["date"])]),
                                          thr75=summary([r for r in allrows["thr75"] if not is_eval(r["date"])]))
    out_path.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(verdict["label"], json.dumps({k: v.get("ok") for k, v in verdict["criteria"].items()}))


if __name__ == "__main__":
    main(*sys.argv[1:4])
