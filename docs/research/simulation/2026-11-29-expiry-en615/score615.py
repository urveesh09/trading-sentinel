"""EN615: direction edge, random-time null and horizon table. Method: METHOD615.md.

    python -B score615.py freeze            # after causal615.py; commit before run
    python -B score615.py run <new.json>

`edge`, `random_intent`, `draw` and `null_summary` are the yardstick later
families reuse on new cue lists.
"""
from collections import Counter
from dataclasses import replace
from math import floor
import platform
import statistics
import sys

import numpy as np

import promptfill as PF
from common615 import GOVERNING, HERE, SIM, tstat
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import simulate
from docs.research.simulation.expiry_replay.bars import BarTape, BarView
from docs.research.simulation.expiry_replay.engine import Intent, reserve
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

STUDY = SIM / "2026-11-29-expiry-sensex-open"
FREEZE = HERE / "freeze615.json"
SPREAD = HERE / "results616.json"
ALLOWANCE = 1_000_000
ENTRY_OPEN, ENTRY_END = 780 * 60, 900 * 60
STEP = dict(NIFTY=50, SENSEX=100)
MARK = dict(NIFTY=6, SENSEX=20)
LEVELS = {i: tuple(sorted({1, 10, 20, 40, m})) for i, m in MARK.items()}
HORIZONS = (("3m", 180), ("8m", 480), ("15m", 900), ("30m", 1800), ("1512", 10 ** 6))
SIDES = ("CHOSEN", "OPPOSITE")
LISTS = (("CROSS", "SENSEX"), ("E032", "SENSEX"), ("P21", "SENSEX"), ("E032", "NIFTY"), ("P21", "NIFTY"))
REPLICATES, SEED = 200, 615
NULL_VERDICT_TICKS = 1
# The plan's evidence/OUTPUTS.md and PROPOSAL.md table, rupees: (list, ticks) -> figures.
EXPECTED = {
    ("CROSS|SENSEX", 1): dict(chosen=8029, opposite=-17003, edge=117, t=1.91, fee=52, premium=2424),
    ("CROSS|SENSEX", 20): dict(t=2.04),
    ("E032|SENSEX", 1): dict(chosen=-2957, opposite=-1914, edge=-35, t=-0.19),
    ("E032|NIFTY", 1): dict(chosen=-1911, opposite=-2280, edge=6, t=0.07),
    ("P21|NIFTY", 1): dict(chosen=-1934, opposite=-187, edge=-42, t=-0.38),
}


# ---------------------------------------------------------------- one purchase
def only_at(enter, clock):
    return lambda view: enter(view) if view.clock == clock else None


def intent_at(tape, enter, clock):
    if not ENTRY_OPEN <= clock < ENTRY_END:
        return None
    return enter(BarView(tape, clock, 60, True))


def isolated(tape, enter, clock, ticks):
    """One cue alone in a fresh account, prompt fill, standard management."""
    book = PF.score(tape, only_at(enter, clock), "PROMPT", ticks)
    trades = PF.trades_of(book)
    if len(trades) > 1:
        raise AssertionError("An isolated cue bought twice")
    if not trades:
        return dict(attempted=bool(book["trace"]), filled=False, net=None)
    trade = trades[0]
    sale = trade["sell"]
    return dict(attempted=True, filled=True, net=trade["net"], gross=trade["gross"], fees=trade["fees"],
                premium=trade["buy"]["premium"], token=trade["buy"]["token"],
                entry=trade["buy"]["proxy_open"], exit=None if sale is None else sale["proxy_open"],
                reason=None if sale is None else sale["reason"])


def horizon_sale(tape, enter, clock, ticks, seconds):
    """The same purchase sold only by time (a 100% loss stop, no target)."""
    cfg = replace(PF.SETTINGS, hold=seconds, stop_percent=100, target_percent=None)
    rules = PF.rules(ticks)
    book = simulate(tape, cfg, rules, PF.widened(only_at(enter, clock), ticks - 1), period=60)
    audit_bars(tape, cfg, rules, book)
    trades = PF.trades_of(book)
    if not trades:
        return None
    trade = trades[0]
    return dict(net=trade["net"], premium=trade["buy"]["premium"], entry=trade["buy"]["proxy_open"],
                reason=None if trade["sell"] is None else trade["sell"]["reason"])


# ---------------------------------------------------------------- random-time null
def moneyness(tape, intent, clock, side, step):
    """Signed strikes from the spot-nearest strike; out of the money is positive."""
    view = BarView(tape, clock, 60, True)
    spot = view.latest(view.spot)
    if spot is None or spot.end != clock:
        raise AssertionError("No fresh index close at a cue")
    steps = side * (tape.options[intent.token]["strike"] - round(spot.close / step) * step) / step
    if abs(steps - round(steps)) > 1e-9:
        raise AssertionError("Contract is not a whole number of strikes from the money")
    return int(round(steps))


def random_intent(view, side, offset, step, tariff):
    """The null's contract at one minute: same moneyness, fresh bar, 8% ceiling."""
    spot = view.latest(view.spot)
    if spot is None or spot.end != view.clock:
        return None
    strike = round(spot.close / step) * step + side * offset * step
    right = "CE" if side == 1 else "PE"
    tokens = [t for t, m in view.options.items() if m["type"] == right and m["strike"] == strike]
    if not tokens:
        return None
    bar = view.latest(tokens[0])
    if bar is None or bar.end != view.clock or bar.volume is None or bar.volume <= 0:
        return None
    limit = floor(bar.close * 108 / view.tick + 1e-8) * view.tick
    if limit <= 0 or reserve(1, limit, tariff) > ALLOWANCE:
        return None
    return Intent(tokens[0], limit, "NULL", direction=side, entry_deadline=ENTRY_END)


def null_enter(tape, side, offset, step):
    return lambda view: random_intent(view, side, offset, step, tape.spec.tariff)


def half_hour(clock):
    start = ENTRY_OPEN + (clock - ENTRY_OPEN) // 1800 * 1800
    return [t for t in range(start, start + 1800, 60) if ENTRY_OPEN <= t < ENTRY_END]


def draw(eligible, replicates=REPLICATES, seed=SEED):
    """eligible[cue][side] -> minutes. Returns, per replicate, [(cue, side, minute) or None]."""
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(replicates):
        picks = []
        for cue, by_side in enumerate(eligible):
            side = 1 if rng.integers(2) == 1 else -1
            minutes = by_side[side]
            picks.append((cue, side, minutes[rng.integers(len(minutes))]) if minutes else None)
        out.append(picks)
    return out


def null_summary(replicates, chosen_net, chosen_years):
    """replicates: [{"net", "fills", "skipped", "by_year"}]. The C8 rule."""
    pooled = np.array([r["net"] for r in replicates], float)
    p95 = float(np.percentile(pooled, 95))
    medians = {y: float(np.median([r["by_year"].get(y, 0) for r in replicates])) for y in sorted(chosen_years)}
    checks = dict(pooled_above_p95=bool(chosen_net > p95))
    for year in ("2025", "2026"):
        checks[f"above_median_{year}"] = bool(year in chosen_years and chosen_years[year] > medians[year])
    return dict(
        replicates=len(replicates), chosen_net=chosen_net, chosen_by_year=chosen_years,
        replicate_p50=float(np.median(pooled)), replicate_p95=p95, replicate_mean=float(pooled.mean()),
        replicate_min=float(pooled.min()), replicate_max=float(pooled.max()),
        share_of_replicates_at_or_above_chosen=float((pooled >= chosen_net).mean()),
        replicate_median_by_year=medians, mean_fills=float(np.mean([r["fills"] for r in replicates])),
        mean_cues_without_a_minute=float(np.mean([r["skipped"] for r in replicates])), checks=checks,
        verdict="ABOVE_NULL" if all(checks.values()) else "NOT_ABOVE_NULL")


# ---------------------------------------------------------------- summaries
def edge(pairs):
    """pairs: [(day, chosen net, opposite net)] for cues where both sides filled."""
    if not pairs:
        return dict(pairs=0, dates=0, edge_per_pair=None, t=None, by_year={})

    def of(rows):
        dates = {}
        for day, chosen, opposite in rows:
            dates[day] = dates.get(day, 0) + (chosen - opposite) / 2
        return dict(pairs=len(rows), dates=len(dates),
                    edge_per_pair=float(np.mean([(c - o) / 2 for _, c, o in rows])),
                    t=tstat(list(dates.values())))

    out = of(pairs)
    out["by_year"] = {y: of([p for p in pairs if p[0][:4] == y]) for y in sorted({p[0][:4] for p in pairs})}
    return out


def totals(rows):
    """rows: [(day, result)] for one side."""
    filled = [(d, r) for d, r in rows if r["filled"]]
    years = {}
    for day, result in filled:
        years[day[:4]] = years.get(day[:4], 0) + result["net"]
    return dict(cues=len(rows), attempts=sum(r["attempted"] for _, r in rows), fills=len(filled),
                net=sum(r["net"] for _, r in filled), by_year=dict(sorted(years.items())),
                winners=sum(r["net"] > 0 for _, r in filled),
                fees=sum(r["fees"] for _, r in filled), premium=sum(r["premium"] for _, r in filled),
                exits=dict(Counter(r["reason"] for _, r in filled)))


def saved_table():
    """(a) The plan's table from the saved whole books, with the plan's own formula."""
    results = read(STUDY / "results.json")
    books = {}
    for name, expected in results["book_hashes"].items():
        path = STUDY / "_local" / "books" / name
        if digest(path) != expected:
            raise ValueError("Saved book differs from its receipt " + name)
        value = read(path)
        books[value["index"], value["day"]] = value["books"]
    out = {}
    for arm, index in LISTS:
        for ticks in (1, 20):
            diffs, years, sides = [], {}, {s: [0, 0] for s in SIDES}
            fee = premium = 0
            for (book_index, day), by_name in sorted(books.items()):
                if book_index != index:
                    continue
                nets = {}
                for side in SIDES:
                    book = by_name[f"{arm}|{side}|PROMPT|{ticks}"]
                    nets[side] = book["realized_net"] / 100
                    trades = PF.trades_of(book)
                    sides[side][0] += book["realized_net"] / 100
                    sides[side][1] += len(trades)
                    if side == "CHOSEN":
                        fee += sum(t["fees"] for t in trades) / 100
                        premium += sum(t["buy"]["premium"] for t in trades) / 100
                if nets["CHOSEN"] or nets["OPPOSITE"]:
                    diffs.append(nets["CHOSEN"] - nets["OPPOSITE"])
                    years.setdefault(day[:4], []).append(diffs[-1])
            trades = sides["CHOSEN"][1]
            both = sides["CHOSEN"][1] + sides["OPPOSITE"][1]
            out[f"{arm}|{index}|{ticks}"] = dict(
                chosen=sides["CHOSEN"][0], opposite=sides["OPPOSITE"][0], chosen_trades=trades,
                opposite_trades=sides["OPPOSITE"][1],
                edge_per_trade=statistics.mean(diffs) * len(diffs) / 2 / trades, dates=len(diffs),
                t=tstat(diffs), t_by_year={y: tstat(v) for y, v in sorted(years.items())},
                fee_per_trade=fee / trades, premium_per_trade=premium / trades,
                random_buyer_per_trade=(sides["CHOSEN"][0] + sides["OPPOSITE"][0]) / both)
    for (name, ticks), wanted in EXPECTED.items():
        found = out[f"{name}|{ticks}"]
        got = dict(chosen=round(found["chosen"]), opposite=round(found["opposite"]),
                   edge=round(found["edge_per_trade"]), t=round(found["t"], 2),
                   fee=round(found["fee_per_trade"]), premium=round(found["premium_per_trade"]))
        if any(got[k] != v for k, v in wanted.items()):
            raise AssertionError(f"The plan's figure is not reproduced: {name} {ticks} {got} {wanted}")
    return out


# ---------------------------------------------------------------- the run
class Days:
    """The saved study's tapes and policies, one date at a time."""

    def __init__(self):
        self.events = PF.cross_cues()
        self.counts = read(PF.EN584.HERE / "benchmark-counts.json")
        self.coverage = read(PF.EN584.COVERAGE)["days"]
        self._tapes = {}

    def tape(self, arm, index, day):
        kind = "CROSS" if arm == "CROSS" else "NEAREST"
        key = kind, index, day
        if key not in self._tapes:
            PF.S.admitted(index, day)
            if kind == "CROSS":
                self._tapes[key] = PF.S.make_tape(index, day)
            else:
                self._tapes[key] = BarTape(PF.e_spec(index, day, self.counts, self.coverage))
        return self._tapes[key]

    def days(self, index):
        return sorted(self.counts[index]["sessions"])

    def cues(self, arm, index, day):
        if arm == "CROSS":
            return [(e["clock"], e["side"]) for e in self.events.get(day, [])]
        return [(c, d) for c, d in self.counts[index]["sessions"][day]["clocks"][PF.SOURCE[arm]]]

    def enter(self, arm, side, index, day):
        tape = self.tape(arm, index, day)
        clocks = self.counts[index]["sessions"][day]["clocks"]
        return PF.arm_entry(arm, side, tape, self.events.get(day) if arm == "CROSS" else None, clocks)

    def all_cues(self, arm, index):
        return [(day, clock, side) for day in self.days(index) for clock, side in sorted(self.cues(arm, index, day))]


def score_list(source, arm, index):
    step = STEP[index]
    levels, mark = LEVELS[index], MARK[index]
    cue_rows, null_cues = [], []
    for day, clock, side in source.all_cues(arm, index):
        tape = source.tape(arm, index, day)
        enters = {s: source.enter(arm, s, index, day) for s in SIDES}
        intents = {s: intent_at(tape, enters[s], clock) for s in SIDES}
        row = dict(day=day, clock=clock, side=side, in_window=ENTRY_OPEN <= clock < ENTRY_END,
                   contracts={s: None if i is None else
                              f"{tape.options[i.token]['strike']:g}-{tape.options[i.token]['type']}"
                              for s, i in intents.items()},
                   isolated={str(t): {s: isolated(tape, enters[s], clock, t) for s in SIDES} for t in levels},
                   horizons={})
        for ticks in sorted({1, mark}):
            for s in SIDES:
                base = row["isolated"][str(ticks)][s]
                sales = {}
                for name, seconds in HORIZONS:
                    found = horizon_sale(tape, enters[s], clock, ticks, seconds)
                    if (found is None) != (not base["filled"]) or found is not None and (
                            found["premium"], found["entry"]) != (base["premium"], base["entry"]):
                        raise AssertionError("The horizon purchase differs from the standard one")
                    sales[name] = found
                row["horizons"][f"{s}|{ticks}"] = sales
        if intents["CHOSEN"] is not None:
            offset = moneyness(tape, intents["CHOSEN"], clock, side, step)
            own = random_intent(BarView(tape, clock, 60, True), side, offset, step, tape.spec.tariff)
            if own is None or (own.token, own.limit) != (intents["CHOSEN"].token, intents["CHOSEN"].limit):
                raise AssertionError(f"The null rule does not reproduce the cue's contract {arm} {day} {clock}")
            row["moneyness"] = offset
            null_cues.append((day, clock, offset, len(cue_rows)))
        cue_rows.append(row)
    return cue_rows, null_cues


def run_null(source, arm, index, cue_rows, null_cues, ticks_list):
    step = STEP[index]
    eligible = []
    for day, clock, offset, _ in null_cues:
        tape = source.tape(arm, index, day)
        eligible.append({side: [t for t in half_hour(clock) if random_intent(
            BarView(tape, t, 60, True), side, offset, step, tape.spec.tariff) is not None] for side in (1, -1)})
    picks = draw(eligible)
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
                    tape = source.tape(arm, index, day)
                    cache[key] = isolated(tape, null_enter(tape, side, offset, step), minute, ticks)
                result = cache[key]
                if result["filled"]:
                    row["net"] += result["net"]
                    row["fills"] += 1
                    row["by_year"][day[:4]] = row["by_year"].get(day[:4], 0) + result["net"]
            replicates.append(row)
        mine = totals([(cue_rows[at]["day"], cue_rows[at]["isolated"][str(ticks)]["CHOSEN"])
                       for *_, at in null_cues])
        years = {y: mine["by_year"].get(y, 0) for y in sorted({d[:4] for d, *_ in null_cues})}
        summary = null_summary(replicates, mine["net"], years)
        summary["cues"] = len(null_cues)
        summary["replicate_nets"] = [r["net"] for r in replicates]
        summary["replicate_nets_by_year"] = [r["by_year"] for r in replicates]
        out[str(ticks)] = summary
    out["eligible_minutes"] = [{"UP": len(e[1]), "DOWN": len(e[-1])} for e in eligible]
    return out


def summarize_list(cue_rows, index):
    out = dict(cues=len(cue_rows), outside_entry_window=sum(not r["in_window"] for r in cue_rows), levels={},
               horizons={})
    for ticks in LEVELS[index]:
        sides = {s: totals([(r["day"], r["isolated"][str(ticks)][s]) for r in cue_rows]) for s in SIDES}
        pairs, unpaired = [], Counter()
        for row in cue_rows:
            chosen, opposite = (row["isolated"][str(ticks)][s] for s in SIDES)
            if chosen["filled"] and opposite["filled"]:
                pairs.append((row["day"], chosen["net"], opposite["net"]))
            else:
                unpaired["chosen_only" if chosen["filled"] else
                         "opposite_only" if opposite["filled"] else "neither"] += 1
        paired_fee = [row["isolated"][str(ticks)]["CHOSEN"]["fees"] for row in cue_rows
                      if all(row["isolated"][str(ticks)][s]["filled"] for s in SIDES)]
        paired_premium = [row["isolated"][str(ticks)]["CHOSEN"]["premium"] for row in cue_rows
                          if all(row["isolated"][str(ticks)][s]["filled"] for s in SIDES)]
        out["levels"][str(ticks)] = dict(
            sides=sides, edge=edge(pairs), unpaired=dict(unpaired),
            random_buyer_per_pair=float(np.mean([(c + o) / 2 for _, c, o in pairs])) if pairs else None,
            chosen_fee_per_pair=float(np.mean(paired_fee)) if paired_fee else None,
            chosen_premium_per_pair=float(np.mean(paired_premium)) if paired_premium else None)
    for ticks in sorted({1, MARK[index]}):
        table = {}
        for name, _ in HORIZONS:
            pairs, nets, stops = [], {s: [0, 0] for s in SIDES}, 0
            for row in cue_rows:
                found = {s: row["horizons"][f"{s}|{ticks}"][name] for s in SIDES}
                for s in SIDES:
                    if found[s] is not None:
                        nets[s][0] += found[s]["net"]
                        nets[s][1] += 1
                        stops += found[s]["reason"] == "NET_STOP"
                if all(found[s] is not None for s in SIDES):
                    pairs.append((row["day"], found["CHOSEN"]["net"], found["OPPOSITE"]["net"]))
            table[name] = dict(chosen_net=nets["CHOSEN"][0], chosen_fills=nets["CHOSEN"][1],
                               opposite_net=nets["OPPOSITE"][0], opposite_fills=nets["OPPOSITE"][1],
                               edge=edge(pairs), full_loss_stops=stops)
        out["horizons"][str(ticks)] = table
    return out


def inputs():
    files = [HERE / n for n in ("METHOD615.md", "score615.py", "test_score615.py", "check615.py",
                                "causal615.py", "causal615-receipt.json", "common615.py", "PLAN.md",
                                "results616.json")]
    files += [STUDY / n for n in ("promptfill.py", "recompute_pf.py", "cross_open.py", "results.json", "freeze.json")]
    return files + list(GOVERNING) + [p for p in PF.inputs() if p.parent == PF.ENGINE]


def binding():
    return dict(family="EN615", files={p.relative_to(SIM).as_posix(): digest(p) for p in sorted(set(inputs()))},
                lists=[list(x) for x in LISTS], levels={k: list(v) for k, v in LEVELS.items()}, mark=MARK,
                horizons=[list(h) for h in HORIZONS], replicates=REPLICATES, seed=SEED,
                null_verdict_ticks=NULL_VERDICT_TICKS, python=platform.python_version(), numpy=np.__version__)


def run(target):
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    if read(SPREAD)["marks"] != MARK:
        raise ValueError("The EN616 marks differ from the frozen ones")
    table = saved_table()
    source = Days()
    lists, rows = {}, {}
    for arm, index in LISTS:
        name = f"{arm}|{index}"
        cue_rows, null_cues = score_list(source, arm, index)
        lists[name] = summarize_list(cue_rows, index)
        lists[name]["null"] = run_null(source, arm, index, cue_rows, null_cues,
                                       sorted({NULL_VERDICT_TICKS, MARK[index]}))
        rows[name] = cue_rows
        verdict = lists[name]["null"][str(NULL_VERDICT_TICKS)]
        print(name, "cues", len(cue_rows), "pairs@1", lists[name]["levels"]["1"]["edge"]["pairs"],
              "null", verdict["verdict"], flush=True)
    value = dict(family="EN615", freeze_sha256=digest(FREEZE), units="paise unless stated",
                 saved_book_table_rupees=table, lists=lists, cue_rows=rows,
                 cross_verdict=lists["CROSS|SENSEX"]["null"][str(NULL_VERDICT_TICKS)]["verdict"],
                 note="Exposed dates. Description only. Choosing a horizon here would be hindsight.")
    write_new(HERE / target, value)
    print("CROSS", value["cross_verdict"])


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
    elif sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])
