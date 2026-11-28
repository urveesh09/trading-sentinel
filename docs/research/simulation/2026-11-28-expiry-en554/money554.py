"""EN554 registration, per-family count-only freezes, scoring and verification."""
from collections import Counter
from dataclasses import asdict
from hashlib import sha256
import json

import study554 as T
from study554 import DELAYS, HERE, PARENT, PHASES, PROFILES, ROOT, read, write
import adapter554 as A
import audit554
import book554 as B
import source554 as S
import compare554

PHASE_ARMS = [f"EN562-{group}-p{phase:g}" for group, (_, phases) in PHASES.items() for phase in phases]
FAMILIES = {
    "REF": (["REF"], "parity.json"),
    "EN555": (["EN555-B", "EN555-C"], "EN555-counts.json"),
    "EN556": (["EN556-DEDUP"], "EN556-counts.json"),
    "EN557": (["EN557-B", "EN557-C"], "EN557-counts.json"),
    "EN558": (["EN558-ATM", "EN558-ITM1"], "EN558-witness.json"),
    "EN559": (["EN559-C"], "EN559-witness.json"),
    "EN560": (["EN560-B", "EN560-C"], "EN560-witness.json"),
    "EN561": (["EN561-B", "EN561-C"], "EN561-witness.json"),
    "EN562": (PHASE_ARMS, "EN562-harness.json"),
}
EXIT_POLICY = {"EN559-C": "adverse_confirm", "EN560-B": "deadline_unproven",
               "EN560-C": "deadline_damaged", "EN561-B": "range_target", "EN561-C": "no_target"}
MAX_NEW, MAX_RECORDS = 24, 300


def dispositions(family):
    arms, receipt = FAMILIES[family]
    if family == "REF":
        return {"REF": "REFERENCE"}
    data = read(HERE / receipt)["dispositions"]
    if family == "EN562":
        return {arm: data["EN562-schedules"] for arm in arms}
    return {arm: data[arm] for arm in arms}


def opened_arms(family):
    return [arm for arm, state in dispositions(family).items() if state in ("ACTIVE", "REFERENCE")]


def freeze_path(family):
    return HERE / f"family-freeze-{family}.json"


def budget():
    new = sum(len(opened_arms(f)) for f in FAMILIES if f != "REF" and (HERE / FAMILIES[f][1]).exists())
    assert new <= MAX_NEW and 12 * (new + 1) <= MAX_RECORDS
    return dict(new_policies=new, reference_policies=1, planned_records=12 * (new + 1))


def freeze_family(family):
    T.require_parity()
    spec, tape, arms, foundation = T.guarded_context()
    receipt = HERE / FAMILIES[family][1]
    head = T.head_blobs()
    for name, blob in T.blobs([receipt]).items():
        if head.get(name) != blob and family != "REF":
            raise ValueError("The count-only receipt must be committed before its money freeze")
    opened = opened_arms(family)
    if not opened:
        raise ValueError(f"{family}: no arm passed its gate; no money freeze")
    S.generate(tape, arms["base"])
    import witness554  # noqa: F401
    import audit49  # noqa: F401
    files = [T.FOUNDATION, HERE / "parity.json", HERE / "source-states.json", receipt,
             HERE / "money554.py", HERE / "compare554.py", *T.loaded_repo_modules()]
    if family == "REF":
        files.remove(receipt)
        files.append(HERE / "parity.json")
    files = sorted({p.resolve() for p in files})
    T.freeze(freeze_path(family), files, dict(
        stage="count-only freeze", family=family, settings=T.settings(spec),
        dispositions=dispositions(family), opened=opened, records_per_policy=12,
        planned_records=12 * len(opened), budget=budget()))
    print(family, "opened", opened)


def frozen(family):
    T.require_parity()
    spec, tape, arms, foundation = T.guarded_context()
    note = T.guard(freeze_path(family), T.settings(spec))
    if note["opened"] != opened_arms(family):
        raise ValueError("Opened arms differ from the count-only freeze")
    return spec, tape, arms, foundation, note


def theses_for(tape, arm, src, fee):
    if arm == "EN555-B":
        return S.reclaim_arm(tape, src)[0]
    if arm == "EN555-C":
        return S.band_arm(tape, src)[0]
    if arm == "EN557-B":
        return S.tight_arm(tape, src)
    if arm.startswith("EN558-"):
        return S.route_arm(tape, fee, src, arm.split("-", 1)[1])[0]
    return src.arms["retest"]


def options_for(tape, arm, src):
    out = {}
    if arm in EXIT_POLICY:
        out = dict(policy=EXIT_POLICY[arm], episodes=src.episodes)
    if arm == "EN557-C":
        out["fill_mode"] = "first_packet"
    if arm == "EN556-DEDUP":
        labels = S.excursion_labels(tape, src.crosses)[0]
        out["excursions"] = S.episode_excursions(src, labels)
    return out


def phase_of(arm):
    _, group, tail = arm.split("-")
    return PHASES[group][0], float(tail[1:])


def run_arm(tape, arm, src, fee, delay, profile):
    theses = theses_for(tape, arm, src, fee)
    if arm.startswith("EN562-"):
        period, phase = phase_of(arm)
        return B.scheduled(tape, theses, fee, delay, profile, period, phase)[0]
    return B.replay(tape, theses, fee, delay, profile, **options_for(tape, arm, src))[0]


def canonical(row):
    return sha256(json.dumps(row, sort_keys=True).encode()).hexdigest()


def reference_records(tape, arms, src):
    archive = read(PARENT / "EN527-Q.json")
    records = {}
    for profile in PROFILES:
        for scenario, delay in DELAYS.items():
            for treatment, stress in (("base", "base"), ("adaptive5", "extra_fee")):
                key = f"retest|{profile}|{scenario}|{stress}"
                records[f"REF|{profile}|{scenario}|{treatment}"] = dict(
                    reuse=f"EN527-Q.json#{key}", row_sha256=canonical(archive[key]))
            base = archive[f"retest|{profile}|{scenario}|base"]
            records[f"REF|{profile}|{scenario}|pure5"] = B.reprice(tape, base, arms["base"])
    return records


def reset_cohort(tape, arm, src, fee, delay):
    """Every cue of the arm, one lot, a fresh account each."""
    out = []
    for thesis in theses_for(tape, arm, src, fee):
        options = options_for(tape, arm, src)
        out.append(B.replay(tape, [thesis], fee, delay, "one", **options)[0])
    return out


def paired_cohort(tape, family, opened, arms, src):
    """Identical frozen purchases from each base reference book."""
    fee = arms["base"]
    out = {}
    for profile in PROFILES:
        for scenario, delay in DELAYS.items():
            _, held = B.replay(tape, src["base"].arms["retest"], fee, delay, profile)
            node = dict(purchases=[[h["thesis"].episode, h["fill"][0].packet, h["lots"]] for h in held])
            for name, policy in [("C0", "c0"), *[(arm, EXIT_POLICY[arm]) for arm in opened]]:
                rows = [B.paired(tape, h, fee, delay, policy, src["base"].episodes) for h in held]
                node[name] = rows
                node[name + "|pure5"] = [B.reprice(tape, row, fee) for row in rows]
            if family == "EN559":
                node["EN541_B_reuse"] = dict(
                    reuse=f"EN541-Q.json#EN527|{profile}|{scenario}|base/paired/boundary_confirm")
            out[f"{profile}|{scenario}"] = node
    return out


def score(family):
    spec, tape, arms, foundation, note = frozen(family)
    src = T.sources_by_fee(tape, arms)
    opened = note["opened"]
    records, cohorts = {}, {}
    if family == "REF":
        records = reference_records(tape, arms, src)
    else:
        for arm in opened:
            for profile in PROFILES:
                for scenario, delay in DELAYS.items():
                    base = run_arm(tape, arm, src["base"], arms["base"], delay, profile)
                    records[f"{arm}|{profile}|{scenario}|base"] = base
                    records[f"{arm}|{profile}|{scenario}|pure5"] = B.reprice(tape, base, arms["base"])
                    records[f"{arm}|{profile}|{scenario}|adaptive5"] = run_arm(
                        tape, arm, src["extra_fee"], arms["extra_fee"], delay, profile)
        if family in ("EN555", "EN557", "EN558"):
            for scenario, delay in DELAYS.items():
                cohorts[f"A|{scenario}"] = reset_cohort(tape, "A", src["base"], arms["base"], delay)
                for arm in opened:
                    cohorts[f"{arm}|{scenario}"] = reset_cohort(tape, arm, src["base"], arms["base"], delay)
        if family in ("EN559", "EN560", "EN561"):
            cohorts = paired_cohort(tape, family, opened, arms, src)
    assert len(records) == 12 * len(opened)
    T.check_modules(foundation, note)
    out = dict(family=family, opened=opened, dispositions=note["dispositions"], records=records,
               cohorts=cohorts, exposure="NIFTY 2026-11-17 exposed received-depth tape only")
    write(HERE / f"{family}-Q.json", out)
    for key, row in records.items():
        if "reuse" in row:
            continue
        if key.endswith("|base"):
            print(key, "intents", len(row["trace"]), "buys",
                  sum(o["side"] == "BUY" for o in row["orders"]), "net", row["realized_net"] / 100,
                  "open", row["open_lots"])


# --- Verification of scored rows -------------------------------------------------

def tariff_of(fee):
    return dict(fixed=fee.fixed, buy_rate=fee.buy_rate, sell_rate=fee.sell_rate)


def verify(family):
    """Audit every scored row twice and rebuild each family rule from raw arrays."""
    import witness554 as W
    from audit49 import audit as ancestor_audit
    spec, tape, arms, foundation, note = frozen(family)
    src = T.sources_by_fee(tape, arms)
    states = read(HERE / "source-states.json")
    data = read(HERE / f"{family}-Q.json")
    old = W.anc()
    raw = audit554.RawDay(spec)
    fees = {"base": arms["base"], "pure5": arms["base"].plus(500), "adaptive5": arms["extra_fee"]}
    totals = Counter()

    def check(row, arm, delay, profile, treatment, sizing):
        fee = fees[treatment]
        frozen_row = treatment == "pure5"
        totals["own_audit_orders"] += audit554.audit(
            raw, row, tariff_of(fee), lot=spec.lot_units, tick=spec.tick_paise, delay=delay,
            last_sale=spec.calendar.last_sale, flat=spec.calendar.flat, profile=profile,
            fill_mode="first_packet" if arm == "EN557-C" else "ttl",
            sizing=sizing and not frozen_row, frozen=frozen_row)
        totals["ancestor_audit_orders"] += ancestor_audit(old, row, fee)
        totals["books"] += 1
        if not frozen_row:
            # Pure-fee rows keep base decisions; equality with the base book is checked instead.
            stress = "extra_fee" if treatment == "adaptive5" else "base"
            episodes = {e["episode"]: e for e in states[stress]["episodes"]}
            policy = EXIT_POLICY.get(arm, "c0")
            totals["exit_decisions_rebuilt"] += W.check_exits(row, episodes, fee, policy)

    def cue_rules(row, arm, treatment):
        stress = "extra_fee" if treatment == "adaptive5" else "base"
        fee = arms[stress]
        breaks = {e["episode"]: e["break_packet"] for e in states[stress]["episodes"]}
        for intent in row["trace"]:
            k = breaks[intent["episode"]]
            cue = intent["cue"]
            if arm in ("EN555-B", "EN555-C"):
                assert abs(W.event_clocks(fee, arm)[k] - cue["clock"]) < 1e-9
                assert cue["limit"] == W.tight_limits(fee)[k][0]
            elif arm == "EN557-B":
                assert cue["limit"] == W.tight_limits(fee)[k][1]
            elif arm.startswith("EN558-"):
                offset = S.ROUTES[arm.split("-")[1]]
                token, limit, clock, _ = W.route_cues(fee, offset)[k]
                assert (cue["token"], cue["limit"]) == (token, limit) and abs(cue["clock"] - clock) < 1e-9
            else:
                assert cue["limit"] == W.tight_limits(fee)[k][0]
            totals["cue_rules_rebuilt"] += 1

    if family == "REF":
        archive = read(PARENT / "EN527-Q.json")
        for key, row in data["records"].items():
            _, profile, scenario, treatment = key.split("|")
            if "reuse" in row:
                source = archive[row["reuse"].split("#")[1]]
                assert canonical(source) == row["row_sha256"]
                row = source
            check(row, "REF", DELAYS[scenario], profile, treatment, True)
    else:
        for key, row in data["records"].items():
            arm, profile, scenario, treatment = key.split("|")
            check(row, arm, DELAYS[scenario], profile, treatment, True)
            cue_rules(row, arm, treatment)
            if treatment == "pure5":
                base = data["records"][f"{arm}|{profile}|{scenario}|base"]
                same = ("side", "token", "packet", "units", "premium", "decision", "reason")
                kept = {r["key"] for r in row["feasibility"]["receipts"] if r["feasible"]}
                assert [t.get("exit") for t in row["trace"] if t["key"] in kept] == [
                    t.get("exit") for t in base["trace"] if t["key"] in kept]
                assert [[o.get(k) for k in same] for o in row["orders"]] == [
                    [o.get(k) for k in same] for o in base["orders"] if o["key"] in kept]
                for o, z in zip(row["orders"], [o for o in base["orders"] if o["key"] in kept]):
                    assert o["fees"] == z["fees"] + 500
                totals["pure_refused_intents"] += row["feasibility"]["refused"]
            if arm.startswith("EN562-") and treatment != "pure5":
                period, phase = phase_of(arm)
                stress = "extra_fee" if treatment == "adaptive5" else "base"
                cues = [(t.episode, t.cue.token, t.cue.clock, t.cue.anchor, t.cue.limit)
                        for t in src[stress].arms["retest"]]
                totals["schedule_cues_rebuilt"] += W.check_schedule(row, cues, fees[treatment], period, phase)
            if arm == "EN556-DEDUP":
                labels = W.excursions(arms["extra_fee" if treatment == "adaptive5" else "base"])
                stress = "extra_fee" if treatment == "adaptive5" else "base"
                mapping = {e["episode"]: labels[e["break_packet"]] for e in states[stress]["episodes"]}
                totals["dedup_intents_checked"] += W.check_dedup(row, mapping)
        for key, node in data["cohorts"].items():
            if family in ("EN555", "EN557", "EN558"):
                arm, scenario = key.split("|")
                for row in node:
                    check(row, arm, DELAYS[scenario], "one", "base", True)
            else:
                profile, scenario = key.split("|")
                for name, rows in node.items():
                    if name in ("purchases", "EN541_B_reuse"):
                        continue
                    arm, _, tail = name.partition("|")
                    for row, purchase in zip(rows, node["purchases"], strict=True):
                        check(row, arm, DELAYS[scenario], profile, tail or "base", False)
                        buy, = [o for o in row["orders"] if o["side"] == "BUY"]
                        assert [row["trace"][0]["episode"], buy["packet"], row["trace"][0]["lots"]] == purchase
    T.check_modules(foundation, note)
    out = dict(family=family, PASS=True, result_blob=T.blobs([HERE / f"{family}-Q.json"]),
               totals=dict(totals),
               scope="Separate checks written by the same agent; not an independent reviewer.")
    write(HERE / f"{family}-audit.json", out)
    print(family, dict(totals))


# --- EN554 registration ----------------------------------------------------------

ROSTER = [
    ("EN554-SEC-FIRSTBREAK", "Exact first-break source (primary comparator)", None),
    ("EN554-SEC-OPPOSITE", "retest_opposite as emitted by sources49: own token, cue, ceiling, non-fill; "
     "reported as plain retest minus opposite [C2]", None),
    ("EN554-SEC-FULL", "Plain retest and first break at supported full size", None),
    ("EN554-SEC-PURE5", "Plus 5 rupees per order, frozen intents with feasibility receipts", None),
    ("EN554-SEC-ADAPTIVE5", "Plus 5 rupees per order, fee-sensitive decisions regenerated", None),
    ("EN555-B", "Reclaim: distance > K after the return, before break+120s", "EN555"),
    ("EN555-C", "Band touch [0, K] with an earlier distinct state above K", "EN555"),
    ("EN557-B", "min(break ceiling, return one-percent ceiling)", "EN557"),
    ("EN557-C", "First supported post-arrival packet only", "EN557"),
    ("EN558-ATM", "Dated ATM route selected strictly before setup", "EN558"),
    ("EN558-ITM1", "Dated one-step ITM route selected strictly before setup", "EN558"),
    ("EN559-C", "Confirmed adverse boundary using K (identical buys)", "EN559"),
    ("EN560-B", "break+120s unproven-thesis deadline (identical buys)", "EN560"),
    ("EN560-C", "Same deadline only when sellable value is below entry (identical buys)", "EN560"),
    ("EN561-B", "Range projection target instead of +50 percent (identical buys)", "EN561"),
    ("EN561-C", "No profit target (identical buys)", "EN561"),
]


def register():
    T.require_parity()
    spec, tape, arms, note = T.guarded_context()
    roster = []
    for identity, rule, family in ROSTER:
        if family is None:
            roster.append(dict(id=identity, rule=rule, member=True, basis="Required by the proposal"))
            continue
        state = dispositions(family)[identity]
        roster.append(dict(id=identity, rule=rule, member=state == "ACTIVE", basis=state,
                           management_identical_buys=family in ("EN559", "EN560", "EN561")))
    later = sorted({m["expiry"] for m in A.catalogue(spec) if m["underlying"] == "NIFTY"
                    and m["type"] in ("CE", "PE") and m["expiry"] > spec.date})
    prereg = read(HERE.with_name("2026-11-24-expiry-en246-review") / "archive24.json")["sessions"]
    identities = [s["identity"] for s in prereg]
    receipts = read(HERE.with_name("2026-11-27-expiry-en476") / "received43.json")["received"]
    dated_q = sorted(r["date"] for r in receipts)
    ledger = []
    for position, day in enumerate(later, 1):
        reserved = ("NIFTY", day) in A.RESERVED
        ledger.append(dict(
            position=position, index="NIFTY", expiry=day,
            in_committed_trade_second_preregistration=any(
                i["name"] == "NIFTY" and i["date"] == day for i in identities),
            reserved=reserved,
            committed_received_quote_receipt=day in dated_q,
            status=("RESERVED_AWAIT_OWNER" if reserved else
                    "NOT_YET_OCCURRED" if day > "2026-11-28" else "METADATA_REVIEW_REQUIRED"),
            opened=False, outcome_read=False))
    out = dict(
        family="EN554", stage="registration only", money="DATA_BLOCKED", registered_on="2026-11-28",
        primary=dict(
            id="EN554-PRIMARY",
            policy="Unchanged plain EN527 retest + C0, one lot, shared 30,000 / 10,000 account",
            comparator="Unchanged first break on the same supported NIFTY dates",
            estimand="Per-date paired net difference retest minus first break at one lot, "
                     "separately for 0.25s and 3s arrival",
            zero_rule="Covered no-cue and no-fill dates contribute the actual policy result (zero where "
                      "nothing filled)",
            missing_rule="Missing or unresolved days are reported separately, never zeroed into the mean; "
                         "any unresolved arm blocks a complete-batch improvement claim",
            decision="No improvement means a non-positive mean paired difference in either arrival over "
                     "the fixed batch",
            batch="Next ten eligible NIFTY expiries in chronological order after 2026-11-17; "
                  "descriptive replication, no significance or qualification"),
        secondary_roster=roster,
        direction_control="Plain retest minus retest_opposite beside plain retest minus first break [C2]",
        management_note="Management secondaries use identical buys and are never added to primary wallet P&L.",
        membership_rule="Fixed by November 17 activation or alias disposition, never by a money sign [C1].",
        adapter_requirements=dict(
            spec_fields=list(A.DatedSpec.__dataclass_fields__),
            evidence=["Registered packet and its SHA256", "Dated instrument catalogue and export manifest",
                      "Uniform lot and tick; strike increment from the catalogue",
                      "Eleven completed index minutes with edges and gaps of at most 5s",
                      "Original-contract quotes at selection, break, return, arrival and exit tail",
                      "Dated terminal calendar and tariff receipt", "Owner usage authorization"],
            parity_precondition="Byte-identical November 17 EN527 ledgers (parity.json) on this adapter"),
        eligibility_ledger=ledger,
        later_positions="Positions after the last catalogue-registered expiry are not enumerated: no "
                        "committed dated catalogue covers them.",
        ledger_sources=["Nov 17 dated instrument catalogue (registered later NIFTY expiries)",
                        "2026-11-24-expiry-en246-review/archive24.json session identities only",
                        "2026-11-27-expiry-en476/received43.json committed received-quote receipts: "
                        + ", ".join(dated_q),
                        "RESERVED set in the new adapter (matches data24.py and seconds46.py)"],
        batch_state="SUSPENDED_AT_POSITION_1",
        eligible_new_dates=0,
        suspension="Position 1 (2026-11-23) is reserved. It is neither opened nor skipped. Whether "
                   "eligible received-depth data exists for it was not established: no committed receipt "
                   "lists it and no acquisition or export folder was searched.",
        not_replaced_by="Trade seconds never substitute for received quotes.")
    T.check_modules(note)
    write(HERE / "EN554-registration.json", out)
    for row in roster:
        print(row["id"], "MEMBER" if row["member"] else "NOT_MEMBER", row["basis"])
    for row in ledger:
        print(row["position"], row["expiry"], row["status"])


def main(command, argument=None):
    if command == "register":
        register()
    elif command == "freeze-family":
        freeze_family(argument)
    elif command == "score":
        score(argument)
    elif command == "verify":
        verify(argument)
    elif command == "compare":
        compare554.main(argument)
    else:
        raise ValueError(command)
