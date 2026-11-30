"""EN625's one opening, with test (i) and the EN634 description. METHOD625.md.

    python -B study625.py rehearse <rehearsal625.json>   # exposed dates, the same code path
    python -B study625.py freeze                         # commit before open
    python -B study625.py open                           # ONCE: marker, then the 42 dates

The opening writes opening625.json before the first row is read, then
coverage625.json before anything is priced, then results625.json. It refuses to
start if the marker or the results already exist.
"""
from datetime import datetime, timedelta, timezone
import json
import platform
import sys
import tempfile

import numpy as np

import cheap623
import itm630 as K
import lab_rules as Rules
import loader625 as L
import money618 as M
import promptfill as PF
import score615 as E
import study604 as S
from common615 import boot_interval, boot_p, date_means, tstat, without_best_two
from common630 import GOVERNING, HERE, LOCAL, SIM, hashes
from points617 import points
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

FREEZE = HERE / "freeze625.json"
MARKER = L.MARKER
COVERAGE = HERE / "coverage625.json"
RESULTS = HERE / "results625.json"
INDEX, MARK, NO_DELAY_REPORT = "SENSEX", 20, 40
ALPHA_PRIMARY, ALPHA_I, SEED, NULL_REPLICATES = .05, .025, 625, 200
GATE_PAIRS, GATE_DATES = 30, 15
IST = timezone(timedelta(hours=5, minutes=30))
EN615_RESULTS = SIM / "2026-11-29-expiry-en615" / "results615.json"
EXTRA = 3                      # EN630's D, checked against spread630.json


# ---------------------------------------------------------------- loading
class Opened:
    """Every date's tapes and signals, loaded before anything is priced."""

    def __init__(self, loader, days):
        self.loader, self.days = loader, list(days)
        self.panels, self.money, self.events, self.facts = {}, {}, {}, {}
        for day in self.days:
            panel = loader.panel(day)
            money = loader.money(day)
            events = L.cross_events(panel)
            counts, taken = L.blocked(panel)
            if taken != [(e["clock"], e["side"], float(e["strike"])) for e in events]:
                raise AssertionError("The blocked-cue walk does not take the rule's cues " + day)
            rows = loader.rows(day)
            self.panels[day], self.money[day] = panel, money
            self.events[day] = [dict(e, strike=float(e["strike"])) for e in events]
            self.facts[day] = dict(
                front_future=rows["front"], index_rows=len(rows["index"]), future_rows=len(rows["future"]),
                option_rows=len(rows["option"]),
                option_contracts=len({(r[3], r[4]) for r in rows["option"]}),
                invalid_candles_in_panel=int(panel.invalid), cues=len(events), blocked=counts,
                snapshot_sha256=money.spec.database.sha256)


class Source:
    """score615's interface over the opened money tapes."""

    def __init__(self, opened):
        self.o = opened

    def tape(self, arm, index, day):
        return self.o.money[day]

    def all_cues(self, arm, index):
        return [(day, e["clock"], e["side"]) for day in self.o.days
                for e in sorted(self.o.events[day], key=lambda e: e["clock"])]

    def enter(self, arm, side, index, day):
        return M.policy(self.o.money[day], self.o.events[day], side)


def null_run(source, cue_rows, null_cues, ticks_list, seed):
    """`score615.run_null` with the draw's seed as a parameter (EN625-plan C6)."""
    step = E.STEP[INDEX]
    eligible = []
    for day, clock, offset, _ in null_cues:
        tape = source.tape("CROSS", INDEX, day)
        eligible.append({side: [t for t in E.half_hour(clock) if E.random_intent(
            E.BarView(tape, t, 60, True), side, offset, step, tape.spec.tariff) is not None] for side in (1, -1)})
    picks = E.draw(eligible, NULL_REPLICATES, seed)
    out, cache = {}, {}
    for ticks in ticks_list:
        replicates = []
        for chosen in picks:
            row = dict(net=0, fills=0, skipped=0, by_year={})
            for number, pick in enumerate(chosen):
                if pick is None:
                    row["skipped"] += 1
                    continue
                _, side, minute = pick
                day, _, offset, _ = null_cues[number]
                key = day, minute, side, offset, ticks
                if key not in cache:
                    tape = source.tape("CROSS", INDEX, day)
                    cache[key] = E.isolated(tape, E.null_enter(tape, side, offset, step), minute, ticks)
                result = cache[key]
                if result["filled"]:
                    row["net"] += result["net"]
                    row["fills"] += 1
                    row["by_year"][day[:4]] = row["by_year"].get(day[:4], 0) + result["net"]
            replicates.append(row)
        mine = E.totals([(cue_rows[at]["day"], cue_rows[at]["isolated"][str(ticks)]["CHOSEN"])
                         for *_, at in null_cues])
        years = {y: mine["by_year"].get(y, 0) for y in sorted({d[:4] for d, *_ in null_cues})}
        summary = E.null_summary(replicates, mine["net"], years)
        summary["cues"] = len(null_cues)
        summary["replicate_nets"] = [r["net"] for r in replicates]
        summary["replicate_nets_by_year"] = [r["by_year"] for r in replicates]
        out[str(ticks)] = summary
    out["eligible_minutes"] = [{"UP": len(e[1]), "DOWN": len(e[-1])} for e in eligible]
    return out


# ---------------------------------------------------------------- the registered rules
def level_facts(cue_rows, ticks, keep=None):
    """Edge, its date-sum bootstrap, and chosen net with and without its two best dates."""
    rows = [r for r in cue_rows if keep is None or r["day"] in keep]
    pairs, chosen = [], {}
    for row in rows:
        c, o = (row["isolated"][str(ticks)][s] for s in M.SIDES)
        if c["filled"]:
            chosen[row["day"]] = chosen.get(row["day"], 0) + c["net"]
        if c["filled"] and o["filled"]:
            pairs.append((row["day"], c["net"], o["net"]))
    by_day = {}
    for day, c, o in pairs:
        by_day[day] = by_day.get(day, 0) + (c - o) / 2
    values = [by_day[d] for d in sorted(by_day)]
    nets = sorted(chosen.values())
    edge = E.edge(pairs)
    return dict(cues=len(rows), pairs=edge["pairs"], pair_dates=edge["dates"], edge_per_pair=edge["edge_per_pair"],
                edge_t=edge["t"], edge_by_year=edge["by_year"],
                cost_per_pair=None if not pairs else -float(np.mean([(c + o) / 2 for _, c, o in pairs])),
                edge_p_bootstrap=boot_p(values, SEED) if values else None, chosen_fills=sum(
                    r["isolated"][str(ticks)]["CHOSEN"]["filled"] for r in rows),
                chosen_net=int(sum(nets)), chosen_dates=len(nets),
                chosen_net_without_best_two=int(sum(nets[:-2])),
                edge_sum_without_best_two=float(sum(sorted(values)[:-2])) if len(values) > 2 else None)


def primary_rule(facts):
    support = facts["pairs"] >= GATE_PAIRS and facts["pair_dates"] >= GATE_DATES
    if not support:
        return dict(verdict="SUPPORT_BLOCKED", checks=dict(support=False))
    checks = dict(support=True, edge_p_below_alpha=facts["edge_p_bootstrap"] < ALPHA_PRIMARY,
                  chosen_net_positive=facts["chosen_net"] > 0,
                  chosen_net_without_best_two_positive=facts["chosen_net_without_best_two"] > 0)
    if facts["edge_per_pair"] <= 0:
        verdict = "REJECTED"
    elif all(checks.values()):
        verdict = "PASS"
    else:
        verdict = "NOT_CONFIRMED"
    return dict(verdict=verdict, checks=checks)


def hold_table(cue_rows, ticks):
    """EN634: each timed sale minus the standard isolated sale on the same buys."""
    out = {}
    for label, _ in E.HORIZONS:
        row = {}
        for side in M.SIDES:
            by_day, per_cue = {}, []
            for cue in cue_rows:
                base = cue["isolated"][str(ticks)][side]
                sale = cue["horizons"][f"{side}|{ticks}"][label]
                if not base["filled"] or sale is None:
                    continue
                diff = sale["net"] - base["net"]
                by_day[cue["day"]] = by_day.get(cue["day"], 0) + diff
                per_cue.append(diff)
            values = [by_day[d] for d in sorted(by_day)]
            row[side] = dict(
                cues=len(per_cue), dates=len(values), total=int(sum(per_cue)),
                per_cue=float(np.mean(per_cue)) if per_cue else None, t_dates=tstat(values),
                share_of_dates_better=float(np.mean([v > 0 for v in values])) if values else None,
                total_without_best_two=int(sum(sorted(values)[:-2])) if len(values) > 2 else None,
                by_year={y: int(sum(v for d, v in by_day.items() if d[:4] == y))
                         for y in sorted({d[:4] for d in by_day})},
                sale_net=int(sum(c["horizons"][f"{side}|{ticks}"][label]["net"] for c in cue_rows
                                 if c["horizons"][f"{side}|{ticks}"][label] is not None)))
        out[label] = row
    return out


def index_points(opened):
    """8-minute index moves for CROSS and for the same grid without the premium test."""
    records = dict(CROSS13=[], L1_without_premium=[])
    for day in opened.days:
        tape = opened.panels[day]
        series = Rules.Day(day, E.STEP[INDEX], tape.minute, tape.x[:, 0], tape.close, tape.f, tape.noise13)
        found = dict(CROSS13=[Rules.event(series, e["source_index"], e["side"], e["strike"])
                              for e in opened.events[day]],
                     L1_without_premium=Rules.grid(series))
        for name, items in found.items():
            for item in items:
                records[name].append(dict(day=day, index=Rules.outcome(series, item, Rules.HOLD, 0, "index")))
    summary = {name: points(rows, "index") for name, rows in records.items() if any(r["index"] for r in rows)}
    means = {}
    for name, rows in records.items():
        by_day = {}
        for r in rows:
            if r["index"] is not None:
                by_day.setdefault(r["day"], []).append(r["index"]["points"])
        means[name] = date_means(by_day)
    both = sorted(set(means["CROSS13"]) & set(means["L1_without_premium"]))
    diffs = [means["CROSS13"][d] - means["L1_without_premium"][d] for d in both]
    return dict(rules=summary, premium_minus_no_premium=dict(
        dates=len(both), mean_points=float(np.mean(diffs)) if diffs else None, t=tstat(diffs),
        interval_95=boot_interval(diffs, SEED) if diffs else None))


def account_at_mark(opened):
    """One account a day at the mark: activity, not the owner's daily goal (C16)."""
    books, labels = {}, {}
    for day in opened.days:
        tape = opened.money[day]
        books[day] = M.whole_book(tape, opened.events[day], "CHOSEN", MARK)
        labels[day] = M.dispositions(tape, opened.events[day], "CHOSEN", books[day])
    traded = [d for d, b in books.items() if PF.trades_of(b)]
    positive = [d for d, b in books.items() if b["realized_net"] > 0]
    return dict(summary=M.summarize(books, labels), afternoons=len(books), afternoons_with_a_trade=len(traded),
                afternoons_ending_positive=len(positive),
                days={d: dict(net=b["realized_net"], orders=len(b["orders"])) for d, b in books.items()})


def in_the_money(opened, cue_rows, extra):
    events = {d: v for d, v in opened.events.items() if v}
    cue_i, itm_i, excluded = K.score_signals(lambda d: opened.money[d], events, extra)
    by_key = {(r["day"], r["clock"]): r for r in cue_rows}
    for row in cue_i:
        for ticks in K.CUE_LEVELS:
            for s in M.SIDES:
                a, b = row["isolated"][str(ticks)][s], by_key[row["day"], row["clock"]]["isolated"][str(ticks)][s]
                if {k: v for k, v in a.items() if k not in ("reserved", "token")} != {
                        k: v for k, v in b.items() if k != "token"}:
                    raise AssertionError(f"Test (i)'s own buys differ from the primary's {row['day']}")
    mark = MARK + extra
    found = K.paired(cue_i, itm_i, MARK, mark)
    itm_net = sum(r["isolated"][str(mark)]["CHOSEN"]["net"] for r in itm_i
                  if r["isolated"][str(mark)]["CHOSEN"]["filled"])
    return dict(
        D=extra, itm_mark=mark, scored=len(itm_i), excluded=excluded, paired_at_marks=found,
        paired_unfilled_as_zero=K.paired(cue_i, itm_i, MARK, mark, unfilled_zero=True),
        paired_at_other_levels={f"cue{c}_itm{i}": K.paired(cue_i, itm_i, c, i)
                                for c, i in ((1, 1 + extra), (40, 40 + extra), (1, 1), (20, 20), (40, 40))},
        itm_direction={str(t): K.itm_direction(itm_i, t) for t in K.itm_levels(extra)},
        cue_direction={str(t): K.itm_direction(cue_i, t) for t in K.CUE_LEVELS},
        itm_chosen_net_at_mark=int(itm_net), test=K.test_i(found, itm_net, ALPHA_I),
        cue_rows=cue_i, itm_rows=itm_i)


def pipeline(opened, *, extra, null_seed):
    """Everything priced, from already-loaded dates."""
    source = Source(opened)
    cue_rows, null_cues = E.score_list(source, "CROSS", INDEX)
    summary = E.summarize_list(cue_rows, INDEX)
    null = null_run(source, cue_rows, null_cues, sorted({1, MARK}), null_seed)
    stale = [L.zero_volume_future(opened.panels[d], opened.loader.rows(d), e)
             for d in opened.days for e in opened.events[d]]
    return dict(
        summary=summary, null=null,
        levels={str(t): level_facts(cue_rows, t) for t in E.LEVELS[INDEX]},
        hold_table={str(t): hold_table(cue_rows, t) for t in (1, MARK)},
        index_points=index_points(opened),
        zero_volume_future_at_decision=dict(cues=len(stale), zero_volume=int(sum(stale))),
        account_at_mark=account_at_mark(opened),
        in_the_money=in_the_money(opened, cue_rows, extra),
        cue_rows=cue_rows)


# ---------------------------------------------------------------- rehearsal
def strip(value):
    """Tape token numbers depend on which streams a snapshot holds; everything else must match."""
    if isinstance(value, dict):
        return {k: strip(v) for k, v in value.items() if k != "token"}
    if isinstance(value, list):
        return [strip(v) for v in value]
    return value


def as_json(value):
    return json.loads(json.dumps(value, allow_nan=False))


def rehearse(target):
    """The opening's code on the 63 exposed SENSEX dates; every known figure must repeat."""
    stored = read(EN615_RESULTS)
    days = sorted(read(SIM / "2026-11-29-expiry-en584" / "benchmark-counts.json")["SENSEX"]["sessions"])
    LOCAL.mkdir(exist_ok=True)
    snapshots = tempfile.mkdtemp(prefix="rehearsal625-", dir=LOCAL)
    loader = L.Loader("REHEARSAL", snapshots=snapshots)
    opened = Opened(loader, days)
    checks = {}
    coverage = read(SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]["SENSEX"]
    for day in days:
        spec, row = opened.money[day].spec, coverage[day]
        if (spec.lot_units, spec.tick_paise, [spec.tariff.buy_rate, spec.tariff.sell_rate], spec.calendar) != (
                row["lot"], row["tick_reference_paise"], row["tariff_component_proxy"], L.CALENDAR):
            raise AssertionError("Lot, tick, fee rates or calendar differ from EN615's " + day)
        dated = S.snapshot_spec("SENSEX", day)
        if (dated.calendar, dated.tariff.fixed) != (spec.calendar, spec.tariff.fixed):
            raise AssertionError("Calendar or order fee differs from EN615's pricing spec " + day)
    if not all(L.sell_rate(d) == L.SELL_RATE for d in L.older_dates()):
        raise AssertionError("An older date would use the later fee rate")
    checks["lot_tick_fees_calendar_equal_on_dates"] = len(days)
    frozen = PF.cross_cues()
    mine = {d: v for d, v in opened.events.items()}
    wanted = {d: [dict(e, strike=float(e["strike"])) for e in frozen[d]] for d in days}
    if as_json(mine) != as_json(wanted):
        raise AssertionError("The loader's CROSS cues differ from the frozen 121")
    checks["cross_cues_equal_on_dates"] = len(days)
    checks["cross_cues"] = sum(map(len, mine.values()))
    result = as_json(pipeline(opened, extra=EXTRA, null_seed=E.SEED))
    theirs = stored["cue_rows"]["CROSS|SENSEX"]
    if strip(result["cue_rows"]) != strip(theirs):
        raise AssertionError("Single buys or horizon sales differ from EN615")
    checks["cue_rows_equal_to_en615"] = len(theirs)
    listed = stored["lists"]["CROSS|SENSEX"]
    for key in ("cues", "outside_entry_window", "levels", "horizons"):
        if result["summary"][key] != listed[key]:
            raise AssertionError("Summary differs from EN615: " + key)
    if result["null"] != listed["null"]:
        raise AssertionError("The null with EN615's seed differs from EN615's")
    checks["summary_and_null_equal_to_en615"] = True
    prior = read(HERE / "results630.json")
    itm = result["in_the_money"]
    if strip(itm["itm_rows"]) != strip(prior["itm_rows"]) or itm["paired_at_marks"] != prior["paired_at_marks"]:
        raise AssertionError("In-the-money buys differ from EN630 stage 1")
    checks["itm_rows_equal_to_en630_stage1"] = len(itm["itm_rows"])
    checks.update(straddles_equal_to_en623=straddle_parity(opened))
    en630_hold = read(SIM / "2026-11-30-expiry-en630-plan" / "evidence" / "exits630.json")
    for label, row in en630_hold["CROSS|SENSEX"]["horizon_minus_standard"].items():
        mine_row = result["hold_table"]["20"][label]["CHOSEN"]
        if (mine_row["cues"], round(mine_row["total"] / 100)) != (row["cues"], row["total"]):
            raise AssertionError("The hold table differs from the planner's saved-row arithmetic " + label)
    checks["hold_table_equals_planner_arithmetic"] = True
    primary = level_facts(result["cue_rows"], MARK)
    checks["exposed_primary_figures"] = dict(
        pairs=primary["pairs"], edge_per_pair=primary["edge_per_pair"], chosen_net=primary["chosen_net"],
        chosen_net_without_best_two=primary["chosen_net_without_best_two"])
    value = dict(family="EN625", stage="REHEARSAL_ON_EXPOSED_DATES", older_rows_read=False,
                 loader_mode="REHEARSAL", dates=len(days), checks=checks,
                 verdict="PASS", note="Exposed figures repeated; nothing here is a new score.")
    write_new(HERE / target, value)
    print(json.dumps(checks, indent=1))


def straddle_parity(opened):
    """C14: EN623's straddle returns repeat on the loader's pricing tapes."""
    stored = read(HERE / "results623.json")["indices"]["SENSEX"]["days"]
    compared = 0
    for day in opened.days:
        tape = opened.money[day]
        lookup = cheap623.tokens(tape)
        for row in stored[day]["minutes"]:
            for hold in cheap623.HOLDS:
                value = cheap623.straddle(tape, lookup, row, hold, MARK)
                if value != row["returns"][str(hold)]:
                    raise AssertionError(f"Straddle differs {day} {row['minute']} {hold}")
                compared += 1
    return compared


# ---------------------------------------------------------------- the freeze and the opening
def decisions():
    """The conditional tests' fate, fixed by earlier results before the opening."""
    h = read(HERE / "results627.json")["admits_en625_test_h"]
    j = read(HERE / "results623.json")["result"]["en633_test_j_opens"]
    if h or j:
        raise ValueError("This runner was written for (h) and (j) not opening")
    return dict(
        g="NOT_OPENED: EN619's SENSEX list was not a lead",
        h="NOT_OPENED: EN627 failed its exploration gate",
        i=f"OPENED at one-sided alpha {ALPHA_I} (EN630-plan C3: .025 because (j) does not open)",
        j="NOT_OPENED: EN623 failed", en633="NOT_OPENED: EN623 failed",
        en634="description inside this opening")


def inputs():
    here = [HERE / n for n in ("METHOD625.md", "PLAN.md", "loader625.py", "study625.py", "check625.py",
                               "test_625.py", "rehearsal625.json", "check625-dryrun-receipt.json",
                               "itm630.py", "METHOD630.md",
                               "spread630.json", "results630.json", "results627.json", "results623.json",
                               "cheap623.py", "common630.py", "replay630.py", "check630.py",
                               "REGISTRATION628.md", "registration628.json")]
    other = [L.EXPOSURE, EN615_RESULTS, SIM / "2026-11-30-expiry-en618" / "money618.py",
             SIM / "2026-11-30-expiry-en618" / "check618.py",
             SIM / "2026-11-29-expiry-en604" / "cross608.py", SIM / "2026-11-29-expiry-en604" / "money606.py",
             SIM / "2026-11-29-expiry-sensex-open" / "promptfill.py",
             SIM / "2026-11-29-expiry-sensex-open" / "recompute_pf.py",
             SIM / "2026-11-17-expiry-en" / "en4_data.py", SIM / "2026-11-17-expiry-en" / "en_lab4.py",
             SIM / "2026-11-03-expiry-e02" / "data.py", SIM / "2026-11-20-expiry-en146" / "data13.py"]
    other += [SIM / "2026-11-29-expiry-en615" / n for n in ("score615.py", "lab_rules.py", "points617.py",
                                                            "common615.py", "check615.py", "check615_v2.py")]
    other += sorted(p for p in (SIM / "expiry_replay").glob("*.py") if not p.name.startswith("test_"))
    other += [SIM / "expiry_replay" / "protected-sessions.json"]
    return here + other + list(GOVERNING)


def binding():
    if read(HERE / "spread630.json")["D"] != EXTRA:
        raise ValueError("D differs from EN630's")
    if read(HERE / "rehearsal625.json")["verdict"] != "PASS":
        raise ValueError("The rehearsal did not pass")
    return dict(
        family="EN625", files=hashes(inputs()), dates=list(L.older_dates()),
        date_list_sha256=L.EXPOSURE_SHA256, window=list(L.WINDOW), cross_settings=L.SETTINGS,
        lot=L.LOT, tick_paise=L.TICK, fixed_fee_paise=2360, buy_rate=L.BUY_RATE, sell_rate=L.SELL_RATE,
        mark=MARK, unmeasured_delay=True, also_reported_ticks=NO_DELAY_REPORT, alpha_primary=ALPHA_PRIMARY,
        alpha_i=ALPHA_I, seed=SEED, null=dict(replicates=NULL_REPLICATES, seed=SEED), D=EXTRA,
        gate=dict(pairs=GATE_PAIRS, dates=GATE_DATES), conditional_tests=decisions(),
        python=platform.python_version(), numpy=np.__version__)


def arm_eligibility(primary, test_i_verdict, fifteen_minute_total):
    passed = primary == "PASS"
    return {"S-A": "may CONTINUE" if passed else "CONTROL_ONLY",
            "S-B": "may CONTINUE" if passed and test_i_verdict not in ("REJECTED", "NOT_OPENED")
            else "CONTROL_ONLY",
            "S-C": "may CONTINUE" if passed and fifteen_minute_total > 0 else "CONTROL_ONLY",
            "N-A": "CONTROL_ONLY", "N-B": "CONTROL_ONLY", "N-C": "CONTROL_ONLY"}


def group_facts(cue_rows):
    ledger = read(L.EXPOSURE)
    groups = dict(G1=set(ledger["G1_never_scored_by_an_EN_option_rule"]),
                  G2=set(ledger["G2_transport_or_shared_with_a_NIFTY_expiry"]))
    years = {y: {r["day"] for r in cue_rows if r["day"][:4] == y}
             for y in sorted({r["day"][:4] for r in cue_rows})}
    return {name: {str(t): level_facts(cue_rows, t, keep) for t in (1, MARK, NO_DELAY_REPORT)}
            for name, keep in list(groups.items()) + list(years.items())}


def combined_holds(cue_rows):
    """57 selected dates plus the new ones, labelled as such; activates nothing (C8)."""
    exposed = read(EN615_RESULTS)["cue_rows"]["CROSS|SENSEX"]
    return {str(t): hold_table(exposed + cue_rows, t) for t in (1, MARK)}


def assemble(opened, receipts):
    """The result file from loaded dates; the opening and the dry run share it."""
    result = pipeline(opened, extra=EXTRA, null_seed=SEED)
    rows = result["cue_rows"]
    mark = result["levels"][str(MARK)]
    primary = primary_rule(mark)
    null = {k: ({n: v[n] for n in ("chosen_net", "replicate_p50", "replicate_p95",
                                   "share_of_replicates_at_or_above_chosen", "replicate_nets",
                                   "replicate_nets_by_year")} if
            k != "eligible_minutes" else v) for k, v in result["null"].items()}
    fifteen = result["hold_table"][str(MARK)]["15m"]["CHOSEN"]["total"]
    test = result["in_the_money"]["test"]
    status = "CANDIDATE" if primary["verdict"] == "PASS" and test["verdict"] == "PASS" else (
        "LEAD_ONLY" if test["verdict"] == "PASS" else "NONE")
    value = dict(
        family="EN625", **receipts, units="paise unless stated",
        data="partly exposed: 17 dates never scored by an EN option rule, 25 scored by other programmes; "
             "not selected on; not untouched",
        delay="UNMEASURED_DELAY: mark 20 ticks, 40 reported beside it",
        disclosure="Planning for EN625 read option open interest on SENSEX 2025-03-18 (above zero or not, "
                   "no price); the date stays in the list (EN625-plan C3).",
        primary=dict(primary, at_mark=mark, at_40=result["levels"][str(NO_DELAY_REPORT)],
                     rule_at_40=primary_rule(result["levels"][str(NO_DELAY_REPORT)])["verdict"]),
        conditional_tests=decisions(), test_i=dict(test, candidate_status=status),
        en634=dict(hold_table=result["hold_table"], combined_57_selected_plus_new=combined_holds(rows),
                   s_c_switch_on=bool(fifteen > 0), note="Description only. The combined view mixes the "
                   "selection dates in and activates nothing (C8)."),
        forward_arms=arm_eligibility(primary["verdict"], test["verdict"], fifteen),
        reported=dict(levels=result["levels"], groups=group_facts(rows), null=null,
                      index_points=result["index_points"],
                      zero_volume_future_at_decision=result["zero_volume_future_at_decision"],
                      account_at_mark=result["account_at_mark"], summary=result["summary"]),
        in_the_money={k: v for k, v in result["in_the_money"].items() if k != "test"},
        cue_rows=rows,
        events={d: opened.events[d] for d in opened.days})
    return as_json(value)


def dry_run(target):
    """The same result file from the exposed dates, to test the separate rebuild. Not a score."""
    from pathlib import Path
    days = sorted(read(SIM / "2026-11-29-expiry-en584" / "benchmark-counts.json")["SENSEX"]["sessions"])
    LOCAL.mkdir(exist_ok=True)
    loader = L.Loader("REHEARSAL", snapshots=tempfile.mkdtemp(prefix="dryrun625-", dir=LOCAL))
    opened = Opened(loader, days)
    write_new(Path(target), dict(assemble(opened, dict(dry_run_on_exposed_dates=True)),
                                 coverage=opened.facts, dates=days))


def open_once():
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    for path in (MARKER, COVERAGE, RESULTS):
        if path.exists():
            raise FileExistsError(f"EN625 was already opened: {path.name}")
    authority = ("Owner sentence 1' (2026-11-30), quoted in PLAN.md; PLAN.md D3. "
                 "One opening; refuses a second.")
    write_new(MARKER, dict(family="EN625", freeze_sha256=digest(FREEZE), dates=list(L.older_dates()),
                           opened_at=datetime.now(IST).isoformat(timespec="seconds"), authority=authority))
    loader = L.Loader("OPENING", freeze_sha256=digest(FREEZE))
    opened = Opened(loader, L.older_dates())
    write_new(COVERAGE, dict(
        family="EN625", written="before any price was scored", marker_sha256=digest(MARKER),
        why_2024_10_18_and_25_load="EN136 refused them as UNDERLYING_OR_LEGACY_SOURCE_GATE with 192 and "
        "194 front-future minutes, under its 200-minute floor. This loader has no coverage floor: it uses "
        "the rows there are, a missing futures bar blocks signals that need it, and no bar is filled.",
        dates_dropped=[], days=opened.facts))
    value = assemble(opened, dict(freeze_sha256=digest(FREEZE), marker_sha256=digest(MARKER),
                                 coverage_sha256=digest(COVERAGE)))
    write_new(RESULTS, value)
    print("primary", value["primary"]["verdict"], value["primary"]["checks"])
    print("(i)", value["test_i"]["verdict"], value["test_i"]["candidate_status"])
    print("arms", value["forward_arms"])


if __name__ == "__main__":
    if sys.argv[1] == "rehearse":
        rehearse(sys.argv[2])
    elif sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
        print("freeze written")
    elif sys.argv[1] == "dryrun":
        dry_run(sys.argv[2])
    elif sys.argv[1] == "open":
        open_once()
    else:
        raise ValueError(sys.argv[1])
