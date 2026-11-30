"""EN628/EN635: cue producers for expiries after the registration commit.

    python -B forward628.py parity <new.json>    # saved E03.2 clocks from history rows
    python -B forward628.py freeze               # registration628.json (commit with the text)

Rows are one day's one-minute index and front-future candles, the shape the
Breeze download writes. E03.2 clocks come from the saved signal functions of
python-engine/expiry_e02.py, loaded without importing the application; the AST
of both functions must equal the one that made the saved clocks. Nothing here
prices an order. REGISTRATION628.md is the rule text.
"""
import ast
from collections import namedtuple
from contextlib import closing
from datetime import datetime, timedelta, timezone
import hashlib
import math
import sqlite3
import sys
from typing import Optional

from common630 import GOVERNING, HERE, HISTORY, ROOT, SIM, hashes
from docs.research.simulation.expiry_replay.workflow import digest, read, write_new

IST = timezone(timedelta(hours=5, minutes=30))
SIGNAL_SOURCE = ROOT / "python-engine" / "expiry_e02.py"
# SHA256 of ast.dump of each function, as in the Production file (SHA256
# fcc24174...) that produced benchmark-counts.json.
SIGNAL_AST = dict(_count="b491a50d19350ff4", signal="4a73262ac2533db9")
SAVED = SIM / "2026-11-29-expiry-en584" / "benchmark-counts.json"
REGISTRATION = HERE / "registration628.json"
TEXT = HERE / "REGISTRATION628.md"
FIRST_END, SLOTS = 556, 375


def signal_function(path=SIGNAL_SOURCE):
    """The two pure functions only; the application is never imported."""
    parsed = ast.parse(path.read_text(encoding="utf-8"))
    functions = [n for n in parsed.body if isinstance(n, ast.FunctionDef) and n.name in SIGNAL_AST]
    found = {n.name: hashlib.sha256(ast.dump(n).encode()).hexdigest()[:16] for n in functions}
    if found != SIGNAL_AST:
        raise ValueError(f"The E03.2 signal functions changed: {found}")
    scope = dict(Optional=Optional, math=math, datetime=datetime, timedelta=timedelta,
                 Reading=namedtuple("Reading", "direction spot atr minute efficiency"))
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), scope)
    return scope["signal"]


def valid(values):
    """The minute builder's candle test; an invalid candle stays a gap."""
    o, high, low, close = values
    return (all(v is not None and math.isfinite(v) and v > 0 for v in values)
            and low <= min(o, close) <= max(o, close) <= high)


def day_rows(database, index, day):
    """(index rows, front-future rows, front expiry): 09:15-15:29 one-minute, read-only."""
    window = (day + " 09:15:00", day + " 15:29:00")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True, timeout=5)) as conn:
        spot = conn.execute(
            "SELECT datetime, open, high, low, close FROM candles WHERE kind='index' AND underlying=?"
            " AND expiry='' AND strike=0 AND opt='' AND interval='1minute' AND datetime BETWEEN ? AND ?"
            " ORDER BY datetime", (index, *window)).fetchall()
        front = conn.execute(
            "SELECT MIN(expiry) FROM candles WHERE kind='future' AND underlying=? AND expiry>=?"
            " AND interval='1minute' AND datetime BETWEEN ? AND ?", (index, day, *window)).fetchone()[0]
        future = conn.execute(
            "SELECT datetime, open, high, low, close FROM candles WHERE kind='future' AND underlying=?"
            " AND expiry=? AND interval='1minute' AND datetime BETWEEN ? AND ? ORDER BY datetime",
            (index, front, *window)).fetchall() if front else []
    return spot, future, front


def slots(rows):
    out = [None] * SLOTS
    for stamp, *values in rows:
        k = (int(stamp[11:13]) - 9) * 60 + int(stamp[14:16]) - 15
        if 0 <= k < SLOTS and valid(values):
            out[k] = [float(v) for v in values]
    return out


def e032_clocks(day, index_rows, future_rows, signal=None):
    """[(decision second, side)] at every minute close 13:00..14:59 that passes."""
    signal = signal or signal_function()
    spot, future = slots(index_rows), slots(future_rows)
    start = datetime.fromisoformat(day + "T09:15:00").replace(tzinfo=IST)
    bars, out = [], []
    for k in range(SLOTS):
        nan = [math.nan] * 4
        bars.append(dict(end=(start + timedelta(minutes=k + 1)).isoformat(),
                         s=spot[k] or nan, f=future[k] or nan))
        minute = FIRST_END + k
        if not 780 <= minute < 900:
            continue
        # Only the last twelve completed bars are read by the signal.
        verdict = signal(bars[-12:])
        if verdict is not None:
            out.append((minute * 60, int(verdict.direction)))
    return out


def parity(database=HISTORY, year="2026"):
    """Rebuild the saved NIFTY E03.2 clocks from history rows on exposed dates."""
    import study604 as S
    saved = read(SAVED)["NIFTY"]["sessions"]
    days = [d for d in sorted(saved) if d.startswith(year)]
    signal = signal_function()
    rows, shifted_differs = [], 0
    for day in days:
        S.admitted("NIFTY", day)
        spot, future, front = day_rows(database, "NIFTY", day)
        expected = [tuple(x) for x in saved[day]["clocks"]["E03.2_RAW"]]
        got = e032_clocks(day, spot, future, signal)
        rows.append(dict(day=day, front_future=front, index_rows=len(spot), future_rows=len(future),
                         saved=len(expected), rebuilt=len(got), equal=got == expected))
        # Negative control: the same rows stamped one minute later must not give the same clocks.
        later = [(stamp_plus(s), *v) for s, *v in spot], [(stamp_plus(s), *v) for s, *v in future]
        shifted_differs += e032_clocks(day, *later, signal) != expected
    value = dict(family="EN635", test="E03.2 clocks from history rows", dates=len(rows),
                 dates_with_saved_cues=sum(r["saved"] > 0 for r in rows),
                 saved_cues=sum(r["saved"] for r in rows), equal_dates=sum(r["equal"] for r in rows),
                 negative_control_dates_that_changed=shifted_differs,
                 source=dict(database=str(database), signal_source=str(SIGNAL_SOURCE),
                             signal_ast=SIGNAL_AST, saved_clocks_sha256=digest(SAVED)), rows=rows)
    value["verdict"] = "PASS" if (value["dates"] >= 20 and value["equal_dates"] == value["dates"]
                                  and shifted_differs > 0) else "FAIL"
    return value


def stamp_plus(stamp):
    return (datetime.fromisoformat(stamp) + timedelta(minutes=1)).isoformat(sep=" ")


# ---------------------------------------------------------------- the registration
def registration():
    common = dict(
        counted_expiries="NIFTY and SENSEX expiry sessions dated after the registration commit date "
                         "(IST), until 2027-04-30",
        data=dict(quotes="that day's TR01 recorder export, made by the owner within 35 days",
                  minutes="Breeze one-minute index, front future and same-expiry options, 13:00 index "
                          "close rounded to the step, plus or minus 10 strikes; no one-second rows",
                  missing="a date without TR01 is NO_RECEIVED_QUOTES and is not scored"),
        account="isolated buys, one lot, dated lot size, engine fee function at dated rates; "
                "Rs 10,000 per-buy ceiling; no Rs 1,250 or Rs 2,500 ticket",
        buy=dict(decision="T = the cue's minute close", latency_seconds=3,
                 fill="first received packet with T+3 <= receipt time < T+60 whose best ask quantity is "
                      "at least one lot and best ask is at or below the ceiling; price = that ask",
                 ceiling="8% above the contract's signal-minute close (Breeze minute), floored to tick",
                 extra_ticks=0, unfilled="counted; adds nothing to any total"),
        standard_exit=dict(
            trigger="on each received packet after the fill, fee-net value at the best bid (quantity at "
                    "least one lot): stop at -35% of premium paid, target at +50%; time at fill+480 s; "
                    "flat request 15:12:00",
            sale="first received packet at or after trigger time + 3 s whose best bid quantity is at "
                 "least one lot, at that bid",
            last_sale="15:14:00; no sale by then is UNRESOLVED and counts as losing premium plus buy fee"),
        opposite="every arm also records the opposite buy under the same rules",
        pair="a cue where both the chosen and the opposite buy filled",
        random_control=dict(rule="EN615 random-time draw: random minute in the cue's half-hour, same "
                                 "moneyness, random side, fresh bar", replicates=20,
                            seed="integer YYYYMMDD of the expiry", applies_to=["S-A", "N-A", "N-C"],
                            use="reported only"),
        judging=dict(
            kill="STOP at once when an arm's cumulative isolated chosen net is at or below -Rs 10,000; "
                 "checked after each recorded expiry; never used to change a rule",
            review="first date with at least 20 recorded expiries and at least 30 pairs for the index "
                   "and arm, or 2027-04-30; nothing else is read before it",
            continue_needs="isolated chosen net > 0, and > 0 without its two best dates",
            insufficient="an arm without both 20 expiries and 30 pairs by 2027-04-30 is INSUFFICIENT: "
                         "reported, cannot CONTINUE, not judged on fewer dates (N-A and N-B are expected "
                         "to end this way)",
            meaning="CONTINUE means keep recording; it qualifies nothing and permits nothing live",
            exit_arms="S-C is also reported paired against S-A, and N-B against N-A, on identical buys",
            error_rate="a zero-edge arm shows net > 0 at review about one time in four and the kill "
                       "rarely fires; expected false CONTINUE 0.25 per eligible arm (at most 0.75 with "
                       "S-A, S-B and S-C all eligible); a real CROSS-sized edge shows net > 0 at 20 dates "
                       "about two times in three"))
    arms = [
        dict(arm="S-A", index="SENSEX", cue="CROSS13: cross608.events(tape, settings, spec, ceiling=None), "
             "approach_noise 0, premium_confirmation 2, 13:00 anchor, three strikes each way, decisions "
             "13:01-14:59", contract="the cue's strike and right", opposite="same strike, other right",
             exit="standard", eligibility="may CONTINUE only if EN625's registered primary is PASS "
             "(PLAN.md D6); otherwise CONTROL_ONLY"),
        dict(arm="S-B", index="SENSEX", cue="S-A's cues", contract="one strike in the money: CE at K-100 "
             "for an up cue, PE at K+100 for a down cue; ceiling from that contract's signal-minute close",
             opposite="the mirrored in-the-money option: PE at K+100 for an up cue, CE at K-100 for a down cue",
             exit="standard", eligibility="may CONTINUE only if EN625's primary is PASS and EN630 test (i) "
             "is neither REJECTED nor NOT_OPENED; otherwise CONTROL_ONLY"),
        dict(arm="S-C", index="SENSEX", cue="S-A's cues", contract="S-A's contract", opposite="same strike, "
             "other right", exit="by time only: sale decided at fill+900 s or 15:12:00, stop at -100% "
             "fee-net, no target; sale and last-sale rules as standard",
             eligibility="may CONTINUE only if EN625's primary is PASS and EN634's older-date 15-minute "
             "paired total is above zero; otherwise CONTROL_ONLY (a switch that passes about half the "
             "time with no effect; it is not evidence)"),
        dict(arm="N-A", index="NIFTY", cue="E03.2: forward628.e032_clocks on that day's index and front "
             "future minutes, decisions 13:00-14:59", contract="EN584 policy: the nearest out-of-the-money "
             "strike within 200 points of the latest completed index close, with a fresh bar with volume, "
             "side by cue direction", opposite="the same rule with the direction reversed", exit="standard",
             eligibility="reference arm; CONTROL_ONLY (E03.2's exposed money verdict failed)"),
        dict(arm="N-B", index="NIFTY", cue="N-A's cues", contract="N-A's contract", opposite="N-A's "
             "opposite", exit="by time only: sale decided at fill+1800 s or 15:12:00, stop at -100% "
             "fee-net, no target", eligibility="CONTROL_ONLY (C11: picked from a hindsight horizon table)"),
        dict(arm="N-C", index="NIFTY", cue="CROSS13 with the S-A settings on NIFTY, step 50 (EN618's rule)",
             contract="the cue's strike and right", opposite="same strike, other right", exit="standard",
             eligibility="EN628 control; CONTROL_ONLY (EN618 failed)"),
    ]
    later = dict(
        S_D="not registered: EN632 is NOT_OPENED", S_E="not registered: EN631 is NOT_OPENED",
        S_F_N_F="added only by the commit that freezes EN623, counting only later expiries",
        rule="a later arm counts only expiries dated after its own commit")
    return dict(family="EN628+EN635", status="REGISTERED_ZERO_OBSERVATIONS", common=common, arms=arms,
                later_arms=later)


def inputs():
    files = [HERE / "forward628.py", HERE / "common630.py", TEXT, HERE / "PLAN.md",
             HERE / "forward628-parity.json", SAVED, SIGNAL_SOURCE,
             SIM / "2026-11-29-expiry-en604" / "cross608.py",
             SIM / "2026-11-29-expiry-en604" / "money606.py",
             SIM / "2026-11-29-expiry-en584" / "benchmark.py",
             SIM / "2026-11-29-expiry-en615" / "score615.py",
             SIM / "2026-11-29-expiry-sensex-open" / "promptfill.py"]
    return files + list(GOVERNING)


def binding():
    return dict(registration(), files=hashes(inputs()), signal_ast=SIGNAL_AST)


if __name__ == "__main__":
    if sys.argv[1] == "parity":
        result = parity()
        write_new(HERE / sys.argv[2], result)
        print(result["verdict"], "dates", result["dates"], "equal", result["equal_dates"],
              "with cues", result["dates_with_saved_cues"], "saved cues", result["saved_cues"],
              "control changed on", result["negative_control_dates_that_changed"])
    elif sys.argv[1] == "freeze":
        if read(HERE / "forward628-parity.json")["verdict"] != "PASS":
            raise ValueError("The E03.2 parity test did not pass")
        write_new(REGISTRATION, binding())
        print("registration written")
    else:
        raise ValueError(sys.argv[1])
