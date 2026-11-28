"""Verification version 2 for the scored EN554-EN563 books.

money554.verify (frozen with the family freezes) took every cue's original
limit from a table holding only episodes that returned. EN555-C can fire on
episodes without a return, so it raised KeyError before writing any receipt.
That is a verifier defect: the frozen scorer and its outputs are unchanged.
This version takes original limits from the independent break detection and
is otherwise the same checks. It leaves every frozen file untouched.

    python -B -W error::RuntimeWarning verify554.py <REF|EN55x>
"""
from collections import Counter
from pathlib import Path
import sys

import study554 as T
from study554 import DELAYS, HERE, PARENT, read, write
import money554 as M
import audit554
import source554 as S

VERSION = 2


def verify(family):
    import witness554 as W
    from audit49 import audit as ancestor_audit
    spec, tape, arms, foundation, note = M.frozen(family)
    src = T.sources_by_fee(tape, arms)
    states = read(HERE / "source-states.json")
    data = read(HERE / f"{family}-Q.json")
    old = W.anc()
    raw = audit554.RawDay(spec)
    fees = {"base": arms["base"], "pure5": arms["base"].plus(500), "adaptive5": arms["extra_fee"]}
    totals = Counter()
    originals = {}

    def original_limits(stress):
        if stress not in originals:
            originals[stress] = {r["break_k"]: r["limit"] for r in W.detect(arms[stress])}
        return originals[stress]

    def check(row, arm, delay, profile, treatment, sizing):
        fee = fees[treatment]
        frozen_row = treatment == "pure5"
        totals["own_audit_orders"] += audit554.audit(
            raw, row, M.tariff_of(fee), lot=spec.lot_units, tick=spec.tick_paise, delay=delay,
            last_sale=spec.calendar.last_sale, flat=spec.calendar.flat, profile=profile,
            fill_mode="first_packet" if arm == "EN557-C" else "ttl",
            sizing=sizing and not frozen_row, frozen=frozen_row)
        totals["ancestor_audit_orders"] += ancestor_audit(old, row, fee)
        totals["books"] += 1
        if not frozen_row:
            stress = "extra_fee" if treatment == "adaptive5" else "base"
            episodes = {e["episode"]: e for e in states[stress]["episodes"]}
            totals["exit_decisions_rebuilt"] += W.check_exits(row, episodes, fee,
                                                              M.EXIT_POLICY.get(arm, "c0"))

    def cue_rules(row, arm, treatment):
        stress = "extra_fee" if treatment == "adaptive5" else "base"
        fee = arms[stress]
        breaks = {e["episode"]: e["break_packet"] for e in states[stress]["episodes"]}
        for intent in row["trace"]:
            k = breaks[intent["episode"]]
            cue = intent["cue"]
            if arm in ("EN555-B", "EN555-C"):
                assert abs(W.event_clocks(fee, arm)[k] - cue["clock"]) < 1e-9
                assert cue["limit"] == original_limits(stress)[k]
            elif arm == "EN557-B":
                assert cue["limit"] == W.tight_limits(fee)[k][1]
            elif arm.startswith("EN558-"):
                token, limit, clock, _ = W.route_cues(fee, S.ROUTES[arm.split("-")[1]])[k]
                assert (cue["token"], cue["limit"]) == (token, limit) and abs(cue["clock"] - clock) < 1e-9
            else:
                assert cue["limit"] == original_limits(stress)[k]
            totals["cue_rules_rebuilt"] += 1

    if family == "REF":
        archive = read(PARENT / "EN527-Q.json")
        for key, row in data["records"].items():
            _, profile, scenario, treatment = key.split("|")
            if "reuse" in row:
                source = archive[row["reuse"].split("#")[1]]
                assert M.canonical(source) == row["row_sha256"]
                row = source
            check(row, "REF", DELAYS[scenario], profile, treatment, True)
    else:
        assert len(data["records"]) == 12 * len(note["opened"])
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
                expected = [o for o in base["orders"] if o["key"] in kept]
                assert [[o.get(k) for k in same] for o in row["orders"]] == [
                    [o.get(k) for k in same] for o in expected]
                assert all(o["fees"] == z["fees"] + 500 for o, z in zip(row["orders"], expected))
                totals["pure_refused_intents"] += row["feasibility"]["refused"]
            if arm.startswith("EN562-") and treatment != "pure5":
                period, phase = M.phase_of(arm)
                stress = "extra_fee" if treatment == "adaptive5" else "base"
                cues = [(t.episode, t.cue.token, t.cue.clock, t.cue.anchor, t.cue.limit)
                        for t in src[stress].arms["retest"]]
                totals["schedule_cues_rebuilt"] += W.check_schedule(row, cues, fees[treatment],
                                                                    period, phase)
            if arm == "EN556-DEDUP":
                stress = "extra_fee" if treatment == "adaptive5" else "base"
                labels = W.excursions(arms[stress])
                mapping = {e["episode"]: labels[e["break_packet"]] for e in states[stress]["episodes"]}
                totals["dedup_intents_checked"] += W.check_dedup(row, mapping)
        for key, node in data["cohorts"].items():
            if family in ("EN555", "EN557", "EN558"):
                arm, scenario = key.split("|")
                for row in node:
                    check(row, arm, DELAYS[scenario], "one", "base", True)
                    totals["reset_cohort_books"] += 1
            else:
                profile, scenario = key.split("|")
                for name, rows in node.items():
                    if name in ("purchases", "EN541_B_reuse"):
                        continue
                    arm, _, tail = name.partition("|")
                    for row, purchase in zip(rows, node["purchases"], strict=True):
                        check(row, arm, DELAYS[scenario], profile, tail or "base", False)
                        buy, = [o for o in row["orders"] if o["side"] == "BUY"]
                        assert [row["trace"][0]["episode"], buy["packet"],
                                row["trace"][0]["lots"]] == purchase
                        totals["paired_books"] += 1
    allowed = {T.rel(Path(__file__))}
    frozen_files = set(foundation["files"]) | set(note["files"])
    extra = {T.rel(p) for p in T.loaded_repo_modules()} - frozen_files
    if not extra <= allowed:
        raise ValueError(f"Unfrozen modules beyond the verifier: {extra - allowed}")
    out = dict(family=family, PASS=True, verifier_version=VERSION,
               verifier_blob=T.blobs([Path(__file__)]),
               result_blob=T.blobs([HERE / f"{family}-Q.json"]), totals=dict(totals),
               scope="Separate checks written by the same agent; not an independent reviewer.")
    write(HERE / f"{family}-audit.json", out)
    print(family, "PASS", dict(totals))


if __name__ == "__main__":
    verify(*sys.argv[1:])
