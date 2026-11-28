"""Pre-money second-path check of the committed count-only receipts.

Verification only: it rebuilds each count and decision-only witness through
witness554 (raw arrays) and compares. It prices no sale and changes nothing
that the foundation freeze binds. Written by the same agent.
"""
from math import ceil
import json

import study554 as T
from study554 import DELAYS, HERE, PARENT, PHASES, read, write
import witness554 as W

EXIT = {"EN559-C": "adverse_confirm", "EN560-B": "deadline_unproven", "EN560-C": "deadline_damaged",
        "EN561-B": "range_target", "EN561-C": "no_target"}


def main():
    spec, tape, arms, note = T.guarded_context()
    states = read(HERE / "source-states.json")
    archive = read(PARENT / "EN527-Q.json")
    out = {}

    def by_break(stress):
        return {e["episode"]: e["break_packet"] for e in states[stress]["episodes"]}

    counts = read(HERE / "EN555-counts.json")
    for arm in ("EN555-B", "EN555-C"):
        for stress, fee in arms.items():
            mine = W.event_clocks(fee, arm)
            theirs = {by_break(stress)[row[0]]: row[1] for row in counts["fingerprints"][arm][stress]}
            assert mine.keys() == theirs.keys(), (arm, stress)
            assert all(abs(mine[k] - theirs[k]) < 1e-8 for k in mine)
        out[arm + "_cue_clocks"] = len(mine)

    counts = read(HERE / "EN556-counts.json")
    labels = W.excursions(arms["base"])
    theirs = {c["clock"]: c["excursion"] for c in counts["crosses"]}
    mine = {e["break_clock"]: labels[e["break_packet"]] for e in states["base"]["episodes"]}
    assert mine == theirs
    out["EN556_labels"] = len(mine)

    counts = read(HERE / "EN557-counts.json")
    for stress, fee in arms.items():
        limits = W.tight_limits(fee)
        rows = counts["limits"][stress]
        assert len(rows) == len(limits)
        for row in rows:
            assert limits[by_break(stress)[row["episode"]]] == (row["break_limit"], row["tight_limit"])
    out["EN557_limits"] = len(rows)

    counts = read(HERE / "EN558-witness.json")
    for route, offset in (("ATM", 0), ("ITM1", -1)):
        cues = W.route_cues(arms["base"], offset)
        rows = [r for r in counts["routes"]["EN558-" + route] if r["status"] == "SELECTED"]
        assert len(rows) == len(cues)
        for row in rows:
            token, limit, _, packet = cues[by_break("base")[row["episode"]]]
            assert (token, limit, packet) == (row["token"], row["break_limit"], row["return_quote_packet"])
        out["EN558_" + route + "_cues"] = len(rows)

    witnesses = {"EN559": read(HERE / "EN559-witness.json"), "EN560": read(HERE / "EN560-witness.json"),
                 "EN561": read(HERE / "EN561-witness.json")}
    checked = 0
    for stress, fee in arms.items():
        episodes = {e["episode"]: e for e in states[stress]["episodes"]}
        for profile in T.PROFILES:
            for scenario in DELAYS:
                book = f"{profile}|{scenario}|{stress}"
                row = archive[f"retest|{book}"]
                buys = {o["key"]: o for o in row["orders"] if o["side"] == "BUY"}
                funded = [t for t in row["trace"] if t["key"] in buys]
                expected = {
                    "EN559-C": [r["c"] for r in witnesses["EN559"]["rows"] if r["book"] == book],
                    "EN560-B": [[r["decided"], r["reason"]] for r in witnesses["EN560"]["rows"]["EN560-B"][book]],
                    "EN560-C": [[r["decided"], r["reason"]] for r in witnesses["EN560"]["rows"]["EN560-C"][book]],
                    "EN561-B": [r[:2] for r in witnesses["EN561"]["decisions"]["EN561-B"][book]],
                    "EN561-C": [r[:2] for r in witnesses["EN561"]["decisions"]["EN561-C"][book]]}
                for arm, policy in EXIT.items():
                    assert len(expected[arm]) == len(funded)
                    for t, want in zip(funded, expected[arm], strict=True):
                        clock, reason = W.exit_decision(buys[t["key"]], episodes[t["episode"]], fee,
                                                        policy, t["boundary"])
                        assert reason == want[1] and abs(clock - want[0]) < 1e-6, (arm, book, t["episode"],
                                                                                   (clock, reason), want)
                        checked += 1
    out["exit_decisions_rebuilt"] = checked

    counts = read(HERE / "EN562-harness.json")["nov17_account_independent"]
    srecv = W.spot_values()[0]
    detected = [r for r in W.detect(arms["base"]) if r["return_k"] is not None]
    phase_rows = 0
    for group, (period, phases) in PHASES.items():
        for phase in phases:
            rows = counts[f"{group}:p{phase:g}"]["rows"]
            assert len(rows) == len(detected)
            for row, found in zip(rows, detected, strict=True):
                clock = float(srecv[found["return_k"]])
                check = phase + period * ceil((clock - phase) / period)
                assert abs(check - row["check"]) < 1e-9
                if check >= 15 * 3600:
                    status = "AFTER_ENTRY_WINDOW"
                elif check >= found["break_clock"] + 120:
                    status = "EXPIRED_AT_CHECK"
                else:
                    quote = W.two_sided(found["token"], W.last(found["token"], check))
                    status = ("STALE_AT_CHECK" if quote is None else
                              "ABOVE_CEILING_AT_CHECK" if quote[1][0][0] > found["limit"] else "SUBMITTABLE")
                assert status == row["status"], (group, phase, row["episode"], status, row["status"])
                phase_rows += 1
    out["EN562_phase_rows"] = phase_rows

    ledger = read(HERE / "EN563-ledger.json")
    for profile in T.PROFILES:
        for scenario in DELAYS:
            trace = archive[f"retest|{profile}|{scenario}|base"]["trace"]
            claim, = ledger["ledgers"][f"{profile}|{scenario}"]["p21_claims"]
            assert len(trace) == 6 and trace[5]["decision"] < claim["clock"] == 50401
            assert claim["disposition"] == "DISPLACED" and claim["blockers"] == ["SHARED_SIX_INTENT_CAP"]
    out["EN563_books"] = 4
    out = dict(PASS=True, scope="Second path by the same agent; decision-only, no sale pricing.",
               checked=out, receipts=T.blobs(
                   [HERE / f for f in ("EN555-counts.json", "EN556-counts.json", "EN557-counts.json",
                                       "EN558-witness.json", "EN559-witness.json", "EN560-witness.json",
                                       "EN561-witness.json", "EN562-harness.json", "EN563-ledger.json")]))
    write(HERE / "count-witness.json", out)
    print(json.dumps(out["checked"]))


if __name__ == "__main__":
    main()
