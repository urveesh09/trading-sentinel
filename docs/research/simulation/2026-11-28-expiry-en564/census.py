"""Availability-only study preflight, before constructing a money experiment."""
from collections import Counter
from statistics import median

from docs.research.simulation.expiry_replay.bars import BarTape, BarView
from docs.research.simulation.expiry_replay.workflow import write_new

from retest import WINDOWS, fresh_trade, minute_features
from roster import HERE, eligible

MODES = ("STRICT", "OBSERVED_PARTIAL")


def coverage(tape, row):
    option_series = []
    for t, meta in tape.options.items():
        bars = tape.raw[t]
        first = next((b.end+1 for b in bars if b.volume and b.volume > 0), None)
        option_series.append(dict(token=t, right=meta["type"], strike=meta["strike"],
                                  first_observed=tape.registration[t], first_active=first,
                                  native_rows=len(bars),
                                  tail=any(b.volume and b.volume>0 and tape.spec.calendar.flat <= b.start
                                           <= tape.spec.calendar.last_sale for b in bars)))
    windows = {}
    for name, (start, end) in WINDOWS.items():
        if name == "all-day":
            continue
        counts = {m: Counter() for m in MODES}
        for t in range(start+1, end, 60):
            view = BarView(tape, t, 1, True)
            seen = Counter(meta["type"] for token, meta in view.options.items() if fresh_trade(view, token))
            for mode in MODES:
                feat = minute_features(view, mode)
                if feat is not None and feat["high"] > feat["low"]:
                    counts[mode]["features"] += 1
                    counts[mode]["right"] += bool(seen)
                    counts[mode]["pair"] += len(seen) == 2
                    counts[mode]["multiple"] += any(x > 1 for x in seen.values())
        windows[name] = {mode: dict(res) for mode, res in counts.items()}
    return dict(windows=windows, option_series=option_series,
                spot_native_rows=len(tape.raw[tape.spot]), increment=row["step"])


def run():
    rows = {}
    for key, row, spec in eligible():
        try:
            tape = BarTape(spec)
        except ValueError as exc:
            # Hash failure is an evidence error, not a coverage exclusion.
            if "Need one index" not in str(exc):
                raise
            rows[key] = dict(index=row["index"], status="NO_VALID_SPOT_OR_OPTION", reason=str(exc))
            continue
        rows[key] = dict(index=row["index"], status="OBSERVED", **coverage(tape, row))
    locks, summary = {}, {}
    for index in ("NIFTY", "SENSEX"):
        days = [res for res in rows.values() if res["index"] == index and res["status"] == "OBSERVED"]
        summary[index] = {mode: {window: dict(
            at_least_10=sum(x["windows"][window][mode].get("right", 0) >= 10 for x in days),
            any_covered=sum(x["windows"][window][mode].get("right", 0) > 0 for x in days),
            median_clocks=median(x["windows"][window][mode].get("right", 0) for x in days) if days else 0,
            multiple=sum(x["windows"][window][mode].get("multiple", 0)>0 for x in days))
            for window in ("morning", "midday", "afternoon")} for mode in MODES}
        locks[index] = next((m for m in MODES if summary[index][m]["afternoon"]["at_least_10"] >= 3), None)
    return dict(selected_mode=locks, summary=summary, sessions=rows)


if __name__ == "__main__":
    data = run()
    write_new(HERE / "coverage.json", data)
    print(data["selected_mode"], data["summary"])
