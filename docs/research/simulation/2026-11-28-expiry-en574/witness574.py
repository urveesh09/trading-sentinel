"""EN574: Day-0 parity witness and real-data later-bar independence. No orders.

The S1 policy is driven by the shared engine's bar dispatcher on every D0
session, and its probe log must equal derivation-episodes.json exactly. A second
path drives the same source from the U map. Then each date is cut at three
clocks and its later rows are replaced; nothing known at the cut may change.

The witness uses IEEE (K + C) - P arithmetic. The same run in exact paise is
compared too: every difference must be an exact tie at the exact-rule return.

    python -B witness574.py <out.json>
"""
from copy import copy
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[3]), str(HERE)]

from cpf import EXACT, IEEE, run_series  # noqa: E402
from s1_policy import Policy  # noqa: E402
from sessions574 import PLAN, manifests  # noqa: E402
from docs.research.simulation.expiry_replay.bar_replay import BarRules, bar_cues  # noqa: E402
from docs.research.simulation.expiry_replay.cp_underlying import (  # noqa: E402
    ParityBarTape, ParitySession, paise, parity_series)
from docs.research.simulation.expiry_replay.bars import Bar  # noqa: E402
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new  # noqa: E402

CUTS = (13 * 3600 + 20 * 60 + 1, 14 * 3600 + 10 * 60 + 1, 14 * 3600 + 45 * 60 + 31)
RULES = BarRules(1, 1)


def u_map(tape, arithmetic=IEEE):
    return {bar.end: round(bar.close * 100) if arithmetic == EXACT else bar.close
            for bar in tape.raw[tape.spot]}


def engine_run(tape, last_clock=None, arithmetic=IEEE):
    """All S1 intents and the probe log, through the shared engine's clock loop."""
    policy, intents = Policy(arithmetic), []

    def enter(view):
        if last_clock is not None and view.clock > last_clock:
            return None
        return policy(view)

    for clock, intent in bar_cues(tape, enter, RULES, period=1):
        intents.append((clock, intent.token, intent.limit, intent.anchor, intent.entry_deadline,
                        intent.direction))
    return policy, intents


def short(probe):
    return (probe["break"], probe["side"], probe["returned"], probe["day_direction"], probe["counter_day"])


def as_known(probe, cut):
    """What a run stopping at cut can know about a probe that broke by then."""
    returned = probe["returned"] if probe["returned"] is not None and probe["returned"] <= cut else None
    return (probe["break"], probe["side"], probe["edge"], probe["setup"], probe["atr"], returned,
            probe["day_direction"] if returned else None)


def with_future(tape, cut, scramble):
    """Copy the tape with every option bar ending after cut-1 removed or replaced."""
    other = copy(tape)
    other.raw = dict(tape.raw)
    for token in tape.options:
        kept = tuple(bar for bar in tape.raw[token] if bar.end <= cut - 1)
        if scramble:
            later = tuple(replace(bar, open=(i % 7 + 1) * 111.05, high=(i % 7 + 1) * 111.05,
                                  low=(i % 7 + 1) * 111.05, close=(i % 7 + 1) * 111.05, volume=1)
                          for i, bar in enumerate(b for b in tape.raw[token] if b.end > cut - 1))
            kept += later
        other.raw[token] = kept
    series = parity_series(other.raw[tape.parity["ce"]], other.raw[tape.parity["pe"]],
                           tape.parity["strike"])
    other.raw[tape.spot] = tuple(Bar(e - 1, e, None, None, None, v, None) for e, v in series.items())
    other.starts = {t: tuple(b.start for b in rows) for t, rows in other.raw.items()}
    other.aggregate = lru_cache(maxsize=256)(ParityBarTape.aggregate.__get__(other))
    return other


def tie_differences(day, tape, probes):
    """Where exact paise disagrees with IEEE, prove the first cause is an exact tie."""
    series = u_map(tape, EXACT)
    exact = run_series(series, tape.parity["open_paise"], EXACT)
    if [short(p) for p in exact] == [short(p) for p in probes]:
        return None
    for index, (a, b) in enumerate(zip(probes, exact)):
        if short(a) == short(b):
            continue
        returned = b["returned"]
        tie = (a["break"] == b["break"] and a["side"] == b["side"] and returned is not None
               and series.get(returned - 1) == b["edge"])
        return dict(date=day, index=index, ieee=list(short(a)), exact=list(short(b)),
                    underlying_equals_edge_at_exact_return=tie,
                    probes_ieee=len(probes), probes_exact=len(exact),
                    differing_probes=sum(short(x) != short(y) for x, y in zip(probes, exact)),
                    exact_counter_day=sum(bool(p["counter_day"]) for p in exact),
                    ieee_counter_day=sum(bool(p["counter_day"]) for p in probes))
    return dict(date=day, index=None, underlying_equals_edge_at_exact_return=False,
                probes_ieee=len(probes), probes_exact=len(exact))


def run():
    witness = read(PLAN / "derivation-episodes.json")["dates"]
    days, mismatches, ties, checked_cuts = {}, [], [], 0
    exact_totals = dict(breaks=0, returns=0, counter_day=0)
    totals = dict(breaks=0, returns=0, counter_day=0, emitted=0, no_fresh_leg=0)
    dates = []
    for day, path in manifests("D0"):
        tape = ParityBarTape(ParitySession.read(path))
        dates.append(day)
        policy, intents = engine_run(tape)
        probes = policy.source.probes
        direct = run_series(u_map(tape), tape.parity["open"])
        exact = run_series(u_map(tape, EXACT), tape.parity["open_paise"], EXACT)
        exact_totals["breaks"] += len(exact)
        exact_totals["returns"] += sum(p["returned"] is not None for p in exact)
        exact_totals["counter_day"] += sum(bool(p["counter_day"]) for p in exact)
        if difference := tie_differences(day, tape, probes):
            ties.append(difference)
        if [short(p) for p in direct] != [short(p) for p in probes]:
            raise ValueError(f"Engine path and series path differ on {day}")
        expected = witness[day]
        reference = [(e["break"], e["side"], e["return"], e.get("day_direction"), e.get("counter_day"))
                     for e in expected["episodes"]]
        identity = (tape.parity["strike"] == expected["strike"]
                    and tape.parity["open_paise"] == paise(expected["day_open"]))
        if reference != [short(p) for p in probes] or not identity:
            mismatches.append(dict(date=day, identity=identity, expected=len(reference), got=len(probes),
                                   first_difference=next((dict(i=i, expected=a, got=b) for i, (a, b) in
                                                          enumerate(zip(reference, map(short, probes)))
                                                          if a != b), None)))
        for cut in CUTS:
            for scramble in (False, True):
                other_tape = with_future(tape, cut, scramble)
                other, other_intents = engine_run(other_tape, last_clock=cut)
                left = [as_known(p, cut) for p in probes if p["break"] <= cut]
                right = [as_known(p, cut) for p in other.source.probes if p["break"] <= cut]
                if left != right or [i for i in intents if i[0] <= cut] != other_intents:
                    raise ValueError(f"Later bars changed an earlier probe or intent: {day} {cut}")
                before = [bar for bar in tape.raw[tape.spot] if bar.end <= cut - 1]
                if before != [bar for bar in other_tape.raw[tape.spot] if bar.end <= cut - 1]:
                    raise ValueError(f"Later bars changed earlier U: {day} {cut}")
                checked_cuts += 1
        returned = [p for p in probes if p["returned"] is not None]
        totals["breaks"] += len(probes)
        totals["returns"] += len(returned)
        totals["counter_day"] += sum(p["counter_day"] for p in returned)
        totals["emitted"] += policy.counts["EMITTED"]
        totals["no_fresh_leg"] += policy.counts["NO_FRESH_LEG"]
        coverage = tape.coverage()["parity"]
        days[day] = dict(strike=tape.parity["strike"], open_paise=tape.parity["open_paise"],
                         eligible_strikes=tape.parity["eligible_strikes"],
                         underlying_share=coverage["underlying_seconds"] / coverage["entry_seconds"],
                         probes=[list(short(p)) + [p["edge"], p["setup"], p["atr"], p["end"]]
                                 for p in probes],
                         intents=len(intents))
    if set(dates) != set(witness):
        raise ValueError("Witness and D0 roster name different dates")
    return dict(scope="D0 witness through the shared engine clock loop; no orders and no money",
                witness_sha256=digest(PLAN / "derivation-episodes.json"), totals=totals,
                dates=len(dates), mismatched_dates=mismatches, prefix_checks=checked_cuts,
                arithmetic=IEEE, exact_paise_totals=exact_totals, exact_paise_differences=ties,
                all_first_differences_are_exact_ties=all(
                    t["underlying_equals_edge_at_exact_return"] for t in ties),
                probe_fields=["break", "side", "returned", "day_direction", "counter_day", "edge_rupees",
                              "setup_clock", "atr_rupees", "end"], days=days)


if __name__ == "__main__":
    report = run()
    write_new(Path(sys.argv[1]).resolve(), report)
    print("witness totals", report["totals"], "| mismatched dates", len(report["mismatched_dates"]),
          "| later-bar checks", report["prefix_checks"])
    print("exact paise totals", report["exact_paise_totals"], "| differing dates",
          len(report["exact_paise_differences"]), "| first differences all exact ties",
          report["all_first_differences_are_exact_ties"])
    for item in report["exact_paise_differences"]:
        print(" ", item["date"], "ieee", item["ieee"], "exact", item["exact"], "tie",
              item["underlying_equals_edge_at_exact_return"], "differing", item.get("differing_probes"))
    for item in report["mismatched_dates"][:3]:
        print(item)
