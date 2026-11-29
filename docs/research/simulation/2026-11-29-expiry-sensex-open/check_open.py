"""Rebuild all 63 exposed SENSEX dates: the no-limit source against EN608's frozen cues.

Signals only, nothing priced. Usage (Dev root): python <this file>
"""
from inspect import signature
import cross_open as O

S = O.cross608.S
import intent44 as I
import policies15


def main():
    frozen = S.read(O.STUDY / "EN608-counts.json")["sessions"]
    config = I.parent.config("LEASE", type("T", (), {"und": "SENSEX"})())
    cues = dates = old = added = seen = 0
    for tape, _, _ in S.M.panels("SENSEX"):
        base = policies15.base(config, tape)
        spec = S.M.data8.L7.L4.spec_of(tape)
        new = O.events(tape, base.settings, spec)
        saved = frozen["SENSEX-" + tape.day]["profiles_by_fee"]["0"]
        assert new == saved["CROSS_OPEN"], tape.day
        # Removing the limit may only add cues, never move or drop an old one.
        assert all(e in new for e in saved["CROSS1250"]), tape.day
        cues += len(new); dates += bool(new); old += len(saved["CROSS1250"])
        added += len(new) - len(saved["CROSS1250"]); seen += 1
    assert (seen, cues, dates, old, added) == (63, 121, 57, 7, 114), (seen, cues, dates, old, added)
    assert "ceiling" not in signature(O.events).parameters
    try:
        O.events(type("T", (), {"und": "NIFTY"})(), None, None)
    except ValueError:
        pass
    else:
        raise AssertionError("NIFTY must be refused")
    print(dict(dates=seen, cues=cues, cue_dates=dates, old_cues_kept=old, added=added))


if __name__ == "__main__":
    main()
