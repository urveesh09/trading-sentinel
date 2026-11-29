"""Causal check of the EN615 adapters by cut and by corrupted rows. No result is read.

    python -B causal615.py <new-receipt.json>

For every cue the chosen and opposite contract and ceiling, and the null rule's
contract at that minute, must not change when every row stamped at or after the
cue is removed or replaced by random rows. Replacing the bar that ended at the
cue must change at least one of them somewhere (the control that can fail).
"""
from functools import lru_cache
import random
import sys

import score615 as E
from common615 import HERE
from docs.research.simulation.expiry_replay.bars import Bar, BarTape, BarView
from docs.research.simulation.expiry_replay.workflow import write_new


def altered(tape, change):
    """A copy of a loaded tape with each bar passed through change(token, bar)."""
    other = object.__new__(BarTape)
    other.__dict__.update(tape.__dict__)
    other.__dict__.pop("aggregate")
    other.raw = {t: tuple(x for x in (change(t, bar) for bar in rows) if x is not None)
                 for t, rows in tape.raw.items()}
    other.starts = {t: tuple(x.start for x in rows) for t, rows in other.raw.items()}
    other.aggregate = lru_cache(maxsize=256)(other.aggregate)
    return other


def randomized(rng, bar):
    values = [bar.close * rng.uniform(.2, 3) for _ in range(4)]
    return Bar(bar.start, bar.end, values[0], max(values), min(values), values[3],
               rng.choice((0, rng.randrange(1, 100000))))


def picks(tape, enters, clock, side, offset, step):
    out = []
    for name in E.SIDES:
        intent = E.intent_at(tape, enters[name], clock)
        out.append(None if intent is None else (intent.token, intent.limit))
    if offset is not None:
        own = E.random_intent(BarView(tape, clock, 60, True), side, offset, step, tape.spec.tariff)
        out.append(None if own is None else (own.token, own.limit))
    return out


def check_list(source, arm, index, rng):
    step = E.STEP[index]
    checked = nulls = control_changed = 0
    for day, clock, side in source.all_cues(arm, index):
        if not E.ENTRY_OPEN <= clock < E.ENTRY_END:
            continue
        tape = source.tape(arm, index, day)
        enters = {s: source.enter(arm, s, index, day) for s in E.SIDES}
        chosen = E.intent_at(tape, enters["CHOSEN"], clock)
        offset = None if chosen is None else E.moneyness(tape, chosen, clock, side, step)
        original = picks(tape, enters, clock, side, offset, step)
        cut = altered(tape, lambda t, b: None if b.start >= clock else b)
        noise = altered(tape, lambda t, b: randomized(rng, b) if b.start >= clock else b)
        for name, other in (("cut", cut), ("corrupted", noise)):
            if picks(other, enters, clock, side, offset, step) != original:
                raise AssertionError(f"A later row changed a decision ({name}) {arm} {index} {day} {clock}")
        signal = altered(tape, lambda t, b: randomized(rng, b) if b.start == clock - 60 else b)
        control_changed += picks(signal, enters, clock, side, offset, step) != original
        checked += 1
        nulls += offset is not None
    return dict(cues_checked=checked, with_null_contract=nulls, control_changed=control_changed)


def main(target):
    source, rng = E.Days(), random.Random(615)
    lists = {f"{arm}|{index}": check_list(source, arm, index, rng) for arm, index in E.LISTS}
    if not all(r["cues_checked"] and r["control_changed"] for r in lists.values()):
        raise AssertionError("A list checked nothing, or its control never failed")
    value = dict(check="Cut and corrupted rows from the cue second leave every decision unchanged",
                 lists=lists, changed_by_later_rows=0, results_read=False)
    write_new(HERE / target, value)
    for name, row in lists.items():
        print(name, row)


if __name__ == "__main__":
    main(sys.argv[1])
