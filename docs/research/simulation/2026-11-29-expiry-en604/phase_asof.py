"""EN605/607 vote availability, with the episode rule written again from the proposal text.

The 60-second bin builder and the E03.2 verdict are the EN597 ones. The episode
machine below does not call phase605.machine; its cues must equal EN605's saved
cues. No money.

    python -B phase_asof.py <new-receipt.json>
"""
from collections import Counter
from math import isfinite
import sys

import study604 as S
import clock597 as GRID
import phase605 as EN605

LIFE = 60


def votes_at(history, now):
    """Each phase's newest published verdict, if its bar ended at most 60 s before `now`."""
    newest = {}
    for at, phase, side, spot, end in history:
        if at <= now:
            newest[phase] = (side, end, at)
    return {p: v for p, v in newest.items() if now - v[1] <= LIFE}


def episodes(stream, minimum):
    """Walk publication times. Returns (cues, log of every episode's fate)."""
    cues, log = [], []
    live, armed, quiet = None, True, None
    published = []
    for row in stream:
        published.append(row)
        now = row[0]
        if now >= EN605.END:
            break
        if now < EN605.OPEN:
            continue
        if live and now >= live["start"] + LIFE:
            log.append(dict(live, fate="EMITTED" if live["cue"] else "EXPIRED_WITHOUT_INTENT"))
            live, armed = None, False
        current = votes_at(published, now)
        sides = {v[0] for v in current.values() if v[0] in (-1, 1)}
        if not sides:
            complete = len(current) == len(GRID.PHASES) and all(v[0] is not None for v in current.values())
            quiet = (now if quiet is None else quiet) if complete else None
            if quiet is not None and now - quiet >= LIFE:
                armed = True
            continue
        quiet = None
        side = max(sides)
        if len(sides) > 1 or (live and side != live["side"]):
            if live:
                log.append(dict(live, fate="CANCELLED_BY_OPPOSITE_VOTE"))
            live, armed = None, False
            continue
        if live is None:
            if not armed:
                continue
            live = dict(start=now, side=side, cue=False)
        voters = [dict(phase=p, feature_end=v[1], available=v[2]) for p, v in sorted(current.items()) if v[0] == side]
        if not live["cue"] and len(voters) >= minimum and row[3] is not None:
            live["cue"] = True
            cues.append(dict(clock=now, side=side, spot=row[3], episode_start=live["start"], voters=voters))
    if live:
        log.append(dict(live, fate="EMITTED" if live["cue"] else "OPEN_AT_WINDOW_END"))
    return cues, log


def source_rows(native, end):
    """Coverage and newest actual source second of the voting bin [end-60, end), per series."""
    out = {}
    for kind in ("index", "future"):
        seconds = [s for s in native[kind]["rows"] if end - LIFE <= s < end]
        out[kind + "_rows"] = len(seconds)
        out[kind + "_last_source_second"] = max(seconds, default=None)
    return out


def comparable(cues, mine):
    return [(c["clock"], c["side"], c["spot"], c["episode_start"],
             [v["phase"] for v in c["voters"]] if mine else c["phases"]) for c in cues]


def run():
    saved = S.read(S.HERE / "EN605-results.json")
    source = S.read(S.SIM / "2026-11-28-expiry-en564/roster.json")["source"]
    signal = S.C.pure_signal()[0]
    out, checked = {}, 0
    fates = {k: Counter() for k in (1, 2, 3)}
    for key, session in saved["sessions"].items():
        S.admitted(session["index"], session["day"])
        native = GRID.native_rows(source, session["index"], session["day"])
        stream = EN605.stream_of(native, signal, session["day"])
        if S.hash_json(stream) != session["stream_sha256"]:
            raise ValueError("Vote stream does not reproduce " + key)
        row = {}
        for minimum in (1, 2, 3):
            cues, log = episodes(stream, minimum)
            if comparable(cues, True) != comparable(session["profiles"][f"PHASE{minimum}"], False):
                raise ValueError(f"Second episode machine differs: {key} PHASE{minimum}")
            for cue in cues:
                if not all(v["available"] <= cue["clock"] and v["available"] == v["feature_end"] + 1
                           and cue["clock"] - v["feature_end"] <= LIFE for v in cue["voters"]):
                    raise ValueError("A vote was unavailable or stale " + key)
                for voter in cue["voters"]:
                    voter.update(source_rows(native, voter["feature_end"]))
                    if not voter["index_rows"] or not voter["future_rows"]:
                        raise ValueError("A vote rests on a bin with no source row " + key)
            fates[minimum].update(e["fate"] for e in log)
            row[f"PHASE{minimum}"] = cues
            checked += len(cues)
        out[key] = row
    voters = [v for row in out.values() for cues in row.values() for c in cues for v in c["voters"]]
    coverage = {name: dict(minimum_rows=min(v[name + "_rows"] for v in voters),
                           bins_below_60_rows=sum(v[name + "_rows"] < LIFE for v in voters),
                           oldest_last_row_seconds_before_bin_end=max(
                               v["feature_end"] - v[name + "_last_source_second"] for v in voters))
                for name in ("index", "future")}
    return dict(family="EN605", scope="Vote availability and second episode machine; no money",
                votes=len(voters), vote_bin_coverage=coverage,
                sessions=out, dates=len(out), cues_matched=checked,
                episode_fates={f"PHASE{k}": dict(v) for k, v in fates.items()},
                availability_lag_seconds=1, coverage_rule="As EN597: a bin exists with at least one native row; there is no per-bin minimum",
                limit="Observed one-second trade bins; not quote freshness or receipt times",
                source_counts_sha256=S.digest(S.HERE / "EN605-results.json"))


if __name__ == "__main__":
    value = run()
    S.result(S.HERE / sys.argv[1], value)
    print("dates", value["dates"], "cues matched", value["cues_matched"], value["episode_fates"])
    print("votes", value["votes"], value["vote_bin_coverage"])
