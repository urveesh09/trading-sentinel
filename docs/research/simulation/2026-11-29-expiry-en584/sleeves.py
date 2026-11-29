"""EN586 EARLY-only contrast using the shared replay and retained M engine."""
from collections import Counter, defaultdict
from copy import copy
from dataclasses import replace
import sys
from unittest.mock import patch

import archives as A
from attribution import dispatch_plans
import benchmark as B
import benchmark_report as V
import minute_inputs as M
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, bar_cues, simulate
from docs.research.simulation.expiry_replay.bars import BarTape
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

HERE = M.HERE
FREEZE = HERE / "sleeve-freeze.json"
COUNTS = HERE / "EN586-counts.json"


def binding():
    files = [HERE / p for p in ("sleeves.py", "attribution.py", "benchmark-freeze.json",
                                "EN584-results.json", "EN585-results.json", COUNTS.name)]
    files += [M.OLD / "budget-v3-freeze.json", M.OLD / "budget46.py"]
    return dict(files={p.relative_to(A.SIM).as_posix(): digest(p) for p in files},
        active="NIFTY EARLY only versus frozen combined; LATE-only and SENSEX money underpowered",
        normalized="EN584 one-lot C0 clock, eight-percent limit, all 16 cost/arrival scenarios",
        native="If normalized orders differ on two or more dates, run both through BUDGET_ONE_LOT with add=False and native exits",
        min_changed_dates=2)


def normalized(known):
    readback = read(HERE / "EN584-results.json")
    original = readback["normalized_daily_book_hashes"]
    cases = read(HERE / "benchmark-counts.json")["NIFTY"]["sessions"]
    lots = read(B.COVERAGE)["days"]["NIFTY"]
    target = B.LOCAL / "sleeve-books"
    target.mkdir(exist_ok=True)
    measured, compare, changed, hashes = defaultdict(dict), defaultdict(Counter), defaultdict(list), {}
    for day, row in cases.items():
        assert row["disposition"] == "COVERED"
        baseline_file = B.LOCAL / "benchmark-books" / f"NIFTY-{day}.json"
        if digest(baseline_file) != original[baseline_file.name]:
            raise ValueError("Retained EN584 control changed")
        base = read(baseline_file)["books"]
        path = B.LOCAL / "benchmark-minute" / f"NIFTY-{day}.sqlite"
        spec = B.dated_spec("NIFTY", day, lots[day], path, row["database_sha256"])
        tape = BarTape(spec)
        early = {int(k) * 60 for k, v in known[day]["funnel"].items() if v["branch"] == "EARLY"}
        cues = [(c, d) for c, d in row["clocks"]["P21_ARCHIVED_THESIS"] if c in early]
        out = target / f"{day}.json"
        resume = read(out) if out.exists() else None
        seal = digest(FREEZE)
        if resume is not None and resume["freeze_sha256"] != seal:
            raise ValueError("Resume receipt belongs to a different sleeve freeze")
        day_books = {}
        for delay, ticks, extra, nblp in B.SCENARIOS:
            tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + extra))
            rules, settings = BarRules(60, ticks, no_better_than_last=nblp), Settings(delay, ttl=60)
            enter = B.policy(tape, "P21_EARLY_ONLY", cues)
            expected = [tuple(x) for x in row["actionable"][str(extra)]["P21_ARCHIVED_THESIS"] if x[0] in early]
            assert [(c, p.direction) for c, p in bar_cues(tape, enter, rules, period=60)] == expected
            suffix = f"{delay}|{ticks}|{extra}|{int(nblp)}"
            result = (simulate(tape, settings, rules, enter, period=60)
                      if resume is None else resume["books"][suffix])
            audit_bars(tape, settings, rules, result)
            V.cash(result, spec.lot_units, False)
            control = base[f"P21_ARCHIVED_THESIS|{suffix}"]
            a, b = V.by_campaign(result), V.by_campaign(control)
            # A later source cannot change an earlier initial in an unchanged
            # start-of-day wallet. Compare money and every identical purchase.
            assert a.keys() <= b.keys() and all(b[k] == v for k, v in a.items())
            compare[suffix].update(common_buys=len(a), late_exclusive_buys=len(b.keys() - a.keys()),
                                   early_exclusive_buys=len(a.keys() - b.keys()))
            if a != b:
                changed[suffix].append(day)
            measured[suffix][day] = result | dict(drawdown=V.marks(tape, result, rules)[0])
            day_books[suffix] = result
        if resume is None:
            write_new(out, dict(freeze_sha256=seal, books=day_books))
        hashes[out.name] = digest(out)
    return dict(summaries={k: V.summary(d) for k, d in measured.items()},
                pairs=compare, changed_dates=changed, book_hashes=hashes)


def native():
    archive = A.archived_theses("NIFTY", read(HERE / "source-counts.json")["indices"]["NIFTY"]["dates"])
    table = []
    for tape, spec, exact in M.panels("NIFTY"):
        market = {r["minute"]: r for r in archive[tape.day]["market"].values()}
        plans, labels = dispatch_plans(tape, spec, exact, market)
        early = {i: plan for i, plan in plans.items() if labels[int(tape.minute[i])] == "EARLY"}
        table.append((tape, spec, plans, early))
    config, setting = M.B.settings()
    if any(setting.get(k) for k in ("r25", "r29", "tail21", "r34")) or not setting.get("add"):
        raise ValueError("Inspect changed P21 add consumers")
    setting = setting | {"add": False}
    result = {}
    target = B.LOCAL / "sleeve-native"
    target.mkdir(exist_ok=True)
    for extra in (0, 5):
        result[str(extra)] = {}
        for arm in ("ordinary", "adverse"):
            report = {}
            for name in ("combined", "early"):
                inputs = []
                spec_by_day = {}
                for tape, spec, combined, early in table:
                    basis = copy(spec)
                    object.__setattr__(basis, "order", basis.order + extra)
                    spec_by_day[tape.day] = basis
                    inputs.append((tape, basis, {}, combined if name == "combined" else early))
                path = target / f"{name}-{arm}-{extra}.json"
                prior = read(path) if path.exists() else None
                seal = digest(FREEZE)
                if prior is not None:
                    if prior["freeze_sha256"] != seal:
                        raise ValueError("Native M resume receipt belongs to a different sleeve freeze")
                    wallet = prior["wallet"]
                else:
                    with patch.object(M.B, "settings", return_value=(config, setting)):
                        wallet = M.B.wallet("NIFTY", "budget_one_lot", arm, inputs)
                cash = 3_000_000
                cumulative = sweep = 0
                for row in wallet["rows"]:
                    assert row["opening"] == cash
                    assert all(o["lots"] == 1 and o["pid"].endswith(":0") for o in row["orders"] if o["side"] == "BUY")
                    V.cash(row, spec_by_day[row["day"]].lot, True)
                    cumulative += row["net"]
                    sweep = max(sweep, cumulative // 2)
                    cash = 3_000_000 + cumulative - sweep
                assert cash == wallet["summary"]["ending_retained"]
                if prior is None:
                    write_new(path, dict(freeze_sha256=seal, wallet=wallet))
                report[name] = dict(summary=V.summary({r["day"]: r for r in wallet["rows"]}, legacy=True),
                                    audit=wallet["summary"], sha256=digest(path))
            result[str(extra)][arm] = report
    return result


def run():
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Changed sleeve freeze")
    gate = read(COUNTS)
    if digest(B.LOCAL / "EN585-clock-ledger.json") != gate["clock_ledger_sha256"]:
        raise ValueError("Changed registered branch mapping")
    early = gate["indices"]["NIFTY"]["counts"]["EARLY"]
    if early["actionable_episodes"] < 10 or len(early["actionable_dates"]) < 3:
        raise ValueError("EARLY-only failed the support gate")
    normalized_result = normalized(read(B.LOCAL / "EN585-clock-ledger.json")["NIFTY"])
    n_changed = len(normalized_result["changed_dates"].get("0.25|1|0|0", []))
    native_result = native() if n_changed >= 2 else None
    write_new(HERE / "EN586-results.json", dict(normalized=normalized_result, native_m=native_result,
              normalized_changed_dates=n_changed, count_gate=digest(COUNTS)))
    print("EN586", n_changed, "changed normalized dates; M replay", native_result is not None)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
    elif sys.argv[1] == "run":
        run()
    else:
        raise ValueError(sys.argv[1])
