"""EN605: a raw-row prefix check at every cue's own clock, with a hidden-bar control. No money.

EN605-results.json checked three fixed cutoffs per date and threshold; 87 of those
117 expected no cue and five cues were never inside a checked prefix.

    python -B check_phase.py <new-receipt.json>
"""
import sys

import study604 as S
import clock597 as GRID
import phase605 as P


def cut_rows(native, before):
    return {k: dict(v, rows={s: r for s, r in v["rows"].items() if s < before}) for k, v in native.items()}


def run():
    saved = S.read(S.HERE / "EN605-results.json")
    source = S.read(S.SIM / "2026-11-28-expiry-en564/roster.json")["source"]
    signal = S.C.pure_signal()[0]
    confirmed = controls = 0
    for key, session in saved["sessions"].items():
        S.admitted(session["index"], session["day"])
        native = GRID.native_rows(source, session["index"], session["day"])
        for minimum in (1, 2, 3):
            cues = session["profiles"][f"PHASE{minimum}"]
            for cue in cues:
                now = cue["clock"]
                # The same raw cut EN605 used, placed at this cue: nothing from `now` onward.
                prefix = P.stream_of(cut_rows(native, now), signal, session["day"], now + 1)
                got = P.machine(prefix, minimum, now + 1)
                if got != [c for c in cues if c["clock"] <= now]:
                    raise ValueError(f"Cue not reproduced from its own prefix: {key} {minimum} {now}")
                confirmed += 1
                # Control: drop the newest voting bar entirely. The cue at this clock must go.
                hidden = P.stream_of(cut_rows(native, cue["end"] - 60), signal, session["day"], now + 1)
                if any(c["clock"] == now for c in P.machine(hidden, minimum, now + 1)):
                    raise ValueError(f"Cue survived without its newest bar: {key} {minimum} {now}")
                controls += 1
    expected = sum(len(s["profiles"][f"PHASE{k}"]) for s in saved["sessions"].values() for k in (1, 2, 3))
    if confirmed != expected:
        raise ValueError("Not every cue was checked")
    return dict(family="EN605", scope="Per-cue raw-row prefix and hidden-bar control", cues=expected,
                confirmed_from_own_prefix=confirmed, hidden_newest_bar_controls=controls, money_scored=False,
                source_counts_sha256=S.digest(S.HERE / "EN605-results.json"))


if __name__ == "__main__":
    value = run()
    S.result(S.HERE / sys.argv[1], value)
    print("per-cue prefix", value["confirmed_from_own_prefix"], "of", value["cues"],
          "controls", value["hidden_newest_bar_controls"])
