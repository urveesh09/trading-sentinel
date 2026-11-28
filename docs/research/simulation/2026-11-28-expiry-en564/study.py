"""Counts, committed case freeze and shared-engine replay for the reviewed S studies."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from pathlib import Path
import platform

import numpy as np

from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules, price_proxy, simulate
from docs.research.simulation.expiry_replay.bars import BarTape, BarView
from docs.research.simulation.expiry_replay.engine import Settings, reserve
from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new

from price_events import Changes, match
from retest import AFTERNOON, END, WINDOWS, Retest
from roster import HERE, LOCAL, eligible

STUDIES = {
    "F": {"EN565": ("return", "first", "opposite"),
          "EN566": ("rolling",), "EN567": ("ACCEPTED", "NOT_ACCEPTED_COMPLETE")},
    "G": {"EN568": ("trend", "nontrend"), "EN569": ("failure_same", "failure_opposite"),
          "EN570": ("out", "in")},
    "H": {"EN572": ("change", "change_opposite"), "EN573": ("morning", "midday", "all-day")},
}
SCENARIOS = {f"{delay:g}s/{ticks}tick/{extra}paise": (delay, ticks, extra)
             for delay in (.25, 3.) for ticks, extra in ((1, 0), (3, 0), (1, 500))}
ARM_WINDOW = {name: name for name in ("morning", "midday", "all-day")}
ARM_SOURCE = dict(rolling="rolling", morning="morning", midday="midday", **{"all-day":"all-day"})
R2 = HERE.parent/"2026-11-28-expiry-en564-plan"
ENGINE = HERE.parent/"expiry_replay"


def poll(tape, source, first=34200, last=END):
    for t in range(first, last):
        source(BarView(tape, t, 1, True))
    return source


def observations(tape, row, mode, batch, arms, *, alias=False):
    results, episodes = {}, {}
    wanted = set(arms) | {"return"}
    suffix = ARM_SOURCE.get
    for name in {"afternoon", *(suffix(arm, "afternoon") for arm in wanted)}:
        window = "afternoon" if name == "rolling" else name
        start, end = WINDOWS[window]
        source = poll(tape, Retest(mode, tape.spec.tariff, row["step"], start=start, end=end,
                                   refresh=10 if name=="rolling" else 60), start, end)
        eps = {e["clock"]:e["episode"] for e in source.events if e["rule"]=="episode"}
        episodes[name] = eps
        for arm in wanted:
            if suffix(arm, "afternoon") != name:
                continue
            label = "return" if arm in ARM_SOURCE else arm
            results[arm] = [e | dict(cohort=eps[e["intent"].anchor]["setup"]["menu"])
                            for e in source.events if e["rule"] == label]
    alias_summary = None
    if batch == "H" and wanted & {"change", "change_opposite"}:
        native = poll(tape, Changes(mode, tape.spec.tariff, row["step"]), 46141).events
        for arm in wanted & {"change", "change_opposite"}:
            results[arm] = [e["cues"][arm] | dict(cohort=e["menu"]) for e in native if arm in e["cues"]]
        if alias:
            shadow = poll(tape, Changes(mode, tape.spec.tariff, row["step"], width=60), 46141).events
            alias_summary = match(native, shadow)
            alias_summary.update(native_events=[event_fields(x) for x in native],
                                 minute_events=[event_fields(x) for x in shadow])
    return results, episodes, alias_summary


def event_fields(event):
    return {k: event[k] for k in ("clock", "direction", "delta", "extreme")} | {
        "cues": {k: [v["intent"].token, v["intent"].limit, v["execution_fresh"]]
                 for k, v in event["cues"].items()}}


def prospective_count(tape, cue, delay):
    intent, t = cue["intent"], cue["clock"]
    arrival = t + delay
    end = min(arrival+2, intent.entry_deadline)
    return (cue["execution_fresh"] and arrival <= end and t < intent.entry_deadline
            and reserve(1, intent.limit, tape.spec.tariff) + tape.spec.tariff.fixed <= 1_000_000
            and any(bar.start > t for _, bar in tape.openings(intent.token, arrival, end)))


def common_arrival(tape,a,b):
    return any(prospective_count(tape,a,d) and prospective_count(tape,b,d) for d in (.25,3.))


def action_id(cue):
    i = cue["intent"]
    return cue["clock"], i.token, i.limit, i.entry_deadline


def window_usable(record, mode, arm):
    window = ARM_WINDOW.get(arm, "afternoon")
    windows = ("morning", "midday", "afternoon") if window == "all-day" else (window,)
    return any(record["windows"][name][mode].get("right", 0) for name in windows)


def count(batch):
    cov = read(HERE/"coverage.json")
    requested = tuple(a for variants in STUDIES[batch].values() for a in variants)
    counted, aliases = {}, {}
    common_ref = read(HERE/"counts-F.json")["support"] if batch == "H" else None
    direction_pair = {"G": ("failure_same", "failure_opposite"),
                      "H": ("change", "change_opposite")}.get(batch)
    for key, row, spec in eligible():
        saved = cov["sessions"][key]
        mode = cov["selected_mode"][row["index"]]
        if saved["status"]!="OBSERVED" or mode is None:
            continue
        arms = [a for a in requested if window_usable(saved, mode, a)]
        if not arms:
            continue
        tape = BarTape(spec)
        cues, episodes, alias = observations(tape, row, mode, batch, arms, alias=True)
        if alias is not None:
            aliases[key] = alias
        daily = {}
        base = {action_id(c) for c in cues["return"]}
        base_viable = {action_id(c) for c in cues["return"]
                       if any(prospective_count(tape, c, d) for d in (.25, 3.))}
        for arm in arms:
            items = cues.get(arm, ())
            viable = [c for c in items if any(prospective_count(tape, c, d) for d in (.25, 3.))]
            if arm in ("out", "in"):
                by_episode = {c["intent"].anchor:c for c in cues["return"]}
                viable = [c for c in viable if c["intent"].anchor in by_episode
                          and c["intent"].token != by_episode[c["intent"].anchor]["intent"].token
                          and common_arrival(tape,c,by_episode[c["intent"].anchor])]
            available = {action_id(c) for c in items}
            daily[arm] = dict(raw=len(items), fresh=sum(c["execution_fresh"] for c in items),
                possible=len(viable), ordinary=sum(prospective_count(tape, c, .25) for c in items),
                adverse=sum(prospective_count(tape, c, 3.) for c in items),
                changed=len(available ^ base),
                changed_actionable=len({action_id(c) for c in viable} - base_viable),
                near=sum(c["cohort"]["near"] for c in viable),
                same_strike=sum(c["cohort"]["same_strike"] for c in viable),
                missing_open_evidence=len(items)-len(viable))
        if direction_pair is not None and all(arm in daily for arm in direction_pair):
            left, right = direction_pair
            reference = {(x["clock"],x["intent"].anchor):x for x in cues[left]}
            paired = sum((c["clock"],c["intent"].anchor) in reference and
                         common_arrival(tape,c,reference[c["clock"],c["intent"].anchor]) for c in cues[right])
            for arm in direction_pair:
                daily[arm]["paired_possible"] = paired
        base_episodes = episodes["afternoon"]
        if batch == "F":
            for arm in ("ACCEPTED", "NOT_ACCEPTED_COMPLETE", "return", "opposite", "first"):
                if arm in daily:
                    daily[arm]["returns_with_gap"] = sum(e.get("acceptance")=="UNDETERMINED_GAP"
                                                        for e in base_episodes.values())
            if "rolling" in daily:
                def related(e, b):
                    return (e["side"]==b["side"] and e["break"]<=b.get("return",b["expiry"])
                            and b["break"]<=e.get("return",e["expiry"]))
                running = episodes["rolling"].values()
                daily["rolling"]["new_excursions"] = sum(
                    "return" in e and not any(related(e,b) for b in base_episodes.values()) for e in running)
        counted[key] = daily
    summary, cases = {}, {}
    for index in ("NIFTY", "SENSEX"):
        selected = {k: obj for k,obj in counted.items() if k.startswith(index+"-")}
        index_aliases = [obj for k,obj in aliases.items() if k.startswith(index+"-")]
        exact, union = (sum(x[k] for x in index_aliases) for k in ("exact","union"))
        is_alias = bool(union and exact/union>=.90 and all(x["first_six_equal"] for x in index_aliases))
        summary[index] = {}
        for arm in requested:
            relevant = {d: a[arm] for d,a in selected.items() if arm in a}
            dates = [d for d,r in relevant.items() if r["possible"]]
            entries = sum(relevant[d]["possible"] for d in dates)
            # In the route census only days with an actionable route difference
            # belong to the potential dense-date support cohort.
            if arm in ("out","in"):
                pool = dates
            else:
                pool = sorted(relevant)
            changed = sum(r["changed"] for r in relevant.values())
            phase = "DATA_BLOCKED" if not relevant else "UNDERPOWERED"
            if arm in ("out","in") and (len(dates) < 3 or entries < 10):
                phase = "DATA_BLOCKED"
            if len(dates) >= 3 and entries >= 10 and (changed or arm == "return"):
                phase = "READY"
            if direction_pair is not None and arm in direction_pair:
                paired_dates = sum(x.get("paired_possible",0) > 0 for x in relevant.values())
                paired_count = sum(x.get("paired_possible",0) for x in relevant.values())
                if phase == "READY" and (paired_dates<3 or paired_count<10):
                    phase = "CONTROL_UNDERPOWERED"
            if arm == "rolling":
                distinct = [r for r in relevant.values() if r["changed_actionable"]]
                enough_changes = len(distinct)>=3 and sum(r["changed_actionable"] for r in distinct)>=10
                if not enough_changes or not any(r.get("new_excursions", 0) for r in relevant.values()):
                    phase = "UNDERPOWERED" if relevant else "DATA_BLOCKED"
            if batch == "H" and arm in ARM_WINDOW and phase == "READY":
                if common_ref[index]["return"]["stage"] != "READY":
                    phase = "CONTROL_UNDERPOWERED"
            if arm.startswith("change") and is_alias:
                phase = "ALIAS"
            summary[index][arm] = dict(stage=phase, actionable_dates=len(dates),
                                      episodes=entries, covered_dates=len(relevant), changed=changed,
                                      changed_actionable=sum(r["changed_actionable"] for r in relevant.values()),
                                      new_excursions=sum(x.get("new_excursions",0) for x in relevant.values()))
            if direction_pair is not None and arm in direction_pair:
                summary[index][arm].update(paired_dates=paired_dates, paired_episodes=paired_count)
            if phase == "READY":
                for key in pool:
                    cases.setdefault(key, []).append(arm)
        if batch == "F" and summary[index]["return"]["stage"] != "READY":
            # The previously unpriced canonical S reference is also subject
            # to the registered gate. These families require that comparison.
            for arm, item in summary[index].items():
                if item["stage"] == "READY":
                    item["stage"] = "CONTROL_UNDERPOWERED"
            cases = {k:v for k,v in cases.items() if not k.startswith(index+"-")}
    return dict(batch=batch, daily=counted, support=summary, cases=cases, alias=aliases)


def seal(batch):
    names = ["session-index.json", "roster.json", "coverage.json", f"counts-{batch}.json",
             "retest.py", "price_events.py", "study.py", "roster.py", "census.py", "PLAN.md",
             "CLOCK_MATCH.md"]
    if batch == "H":
        names.extend(("counts-F.json", "freeze-F.json"))
    files = [HERE/f for f in names]
    files.extend(R2/f for f in ("PROPOSAL-R2.md", "REVIEW_RESOLUTION.md", "claude-review-r2.json"))
    files.extend(p for p in ENGINE.glob("*.py") if not p.name.startswith("test_"))
    return dict(batch=batch, python=platform.python_version(), numpy=np.__version__,
                files={p.relative_to(HERE.parent).as_posix():digest(p) for p in files},
                scenarios=SCENARIOS, commitment="No parameters or exclusions selected from profits")


def phase_marks(tape, result, rules):
    """Observed net liquidation marks; no mark is invented for stale seconds."""
    peak, drawdown, known, missing = result["opening"], 0, 0, 0
    sales = {x["key"]:x for x in result["orders"] if x["side"]=="SELL"}
    fee, tick = tape.spec.tariff, tape.spec.tick_paise
    for order in (x for x in result["orders"] if x["side"]=="BUY"):
        sale = sales.get(order["key"])
        last = tape.spec.calendar.last_sale if sale is None else int(sale["proxy_open"])
        for t in range(int(order["proxy_open"])+1, last+1):
            bar = BarView(tape,t,1,True).latest(order["token"],1)
            if bar is None or bar.end != t-1 or bar.start < order["proxy_open"]:
                missing += 1
                continue
            gross = price_proxy(bar.close, tick, rules.slippage_ticks, False)*order["units"]
            if gross <= 0:
                missing += 1
                continue
            known += 1
            equity = order["cash"]+gross-fee.all(gross,False)
            peak = max(peak,equity)
            drawdown = max(drawdown,peak-equity)
        if sale is not None:
            peak = max(peak,sale["cash"])
            drawdown = max(drawdown,peak-sale["cash"])
    return dict(drawdown=drawdown, observed_marks=known, stale_or_unusable_marks=missing)


def book(tape, cues, delay, ticks):
    settings, rules = Settings(delay), BarRules(1,ticks)
    source = {e["clock"]:e for e in cues}
    if len(source) != len(cues):
        raise ValueError("Source emitted multiple actions at one clock")
    def enter(view):
        now = source.get(view.clock)
        return now["intent"] if now else None
    result = simulate(tape, settings, rules, enter, period=1)
    audit_bars(tape,settings,rules,result)
    cohort = {}
    for e in cues:
        t, intent = e["clock"], e["intent"]
        spot = BarView(tape,t,1,True).latest(tape.spot,1)
        end = BarView(tape,t+480,1,True).latest(tape.spot,1)
        signed = (intent.direction*(end.close-spot.close)
                  if end is not None and end.end == t+479 and spot is not None else None)
        chosen_meta = tape.meta[intent.token]
        cohort[t] = dict(selection_spot=e["cohort"]["spot"], increment=e["cohort"]["increment"],
                         distance=e["cohort"]["signed_distance"], chosen_strike=chosen_meta["strike"],
                         sides=e["cohort"]["chosen"], candidate_counts=e["cohort"]["candidate_counts"],
                         same_strike=e["cohort"]["same_strike"], near=e["cohort"]["near"],
                         index_480s=signed, anchor=intent.anchor)
    return result | phase_marks(tape,result,rules) | dict(fidelity=tape.fidelity, cohort=cohort)


def execute(batch):
    freeze_path = HERE/f"freeze-{batch}.json"
    committed(freeze_path)
    if read(freeze_path) != read_verified_seal(batch):
        raise ValueError("Frozen source, registration, count and runtime differ")
    cases = read(HERE/f"counts-{batch}.json")["cases"]
    cov = read(HERE/"coverage.json")
    target = LOCAL/f"books-{batch}"
    target.mkdir(exist_ok=True)
    for key,row,spec in eligible():
        if key not in cases:
            continue
        path = target/f"{key}.json"
        books = {}
        if path.exists():
            saved = read(path)
            if saved["freeze"] != digest(freeze_path):
                raise ValueError("Partial restart used another freeze")
            continue
        tape = BarTape(spec)
        mode = cov["selected_mode"][row["index"]]
        for extra in (0,500):
            tape.spec = replace(spec,tariff=replace(spec.tariff,fixed=spec.tariff.fixed+extra))
            signals, _, _ = observations(tape,row,mode,batch,cases[key])
            for name,(delay,ticks,fee) in SCENARIOS.items():
                if fee!=extra:
                    continue
                for arm in cases[key]:
                    books[f"{arm}|{name}"] = book(tape,signals[arm],delay,ticks)
        write_new(path,dict(freeze=digest(freeze_path),session=key,books=books))
    print(batch, "completed", len(cases), "dated ledger files")


def read_verified_seal(batch):
    import json
    return json.loads(json.dumps(seal(batch)))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=("count","freeze","score"))
    parser.add_argument("batch",choices=sorted(STUDIES))
    a = parser.parse_args()
    if a.stage=="count":
        data = count(a.batch)
        write_new(HERE/f"counts-{a.batch}.json",data)
        print(a.batch, data["support"])
    elif a.stage=="freeze":
        write_new(HERE/f"freeze-{a.batch}.json",seal(a.batch))
    else:
        execute(a.batch)
