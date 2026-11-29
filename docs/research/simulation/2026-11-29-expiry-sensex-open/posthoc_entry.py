"""POST-HOC, written after the results. Explains them; it cannot change a verdict.

Why does the prompt CROSS book fund trades that the saved late book never held?
Splits the prompt trades by what the saved late book (EN604, 1 tick) did with the
same cue, and shows how far the option rose inside the minute that was bought.
Reads scored books and sealed minute bars only. No new book is scored.

    python -B posthoc_entry.py <new-receipt.json>
"""
from statistics import median
import sys

import promptfill as P

GROUPS = ("LATE_HELD_IT_TOO", "LATE_TRIED_AND_COULD_NOT_FILL", "LATE_NEVER_TRIED")


def main(target):
    counts = P.read(P.EN584.HERE / "benchmark-counts.json")
    rows = []
    for day in sorted(counts["SENSEX"]["sessions"]):
        books = P.read(P.BOOKS / f"SENSEX-{day}.json")["books"]
        late = P.S.read(P.MONEY.BOOKS / f"SENSEX-{day}.json")["books"]["CROSS_OPEN|" + P.LATE_KEY]
        held = {(o["decision"], o["token"]) for o in late["orders"] if o["side"] == "BUY"}
        tried = {(a["decision"], a["token"]): a for a in late["trace"]}
        tape = P.S.make_tape("SENSEX", day)
        by_ticks = {n: {(t["buy"]["decision"], t["buy"]["token"]): t["net"]
                        for t in P.trades_of(books[f"CROSS|CHOSEN|PROMPT|{n}"])} for n in P.TICKS}
        for key, net in by_ticks[1].items():
            decision, token = key
            bars = {b.start: b for b in tape.raw[token]}
            entry, following = bars[decision], bars.get(decision + 60)
            group = (GROUPS[0] if key in held else
                     GROUPS[1] if key in tried and tried[key]["result"] == "NONFILL" else GROUPS[2])
            ceiling = tried[key]["limit"] / 100 if key in tried else None
            rows.append(dict(day=day, decision=decision, contract=tape.symbols[token] if hasattr(tape, "symbols")
                             else str(token), group=group,
                             net={str(n): by_ticks[n].get(key) for n in P.TICKS},
                             rise_to_minute_high_pct=100 * (entry.high / entry.open - 1),
                             rise_to_minute_close_pct=100 * (entry.close / entry.open - 1),
                             next_minute_open_vs_open_pct=None if following is None
                             else 100 * (following.open / entry.open - 1),
                             late_ceiling=ceiling,
                             next_open_above_late_ceiling=None if following is None or ceiling is None
                             else following.open > ceiling))
    table = {}
    for group in GROUPS:
        part = [r for r in rows if r["group"] == group]
        table[group] = dict(
            trades=len(part),
            net={n: sum(r["net"][n] for r in part if r["net"][n] is not None) for n in map(str, P.TICKS)},
            median_rise_to_minute_close_pct=median(r["rise_to_minute_close_pct"] for r in part) if part else None,
            median_next_minute_open_vs_open_pct=median(
                r["next_minute_open_vs_open_pct"] for r in part
                if r["next_minute_open_vs_open_pct"] is not None) if part else None,
            next_open_above_late_ceiling=sum(bool(r["next_open_above_late_ceiling"]) for r in part))
    if sum(v["trades"] for v in table.values()) != len(rows) or not rows:
        raise AssertionError("Groups do not cover the prompt book")
    P.write_new(P.HERE / target, dict(label="POST-HOC explanation; not part of the frozen verdict",
                                      book="CROSS SENSEX chosen, PROMPT lane", units="paise",
                                      groups=table, trades=rows))
    for group, value in table.items():
        print(group, value)


if __name__ == "__main__":
    main(sys.argv[1])
