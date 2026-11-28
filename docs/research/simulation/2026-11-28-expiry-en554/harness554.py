"""Synthetic received tapes and the EN562 clock, latch and restart harness.

Known break/return paths go through the real generator and the real scheduled
dispatcher. No market packet is opened here.
"""
from bisect import bisect_left, bisect_right
from types import SimpleNamespace
import json

from adapter554 import Calendar, Fee
from quotes46 import Quote
import book554 as B
import source554 as S

SPOT, CE, PE = 1, 10, 11
H13 = 13 * 3600
FEE = Fee(2360, 0.00045043518, 0.00192043518, 65)
OPTIONS = {CE: dict(type="CE", strike=25050.0), PE: dict(type="PE", strike=24950.0),
           12: dict(type="CE", strike=25000.0), 13: dict(type="CE", strike=24950.0),
           14: dict(type="PE", strike=25000.0), 15: dict(type="PE", strike=25050.0)}


class SynthTape:
    spot = SPOT

    def __init__(self, series, options=None):
        self.spec = SimpleNamespace(lot_units=65, tick_paise=5, strike_increment=50, otm_strikes=4,
                                    calendar=Calendar())
        self.series = {t: [Quote(t, k, q[0], q[1], q[2], q[3], q[4]) for k, q in enumerate(rows)]
                       for t, rows in series.items()}
        self.recv = {t: [q.recv for q in rows] for t, rows in self.series.items()}
        self.options = {t: m for t, m in (options or OPTIONS).items() if t in self.series}

    def row(self, token, k):
        rows = self.series[token]
        return rows[k] if 0 <= k < len(rows) else None

    def at(self, token, now, strict=False):
        find = bisect_left if strict else bisect_right
        row = self.row(token, find(self.recv[token], now) - 1)
        return row if row is not None and now - row.exch <= 2 else None

    def events(self, token, first, last):
        lo = bisect_left(self.recv[token], first)
        hi = bisect_left(self.recv[token], last)
        yield from self.series[token][lo:hi]

    def completed_bars(self, token):
        rows = self.series[token]
        out = {}
        for minute in range(556, 901):
            cut = minute * 60
            batch = [q for q in rows[bisect_left(self.recv[token], cut - 60):bisect_left(self.recv[token], cut)]]
            if len(batch) < 2:
                continue
            stamps = [cut - 60, *[q.recv for q in batch], cut]
            if max(b - a for a, b in zip(stamps, stamps[1:])) <= 5:
                prices = [q.trade for q in batch]
                out[minute] = [prices[0], max(prices), min(prices), prices[-1]]
        return out


def steps(changes, clock):
    """Piecewise-constant value from (start, value) pairs."""
    value = changes[0][1]
    for start, item in changes:
        if clock >= start:
            value = item
    return value


def index_rows(changes, first=H13 - 900, last=H13 + 900, gaps=()):
    rows = []
    for second in range(first, last):
        if any(a <= second < b for a, b in gaps):
            continue
        clock = second + .5
        if clock < H13 and changes[0][0] > clock:
            price = 25005.0 if second % 20 < 10 else 24995.0
        else:
            price = steps(changes, clock)
        rows.append((clock, second, (), (), price))
    return rows


def option_rows(changes, first=H13 - 900, last=H13 + 900, gaps=(), qty=650):
    """changes: (start, (bid, ask)) pairs in paise; None removes that side."""
    rows = []
    for second in range(first, last):
        if any(a <= second < b for a, b in gaps):
            continue
        clock = second + .25
        bid, ask = steps(changes, clock)
        rows.append((clock, second, () if bid is None else ((bid, qty),),
                     () if ask is None else ((ask, qty),), (ask or bid or 0) / 100))
    return rows


KNOWN_INDEX = [(H13, 25000.0), (H13 + 20, 25012.0), (H13 + 40, 25003.0), (H13 + 44, 25015.0)]
KNOWN_CE = [(0, (1995, 2000)), (H13 + 20, (2195, 2200)), (H13 + 40, (2095, 2100)),
            (H13 + 70, (3395, 3400))]
PUT = [(0, (1995, 2000))]


def known(ce=None, index=None, ce_gaps=(), index_gaps=()):
    return SynthTape({SPOT: index_rows(index or KNOWN_INDEX, gaps=index_gaps),
                      CE: option_rows(ce or KNOWN_CE, gaps=ce_gaps), PE: option_rows(PUT)})


def hand_cue(tape, clock, anchor, episode, token=CE, limit=2220):
    q = tape.at(token, clock)
    cue = S.Cue(token, clock, q.packet, anchor, "synthetic", limit)
    return S.Thesis(cue, episode, 1, 25003.0, None, anchor, None)


def statuses(result):
    return [[x["episode"], x["status"], x["check"]] for x in result["schedule"]["log"]]


def run():
    cases = {}

    def record(name, expected, observed):
        cases[name] = dict(expected=expected, observed=observed, ok=expected == observed)

    # Known path through the real generator.
    tape = known()
    src = S.generate(tape, FEE)
    ep = next(iter(src.episodes.values()))
    record("generator_known_break_and_return", [H13 + 20.5, H13 + 40.5, 25005.0, 2220],
           [ep.break_clock, ep.return_clock, ep.range_edge, ep.break_limit])
    retest = src.arms["retest"]
    event, _ = B.replay(tape, retest, FEE, .25, "one")
    record("event_driven_funded", ["FUNDED", "NET_TARGET", 0],
           [event["trace"][0]["result"], event["trace"][0]["exit"]["reason"], event["open_lots"]])

    # Retained state fires after the index has moved back outside.
    polled, _ = B.scheduled(tape, retest, FEE, .25, "one", 10, 6)
    check = H13 + 46
    endpoint = tape.at(SPOT, check).trade - ep.range_edge <= 0
    record("retained_cue_fires_outside_range", [[check, "FUNDED"], False],
           [[polled["schedule"]["log"][0]["check"], polled["schedule"]["log"][0]["status"]], endpoint])
    record("decision_never_backdated", [check, H13 + 40.5],
           [polled["trace"][0]["decision"], polled["trace"][0]["source_clock"]])

    # Phase-shifted clocks on 1s and 10s grids.
    shifted = {}
    for period, phase in [(1, 0.0), (1, 0.5), *[(10, p) for p in range(10)]]:
        row, _ = B.scheduled(tape, retest, FEE, .25, "one", period, phase)
        shifted[f"{period}:{phase:g}"] = row["schedule"]["log"][0]["check"] - H13
    record("phase_shifted_checks",
           {"1:0": 41.0, "1:0.5": 40.5, "10:0": 50, "10:1": 41, "10:2": 42, "10:3": 43, "10:4": 44,
            "10:5": 45, "10:6": 46, "10:7": 47, "10:8": 48, "10:9": 49}, shifted)

    # Stale option quotes at the check.
    stale = known(ce_gaps=[(H13 + 41, H13 + 55)])
    cues = [hand_cue(stale, H13 + 40.5, H13 + 20.5, "first"),
            hand_cue(stale, H13 + 56.5, H13 + 55.0, "later")]
    row, _ = B.scheduled(stale, cues, FEE, .25, "one", 10, 0)
    record("stale_then_later_distinct_cue_latches",
           [["first", "STALE_AT_CHECK", H13 + 50], ["later", "FUNDED", H13 + 60]], statuses(row))

    # Coalescing: one latch, earliest wins, no queue.
    cues = [hand_cue(tape, H13 + 40.5, H13 + 20.5, "earliest"),
            hand_cue(tape, H13 + 42.5, H13 + 30.0, "second")]
    row, _ = B.scheduled(tape, cues, FEE, .25, "one", 10, 0)
    record("coalesced_cues_keep_earliest",
           [["second", "SHADOWED_BY_LATCH", H13 + 50], ["earliest", "FUNDED", H13 + 50]], statuses(row))

    # Occupied arrivals are not queued, and a break before the sale is refused.
    flat = known(ce=[(0, (1995, 2000)), (H13 + 20, (2195, 2200)), (H13 + 40, (2095, 2100)),
                     (H13 + 100, (3395, 3400)), (H13 + 102, (2095, 2100))])
    cues = [hand_cue(flat, H13 + 40.5, H13 + 20.5, "opened"),
            hand_cue(flat, H13 + 60.5, H13 + 55.0, "occupied"),
            hand_cue(flat, H13 + 170.5, H13 + 90.0, "old_anchor"),
            hand_cue(flat, H13 + 180.5, H13 + 165.0, "fresh")]
    row, _ = B.scheduled(flat, cues, FEE, .25, "one", 10, 0)
    record("occupied_and_prior_anchor_refused",
           ["FUNDED", "BUSY_COOLDOWN_OR_PRIOR_ANCHOR", "BUSY_COOLDOWN_OR_PRIOR_ANCHOR", "FUNDED"],
           [x[1] for x in statuses(row)])

    # Expiry: the check at or after break + 120s cancels.
    cues = [hand_cue(tape, H13 + 135.5, H13 + 20.5, "late")]
    row, _ = B.scheduled(tape, cues, FEE, .25, "one", 10, 1)
    record("expired_at_check", [["late", "EXPIRED_AT_CHECK", H13 + 141]], statuses(row))
    level = known(ce=[(0, (1995, 2000)), (H13 + 20, (2195, 2200)), (H13 + 40, (2095, 2100))])
    row, _ = B.scheduled(level, [hand_cue(level, H13 + 135.5, H13 + 20.5, "in_time")], FEE, .25, "one", 1, 0)
    record("one_second_still_in_time", ["FUNDED"], [x[1] for x in statuses(row)])

    # No new entry from a check at or after 15:00.
    end = 15 * 3600
    late = SynthTape({SPOT: index_rows(KNOWN_INDEX, end - 60, end + 60),
                      CE: option_rows([(0, (2095, 2100))], end - 60, end + 60), PE: option_rows(PUT)})
    row, _ = B.scheduled(late, [hand_cue(late, end - 4.5, end - 30.0, "closing")], FEE, .25, "one", 10, 0)
    record("no_poll_after_1500", [["closing", "AFTER_ENTRY_WINDOW", end]], statuses(row))

    # Limit non-fill, above-ceiling refusal and unresolved exit through the dispatcher.
    runaway = known(ce=[(0, (1995, 2000)), (H13 + 20, (2195, 2200)), (H13 + 40, (2095, 2100)),
                        (H13 + 46, (2395, 2400))])
    first = S.generate(runaway, FEE).arms["retest"]
    row, _ = B.scheduled(runaway, first, FEE, .25, "one", 10, 6)
    record("limit_nonfill_after_submission", ["NONFILL"], [x[1] for x in statuses(row)])
    row, _ = B.scheduled(runaway, first, FEE, .25, "one", 10, 8)
    record("above_original_ceiling_at_check", ["ABOVE_CEILING_AT_CHECK"], [x[1] for x in statuses(row)])
    dry = known(ce=[(0, (1995, 2000)), (H13 + 20, (2195, 2200)), (H13 + 40, (2095, 2100)),
                    (H13 + 47, (None, 2100))])
    row, _ = B.scheduled(dry, S.generate(dry, FEE).arms["retest"], FEE, .25, "one", 10, 6)
    record("unresolved_without_bids", [["UNRESOLVED"], 1],
           [[x[1] for x in statuses(row)], row["open_lots"]])

    # Six admitted intents, including non-fills, then no more latches.
    # The ask leaves the limit right after each check, so every intent is a non-fill.
    capped = known(ce=[(0, (2095, 2100)), (H13 + 1, (2495, 2500))] + [
        item for n in range(8) for item in ((H13 + 40 + 60 * n, (2095, 2100)),
                                           (H13 + 50 + 60 * n, (2495, 2500)))])
    cues = [hand_cue(capped, H13 + 40.5 + 60 * n, H13 + 35.0 + 60 * n, f"e{n}") for n in range(8)]
    row, _ = B.scheduled(capped, cues, FEE, .25, "one", 10, 0)
    record("six_intent_cap_with_nonfills", [6, ["SIX_INTENT_CAP", "SIX_INTENT_CAP"]],
           [len(row["trace"]), [x[1] for x in statuses(row)][6:]])

    # Restart from a serialized scheduler (pending latch included).
    cues = [hand_cue(flat, H13 + 40.5, H13 + 20.5, "opened"),
            hand_cue(flat, H13 + 170.5, H13 + 165.0, "pending_at_restart"),
            hand_cue(flat, H13 + 172.5, H13 + 171.0, "shadowed"),
            hand_cue(flat, H13 + 400.5, H13 + 395.0, "after")]
    whole, _ = B.scheduled(flat, cues, FEE, .25, "one", 10, 0)
    splits = []
    for split in range(1, len(cues)):
        first_half = B.Scheduler(B.Book(flat, FEE, .25, "one"), 10, 0)
        for thesis in cues[:split]:
            first_half.feed(thesis)
        saved = json.loads(json.dumps(first_half.snapshot()))
        second = B.Scheduler(B.Book(flat, FEE, .25, "one"), 10, 0)
        second.restore(saved)
        for thesis in cues[split:]:
            second.feed(thesis)
        second.finish()
        resumed = second.book.result()
        resumed["schedule"] = dict(period=10, phase=0, log=second.log)
        splits.append([saved["pending"] is not None,
                       json.dumps(resumed, sort_keys=True) == json.dumps(whole, sort_keys=True)])
    record("restart_equals_uninterrupted", [[True, True], [True, True], [True, True]], splits)

    # An index gap above five seconds keeps the generator from crossing on it.
    gapped = known(index_gaps=[(H13 + 14, H13 + 20)])
    record("index_gap_blocks_cross", 0, len(S.generate(gapped, FEE).arms["retest"]))

    return dict(cases=cases, passed=sum(c["ok"] for c in cases.values()), total=len(cases),
                PASS=all(c["ok"] for c in cases.values()))


if __name__ == "__main__":
    report = run()
    for name, case in report["cases"].items():
        if not case["ok"]:
            print("FAIL", name, case["expected"], case["observed"])
    print(report["passed"], "/", report["total"])
