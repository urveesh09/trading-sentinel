"""CROSS causality, original-rule parity and profile order. Cues only; no money."""
from contextlib import closing
import inspect
import sqlite3
import sys

import numpy as np

import study604 as S
import cross608 as X

KEYS = ("clock", "side", "strike", "right", "mark", "symbol", "source_index", "spot")
FIXED = (13 * 3600 + 1800, 14 * 3600, 14 * 3600 + 1800, 15 * 3600)


def plain(events):
    return [tuple(e[k] for k in KEYS) for e in events]


def truncated(day, cut):
    """Rebuild one admitted SENSEX tape from raw rows whose bar started before `cut`."""
    import data13
    import data15
    S.admitted("SENSEX", day)
    D4 = S.M.D4
    S.M.checked(D4.EXPORT, S.M.inputs()[D4.EXPORT])
    stamp = f"{day} {cut // 3600:02d}:{cut % 3600 // 60:02d}:00"
    with closing(sqlite3.connect(D4.EXPORT.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        # A temp view shadows main.candles for the unchanged builder query.
        conn.execute("CREATE TEMP VIEW candles AS SELECT * FROM main.candles WHERE underlying='SENSEX' "
                     f"AND datetime>='{day} 09:15:00' AND datetime<'{stamp}'")
        tape = D4.build(conn, "SENSEX", day, D4._D())
    data15.attach(tape)
    tape.sig11 = {"B1": np.zeros(tape.n, dtype=np.int8)}
    data13.attach(tape)
    hidden = np.asarray(tape.minute) * 60 > cut
    if np.isfinite(tape.x[hidden]).any() or np.isfinite(tape.f[hidden]).any() or np.isfinite(tape.q[hidden]).any():
        raise AssertionError("Truncated tape still holds later bars")
    return tape


def specs():
    """The fee-0 and fee-500 profiles exactly as cross608.count dates them."""
    from copy import copy
    out = {}
    for tape, spec, _ in S.M.panels("SENSEX"):
        out[tape.day] = {}
        for fee in (0, 500):
            dated = copy(spec)
            object.__setattr__(dated, "order", spec.order + fee / 100)
            out[tape.day][str(fee)] = dated
    return out


def original_parity():
    """Run the untouched original rule and an uncapped copy that differs by one condition."""
    import intent44 as I
    import policies14
    import policies15
    source = inspect.getsource(policies14.crossing)
    cap = "L4.reserve(sp,ask,1)>1250 or "
    if source.count(cap) != 1:
        raise AssertionError("Original cap text changed")
    scope = dict(vars(policies14))
    exec(source.replace(cap, ""), scope)
    uncapped = scope["crossing"]
    cfg = I.parent.config("LEASE", type("T", (), {"und": "SENSEX"})())
    saved = S.read(S.HERE / "EN608-counts.json")["sessions"]
    rows = dict(dates=0, capped_cues=0, uncapped_cues=0, order_checks=0)
    for tape, spec, _ in S.M.panels("SENSEX"):
        base = policies15.base(cfg, tape)
        oldspec = S.M.data8.L7.L4.spec_of(tape)
        for name, rule, ceiling in (("capped_cues", policies14.crossing, 1250), ("uncapped_cues", uncapped, None)):
            tape.cache14 = {}
            direction, meta = rule(tape, base)
            theirs = [(int(i), int(direction[i]), tape.symbols[meta[int(i)]["forced_j14"]])
                      for i in np.flatnonzero(direction)]
            mine = [(e["source_index"], e["side"], e["symbol"])
                    for e in X.events(tape, base.settings, oldspec, ceiling)]
            if theirs != mine:
                raise AssertionError(f"Original-rule parity failed: {tape.day} {name}")
            rows[name] += len(mine)
        tape.cache14 = {}
        # New/old/new here; cross608.count already ran old/new/old.
        first = X.events(tape, base.settings, oldspec, None)
        capped = X.events(tape, base.settings, oldspec, 1250)
        if X.events(tape, base.settings, oldspec, None) != first:
            raise AssertionError("Profile order changed the uncapped cues " + tape.day)
        stored = saved["SENSEX-" + tape.day]["profiles_by_fee"]["0"]
        if plain(first) != plain(stored["CROSS_OPEN"]) or plain(capped) != plain(stored["CROSS1250"]):
            raise AssertionError("Saved cue counts do not reproduce " + tape.day)
        rows["order_checks"] += 1
        rows["dates"] += 1
    return rows


def prefix():
    saved = S.read(S.HERE / "EN608-counts.json")["sessions"]
    dated = specs()
    totals = dict(dates=0, cutoffs=0, comparisons=0, cues_confirmed_at_own_clock=0,
                  hidden_bar_controls=0, mismatches=[])
    for key, session in saved.items():
        day = session["day"]
        settings = session["source_settings"]
        own = sorted({e["clock"] for fee in ("0", "500") for p in session["profiles_by_fee"][fee].values() for e in p})
        for cut in sorted(set(own) | set(FIXED)):
            tape = truncated(day, cut)
            totals["cutoffs"] += 1
            for fee, spec in dated[day].items():
                for profile, ceiling in (("CROSS1250", 1250), ("CROSS_OPEN", None)):
                    expected = [e for e in session["profiles_by_fee"][fee][profile] if e["clock"] <= cut]
                    got = [e for e in X.events(tape, settings, spec, ceiling) if e["clock"] <= cut]
                    totals["comparisons"] += 1
                    if plain(got) != plain(expected):
                        totals["mismatches"].append([day, cut, fee, profile])
                    totals["cues_confirmed_at_own_clock"] += sum(e["clock"] == cut for e in got)
        # Control: hide the cue's own completed bar. The cue must disappear.
        for event in session["profiles_by_fee"]["0"]["CROSS_OPEN"]:
            tape = truncated(day, event["clock"] - 60)
            got = X.events(tape, settings, dated[day]["0"], None)
            totals["hidden_bar_controls"] += 1
            if any(e["clock"] >= event["clock"] for e in got):
                totals["mismatches"].append([day, event["clock"], "control", "CUE_WITHOUT_ITS_BAR"])
        totals["dates"] += 1
        if totals["dates"] % 10 == 0:
            print("prefix dates", totals["dates"], "cutoffs", totals["cutoffs"], flush=True)
    return totals


def run():
    parity = original_parity()
    causal = prefix()
    if causal["mismatches"]:
        raise AssertionError("CROSS prefix mismatch: " + str(causal["mismatches"][:5]))
    expected = sum(len(s["profiles_by_fee"][fee][p]) for s in S.read(S.HERE / "EN608-counts.json")["sessions"].values()
                   for fee in ("0", "500") for p in ("CROSS1250", "CROSS_OPEN"))
    if causal["cues_confirmed_at_own_clock"] != expected:
        raise AssertionError("Not every saved cue was confirmed at its own clock")
    return dict(family="EN608", check="CROSS raw-prefix causality, original-rule parity, profile order",
                money_scored=False, original_parity=parity, raw_prefix=causal, saved_cues_by_fee_and_profile=expected,
                count_sha256=S.digest(S.HERE / "EN608-counts.json"),
                limit="Same data source and builder; proves no later row is used, not that bars were received on time")


if __name__ == "__main__":
    value = run()
    S.result(S.HERE / sys.argv[1], value)
    print("CROSS checks PASS", value["original_parity"],
          {k: v for k, v in value["raw_prefix"].items() if k != "mismatches"})
