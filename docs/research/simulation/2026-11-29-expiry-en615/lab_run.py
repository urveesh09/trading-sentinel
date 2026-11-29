"""EN617-EN621 direction lab: freeze, A, B once, exposed diagnostics. Method: METHOD617.md.

    python -B lab_run.py freeze                 # needs stamp-decision.json; commit before 'a'
    python -B lab_run.py a                      # writes a-results.json once; commit before 'b'
    python -B lab_run.py b                      # opens B once; writes b-results.json
    python -B lab_run.py exposed                # writes exposed617.json
"""
from datetime import datetime, timezone
import platform
import random
import sys

import numpy as np

import lab_load as Load
import lab_roster as Roster
import lab_rules as Rules
from common615 import GOVERNING, HERE, SIM, boot_interval, date_means, summarize_dates, tstat
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

ROSTER = HERE / "lab-roster.json"
DECISION = HERE / "stamp-decision.json"
FREEZE = HERE / "freeze617.json"
A_RESULTS = HERE / "a-results.json"
B_MARKER = HERE / "b-opened.json"
B_RESULTS = HERE / "b-results.json"
EXPOSED = HERE / "exposed617.json"
A_RULES = ("L1", "L2", "L3a", "L3b", "L4", "L5")
CANDIDATES = ("L2", "L4", "L5")
CHOOSE_AT_MOST, CHOOSE_MIN_DATES = 2, 40
ALPHA = .05 / 3
MEASURES = (("primary", 0, "future"), ("skip", 1, "future"), ("index", 0, "index"), ("index_skip", 1, "index"))


# ---------------------------------------------------------------- scoring
def records_for(day, name):
    out = []
    for found in Rules.RULES[name](day):
        record = dict(day=day.day, **found)
        for measure, skip, source in MEASURES:
            record[measure] = Rules.outcome(day, found, Rules.HOLDS[name], skip, source)
        if name == "L4":
            record["hindsight"] = Rules.spot_after_lead(day, found)
        out.append(record)
    return out


def by_day(records, measure, field="value"):
    out = {}
    for record in records:
        if record[measure] is not None:
            out.setdefault(record["day"], []).append(record[measure][field])
    return out


def summarize(records, dates_read):
    out = dict(cues=len(records), dates_read=dates_read, dates_with_cue=len({r["day"] for r in records}),
               up=sum(r["side"] == 1 for r in records), down=sum(r["side"] == -1 for r in records))
    for measure, _, _ in MEASURES:
        row = summarize_dates(by_day(records, measure))
        row["dropped_cues"] = sum(r[measure] is None for r in records)
        points = date_means(by_day(records, measure, "points"))
        row["mean_points_over_dates"] = float(np.mean(list(points.values()))) if points else None
        out[measure] = row
    if records and "hindsight" in records[0]:
        through = [r for r in records if r["hindsight"]["through_within_window"]]
        reached = [r["hindsight"]["minutes_to_spot"] for r in records if r["hindsight"]["minutes_to_spot"]]
        out["hindsight_only"] = dict(
            through_within_5_minutes=len(through), resolved_back=len(records) - len(through),
            never_reached_by_close=sum(r["hindsight"]["minutes_to_spot"] is None for r in records),
            median_minutes_to_spot=float(np.median(reached)) if reached else None,
            through_cases_primary=summarize_dates(by_day(through, "primary")),
            note="Selected by what happened after the decision. Never a rule.")
    return out


def score(days, names, l5_days):
    out = {}
    for name in names:
        chosen = [d for d in sorted(days) if name != "L5" or d in l5_days]
        records = [r for d in chosen for r in records_for(days[d], name)]
        out[name] = dict(summary=summarize(records, len(chosen)), records=records)
    return out


def contrast(strike_records, placebo_records):
    """Per date, strike rule minus half-step rule, on dates where both have a cue."""
    a = date_means(by_day(strike_records, "primary"))
    b = date_means(by_day(placebo_records, "primary"))
    diffs = {d: a[d] - b[d] for d in sorted(set(a) & set(b))}
    values = list(diffs.values())

    def cell(subset):
        return dict(dates=len(subset), mean_difference=float(np.mean(subset)) if subset else None,
                    t=tstat(subset), interval_95=boot_interval(subset))

    out = cell(values)
    out["by_year"] = {y: cell([v for d, v in diffs.items() if d[:4] == y])
                      for y in sorted({d[:4] for d in diffs})}
    out["note"] = "Descriptive. Decides nothing."
    return out


def choose(summaries):
    """The A choice: at most two of L2, L4, L5 with the largest t that clear the bars."""
    eligible, why = [], {}
    for name in CANDIDATES:
        primary, skip = summaries[name]["primary"], summaries[name]["skip"]
        checks = dict(mean_positive=primary["mean"] is not None and primary["mean"] > 0,
                      skip_mean_positive=skip["mean"] is not None and skip["mean"] > 0,
                      enough_dates=primary["dates"] >= CHOOSE_MIN_DATES)
        why[name] = dict(checks=checks, t=primary["t"])
        if all(checks.values()) and primary["t"] is not None:
            eligible.append(name)
    chosen = sorted(eligible, key=lambda n: (-summaries[n]["primary"]["t"], n))[:CHOOSE_AT_MOST]
    status = {}
    for name in CANDIDATES:
        mean = summaries[name]["primary"]["mean"]
        status[name] = ("CHOSEN" if name in chosen else
                        "NOT_OPENED" if mean is not None and mean > 0 else "NOT_CHOSEN_A_MEAN_NOT_POSITIVE")
    return dict(chosen=chosen, goes_to_b=["L1"] + chosen, status=status, checks=why)


def confirm(summary):
    primary, skip = summary["primary"], summary["skip"]
    years = primary["by_year"]
    checks = dict(
        bootstrap_p_below_alpha=primary["p_bootstrap"] is not None and primary["p_bootstrap"] < ALPHA,
        mean_positive_2021="2021" in years and years["2021"]["mean"] > 0,
        mean_positive_2022="2022" in years and years["2022"]["mean"] > 0,
        positive_without_best_two=primary["mean_without_best_two"] is not None
        and primary["mean_without_best_two"] > 0,
        positive_under_one_bar_skip=skip["mean"] is not None and skip["mean"] > 0)
    return dict(verdict="SHOWN" if all(checks.values()) else "NOT_SHOWN", checks=checks, alpha=ALPHA,
                p_bootstrap=primary["p_bootstrap"])


# ---------------------------------------------------------------- stamp test and causal checks
def lag_correlation(days):
    """Index return at minute t against the future's at t-1, t and t+1, within each date."""
    out = {}
    for year in sorted({d.day[:4] for d in days}):
        pooled = {k: ([], []) for k in (-1, 0, 1)}
        for day in (d for d in days if d.day[:4] == year):
            index, future = np.diff(np.log(day.close)), np.diff(np.log(day.fut[:, 3]))
            for lag, (a, b) in ((-1, (index[1:], future[:-1])), (0, (index, future)),
                                (1, (index[:-1], future[1:]))):
                both = np.isfinite(a) & np.isfinite(b)
                pooled[lag][0].append(a[both])
                pooled[lag][1].append(b[both])
        values = {k: float(np.corrcoef(np.concatenate(a), np.concatenate(b))[0, 1]) for k, (a, b) in pooled.items()}
        out[year] = dict(lag_minus_1=values[-1], lag_0=values[0], lag_plus_1=values[1],
                         pairs_at_lag_0=int(sum(len(x) for x in pooled[0][0])),
                         passes=values[0] > values[-1] and values[0] > values[1])
    return out


def _random_bar(rng, around):
    values = [around * rng.uniform(.99, 1.01) for _ in range(4)]
    return values[0], max(values), min(values), values[3]


def _upto(events, clock):
    return [(e["clock"], e["side"], e["level"], e["spot"], e["noise"]) for e in events if e["clock"] <= clock]


def causal(raws, days, scores, rules=None, seed=617):
    """Cut and corrupted rows from the decision second on leave each cue list up to the cue unchanged."""
    rules = Rules.RULES if rules is None else rules
    rng, out = random.Random(seed), {}
    for name, part in scores.items():
        checked = control_changed = 0
        for record in part["records"]:
            raw, i, clock = raws[record["day"]], record["i"], record["clock"]
            full = _upto(rules[name](days[record["day"]]), clock)
            around = days[record["day"]].close[i]
            cut = {k: {s: v for s, v in rows.items() if s <= i} for k, rows in raw.items()}
            noisy = {k: dict(rows) for k, rows in cut.items()}
            for kind in noisy:
                for slot in range(i + 1, Rules.SLOTS):
                    noisy[kind][slot] = _random_bar(rng, around)
            for label, other in (("cut", cut), ("corrupted", noisy)):
                if _upto(rules[name](Load.build(record["day"], other)), clock) != full:
                    raise AssertionError(f"Later rows changed a cue ({label}) {name} {record['day']} {clock}")
            control = {k: dict(rows) for k, rows in raw.items()}
            for kind in control:
                control[kind][i] = _random_bar(rng, around)
            control_changed += _upto(rules[name](Load.build(record["day"], control)), clock) != full
            checked += 1
        if checked and not control_changed:
            raise AssertionError("The signal-bar control never failed for " + name)
        out[name] = dict(cues_checked=checked, changed_by_later_rows=0, control_changed=control_changed)
    return out


# ---------------------------------------------------------------- stages
def decision():
    value = read(DECISION)
    if value["stamp_reading"] not in Roster.READINGS:
        raise ValueError("Unknown stamp reading")
    return value


def half_days(roster, half, years_ok):
    return [r["day"] for r in roster["dates"]
            if r["admitted"] and r["half"] == half and r["day"][:4] in years_ok]


def load_half(roster, wanted):
    lab = Load.Lab(roster, wanted)
    raws = {d: lab.raw(d) for d in wanted}
    return lab, raws, {d: Load.build(d, raws[d]) for d in wanted}


def open_half(roster, half, wanted, minimum):
    """Load, run the correlation stamp test before any signal, drop failing years."""
    lab, raws, days = load_half(roster, wanted)
    correlation = lag_correlation(list(days.values()))
    years_ok = [y for y, row in correlation.items() if row["passes"]]
    kept = {d: v for d, v in days.items() if d[:4] in years_ok}
    gate = dict(half=half, dates_loaded=len(days), correlation_by_year=correlation, years_kept=years_ok,
                dates_kept=len(kept), minimum=minimum, supported=len(kept) >= minimum,
                dates_read=sorted(lab.read_dates))
    return raws, kept, gate


def base_value(stage):
    return dict(stage=stage, freeze_sha256=digest(FREEZE), stamp_reading=decision()["stamp_reading"],
                units="sigma: signed futures move / (30-minute sigma x sqrt(minutes)); points: index points",
                note="Direction only. Dates not used by any EN expiry study; the non-expiry SN/N08 "
                     "programme replayed these years." if stage != "EXPOSED" else
                     "Already exposed dates. Description only; nothing is selected.")


def check_freeze():
    committed(FREEZE)
    if read(FREEZE) != binding():
        raise ValueError("Frozen inputs or method differ")
    return read(ROSTER), decision()


def stage_a():
    roster, chosen_reading = check_freeze()
    if A_RESULTS.exists():
        raise FileExistsError("A was already scored")
    test = roster["stamp_test"][chosen_reading["stamp_reading"]]
    wanted = half_days(roster, "A", test["years_passing"])
    value = base_value("A")
    if len(wanted) < Roster.A_MINIMUM:
        value.update(disposition="SUPPORT_BLOCKED", first_last_stamp_dates=len(wanted))
        write_new(A_RESULTS, value)
        return value
    raws, days, gate = open_half(roster, "A", wanted, Roster.A_MINIMUM)
    value["gate"] = gate
    if not gate["supported"]:
        value["disposition"] = "SUPPORT_BLOCKED"
        write_new(A_RESULTS, value)
        return value
    l5_days = {r["day"] for r in roster["dates"] if r["l5_bars"]}
    scores = score(days, A_RULES, l5_days)
    summaries = {n: p["summary"] for n, p in scores.items()}
    value.update(
        disposition="SCORED", rules=scores,
        contrasts={"L1_minus_L3a": contrast(scores["L1"]["records"], scores["L3a"]["records"]),
                   "L2_minus_L3b": contrast(scores["L2"]["records"], scores["L3b"]["records"])},
        choice=choose(summaries),
        power_assumption=dict(assumed_date_mean_sd=1.0,
                              measured={n: s["primary"]["sd"] for n, s in summaries.items()}),
        causal=causal(raws, days, scores))
    write_new(A_RESULTS, value)
    return value


def stage_b():
    roster, chosen_reading = check_freeze()
    committed(A_RESULTS)
    first = read(A_RESULTS)
    if first["freeze_sha256"] != digest(FREEZE) or first.get("disposition") != "SCORED":
        raise ValueError("A was not scored under this freeze")
    if B_MARKER.exists() or B_RESULTS.exists():
        raise FileExistsError("B was already opened; it is opened once")
    test = roster["stamp_test"][chosen_reading["stamp_reading"]]
    wanted = half_days(roster, "B", test["years_passing"])
    if len(wanted) < Roster.B_MINIMUM:
        raise ValueError("B lacks the minimum before any price is read")
    goes = list(first["choice"]["goes_to_b"])
    names = goes + ["L3a"] + (["L3b"] if "L2" in goes else [])
    write_new(B_MARKER, dict(opened_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                             a_results_sha256=digest(A_RESULTS), freeze_sha256=digest(FREEZE),
                             rules=names, dates=len(wanted)))
    value = base_value("B")
    value.update(a_results_sha256=digest(A_RESULTS), rules_opened=names)
    raws, days, gate = open_half(roster, "B", wanted, Roster.B_MINIMUM)
    value["gate"] = gate
    if not gate["supported"]:
        value["disposition"] = "SUPPORT_BLOCKED"
        write_new(B_RESULTS, value)
        return value
    l5_days = {r["day"] for r in roster["dates"] if r["l5_bars"]}
    scores = score(days, names, l5_days)
    contrasts = {"L1_minus_L3a": contrast(scores["L1"]["records"], scores["L3a"]["records"])}
    if "L2" in goes:
        contrasts["L2_minus_L3b"] = contrast(scores["L2"]["records"], scores["L3b"]["records"])
    value.update(disposition="SCORED", rules=scores, contrasts=contrasts,
                 confirm={n: confirm(scores[n]["summary"]) for n in goes},
                 not_opened=[n for n in CANDIDATES if n not in goes], causal=causal(raws, days, scores))
    write_new(B_RESULTS, value)
    return value


# ---------------------------------------------------------------- exposed diagnostics
def exposed_tapes(index):
    import study604 as S
    return S.M.panels(index)


def tape_day(tape, step):
    return Rules.Day(tape.day, step, tape.minute, tape.x[:, 0], tape.close, tape.f, tape.noise13)


def cross_settings():
    """The SENSEX CROSS settings (noise 0, two premium rises), used on both indices as the plan did."""
    import intent44 as I
    import policies15
    config = I.parent.config("LEASE", type("T", (), {"und": "SENSEX"})())
    tape = next(iter(exposed_tapes("SENSEX")))[0]
    value = dict(policies15.base(config, tape).settings)
    if (value["approach_noise"], value["premium_confirmation"]) != (0, 2):
        raise ValueError("Not the registered CROSS settings")
    return value


def real_cross(tape, settings):
    import study604 as S
    import cross608
    return cross608.events(tape, settings, S.M.data8.L7.L4.spec_of(tape), None)


def stage_exposed():
    check_freeze()
    if EXPOSED.exists():
        raise FileExistsError("Exposed diagnostics were already scored")
    value = base_value("EXPOSED")
    out, settings = {}, cross_settings()
    for index, step in (("NIFTY", 50), ("SENSEX", 100)):
        parts = {"L1_without_premium": [], "CROSS13_with_premium": []}
        sessions = 0
        for tape, _, _ in exposed_tapes(index):
            day = tape_day(tape, step)
            sessions += 1
            cues = {"L1_without_premium": Rules.grid(day),
                    "CROSS13_with_premium": [Rules.event(day, e["source_index"], e["side"], e["strike"])
                                             for e in real_cross(tape, settings)]}
            for name, found in cues.items():
                for item in found:
                    record = dict(day=day.day, **item)
                    for measure, skip, source in MEASURES:
                        record[measure] = Rules.outcome(day, item, Rules.HOLD, skip, source)
                    parts[name].append(record)
        out[index] = dict(sessions=sessions,
                          primary_outcome="futures" if index == "NIFTY" else "index (thin futures)",
                          rules={n: dict(summary=summarize(r, sessions), records=r) for n, r in parts.items()})
    value["indices"] = out
    write_new(EXPOSED, value)
    return value


def inputs():
    files = [HERE / n for n in ("METHOD617.md", "lab_rules.py", "lab_load.py", "lab_run.py", "lab_roster.py",
                                "lab-roster.json", "stamp-decision.json", "test_lab.py", "parity617.py",
                                "parity617.json", "check617.py", "common615.py", "PLAN.md")]
    files += list(GOVERNING) + [Roster.CENSUS, SIM / "2026-11-20-expiry-en146" / "data13.py",
                                SIM / "2026-11-29-expiry-en604" / "cross608.py",
                                SIM / "2026-11-29-expiry-en584" / "minute_inputs.py",
                                SIM / "2026-11-29-expiry-en615-plan" / "evidence" / "lattice_count.py",
                                SIM / "expiry_replay" / "protection.py",
                                SIM / "expiry_replay" / "protected-sessions.json"]
    return files


def binding():
    value = decision()
    return dict(family="EN617 direction lab (L1-L5), consumed by EN619-EN621",
                files={p.relative_to(SIM).as_posix(): digest(p) for p in inputs()},
                stamp_reading=value["stamp_reading"], owner_authorisation=value["owner_authorisation"],
                guard="date in the frozen roster and <= 2022-12-31, kind in ('index','future'), no option row, "
                      "and no 2023 row, read for any reason",
                a_rules=list(A_RULES), candidates=list(CANDIDATES), choose_at_most=CHOOSE_AT_MOST,
                choose_min_dates=CHOOSE_MIN_DATES, alpha=ALPHA, seed=617, draws=10000,
                holds=Rules.HOLDS, minimum_dates=dict(A=Roster.A_MINIMUM, B=Roster.B_MINIMUM),
                python=platform.python_version(), numpy=np.__version__)


def show(value):
    if value.get("disposition") == "SUPPORT_BLOCKED":
        print(value["stage"], "SUPPORT_BLOCKED")
        return
    if value["stage"] == "EXPOSED":
        for index, part in value["indices"].items():
            for name, rule in part["rules"].items():
                print(index, name, "cues", rule["summary"]["cues"], "dates", rule["summary"]["dates_with_cue"])
        return
    print(value["stage"], "stamp years kept", value["gate"]["years_kept"], "dates", value["gate"]["dates_kept"])
    for name, rule in value["rules"].items():
        row = rule["summary"]
        print(name, "cues", row["cues"], "dates", row["primary"]["dates"], "mean", row["primary"]["mean"],
              "t", row["primary"]["t"], "skip", row["skip"]["mean"])
    print(value.get("choice", {}).get("goes_to_b") or value.get("confirm"))


if __name__ == "__main__":
    task = sys.argv[1]
    if task == "freeze":
        write_new(FREEZE, binding())
    else:
        show(dict(a=stage_a, b=stage_b, exposed=stage_exposed)[task]())
