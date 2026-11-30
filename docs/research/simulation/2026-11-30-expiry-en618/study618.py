"""EN618 and EN619: count-only gates, freezes and one score each.

    python -B study618.py count <new.json>
    python -B study618.py freeze EN618|EN619      # after parity, causal and tests; commit before run
    python -B study618.py run EN618|EN619         # once
"""
from collections import Counter
import json
import platform
import sys

import numpy as np

import cues618 as C
import lab_run
import money618 as M
import promptfill as PF
import score615 as E
from common618 import EN615, GOVERNING, HERE, INDICES, LOCAL, SIM, STEP
from docs.research.simulation.expiry_replay.bars import BarView
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

ARMS = ("CROSS13", "LATTICE", "INCR")
PLAN_OF = dict(EN618=dict(indices=("NIFTY",), arms=("CROSS13",), yardstick="CROSS13"),
               EN619=dict(indices=INDICES, arms=ARMS, yardstick="INCR"))
COUNTS = HERE / "counts618.json"
C9_LIMIT = 1250


def plain(value):
    return json.loads(json.dumps(value, allow_nan=False))


def build_cues():
    """{index: {day: {list: [cues]}}}; lattice and added cues carry their report-only class."""
    settings = lab_run.cross_settings()
    out = {}
    for index in INDICES:
        out[index] = {}
        for day, tape in C.panels(index):
            base = C.cross13(tape, settings)
            history = C.crossings(tape, STEP[index])
            found = [dict(e, **{"class": C.classify(tape, history, e)}) for e in C.lattice(tape, settings)]
            out[index][day] = dict(CROSS13=base, LATTICE=found, INCR=C.incremental(found, base))
    return plain(out)


def lists_of(cues):
    return {(arm, index): {day: row[arm] for day, row in cues[index].items()}
            for index in cues for arm in ARMS}


def frozen_cues(cues):
    if cues != read(COUNTS)["cues"]:
        raise AssertionError("The cue lists differ from the committed counts")


# ---------------------------------------------------------------- counts, no outcome
def shape(by_day):
    rows = [(d, e) for d, events in by_day.items() for e in events]
    out = dict(sessions=len(by_day), cues=len(rows), cue_dates=sum(bool(v) for v in by_day.values()),
               by_year=dict(sorted(Counter(d[:4] for d, _ in rows).items())),
               ce=sum(e["right"] == "CE" for _, e in rows))
    if rows and "class" in rows[0][1]:
        out["classes"] = dict(sorted(Counter(e["class"] for _, e in rows).items()))
    return out


def count(target):
    cues = build_cues()
    lists = lists_of(cues)
    source = M.Source(lists)
    shapes, actionable, status, null_check, missing = {}, {}, {}, {}, {}
    for index in INDICES:
        for arm in ARMS:
            name = f"{arm}|{index}"
            shapes[name] = shape(lists[arm, index])
            usable = {s: [] for s in M.SIDES}
            states = {s: Counter() for s in M.SIDES}
            checked = 0
            for day, events in sorted(lists[arm, index].items()):
                for e in events:
                    tape = source.tape(arm, index, day)
                    for side, row in zip(M.SIDES, (e, M.rows([e], "OPPOSITE")[0])):
                        state = M.contract_status(tape, row)
                        intent = E.intent_at(tape, source.enter(arm, side, index, day), e["clock"])
                        if (state == "USABLE") != (intent is not None):
                            raise AssertionError(f"Contract status disagrees with the policy {name} {day}")
                        states[side][state] += 1
                        if intent is None:
                            continue
                        usable[side].append(day)
                        if side == "CHOSEN":
                            view = BarView(tape, e["clock"], 60, True)
                            offset = E.moneyness(tape, intent, e["clock"], e["side"], STEP[index])
                            own = E.random_intent(view, e["side"], offset, STEP[index], tape.spec.tariff)
                            if own is None or (own.token, own.limit) != (intent.token, intent.limit):
                                raise AssertionError(f"The null rule misses the cue's contract {name} {day}")
                            checked += 1
            actionable[name] = {s: dict(cues=len(v), dates=len(set(v))) for s, v in usable.items()}
            status[name] = {s: dict(sorted(v.items())) for s, v in states.items()}
            null_check[name] = checked
        missing[index] = [dict(day=day, clock=e["clock"], strike=e["strike"], right=e["right"])
                          for day, row in sorted(cues[index].items()) for e in row["CROSS13"]
                          if C.key(e) not in {C.key(x) for x in row["LATTICE"]}]
    gates = {}
    for index in INDICES:
        found = actionable[f"INCR|{index}"]["CHOSEN"]
        gates[index] = dict(needed=M.GATE[index], actionable_added=found,
                            attainable=found["cues"] >= M.GATE[index]["trades"]
                            and found["dates"] >= M.GATE[index]["funded_dates"])
    # C9: which NIFTY CROSS13 cues the old Rs 1,250 ticket would have allowed (signal-bar price only).
    panel = dict(C.panels("NIFTY"))
    old = []
    for day, events in sorted(lists["CROSS13", "NIFTY"].items()):
        for e in events:
            lot = source.tape("CROSS13", "NIFTY", day).spec.tariff.lot
            old.append(dict(day=day, clock=e["clock"], mark=e["mark"], dated_lot=lot,
                            within_at_dated_lot=bool(M.old_reserve(panel[day], e, lot) <= C9_LIMIT),
                            within_at_lot_65=bool(M.old_reserve(panel[day], e, 65) <= C9_LIMIT)))
    value = dict(stage="COUNTS_ONLY_NO_OUTCOME", shapes=shapes, actionable=actionable, contract_status=status,
                 null_rule_reproduces_cue_contract=null_check, cross13_cues_missing_from_lattice=missing,
                 en619_gate=gates, c9_within_old_reserve=old,
                 c9_counts=dict(cues=len(old), at_dated_lot=sum(r["within_at_dated_lot"] for r in old),
                                at_lot_65=sum(r["within_at_lot_65"] for r in old)),
                 median_mark={name: float(np.median([e["mark"] for v in lists[arm, index].values() for e in v]))
                              for name, (arm, index) in ((f"{a}|{i}", (a, i)) for i in INDICES for a in ARMS)},
                 settings=lab_run.cross_settings(), cues=cues)
    write_new(HERE / target, value)
    for name, row in shapes.items():
        print(name, row, "actionable", actionable[name]["CHOSEN"])
    print("status", {k: v["CHOSEN"] for k, v in status.items()})
    print("missing from lattice", {k: len(v) for k, v in missing.items()}, "gates", gates)
    print("C9", value["c9_counts"])


# ---------------------------------------------------------------- freeze
def inputs(family):
    number = family[2:]
    files = [HERE / n for n in ("PLAN.md", f"METHOD{number}.md", "common618.py", "cues618.py", "money618.py",
                                "study618.py", "test_618.py", "parity618.py", "parity618.json", "causal618.py",
                                "causal618.json", "check618.py", "check618-cues-receipt.json", "counts618.json")]
    files += [EN615 / n for n in ("score615.py", "common615.py", "lab_run.py", "lab_load.py", "lab_roster.py",
                                  "lab_rules.py", "parity617.py", "causal615.py", "check615.py",
                                  "check615_v2.py", "test_score615.py", "a-results.json", "results616.json")]
    study = SIM / "2026-11-29-expiry-sensex-open"
    files += [study / n for n in ("promptfill.py", "cross_open.py", "recompute_pf.py", "results.json")]
    en604 = SIM / "2026-11-29-expiry-en604"
    files += [en604 / n for n in ("cross608.py", "money606.py", "study604.py")]
    files += [PF.EN584.HERE / "benchmark.py", PF.EN584.HERE / "benchmark-counts.json", PF.EN584.COVERAGE]
    files += sorted(p for p in PF.ENGINE.glob("*.py") if not p.name.startswith("test_"))
    return files + [PF.ENGINE / "protected-sessions.json"] + list(GOVERNING)


def binding(family):
    plan = PLAN_OF[family]
    return dict(family=family, files={p.relative_to(SIM).as_posix(): digest(p) for p in sorted(set(inputs(family)))},
                indices=list(plan["indices"]), lists=list(plan["arms"]), yardstick_list=plan["yardstick"],
                levels={i: list(E.LEVELS[i]) for i in plan["indices"]},
                mark={i: E.MARK[i] for i in plan["indices"]}, gate=M.GATE if family == "EN619" else None,
                judged_years=list(M.YEARS_JUDGED), null=dict(replicates=E.REPLICATES, seed=E.SEED, verdict_ticks=1),
                risk=dict(opening=PF.SETTINGS.opening, allowance=PF.SETTINGS.allowance, lots=1, lane="PROMPT"),
                python=platform.python_version(), numpy=np.__version__)


# ---------------------------------------------------------------- the one score
def score_books(family, cues, source, signature):
    plan = PLAN_OF[family]
    folder = LOCAL / f"books{family[2:]}"
    folder.mkdir(parents=True, exist_ok=True)
    stored, hashes = {}, {}
    for index in plan["indices"]:
        for day in sorted(cues[index]):
            path = folder / f"{index}-{day}.json"
            if not path.exists():
                tape = source.tape("CROSS13", index, day)
                entry = {}
                for arm in plan["arms"]:
                    events = cues[index][day][arm]
                    for side in M.SIDES:
                        for ticks in E.LEVELS[index]:
                            book = M.whole_book(tape, events, side, ticks)
                            entry[f"{arm}|{side}|{ticks}"] = dict(
                                book=book, labels=M.dispositions(tape, events, side, book),
                                bought=M.bought(tape, events, book))
                write_new(path, plain(dict(index=index, day=day, freeze_sha256=signature, books=entry)))
            value = read(path)
            if value["freeze_sha256"] != signature:
                raise FileExistsError("A book from another freeze exists: " + path.name)
            stored.setdefault(index, {})[day] = value["books"]
            hashes[f"{folder.name}/{path.name}"] = digest(path)
        print("books", index, len(stored[index]), flush=True)
    return stored, hashes


def summaries_of(family, stored):
    out = {}
    for index, days in stored.items():
        for arm in PLAN_OF[family]["arms"]:
            for side in M.SIDES:
                for ticks in E.LEVELS[index]:
                    name = f"{arm}|{side}|{ticks}"
                    out[f"{arm}|{index}|{side}|{ticks}"] = M.summarize(
                        {d: v[name]["book"] for d, v in days.items()}, {d: v[name]["labels"] for d, v in days.items()})
    return out


def rows_at(days, name):
    return [dict(day=day, **row) for day, books in sorted(days.items()) for row in books[name]["bought"]]


def yardstick(source, arm, index):
    cue_rows, null_cues = E.score_list(source, arm, index)
    out = E.summarize_list(cue_rows, index)
    out["null"] = E.run_null(source, arm, index, cue_rows, null_cues, sorted({1, E.MARK[index]}))
    return out, cue_rows


def report_only_c9(counts, days, cue_rows):
    mark = E.MARK["NIFTY"]
    bought = rows_at(days, f"CROSS13|CHOSEN|{mark}")
    isolated = {(r["day"], r["clock"]): r["isolated"][str(mark)]["CHOSEN"] for r in cue_rows}
    out = {}
    for label in ("at_dated_lot", "at_lot_65"):
        inside = {(r["day"], r["clock"]) for r in counts["c9_within_old_reserve"] if r[f"within_{label}"]}
        trades = [r for r in bought if (r["day"], r["clock"]) in inside]
        alone = [isolated[k] for k in inside if isolated[k]["filled"]]
        out[label] = dict(cues=len(inside), account_trades=len(trades), account_net=sum(r["net"] for r in trades),
                          isolated_fills=len(alone), isolated_net=sum(r["net"] for r in alone))
    return out


def lab_l2_flag():
    """C12: L2's B mean if L2 was chosen on A, otherwise its A mean; not above zero flags a NIFTY pass."""
    a = read(EN615 / "a-results.json")
    chosen = "L2" in a["choice"]["chosen"]
    source = read(EN615 / "b-results.json") if chosen else a
    mean = source["rules"]["L2"]["summary"]["primary"]["mean"]
    return dict(panel="B" if chosen else "A", l2_mean=mean, nifty_pass_is_flagged=mean <= 0)


def compare_lists(cues, stored, index, mark):
    """C6 report: displaced CROSS13 trades, classes, and afternoons added or lost."""
    days = stored[index]
    base, wide, added = (rows_at(days, f"{arm}|CHOSEN|{mark}") for arm in ARMS)
    wide_keys = {(r["day"], r["clock"], r["cue_strike"], r["cue_right"]) for r in wide}
    displaced = []
    for r in base:
        if (r["day"], r["clock"], r["cue_strike"], r["cue_right"]) in wide_keys:
            continue
        same = [e for e in cues[index][r["day"]]["LATTICE"]
                if C.key(e) == (r["clock"], r["cue_strike"], r["cue_right"])]
        label = days[r["day"]][f"LATTICE|CHOSEN|{mark}"]["labels"][str(r["clock"])] if same else "NOT_A_LATTICE_CUE"
        displaced.append(dict(day=r["day"], clock=r["clock"], contract=r["contract"], cross13_net=r["net"],
                              in_lattice_account=label))
    classes = {}
    for arm, rows in (("LATTICE", wide), ("INCR", added)):
        for name in ("FIRST", "CASCADE", "RECROSS"):
            mine = [r for r in rows if r["class"] == name]
            classes[f"{arm}|{name}"] = dict(
                cues=sum(e["class"] == name for v in cues[index].values() for e in v[arm]),
                trades=len(mine), net=sum(r["net"] for r in mine), winners=sum(r["net"] > 0 for r in mine))
    dates = {k: {r["day"] for r in v} for k, v in (("CROSS13", base), ("LATTICE", wide), ("INCR", added))}
    return dict(displaced=displaced, displaced_trades=len(displaced),
                displaced_net=sum(r["cross13_net"] for r in displaced), classes=classes,
                funded_dates={k: len(v) for k, v in dates.items()},
                dates_added_by_lattice=sorted(dates["LATTICE"] - dates["CROSS13"]),
                dates_lost_by_lattice=sorted(dates["CROSS13"] - dates["LATTICE"]))


def run(family):
    number = family[2:]
    freeze = HERE / f"freeze{number}.json"
    committed(freeze)
    if read(freeze) != binding(family):
        raise ValueError("Frozen inputs or method differ")
    results = HERE / f"results{number}.json"
    if results.exists():
        raise FileExistsError(f"{family} was already scored")
    counts = read(COUNTS)
    cues = build_cues()
    frozen_cues(cues)
    source = M.Source(lists_of(cues))
    signature = digest(freeze)
    stored, hashes = score_books(family, cues, source, signature)
    books = summaries_of(family, stored)
    value = dict(family=family, freeze_sha256=signature, units="paise", books=books, book_hashes=hashes,
                 exposure="Already-exposed expiry afternoons; trade-bar prompt fill; separate one-day accounts")
    yards, cue_rows, trades = {}, {}, {}
    arm = PLAN_OF[family]["yardstick"]
    for index in PLAN_OF[family]["indices"]:
        mark = E.MARK[index]
        yards[index], cue_rows[index] = yardstick(source, arm, index)
        trades[index] = {a: rows_at(stored[index], f"{a}|CHOSEN|{mark}") for a in PLAN_OF[family]["arms"]}
        print("yardstick", index, flush=True)
    value.update(yardstick_list=arm, yardstick=yards, cue_rows=cue_rows, trades_at_mark=trades)
    if family == "EN618":
        row, edge = books["CROSS13|NIFTY|CHOSEN|6"], yards["NIFTY"]["levels"]["6"]["edge"]
        value.update(verdict=M.pass_rule(row, edge), null_verdict=yards["NIFTY"]["null"]["1"]["verdict"],
                     c9_report_only=report_only_c9(counts, stored["NIFTY"], cue_rows["NIFTY"]))
        print("EN618", value["verdict"])
    else:
        verdicts, contrasts = {}, {}
        for index in INDICES:
            mark = E.MARK[index]
            verdicts[index] = M.lead_rule(index, books[f"INCR|{index}|CHOSEN|{mark}"],
                                          yards[index]["levels"][str(mark)]["edge"],
                                          books[f"LATTICE|{index}|CHOSEN|{mark}"]["net"],
                                          books[f"CROSS13|{index}|CHOSEN|{mark}"]["net"])
            contrasts[index] = compare_lists(cues, stored, index, mark)
        verdicts["NIFTY"]["lab_flag"] = lab_l2_flag()
        value.update(verdicts=verdicts, contrasts=contrasts,
                     note="No list that contains CROSS13 cues is a pass of SENSEX CROSS (C5).")
        for index, row in verdicts.items():
            print("EN619", index, row["verdict"], row["pass_rule"]["checks"])
    write_new(results, value)


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "count":
        count(sys.argv[2])
    elif task == "freeze":
        write_new(HERE / f"freeze{sys.argv[2][2:]}.json", binding(sys.argv[2]))
    elif task == "run":
        run(sys.argv[2])
    else:
        raise ValueError(task)
