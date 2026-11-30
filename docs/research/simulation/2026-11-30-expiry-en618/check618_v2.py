"""check618 with the study's meaning of "attempted" for a single-cue purchase.

    python -B check618_v2.py results <results61x.json> <new-receipt.json>

Added after the EN618 score. The frozen check618.py (through check615.one) called
a single cue "attempted" when a contract could be picked. The study calls it
attempted when a buy order was sent. They differ when the widened ceiling no
longer fits the day allowance: NIFTY 2025-05-15 13:09 at 40 ticks needs
Rs 10,000.43 with both fees, so no order is sent. Fill and money agree under
both. Only that definition changes here; the null still takes every picked cue,
as score615 does. No stored figure or frozen file changed.
"""
import check618 as K

ONE, NULL = K.C615.one, K.check_null
differences = set()


def one(data, cue, kind, index, ticks):
    out = ONE(data, cue, kind, index, ticks)
    labels, _ = K.labels_of(data, index, [cue], ticks)
    sent = labels[cue["clock"]] in ("BOUGHT", "UNFILLED")
    if sent != out["attempted"]:
        differences.add((index, data["lot"], cue["clock"], cue["side"], cue["strike"], ticks, labels[cue["clock"]]))
    return dict(out, picked=out["attempted"], attempted=sent)


def check_null(index, arm, cues, cue_rows, mine, stored, money, counted):
    picked = {key: dict(value, attempted=value["picked"]) for key, value in mine.items()}
    return NULL(index, arm, cues, cue_rows, picked, stored, money, counted)


if __name__ == "__main__":
    K.C615.one, K.check_null = one, check_null
    K.main()
    print("picked but no order sent:", sorted(differences))
