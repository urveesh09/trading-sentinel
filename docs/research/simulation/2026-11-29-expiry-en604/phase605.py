"""Causal fixed-life phase episodes. No future episode memberships enter a cue."""
from collections import Counter
import sys
import study604 as S
import clock597 as OLD

OPEN, END = 780*60, 900*60


def machine(stream, minimum=1, stop=END):
    """stream rows: (availability, phase, direction or None, known spot, feature end)."""
    latest, episode, quiet_since = {}, None, None
    ready = True
    out = []
    for at, phase, side, spot, feature_end in stream:
        if at >= stop:
            break
        latest[phase] = (side, feature_end)
        if not OPEN <= at < END:
            continue
        if episode is not None and at >= episode["until"]:
            episode = None
            ready = False
        current = {p: d for p,(d,e) in latest.items() if 0 <= at-1-e < 60}
        directions = {d for d in current.values() if d in (-1, 1)}
        known = len(current) == 6 and all(d is not None for d in current.values())
        if not directions:
            if known:
                quiet_since = at if quiet_since is None else quiet_since
                if at-quiet_since >= 60:
                    ready = True
            else:
                quiet_since = None
            continue
        quiet_since = None
        if len(directions) > 1:
            episode = None
            ready = False
            continue
        d = next(iter(directions))
        if episode is None and ready:
            episode = dict(start=at, until=at+60, side=d, emitted=False)
        if episode is None:
            continue
        if d != episode["side"]:
            episode = None
            ready = False
            continue
        voters = sorted(p for p,s in current.items() if s == d)
        if not episode["emitted"] and len(voters) >= minimum and spot is not None:
            out.append(dict(clock=at, end=feature_end, side=d, spot=spot, phases=voters,
                            episode_start=episode["start"], episode_end=episode["until"]))
            episode["emitted"] = True
    return out


def stream_of(native, signal, day, through=END):
    events = []
    for phase in OLD.PHASES:
        ends, bars, _, _ = OLD.history(day, native, phase)
        for i, end in enumerate(ends):
            if end+1 >= through:
                continue
            reason, reading = S.C.verdict(signal, bars, i)
            side = reading.direction if reading else (None if reason in S.C.VALIDITY else 0)
            spot = bars[i]["s"][3]
            if not __import__("math").isfinite(spot):
                spot = None
            events.append((end+1, phase, side, spot, end))
    return sorted(events)


def count():
    parity = S.read(S.PRE / "EN597-parity.json")
    source = S.read(S.SIM / "2026-11-28-expiry-en564/roster.json")["source"]
    signal = S.C.pure_signal()[0]
    sessions = {}
    for key, row in parity["dates"].items():
        if not row["admitted"]:
            continue
        index, day = key.split("-", 1)
        S.admitted(index, day)
        native = OLD.native_rows(source, index, day)
        stream = stream_of(native, signal, day)
        profiles = {f"PHASE{k}":machine(stream, k) for k in (1,2,3)}
        # phase0 control uses the SAME causal episode engine, suppressing other
        # phases as valid non-signals rather than selecting a profitable grid.
        zero = [(t,p,d if p==0 or d is None else 0,s,e) for t,p,d,s,e in stream]
        profiles["PHASE0"] = machine(zero, 1)
        sessions[key] = dict(index=index, day=day, profiles=profiles,
                             stream_sha256=S.hash_json(stream), source_rows={k:len(v["rows"]) for k,v in native.items()})
        # Prefix checks use raw rows truncated strictly BEFORE the observation
        # deadline, not slices of a completed future cluster table.
        for cutoff in (OPEN+601, OPEN+2401, END-599):
            prefix = {k:dict(v, rows={s:r for s,r in v["rows"].items() if s < cutoff-1})
                      for k,v in native.items()}
            earlier = stream_of(prefix, signal, day, cutoff)
            for k in (1,2,3):
                mine = machine(earlier, k, cutoff)
                full = [e for e in profiles[f"PHASE{k}"] if e["clock"] < cutoff]
                if mine != full:
                    raise ValueError(f"Raw-prefix decision mismatch: {key} {cutoff} {k}")
        print("phase counts", key, {p:len(e) for p,e in profiles.items()}, flush=True)
    support = {}
    for index in S.scopes():
        rows = [r for r in sessions.values() if r["index"] == index]
        support[index] = {p:dict(episodes=sum(len(r["profiles"][p]) for r in rows),
                                       dates=sum(bool(r["profiles"][p]) for r in rows))
                          for p in ("PHASE0","PHASE1","PHASE2","PHASE3")}
    return dict(family="EN605", money_scored=False, sessions=sessions, support=support,
                source=S.digest(__import__("pathlib").Path(source)),
                prefix_checks=len(sessions)*3*3, window=[OPEN, END], available_lag_seconds=1,
                default_parent_unchanged=True, lane="Native underlying cue counts only")


if __name__ == "__main__":
    result = count()
    S.result(S.HERE / sys.argv[1], result)
    print("EN605", result["support"], flush=True)
