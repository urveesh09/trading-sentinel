"""Count and package paid reachability, source ablation and exit-witness gates."""
from collections import Counter, defaultdict
import sys

import archives as A
from benchmark import group
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new

HERE = A.HERE
LEDGER = HERE / "_local/EN585-clock-ledger.json"


def category(day, historical, arm):
    if historical["unresolved"]:
        return "UNRESOLVED"
    if historical["campaigns"]:
        return "FUNDED"
    if not any(x["thesis"] for x in day["funnel"].values()):
        return ("NO_OBSERVED_THESIS" if all(x["data_warm"] for x in day["funnel"].values())
                else "SOME_SIGNAL_INPUT_MISSING_WITH_NO_OBSERVED_THESIS")
    if not any(x["original_expression"] for x in day["funnel"].values()):
        return "THESIS_WITHOUT_ORIGINAL_EXPRESSION"
    refusal = day["archive_refusals"][arm]
    if any(refusal["lifecycle"].get(k) for k in ("BUY_REJECT", "BUY_NO_QUOTE31")):
        return "LIMIT_OR_CAPACITY_NONFILL"
    if any(refusal["cause"].get(k) for k in ("UNAFFORDABLE", "NO_BUDGET")):
        return "CASH_OR_RESERVE_REFUSAL"
    return "OTHER_ARCHIVED_ACCOUNT_OR_EXECUTION_REFUSAL"


def diagnose():
    raw = read(LEDGER)
    result = {}
    for index, dates in raw.items():
        archive = A.legacy_orders(index, dates)
        stages = {arm: Counter() for arm in archive}
        losses = {arm: Counter() for arm in archive}
        reach = {arm: defaultdict(Counter) for arm in archive}
        flags = Counter()
        per_day = {}
        for day, row in dates.items():
            normalized = {"eligible_minutes": len(row["funnel"]),
                          "warm_minutes": sum(x["data_warm"] for x in row["funnel"].values()),
                          "theses": sum(x["thesis"] is not None for x in row["funnel"].values()),
                          "original_expressions": sum(x["original_expression"] for x in row["funnel"].values()),
                          "simultaneous_flags": dict(Counter("|".join(x["known_flags"]) for x in row["funnel"].values()
                                                            if x["known_flags"])),
                          "native": row["native"], "stages": {}, "transitions": {}}
            flags.update(normalized["simultaneous_flags"])
            for arm in archive:
                hist = archive[arm][day]
                status = category(row, hist, arm)
                normalized["stages"][arm] = status
                stages[arm][status] += 1
                losses[arm].update(x["attribution"] for x in row["loss_attribution"][arm].values())
                for level, cases in row["reachable_archive"][arm].items():
                    reach[arm][level].update(cases)
                normalized["transitions"][arm] = [
                    dict(side=o["side"], campaign=o["gid"], tranche=o["pid"], contract=o["contract"],
                         decision_minute=o["decision_i"] + 556, execution_open_minute=o["i"] + 555)
                    for o in hist["orders"]
                ]
            per_day[day] = normalized
        result[index] = dict(dates=len(dates),
            full_clock_rows=sum(len(d["funnel"]) for d in dates.values()),
            warm_clock_rows=sum(v["warm_minutes"] for v in per_day.values()),
            source_theses=sum(v["theses"] for v in per_day.values()),
            original_expressions=sum(v["original_expressions"] for v in per_day.values()),
            stages=stages, native_loss_identity=losses, observed_flags=flags,
            archived_reachability_at_zero_extra_minutes=reach, per_day=per_day)
    return dict(indices=result, clock_ledger_sha256=digest(LEDGER),
                scope="Existing protected-calendar P21 thesis and funded lifecycle diagnostic. No new order.",
                gap="Source input conditions can be combined. The predecessor did not retain all failed admission predicates per candidate timestamp.")


def ablation():
    full = read(LEDGER)
    normalized = read(HERE / "benchmark-counts.json")
    response = {}
    for index, dates in full.items():
        archive = A.legacy_orders(index, dates)
        per_arm = {}
        ages = sorted({record["branch"] for row in dates.values() for record in row["funnel"].values()
                       if record["branch"]})
        for branch in ages:
            raw_counts = {}
            actionable = {}
            for day, row in dates.items():
                raw_events = [(int(clock) * 60, event["thesis"]) for clock, event in row["funnel"].items()
                              if event["branch"] == branch]
                raw_counts[day] = group(sorted(raw_events))
                allowed = {(c, side) for c, side in normalized[index]["sessions"][day]
                           .get("actionable", {}).get("0", {}).get("P21_ARCHIVED_THESIS", [])}
                actionable[day] = group(sorted(set(raw_events) & allowed))
            present = {day for day, count in actionable.items() if count}
            per_arm[branch] = dict(raw_episodes=sum(raw_counts.values()),
                                   raw_dates=sum(bool(x) for x in raw_counts.values()),
                                   actionable_episodes=sum(actionable.values()), actionable_dates=sorted(present))
        # Realized attribution to original first orders; it preserves the
        # combined wallet and does not simulate the removal of a sleeve.
        observed = {}
        for arm, days in archive.items():
            nets, funded = defaultdict(dict), defaultdict(set)
            for day, row in days.items():
                positions = defaultdict(list)
                for order in row["orders"]:
                    positions[order["gid"]].append(order)
                for orders in positions.values():
                    first = orders[0]
                    assert first["side"] == "BUY"
                    clock = str(first["decision_i"] + 556)
                    branch = dates[day]["funnel"][clock]["branch"]
                    if branch is None:
                        raise ValueError("Archived buy has no bound native branch")
                    funded[branch].add(day)
                    pnl = sum(o["premium"] * (1 if o["side"] == "SELL" else -1) - o["fees"] for o in orders)
                    nets[branch][day] = nets[branch].get(day, 0) + pnl
            observed[arm] = {branch: dict(funded_dates=len(funded[branch]), net_paise=sum(by_day.values()),
                net_2026_paise=sum(v for d, v in by_day.items() if d.startswith("2026")),
                without_best_two_paise=sum(by_day.values()) - sum(sorted((x for x in by_day.values() if x > 0), reverse=True)[:2]),
                daily_net_paise=by_day) for branch, by_day in nets.items()}
        response[index] = dict(counts=per_arm, observed_combined_book_contribution=observed,
            gate="UNDERPOWERED" if any(x["actionable_episodes"] < 10 or len(x["actionable_dates"]) < 3
                                        for x in per_arm.values()) else "REASSESS")
    return dict(indices=response, combined_normalized_reference="EN584-results.json",
                clock_ledger_sha256=digest(LEDGER),
                status="COUNTED", full_three_arm_contrast="LATE_UNDERPOWERED")


def activation():
    loss_gate = read(HERE / "EN585-results.json")["indices"]
    witnesses = read(HERE / "EN587-witnesses.json")
    status = {}
    for arm in ("ordinary", "adverse"):
        states, changes = Counter(), Counter()
        change_dates = defaultdict(set)
        longest = 0
        for name, day in witnesses.items():
            for case in day[arm].values():
                states[case["status"]] += 1
                longest = max(longest, case.get("longest_persistence", 0))
                for threshold in case.get("first_change_clock", {}):
                    changes[threshold] += 1
                    change_dates[threshold].add(name)
        status[arm] = dict(witness_status=states, longest=longest,
             changed_purchases={str(t): changes[str(t)] for t in (30, 60)},
             changed_dates={str(t): sorted(change_dates[str(t)]) for t in (30, 60)},
             supported_intrinsic_gain_losses=sum(d["native_loss_identity"][arm].get(
                 "INTRINSIC_GAIN_AND_EXTRINSIC_LOSS", 0) for d in loss_gate.values()))
    ready = all(d["supported_intrinsic_gain_losses"] and all(
        d["changed_purchases"][str(t)] >= 5 and len(d["changed_dates"][str(t)]) >= 3
        for t in (30, 60)) for d in status.values())
    return dict(status="REPLAY_REQUIRED" if ready else "SUPPORT_BLOCKED", per_arm=status, money="NOT_OPENED",
                gate="At least five changed purchases on three dates and a supported loss mechanism",
                witnesses_sha256=digest(HERE / "EN587-witnesses.json"))


if __name__ == "__main__":
    task = sys.argv[1]
    fun = {"585": diagnose, "586": ablation, "587": activation}[task]
    name = "EN586-counts.json" if task == "586" else f"EN{task}-results.json"
    write_new(HERE / name, fun())
