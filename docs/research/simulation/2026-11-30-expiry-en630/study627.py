"""EN627: counts, committed freeze, one score. Method: METHOD627.md.

    python -B study627.py count <counts627.json>
    python -B study627.py freeze
    python -B study627.py run <results627.json>
"""
import platform
import sys

import numpy as np

import cues618 as C
import money618 as M
import promptfill as PF
import score615 as E
import study604 as S
import lab_run
import ulead627 as U
from common630 import GOVERNING, HERE, SIM, hashes
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

COUNTS = HERE / "counts627.json"
FREEZE = HERE / "freeze627.json"
RESULTS = HERE / "results627.json"
INDEX, MARK = "SENSEX", 20
LEVELS = E.LEVELS[INDEX]
NULL_TICKS = 1
KEEP = ("clock", "side", "spot", "strike", "right", "symbol", "source_index", "u", "u_before",
        "k0", "k0_before", "k0_changed")


def plain(events):
    return [{k: (float(e[k]) if k in ("spot", "strike", "u", "u_before", "k0", "k0_before") else
                 int(e[k]) if k in ("clock", "side", "source_index") else
                 bool(e[k]) if k == "k0_changed" else e[k]) for k in KEEP} for e in events]


def build():
    """{day: cue facts} on the exposed SENSEX roster. No outcome is read."""
    settings, frozen = lab_run.cross_settings(), PF.cross_cues()
    out = {}
    for day, tape in C.panels(INDEX):
        found = plain(U.cues(tape))
        base = frozen[day]
        if [(e["clock"], e["side"], e["strike"]) for e in C.cross13(tape, settings)] != [
                (e["clock"], e["side"], e["strike"]) for e in base]:
            raise AssertionError("CROSS13 differs from the frozen 121 " + day)
        added = U.added_only(found, base)
        decisions, fresh = U.freshness(tape)
        money_tape = S.make_tape(INDEX, day)
        out[day] = dict(cues=found, added_only=[e["clock"] for e in added],
                        offset_removed_cues=U.offset_removed_count(tape),
                        decision_minutes=decisions, both_bars_with_u=fresh, cross13_cues=len(base),
                        contract_status={str(e["clock"]): M.contract_status(money_tape, e) for e in found},
                        availability_failures=[e["clock"] for e in found
                                               if not C.L4._avail(tape, e["source_index"], e["side"])])
    return out


def totals(days):
    cues = [e for d in days.values() for e in d["cues"]]
    status = {}
    for d in days.values():
        for value in d["contract_status"].values():
            status[value] = status.get(value, 0) + 1
    return dict(dates=len(days), cues=len(cues), dates_with_a_cue=sum(bool(d["cues"]) for d in days.values()),
                cues_by_year={y: sum(len(d["cues"]) for k, d in days.items() if k[:4] == y)
                              for y in sorted({k[:4] for k in days})},
                added_only=sum(len(d["added_only"]) for d in days.values()),
                added_only_dates=sum(bool(d["added_only"]) for d in days.values()),
                k0_changed_cues=sum(e["k0_changed"] for e in cues),
                offset_removed_cues=sum(d["offset_removed_cues"] for d in days.values()),
                share_of_decisions_with_both_legs_traded=sum(d["both_bars_with_u"] for d in days.values())
                / sum(d["decision_minutes"] for d in days.values()),
                contract_status=dict(sorted(status.items())),
                cues_failing_cross_availability=sum(len(d["availability_failures"]) for d in days.values()),
                cross13_cues=sum(d["cross13_cues"] for d in days.values()))


def count(target):
    days = build()
    value = dict(family="EN627", stage="COUNT_ONLY", money_read=False, totals=totals(days), days=days)
    write_new(HERE / target, value)
    for k, v in value["totals"].items():
        print(k, v)


def lists_of(days):
    return {("ULEAD", INDEX): {d: row["cues"] for d, row in days.items() if row["cues"]}}


def inputs():
    here = [HERE / n for n in ("METHOD627.md", "PLAN.md", "ulead627.py", "study627.py", "causal627.py",
                               "check627.py", "replay630.py", "test_627.py", "counts627.json",
                               "causal627.json", "common630.py")]
    other = [SIM / "2026-11-30-expiry-en618" / n for n in ("cues618.py", "money618.py", "causal618.py")]
    other += [SIM / "2026-11-29-expiry-en615" / n for n in ("score615.py", "causal615.py", "check615.py",
                                                            "check615_v2.py", "lab_run.py")]
    other += [SIM / "2026-11-29-expiry-sensex-open" / n for n in ("promptfill.py", "recompute_pf.py",
                                                                  "cross_open.py")]
    other += [SIM / "2026-11-29-expiry-en604" / n for n in ("cross608.py", "money606.py", "study604.py",
                                                            "EN608-counts.json")]
    other += sorted(p for p in (SIM / "expiry_replay").glob("*.py") if not p.name.startswith("test_"))
    return here + other + list(GOVERNING)


def binding():
    return dict(family="EN627", files=hashes(inputs()), levels=list(LEVELS), mark=MARK,
                null=dict(replicates=E.REPLICATES, seed=E.SEED, verdict_ticks=NULL_TICKS),
                python=platform.python_version(), numpy=np.__version__)


def gate(summary, added, null):
    mark = summary["levels"][str(MARK)]
    edge = mark["edge"]
    years = {y: edge["by_year"].get(y, {}).get("edge_per_pair") for y in ("2025", "2026")}
    more = added["levels"][str(MARK)]["edge"]
    checks = dict(
        g1_support=edge["pairs"] >= 40 and edge["dates"] >= 20,
        g2_chosen_net_positive=mark["sides"]["CHOSEN"]["net"] > 0,
        g3_edge_t_at_least_1_5=edge["t"] is not None and edge["t"] >= 1.5,
        g4_above_random_null=null[str(NULL_TICKS)]["verdict"] == "ABOVE_NULL",
        g5_edge_positive_both_years=all(v is not None and v > 0 for v in years.values()),
        g6_added_only_veto=more["pairs"] < 20 or more["edge_per_pair"] > 0)
    return dict(checks=checks, added_pairs=more["pairs"],
                verdict="PASS" if all(checks.values()) else "FAIL")


def whole_books(source, days, ticks):
    """One account a day with every cue of the list (reported, not in the gate)."""
    out = {}
    for side in M.SIDES:
        books, labels = {}, {}
        for day, row in sorted(days.items()):
            tape = source.tape("ULEAD", INDEX, day)
            books[day] = M.whole_book(tape, row["cues"], side, ticks)
            labels[day] = M.dispositions(tape, row["cues"], side, books[day])
        summary = M.summarize(books, labels)
        out[side] = dict(summary=summary,
                         days={d: dict(net=b["realized_net"], orders=len(b["orders"])) for d, b in books.items()})
    return out


def run(target):
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    if RESULTS.exists():
        raise FileExistsError("EN627 was already scored")
    counts = read(COUNTS)
    days = build()
    if {d: r["cues"] for d, r in days.items()} != {d: r["cues"] for d, r in counts["days"].items()}:
        raise AssertionError("The cues differ from the counted ones")
    source = M.Source(lists_of(days))
    cue_rows, null_cues = E.score_list(source, "ULEAD", INDEX)
    summary = E.summarize_list(cue_rows, INDEX)
    null = E.run_null(source, "ULEAD", INDEX, cue_rows, null_cues, sorted({NULL_TICKS, MARK}))
    added_keys = {(d, c) for d, r in days.items() for c in r["added_only"]}
    added = E.summarize_list([r for r in cue_rows if (r["day"], r["clock"]) in added_keys], INDEX)
    verdict = gate(summary, added, null)
    value = dict(family="EN627", freeze_sha256=digest(FREEZE), units="paise unless stated",
                 summary=summary, added_only=added, null=null, gate=verdict,
                 admits_en625_test_h=verdict["verdict"] == "PASS",
                 one_account_books_at_mark=whole_books(source, days, MARK), cue_rows=cue_rows,
                 note="Exposed dates: the same ones CROSS was chosen on. A pass admits (h) only.")
    write_new(HERE / target, value)
    print("gate", verdict)


if __name__ == "__main__":
    if sys.argv[1] == "count":
        count(sys.argv[2])
    elif sys.argv[1] == "freeze":
        write_new(FREEZE, binding())
        print("freeze written")
    elif sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        raise ValueError(sys.argv[1])
