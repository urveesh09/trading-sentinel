"""EN598 retimed clones and EN599's staged trend-then-pullback auxiliary, on EN584's money pipeline.

    python -B entries594.py count  <new-counts.json>   signals and eligible contracts; no order or price result
    python -B entries594.py parity <new-parity.json>   this harness reproduces EN584's retained E03.2 books
    python -B entries594.py freeze                     once, after the counts are committed
    python -B entries594.py run    <new-results.json>  prices only what the committed freeze lists
"""
from collections import Counter
from dataclasses import asdict, replace
import platform
import sys

import numpy as np

import common594 as C
import predicates594 as P
import benchmark as B                       # EN584's picker, scenarios and dated sessions
import minute_inputs as M
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, bar_cues, simulate
from docs.research.simulation.expiry_replay.bars import BarTape
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.evidence import Calendar
from docs.research.simulation.expiry_replay.workflow import committed

ALLOWANCE = 1_000_000                        # Rs 10,000, paise
REACH = {"NIFTY": 200, "SENSEX": 400}
FLAT, LAST_SALE = 912 * 60, 914 * 60
COUNTS, FREEZE = C.HERE / "EN598-599-counts.json", C.HERE / "entries-freeze.json"
BOOKS = C.LOCAL / "entry-books"
# name -> completed-bar window of its decisions
PROFILES = {"EN598_MORNING": (570, 780), "EN598_LATE": (900, 904),
            "EN599_GRACE1": (780, 900), "EN599_GRACE3": (780, 900)}
PRIMARY = {"A": "0.25|1|0|0", "B": "0.25|1|0|1", "A_plus5": "0.25|1|500|0", "B_plus5": "0.25|1|500|1"}
FLOOR_EPISODES, FLOOR_DATES = 10, 3


def calendar(low, high):
    return Calendar(556, 914, low * 60, high * 60, FLAT, LAST_SALE)


def scenario_key(delay, ticks, fee_add, nblp):
    return f"{delay}|{ticks}|{fee_add}|{int(nblp)}"


# ---------------------------------------------------------------- EN599 state machine
def arms(result):
    """Strong, unstretched trend with agreeing futures and NO pullback yet."""
    s = result["states"]
    return bool(result["valid"] and result["direction"] and s["efficiency"] == P.PASS
                and s["extension"] == P.PASS and s["futures"] == P.PASS and s["pullback"] == P.FAIL)


def staged(minutes, closes, results, grace, window=(780, 900)):
    """The proposal's fixed machine. Returns (cues [(minute, side, armed_at)], event log)."""
    arm, cues, log = None, [], []
    for minute, close, result in zip(minutes, closes, results):
        if arm is not None:
            reason = None
            if minute - arm["minute"] > grace:
                reason = "EXPIRED"
            elif not result["valid"]:
                reason = "CANCEL_HISTORY"
            elif result["er"] is None or result["er"] * arm["side"] <= 0:
                reason = "CANCEL_REVERSAL"
            elif arm["side"] * (arm["close"] - close) > arm["atr"]:
                reason = "CANCEL_RETRACE"
            if reason:
                log.append((minute, reason, arm["minute"]))
                arm = None
            elif (window[0] <= minute < window[1] and P.passes_without(result, ("efficiency",))
                  and result["direction"] == arm["side"]):
                cues.append((minute, arm["side"], arm["minute"]))
                log.append((minute, "CUE", arm["minute"]))
                arm = None
                continue
        if arm is None and window[0] <= minute < window[1] and arms(result):
            arm = dict(minute=minute, side=result["direction"], close=close, atr=result["atr"])
            log.append((minute, "ARM", minute))
    return cues, log


def source_cues(tape):
    """Every profile's raw cues on one date, with the original 13:00-15:00 rule beside them."""
    bars = C.bars_of(tape)
    minutes = [int(v) for v in tape.minute]
    spot = [[float(v) for v in row] for row in tape.x]
    future = [[float(v) for v in row[:4]] for row in tape.f]
    results = [P.evaluate(minutes, spot, future, i) for i in range(tape.n)]

    def clone(low, high):
        signal = C.cloned_signal(low, high)[0]
        found = []
        for i in range(tape.n):
            reason, reading = C.verdict(signal, bars, i)
            if reason == "passed":
                found.append((minutes[i], reading.direction))
        return found

    original = clone(780, 900)                         # identical to Production's own window
    out = {"ORIGINAL": original, "EN598_MORNING": clone(570, 780), "EN598_LATE": clone(900, 904)}
    logs = {}
    for name, grace in (("EN599_GRACE1", 1), ("EN599_GRACE3", 3)):
        cues, log = staged(minutes, [row[3] for row in spot], results, grace)
        out[name] = [(m, d) for m, d, _ in cues if (m, d) not in original]      # only what the parent lacks
        logs[name] = dict(Counter(kind for _, kind, _ in log),
                          cues_also_original=sum((m, d) in original for m, d, _ in cues))
    return out, logs


# ---------------------------------------------------------------- EN584 expression on a new window
def make_policy(tape, name, events, window):
    chosen = dict(events)                              # seconds -> side
    if len(chosen) != len(events):
        raise ValueError("Duplicate source clock")
    tariff, reach = tape.spec.tariff, REACH[tape.spec.underlying]
    deadline = window[1] * 60

    def enter(view):
        side = chosen.get(view.clock)
        intent = B.choose(view, name, side, ALLOWANCE, tariff, reach) if side else None
        return replace(intent, entry_deadline=deadline) if intent else None
    return enter


def sidecar(index, day, sha, window):
    coverage = C.read(B.COVERAGE)["days"]
    path = C.EN584 / "_local" / "benchmark-minute" / f"{index}-{day}.sqlite"
    if C.protected(index, day):
        raise PermissionError(f"Protected date: {index} {day}")
    return replace(B.dated_spec(index, day, coverage[index][day], path, sha), calendar=calendar(*window))


def option_hours(index, day):
    """'ALL_DAY' when the pricing snapshot holds option bars from the open, else 'FROM_1200'."""
    import sqlite3
    path = C.EN584 / "_local" / "benchmark-minute" / f"{index}-{day}.sqlite"
    conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        first = conn.execute("select min(substr(datetime,12,5)) from candles where kind='option'").fetchone()[0]
    finally:
        conn.close()
    return "ALL_DAY" if first < "09:20" else "FROM_1200"


def eligible(tape, name, events, window, fee_add):
    spec = tape.spec
    tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + fee_add))
    try:
        enter = make_policy(tape, name, [(m * 60, d) for m, d in events], window)
        return [(clock // 60, intent.direction)
                for clock, intent in bar_cues(tape, enter, BarRules(60, 1), period=60)]
    finally:
        tape.spec = spec


def separate_episodes(cues, original):
    """Episodes of added cues that are not an extension of an original same-side run."""
    merged = sorted(set(cues) | set(original))
    total, run, previous = 0, [], None
    for item in merged + [(None, None)]:
        if run and (item[0] is None or previous != (item[0] - 1, item[1])):
            total += not any(x in original for x in run)
            run = []
        if item[0] is not None:
            run.append(item)
            previous = item
    return total


def count():
    roster, receipt = C.source_counts(), C.read(C.EN584 / "benchmark-counts.json")
    table = C.read(C.LOCAL / "table594.json")["dates"]
    M.data8.L7.L5.install()
    report = {}
    for index in C.INDICES:
        sessions, support = {}, {}
        for day in sorted(roster[index]["dates"]):
            tape = M.session(index, day)
            raw, logs = source_cues(tape)
            rows = table[f"{index}-{day}"]["rows"]
            for name in ("ORIGINAL", "EN598_MORNING", "EN598_LATE"):
                low, high = PROFILES.get(name, (780, 900))
                if raw[name] != [(r["m"], r["full_d"]) for r in rows
                                 if r["full"] == "passed" and low <= r["m"] < high]:
                    raise ValueError(f"Clone differs from the table: {index} {day} {name}")
            if raw["ORIGINAL"] != [(c // 60, d) for c, d in receipt[index]["sessions"][day]["clocks"]["E03.2_RAW"]]:
                raise ValueError(f"Original rule differs from EN584: {index} {day}")
            row = receipt[index]["sessions"][day]
            entry = dict(raw={k: [list(c) for c in v] for k, v in raw.items()}, machine=logs,
                         disposition=row["disposition"])
            if row["disposition"] == "COVERED":
                entry["database_sha256"] = row["database_sha256"]
                entry["option_hours"] = option_hours(index, day)
                entry["eligible"] = {}
                for name, window in PROFILES.items():
                    book_tape = BarTape(sidecar(index, day, row["database_sha256"], window))
                    entry["eligible"][name] = {str(fee): [list(c) for c in eligible(book_tape, name, raw[name], window, fee)]
                                               for fee in (0, 500)}
            sessions[day] = entry
        for name in PROFILES:
            original = {d: [tuple(c) for c in v["raw"]["ORIGINAL"]] for d, v in sessions.items()}

            def tally(pick):
                cues = {d: [tuple(c) for c in pick(v)] for d, v in sessions.items()}
                return dict(cue_minutes=sum(map(len, cues.values())), dates=sum(bool(c) for c in cues.values()),
                            episodes=sum(separate_episodes(c, original[d]) for d, c in cues.items()),
                            dates_without_an_original_cue=sum(bool(c) and not original[d] for d, c in cues.items()))
            support[name] = dict(raw=tally(lambda v: v["raw"][name]),
                                 eligible={fee: tally(lambda v, fee=fee: v.get("eligible", {}).get(name, {}).get(fee, []))
                                           for fee in ("0", "500")})
            support[name]["floor_met"] = all(s["episodes"] >= FLOOR_EPISODES and s["dates"] >= FLOOR_DATES
                                             for s in support[name]["eligible"].values())
        machine = {name: dict(sum((Counter(v["machine"][name]) for v in sessions.values()), Counter()))
                   for name in ("EN599_GRACE1", "EN599_GRACE3")}
        report[index] = dict(sessions=sessions, support=support, machine_totals=machine,
                             priced=index == "NIFTY",
                             option_hours=dict(Counter(v.get("option_hours", "MISSING") for v in sessions.values())))
        for name in PROFILES:
            s = support[name]
            print(index, name, "raw", s["raw"], "eligible0", s["eligible"]["0"], "floor", s["floor_met"], flush=True)
    return dict(stage="counts only: no order, fill or money", floors=dict(episodes=FLOOR_EPISODES, dates=FLOOR_DATES),
                indices=report)


# ---------------------------------------------------------------- replay
def replay(index, day, sha, name, events, window, keys=None):
    """All EN584 scenarios for one profile and date, each audited by the engine."""
    tape = BarTape(sidecar(index, day, sha, window))
    spec = tape.spec
    books = {}
    for delay, ticks, fee_add, nblp in B.SCENARIOS:
        key = scenario_key(delay, ticks, fee_add, nblp)
        if keys is not None and key not in keys:
            continue
        tape.spec = replace(spec, tariff=replace(spec.tariff, fixed=spec.tariff.fixed + fee_add))
        settings = Settings(delay, ttl=60)
        rules = BarRules(60, ticks, no_better_than_last=nblp)
        enter = make_policy(tape, name, [(m * 60, d) for m, d in events], window)
        result = simulate(tape, settings, rules, enter, period=60)
        audit_bars(tape, settings, rules, result)
        for order in result["orders"]:
            meta = tape.options[order["token"]]
            order["contract"] = f"{index}-{day}-{meta['strike']:g}-{meta['type']}"
        books[key] = result
    return books


def parity():
    """Same harness, EN584's own E03.2 clocks and window: every retained order and balance must match."""
    receipt = C.read(C.EN584 / "benchmark-counts.json")["NIFTY"]["sessions"]
    compared = Counter()
    for day, row in receipt.items():
        if row["disposition"] != "COVERED":
            continue
        old = C.read(C.EN584 / "_local" / "benchmark-books" / f"NIFTY-{day}.json")["books"]
        events = [(c // 60, d) for c, d in row["clocks"]["E03.2_RAW"]]
        new = replay("NIFTY", day, row["database_sha256"], "E03.2_RAW", events, (780, 900))
        for key, book in new.items():
            reference = old[f"E03.2_RAW|{key}"]
            mine = [{k: v for k, v in o.items() if k != "contract"} for o in book["orders"]]
            if mine != reference["orders"] or any(book[f] != reference[f] for f in
                                                  ("cash", "realized_net", "open_lots", "risk_peak", "total_fees")):
                raise ValueError(f"Harness differs from EN584: {day} {key}")
            compared["books"] += 1
            compared["orders"] += len(mine)
        compared["dates"] += 1
    return dict(stage="harness parity against EN584's retained E03.2 books; no new decision was priced",
                identical=dict(compared))


def priced_profiles(counts):
    return [name for name in PROFILES if counts["indices"]["NIFTY"]["support"][name]["floor_met"]]


def binding():
    counts = C.read(COUNTS)
    files = [C.HERE / n for n in ("PLAN.md", "entries594.py", "common594.py", "predicates594.py",
                                  "EN598-599-counts.json", "entries-parity.json")]
    files += [C.EN584 / n for n in ("benchmark.py", "minute_inputs.py", "source-counts.json",
                                    "benchmark-counts.json", "benchmark-freeze.json")]
    files += [B.COVERAGE] + [p for p in sorted(B.ENGINE.glob("*.py")) if not p.name.startswith("test_")]
    files += [B.ENGINE / "protected-sessions.json"]
    names = priced_profiles(counts)
    sessions = counts["indices"]["NIFTY"]["sessions"]
    return dict(
        family="EN598 and EN599 entry money", lane="NIFTY one-lot trade-bar proxy, 60 s; independent daily books",
        files={p.resolve().relative_to(C.ROOT).as_posix(): C.digest(p) for p in files},
        production_sha256=C.PROD_SHA, python=platform.python_version(), numpy=np.__version__,
        profiles={n: dict(window=list(PROFILES[n]), calendar=asdict(calendar(*PROFILES[n])),
                          events={d: v["raw"][n] for d, v in sessions.items() if v["raw"][n]}) for n in names},
        not_priced={n: "support floor not met" for n in PROFILES if n not in names},
        sessions={d: v["database_sha256"] for d, v in sessions.items() if v["disposition"] == "COVERED"},
        scenarios=[list(s) for s in B.SCENARIOS],
        exit="35% fee-net stop, 50% fee-net target, 480 s, flat request 15:12, last sale 15:14; one lot, no adds",
        wallet="Rs 30,000 own cash and Rs 10,000 all-in session allowance per arm and date",
        primary=PRIMARY,
        decisions=dict(
            development_lead="net > 0 under both A and B",
            en602_gate="net > 0 under A, B, A+5 and B+5, and net without the two best dates > 0 under A and B",
            en602_preference="EN598 before EN599",
            morning_reporting="all cues, then split by option coverage (all-day 2024-25 dates vs from-12:00 dates)"
                              " and by decision before or from 12:00; splits are descriptive"),
        exposure="All dates are exposed development data; mornings of 2024-25 were scored before with another picker")


def run():
    committed(FREEZE)
    sealed = C.read(FREEZE)
    if sealed != binding():
        raise ValueError("Entry freeze differs from the current files")
    BOOKS.mkdir(parents=True, exist_ok=True)
    signature = C.digest(FREEZE)
    for name, profile in sealed["profiles"].items():
        for day, sha in sealed["sessions"].items():
            out = BOOKS / f"{name}-NIFTY-{day}.json"
            if out.exists():
                if C.read(out)["freeze_sha256"] != signature:
                    raise ValueError("Books from a different freeze")
                continue
            events = [tuple(c) for c in profile["events"].get(day, [])]
            books = replay("NIFTY", day, sha, name, events, tuple(profile["window"]))
            C.write_new(out, dict(freeze_sha256=signature, books=books))
        print(name, "priced and audited", flush=True)
    return summarise(sealed)


def campaigns(book):
    out = {}
    for order in book["orders"]:
        out.setdefault(order["key"], []).append(order)
    rows = []
    for orders in out.values():
        buy = orders[0]
        row = dict(decision_minute=int(buy["decision"] // 60), contract=buy["contract"], premium=buy["premium"])
        if len(orders) == 2:
            sale = orders[1]
            row.update(exit_reason=sale["reason"], fees=buy["fees"] + sale["fees"],
                       gross=sale["premium"] - buy["premium"],
                       net=sale["premium"] - sale["fees"] - buy["premium"] - buy["fees"])
        else:
            row.update(exit_reason="UNRESOLVED", fees=buy["fees"], gross=None, net=None)
        rows.append(row)
    return rows


def summary(daily):
    """daily: {date: book} for one profile and scenario. Money in paise."""
    nets = {d: b["realized_net"] for d, b in daily.items()}
    done = [c for b in daily.values() for c in campaigns(b)]
    traded = [d for d, b in daily.items() if b["orders"]]
    ordered = sorted((nets[d] for d in traded), reverse=True)
    total = sum(nets.values())
    years = Counter()
    for d, v in nets.items():
        years[d[:4]] += v
    return dict(
        net=total, trades=len(done), traded_dates=len(traded),
        wins=sum(c["net"] is not None and c["net"] > 0 for c in done),
        losses=sum(c["net"] is not None and c["net"] <= 0 for c in done),
        unresolved=sum(b["open_lots"] for b in daily.values()),
        unfilled_orders=sum(a["result"] == "NONFILL" for b in daily.values() for a in b["trace"]),
        positive_dates=sum(nets[d] > 0 for d in traded), negative_dates=sum(nets[d] < 0 for d in traded),
        gross_before_fees=sum(c["gross"] for c in done if c["gross"] is not None),
        fees=sum(b["total_fees"] for b in daily.values()),
        net_without_best_date=total - sum(ordered[:1]), net_without_two_best_dates=total - sum(ordered[:2]),
        worst_date=min(ordered) if ordered else 0, best_date=max(ordered) if ordered else 0,
        net_by_year=dict(sorted(years.items())), risk_peak=max((b["risk_peak"] for b in daily.values()), default=0),
        exits=dict(Counter(c["exit_reason"] for c in done)))


def summarise(sealed):
    counts = C.read(COUNTS)["indices"]["NIFTY"]["sessions"]
    signature = C.digest(FREEZE)
    out = {}
    for name in sealed["profiles"]:
        books = {}
        for day in sealed["sessions"]:
            stored = C.read(BOOKS / f"{name}-NIFTY-{day}.json")
            if stored["freeze_sha256"] != signature:
                raise ValueError("Books from a different freeze")
            books[day] = stored["books"]
        keys = [scenario_key(*s) for s in sealed["scenarios"]]
        by_scenario = {k: summary({d: b[k] for d, b in books.items()}) for k in keys}
        primary = {label: by_scenario[key] for label, key in sealed["primary"].items()}
        lead = primary["A"]["net"] > 0 and primary["B"]["net"] > 0
        gate = (all(primary[k]["net"] > 0 for k in ("A", "B", "A_plus5", "B_plus5"))
                and all(primary[k]["net_without_two_best_dates"] > 0 for k in ("A", "B")))
        ledger = {label: {d: campaigns(books[d][key]) for d in books if books[d][key]["orders"]}
                  for label, key in sealed["primary"].items() if label in ("A", "B")}
        entry = dict(scenarios=by_scenario, development_lead=lead, passes_en602_gate=gate, campaigns=ledger)
        parents = {d: bool(counts[d]["raw"]["ORIGINAL"]) for d in books}
        entry["by_parent_activity"] = {label: {
            group: sum(books[d][sealed["primary"][label]]["realized_net"] for d in books if parents[d] == flag)
            for group, flag in (("dates_with_an_original_cue", True), ("dates_without_one", False))}
            for label in ("A", "B")}
        if name == "EN598_MORNING":
            splits = {}
            for label in ("A", "B"):
                rows = [(d, c) for d, items in ledger[label].items() for c in items]
                group = {}
                for tag, keep in (("all_day_option_dates", lambda d, c: counts[d]["option_hours"] == "ALL_DAY"),
                                  ("from_1200_dates", lambda d, c: counts[d]["option_hours"] == "FROM_1200"),
                                  ("decided_before_1200", lambda d, c: c["decision_minute"] < 720),
                                  ("decided_from_1200", lambda d, c: c["decision_minute"] >= 720)):
                    chosen = [c for d, c in rows if keep(d, c)]
                    group[tag] = dict(trades=len(chosen), wins=sum((c["net"] or 0) > 0 for c in chosen),
                                      net=sum(c["net"] or 0 for c in chosen))
                splits[label] = group
            entry["morning_splits"] = splits
        out[name] = entry
    return dict(stage="frozen entry money", freeze_sha256=signature, unit="paise", profiles=out,
                not_priced=sealed["not_priced"])


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "count":
        C.write_new(C.Path(sys.argv[2]), count())
    elif task == "parity":
        C.write_new(C.Path(sys.argv[2]), parity())
    elif task == "freeze":
        C.write_new(FREEZE, binding())
    elif task == "run":
        C.write_new(C.Path(sys.argv[2]), run())
    else:
        raise ValueError(task)
