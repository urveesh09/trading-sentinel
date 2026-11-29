"""EN594-EN596 from the shared table and EN584's retained receipts. Counts only; nothing new is priced.

    python -B diagnose594.py <table.json> <new-output-folder>
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import common594 as C
import predicates594 as P

E032_WINDOW = (780, 900)
ARM_A = "|0.25|1|0|0"          # EN584 primary fill A
LEGACY_NAMES = dict(efficiency="low_efficiency", extension="stretched", pullback="no_pullback",
                    resume="no_resume", futures="future_disagrees")


def load(table_path):
    raw = Path(table_path).read_bytes()
    receipt = C.read(C.HERE / "table-parity.json")
    if sha256(raw).hexdigest() != receipt["table_sha256"]:
        raise ValueError("Table differs from the committed parity receipt")
    return json.loads(raw)["dates"]


def en584():
    """EN584's committed actionable cues and its retained books, checked against its own freeze."""
    freeze = C.EN584 / "benchmark-freeze.json"
    sealed = C.read(freeze)["files"]["2026-11-29-expiry-en584/benchmark-counts.json"]
    if C.digest(C.EN584 / "benchmark-counts.json") != sealed:
        raise ValueError("EN584 counts differ from its freeze")
    counts = C.read(C.EN584 / "benchmark-counts.json")
    books = {}
    for day, row in counts["NIFTY"]["sessions"].items():
        if row["disposition"] != "COVERED":
            continue
        book = C.read(C.EN584 / "_local" / "benchmark-books" / f"NIFTY-{day}.json")
        if book["freeze_sha256"] != C.digest(freeze):
            raise ValueError("EN584 book belongs to another freeze")
        books[day] = book["books"]
    return counts, books


def passes(day, window=E032_WINDOW):
    return [(r["m"], r["full_d"]) for r in day["rows"] if r["full"] == "passed" and window[0] <= r["m"] < window[1]]


def p21_early_state(row):
    """Why P21's EARLY sleeve is or is not satisfied at one clock. Unknown never becomes 'no'."""
    base = row["e03"]
    if not row["valid"]:
        return "UNKNOWN_INPUT"
    if not base:
        return "NO_BASE_PATTERN"
    if row["S"] is None:
        return "OI_FEATURE_UNAVAILABLE"
    if base * row["S"] <= 0:
        return "OI_WRONG_SIDE"
    if row.get("threshold") is None:
        return "THRESHOLD_UNKNOWN"
    return "PASS" if base * row["S"] > row["threshold"] else "OI_MAGNITUDE_BELOW_THRESHOLD"


def clock_state(row, window=E032_WINDOW):
    inside = window[0] <= row["m"] < window[1]
    if not row["valid"]:
        return "UNKNOWN_INPUT"
    if inside:
        return "SIGNAL" if row["full"] == "passed" else "ZERO"
    return "OUTSIDE_POLICY_PATTERN" if row["full"] == "passed" else "OUTSIDE_POLICY_NO_PATTERN"


# ---------------------------------------------------------------- EN594
def date_stage(day_name, row, books, arm):
    """Where one date stops for a source in EN584's normalized NIFTY book."""
    if row["disposition"] != "COVERED":
        return "MISSING_EXPRESSION_TAPE"
    if not row["clocks"][arm]:
        return "NO_THESIS"
    if not row["actionable"]["0"][arm]:
        return "THESIS_WITHOUT_ELIGIBLE_CONTRACT"
    if books is None:
        return "ELIGIBLE_NOT_PRICED"
    book = books[day_name][arm + ARM_A]
    if book["open_lots"]:
        return "UNRESOLVED"
    if any(a["result"] == "FUNDED" for a in book["trace"]):
        return "FUNDED"
    return "ATTEMPT_NOT_FILLED" if book["trace"] else "ELIGIBLE_NOT_ATTEMPTED"


def en594(table, counts, books):
    out = {}
    for index in C.INDICES:
        days = {k.split("-", 1)[1]: v for k, v in table.items() if k.startswith(index + "-")}
        windows = {}
        for name, low, high in C.WINDOWS:
            total = Counter()
            dated = Counter()
            events = []
            for day_name, day in days.items():
                rows = [r for r in day["rows"] if low <= r["m"] < high]
                total["grid_clocks"] += len(rows)
                for r in rows:
                    total["index_readable"] += r["index"]
                    total["futures_readable"] += r["future"]
                    total["option_traded"] += r["options"] > 0
                    total["twelve_bar_valid"] += r["valid"]
                    total["state:" + clock_state(r)] += 1
                mine = [(r["m"], r["full_d"]) for r in rows if r["full"] == "passed"]
                events += [(day_name, m, d) for m, d in mine]
                dated["dates_with_pattern"] += bool(mine)
                dated["dates_with_any_unknown_clock"] += any(not r["valid"] for r in rows)
            total["pattern_pass_clocks"] = len(events)
            total["pattern_episodes"] = sum(C.episodes([(m, d) for n, m, d in events if n == day_name])
                                            for day_name in days)
            windows[name] = dict(clocks=dict(sorted(total.items())), dates=dict(dated),
                                 source_policy=("E03.2 window" if (low, high) in ((780, 870), (870, 900))
                                                else "outside the E03.2 window: counterfactual"),
                                 marks_only_after_1512=name == "1500_CLOSE")
        splits = Counter()
        by_date = {}
        for day_name, day in days.items():
            inside = passes(day)
            anywhere = passes(day, (0, 1441))
            elsewhere = sorted({C.window_of(m) for m, _ in anywhere if not 780 <= m < 900})
            kind = ("SIGNAL_IN_WINDOW" if inside else
                    "PATTERN_ONLY_OUTSIDE_WINDOW" if anywhere else "NO_PATTERN_ALL_DAY")
            splits[kind] += 1
            by_date[day_name] = dict(kind=kind, in_window=len(inside), whole_day=len(anywhere),
                                     outside_windows=elsewhere,
                                     unknown_in_window=sum(not r["valid"] for r in day["rows"] if 780 <= r["m"] < 900))
        result = dict(dates=len(days), windows=windows, date_split=dict(splits), per_date=by_date,
                      outside_only_by_window=dict(Counter(w for v in by_date.values()
                                                          if v["kind"] == "PATTERN_ONLY_OUTSIDE_WINDOW"
                                                          for w in v["outside_windows"])))
        if index == "NIFTY":
            waterfall = {}
            for arm in ("E03.2_RAW", "P21_ARCHIVED_THESIS"):
                stages = {n: date_stage(n, r, books, arm) for n, r in counts[index]["sessions"].items()}
                waterfall[arm] = dict(Counter(stages.values()))
                for n, stage in stages.items():
                    result["per_date"][n][arm] = stage
            result["normalized_date_waterfall"] = waterfall
        else:
            waterfall = {arm: dict(Counter(date_stage(n, r, None, arm) for n, r in counts[index]["sessions"].items()))
                         for arm in ("E03.2_RAW", "P21_ARCHIVED_THESIS")}
            result["normalized_date_waterfall"] = waterfall
        # E03.2's thesis clocks in EN584 must be exactly this table's in-window passes.
        mismatch = [n for n, r in counts[index]["sessions"].items()
                    if [(c // 60, s) for c, s in r["clocks"]["E03.2_RAW"]] != passes(days[n])]
        result["e032_clock_mismatch_with_en584"] = mismatch
        out[index] = result
    return out


# ---------------------------------------------------------------- EN595
def mask_name(row):
    if not row["valid"]:
        return "NOT_EVALUABLE:" + row["invalid"]
    states = dict(zip(P.MARKET, row["states"]))
    failed = [n for n in P.MARKET if states[n] == P.FAIL]
    missing = [n for n in P.MARKET if states[n] == P.NA]
    text = "+".join(failed) if failed else "pass"
    return text + (" (not evaluable: " + "+".join(missing) + ")" if missing else "")


def result_of(row):
    return dict(valid=row["valid"], invalid=row["invalid"], direction=row["d"],
                states=dict(zip(P.MARKET, row["states"])))


def ablation(days, removed, window):
    """Clocks that newly pass when the named soft predicates are removed (count-only)."""
    clocks = episodes = new_dates = 0
    dates_touched = 0
    for day in days.values():
        rows = [r for r in day["rows"] if window[0] <= r["m"] < window[1]]
        original = [(r["m"], r["d"]) for r in rows if P.passes_without(result_of(r))]
        union = [(r["m"], r["d"]) for r in rows if P.passes_without(result_of(r), removed)]
        added = set(union) - set(original)
        clocks += len(added)
        dates_touched += bool(added)
        new_dates += bool(added) and not original
        run, previous = [], None
        for m, d in sorted(union) + [(None, None)]:
            if run and (m is None or previous != (m - 1, d)):
                episodes += not any(item in original for item in run)   # an episode with no original cue
                run = []
            if m is not None:
                run.append((m, d))
                previous = (m, d)
    return dict(added_clocks=clocks, dates_with_added=dates_touched,
                added_episodes_without_an_original_cue=episodes, new_dates_without_any_original_cue=new_dates)


def en516_check(table):
    """EN516's retained joint counts, filtered to admitted dates before anything is read from them."""
    path = C.SIM / "2026-11-28-expiry-en516" / "anatomy46.json"
    archive = json.loads(path.read_bytes())
    count, differ = Counter(), []
    for key, day in table.items():
        index, name = key.split("-", 1)
        old = archive[index]["e032"][name]                       # only admitted keys are ever looked up
        joint, single, mine_pass, undefined = Counter(), Counter(), [], 0
        for r in day["rows"]:
            if not 780 <= r["m"] < 900:
                continue
            if r["valid"] and r["states"][0] == P.PASS and not r["d"]:
                undefined += 1
            if r["full"] == "passed":
                mine_pass.append([r["m"], r["full_d"]])
                continue
            if not r["valid"]:
                joint[r["invalid"]] += 1
            elif r["states"][0] != P.PASS:
                joint["no_move"] += 1
            else:
                failed = [LEGACY_NAMES[n] for n, s in zip(P.MARKET[1:], r["states"][1:]) if s == P.FAIL]
                joint["|".join(failed)] += 1
                if len(failed) == 1:
                    single[failed[0]] += 1
        count["dates"] += 1
        count["zero_net_move_clocks"] += undefined
        same = (old["passed"] == mine_pass and old["joint"] == dict(joint)
                and old["additional_if_one_removed"] == dict(single))
        if not same:
            # With a zero net move EN516 still judged the directional predicates (as direction -1); this
            # table marks them NOT_EVALUABLE. Only that relabelling of low-efficiency clocks may differ.
            theirs, ours = Counter(old["joint"]) - joint, joint - Counter(old["joint"])
            older = Counter(old["additional_if_one_removed"])
            explained = (old["passed"] == mine_pass
                         and sum(theirs.values()) == sum(ours.values()) <= undefined
                         and all(k.startswith("low_efficiency") for k in theirs)
                         and set(ours) <= {"low_efficiency", "low_efficiency|stretched"}
                         and all(older[k] == single[k] for k in set(older) | set(single) if k != "low_efficiency")
                         and abs(older["low_efficiency"] - single["low_efficiency"]) <= undefined)
            differ.append(dict(date=key, zero_net_move_clocks=undefined, relabelled=sum(ours.values()),
                               explained_by_zero_net_move=explained))
    return dict(archive_sha256=sha256(path.read_bytes()).hexdigest(), counts=dict(count), differing_dates=differ,
                unexplained=[d["date"] for d in differ if not d["explained_by_zero_net_move"]])


def en595(table):
    out = {}
    pairs = list(combinations(C.SOFT, 2))
    for index in C.INDICES:
        days = {k: v for k, v in table.items() if k.startswith(index + "-")}
        section = {}
        for label, window in (("policy_1300_1500", E032_WINDOW),) + tuple(
                (n, (lo, hi)) for n, lo, hi in C.WINDOWS):
            rows = [r for d in days.values() for r in d["rows"] if window[0] <= r["m"] < window[1]]
            masks = Counter(mask_name(r) for r in rows)
            evaluable = [r for r in rows if r["valid"] and r["d"]]
            fails = {n: sum(r["states"][k] == P.FAIL for r in evaluable) for k, n in enumerate(P.MARKET)}
            sizes = Counter(len(P.failed(result_of(r))) for r in evaluable)
            entry = dict(clocks=len(rows), invalid=sum(not r["valid"] for r in rows),
                         direction_undefined=sum(r["valid"] and not r["d"] for r in rows),
                         evaluable=len(evaluable), independent_fail_counts=fails,
                         failed_predicates_per_clock=dict(sorted(sizes.items())),
                         single_removal={n: ablation(days, (n,), window) for n in C.SOFT})
            if label == "policy_1300_1500":
                entry["failure_masks"] = dict(masks.most_common())
                entry["first_refusal"] = dict(Counter(r["full"] for r in rows).most_common())
                entry["pair_removal"] = {"+".join(p): ablation(days, p, window) for p in pairs}
                # How the pullback and efficiency requirements interact (descriptive).
                table2 = Counter((r["states"][3] == P.PASS, r["states"][1] == P.PASS) for r in evaluable)
                entry["pullback_by_efficiency"] = {
                    f"pullback_{'pass' if a else 'fail'}|efficiency_{'pass' if b else 'fail'}": table2[(a, b)]
                    for a in (True, False) for b in (True, False)}
            section[label] = entry
        out[index] = section
    out["en516_receipt_check"] = en516_check(table)
    return out


def p21_traces(table, counts):
    """P21 NIFTY components against the archived causal theses. SENSEX CROSS is traced in fidelity596."""
    early, late = Counter(), Counter()
    mismatches = defaultdict(list)
    for name, session in counts["NIFTY"]["sessions"].items():
        day = table[f"NIFTY-{name}"]
        certain = day["certain_p21"]
        archived = {c // 60: s for c, s in session["clocks"]["P21_ARCHIVED_THESIS"]}
        for r in day["rows"]:
            m = r["m"]
            if r["late_base"] != r["e032"] and 780 <= m < 900:
                mismatches["late_base_differs_from_research_e032"].append([name, m])
            if 780 <= m < 870:
                state = p21_early_state(dict(r, threshold=day["oi_threshold"] if certain else None))
                early[("rebuildable" if certain else "archived_only") + ":" + state] += 1
                if certain and (state == "PASS") != (m in archived):
                    mismatches["early_rebuild_vs_archive"].append([name, m, state, archived.get(m)])
                if m in archived:
                    early["archived_thesis_clocks"] += 1
                    if not (r["e03"] == archived[m] and r["S"] is not None and r["e03"] * r["S"] > 0):
                        mismatches["early_archive_outside_necessary_conditions"].append([name, m, state])
                    if not certain:
                        early["archived_thesis_clocks_on_dates_with_unknown_threshold"] += 1
            elif 870 <= m < 900:
                d = r["late_base"]
                late["clocks"] += 1
                if d:
                    side = "up" if d > 0 else "down"
                    late["base_pattern"] += 1
                    late["base_and_futures_progress"] += r[f"fut3_{side}"]
                    late["base_futures_and_any_strike_bid_progress"] += r[f"fut3_{side}"] and r[f"bid3_{side}"]
                if m in archived:
                    late["archived_thesis_clocks"] += 1
                if (d != 0) != (m in archived) or (m in archived and d != archived[m]):
                    mismatches["late_base_vs_archived_thesis"].append([name, m, d, archived.get(m)])
    return dict(early=dict(sorted(early.items())), late=dict(sorted(late.items())),
                mismatches={k: v for k, v in mismatches.items()})


def en596(table, counts):
    parity = C.read(C.HERE / "table-parity.json")
    certain = sorted(d["day"] for d in table.values() if d["index"] == "NIFTY" and d["certain_p21"])
    unknown = sorted(d["day"] for d in table.values() if d["index"] == "NIFTY" and not d["certain_p21"])
    return dict(
        pure_vs_research=dict(parity["counts"]), coverage_mask_removals=parity["coverage_mask_removals"],
        en585_early_flag_disagreements=len(parity["en585_early_flags"]["disagreements"]),
        p21=p21_traces(table, counts),
        oi_history=dict(rebuildable_dates=len(certain), archived_output_only_dates=len(unknown),
                        rebuildable=certain, first_admitted=min(certain + unknown)))


def main(table_path, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    table = load(table_path)
    counts, books = en584()
    roster = C.read(C.SIM / "2026-11-27-expiry-en476" / "economics-coverage43.json")["days"]
    sealed = {i: sum(C.protected(i, d) for d in roster[i]) for i in C.INDICES}   # date names only
    first = en594(table, counts, books)
    C.write_new(folder / "EN594-results.json", dict(
        family="EN594", lane="existing minute tapes; counts only",
        protected_dates_on_legacy_calendar=sealed, indices=first))
    C.write_new(folder / "EN595-results.json", dict(family="EN595", lane="counts only", **en595(table)))
    C.write_new(folder / "EN596-table-results.json", dict(family="EN596", lane="fidelity", **en596(table, counts)))
    for index in C.INDICES:
        print(index, "split", first[index]["date_split"], "waterfall", first[index]["normalized_date_waterfall"],
              "e032 clock mismatches", len(first[index]["e032_clock_mismatch_with_en584"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
