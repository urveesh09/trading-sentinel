"""Read-only, count-only diagnostics on the already exposed Nov17 Q prefix."""
from collections import Counter
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.with_name("2026-11-28-expiry-en516")
sys.path.insert(0, str(PRIOR))
from quotes46 import Tape, END, LOT, receipt
from reactive46 import fee_profile, friction, ready_pair
from distinct46 import confirmed


def diagnostic():
    tape, fee = Tape(), fee_profile()
    start, watches = ready_pair(tape, fee)
    output = Counter()
    for watch in watches.values():
        previous = trough = None
        displaced_before = False
        for q in tape.events(watch.token, start, END):
            if not q.bid or not q.ask or q.bid[0][1] < LOT:
                previous = trough = None
                displaced_before = False
                continue
            if previous is not None and q.recv - previous.recv > 5:
                previous = trough = None
                displaced_before = False
            if trough is None or q.bid[0][0] < trough.bid[0][0]:
                trough = q
                displaced_before = False
            displaced = q.bid[0][0] - trough.bid[0][0] >= 2 * friction(q, fee)
            if displaced and not displaced_before:
                output["threshold_crossings_with_running_anchor"] += 1
                if previous is not None and q.bid[0][0] <= previous.bid[0][0]:
                    output["crossings_without_new_best_bid_progress"] += 1
            # This diagnostic holds the trough until a lower observation or gap.
            # It is intentionally not the original strategy's post-cue rearm.
            displaced_before = displaced
            previous = q
    corrected, repeated = confirmed(tape, start, watches, fee)
    for cue in corrected:
        q = tape.row(cue.token, cue.packet)
        earlier = list(tape.events(cue.token, max(start, q.recv - 5), q.recv))
        if earlier and q.bid == earlier[-1].bid and q.ask != earlier[-1].ask:
            output["accepted_cues_with_only_ask_book_changed_since_prior_receipt"] += 1
    def before(token, clock):
        raw = tape.raw[token]
        return int(sum(raw["valid"] & (raw["recv"] < clock)))
    statuses = json.loads((PRIOR / "dispositions46.json").read_text())
    return {
        "kind": "EXPOSED_Q_COUNT_ONLY_NOT_A_POLICY_REPLAY",
        "input_receipt": receipt(),
        "prior_delivery_commit": "0e3cd1fb",
        "dispositions": dict(Counter(x["status"] for x in statuses.values())),
        "registered_options": len(tape.options),
        "fixed_reactive_watch_count": len(watches),
        "option_symbols": [tape.options[q.token]["tradingsymbol"] for q in watches.values()],
        "morning_valid_receipts_before_0945": {
            "index": before(tape.spot, 35100), "future": before(tape.future, 35100),
            "option_tokens": sum(before(t, 35100) > 0 for t in tape.options),
        },
        "anchor_diagnostic": dict(output),
        "corrected_sustained_cues": len(corrected),
        "repeated_confirmation_observations": repeated,
        "limits": "Counts do not prove prediction, every morning interval, fills or new net. No reserved dates or new money read.",
    }


if __name__ == "__main__":
    result = diagnostic()
    destination = HERE / "review48.json"
    if len(sys.argv) > 1 and sys.argv[1] == "--save":
        if destination.exists():
            assert json.loads(destination.read_text()) == result
        else:
            destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))
