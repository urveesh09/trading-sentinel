"""EN600 expression audit, EN601 paid ledger of the added entries and EN602's gate. No new price.

    python -B later594.py <new-output-folder>
"""
from collections import Counter
from math import floor
from pathlib import Path
import sys

import common594 as C
import benchmark as B
import entries594 as E
from docs.research.simulation.expiry_replay.bars import BarTape, BarView
from docs.research.simulation.expiry_replay.engine import reserve

STEP = {"NIFTY": 50, "SENSEX": 100}
LEGACY = 250_000                                    # Rs 2,500, the old ticket allowance


def candidates(view, side, strikes):
    """Fresh traded options of one side at the given strikes, with EN584's 8% ceiling."""
    kind = "CE" if side == 1 else "PE"
    found = {}
    for token, meta in view.options.items():
        if meta["type"] != kind or meta["strike"] not in strikes:
            continue
        bar = view.latest(token)
        if bar is None or bar.end != view.clock or bar.volume is None or bar.volume <= 0:
            continue
        found[meta["strike"]] = floor(bar.close * 108 / view.tick + 1e-8) * view.tick
    return found


def diagnose(tape, minute, side):
    """Why one cue has or has not an eligible contract in EN584's expression."""
    clock = minute * 60
    view = BarView(tape, clock, 60, True)
    spot = view.latest(view.spot)
    if spot is None or spot.end != clock:
        return dict(state="NO_INDEX_BAR")
    if not any((bar := view.latest(t)) is not None and bar.end == clock for t in view.options):
        return dict(state="NO_OPTION_DATA_AT_CLOCK")
    tariff, reach = tape.spec.tariff, E.REACH[tape.spec.underlying]
    full = B.choose(view, "audit", side, E.ALLOWANCE, tariff, reach)
    old = B.choose(view, "audit", side, LEGACY, tariff, reach)
    if full is not None:
        return dict(state="EXPRESSED", refused_at_legacy_2500=old is None)
    kind = "CE" if side == 1 else "PE"
    domain = {m["strike"] for m in view.options.values()
              if m["type"] == kind and 0 < side * (m["strike"] - spot.close) <= reach}
    inside = candidates(view, side, domain)
    state = ("NO_FRESH_OPTION_WITHIN_REACH" if not inside else
             "EVERY_OPTION_WITHIN_REACH_UNAFFORDABLE" if all(
                 limit <= 0 or reserve(1, limit, tariff) > E.ALLOWANCE for limit in inside.values())
             else "UNEXPLAINED")
    step = STEP[tape.spec.underlying]
    atm = round(spot.close / step) * step
    counterfactual = candidates(view, side, {atm, atm - side * step})
    usable = {name: bool(strike in counterfactual and counterfactual[strike] > 0
                         and reserve(1, counterfactual[strike], tariff) <= E.ALLOWANCE)
              for name, strike in (("atm", atm), ("itm1", atm - side * step))}
    return dict(state=state, atm_or_itm1_observed_and_affordable=any(usable.values()), **usable)


def en600(counts):
    receipt = C.read(C.EN584 / "benchmark-counts.json")
    sources = {"E03.2": lambda i, d, v: [(c // 60, s) for c, s in receipt[i]["sessions"][d]["clocks"]["E03.2_RAW"]],
               "EN598_MORNING_added": lambda i, d, v: v["raw"]["EN598_MORNING"],
               "EN599_GRACE3_added": lambda i, d, v: v["raw"]["EN599_GRACE3"]}
    out = {}
    for index in C.INDICES:
        tapes, totals, rows = {}, {name: Counter() for name in sources}, []
        sessions = counts["indices"][index]["sessions"]
        for day, entry in sessions.items():
            for name, pick in sources.items():
                for minute, side in pick(index, day, entry):
                    if entry["disposition"] != "COVERED":
                        result = dict(state="NO_PRICING_SNAPSHOT")
                    else:
                        if day not in tapes:
                            tapes[day] = BarTape(E.sidecar(index, day, entry["database_sha256"], (570, 904)))
                        result = diagnose(tapes[day], int(minute), int(side))
                    totals[name][result["state"]] += 1
                    totals[name]["refused_only_at_legacy_2500"] += result.get("refused_at_legacy_2500", False)
                    if result["state"] not in ("EXPRESSED", "NO_OPTION_DATA_AT_CLOCK", "NO_PRICING_SNAPSHOT"):
                        rows.append(dict(source=name, date=day, minute=minute, side=side, **result))
        rescuable = [r for r in rows if r.get("atm_or_itm1_observed_and_affordable")]
        episodes = sum(C.episodes([(r["minute"], r["side"]) for r in rescuable if r["date"] == day])
                       for day in {r["date"] for r in rescuable})
        out[index] = dict(by_source={k: dict(v) for k, v in totals.items()}, refused_with_data=rows,
                          atm_or_itm1_could_express=dict(cues=len(rescuable), episodes=episodes,
                                                         dates=len({r["date"] for r in rescuable})))
    gate = out["NIFTY"]["atm_or_itm1_could_express"]
    opened = gate["episodes"] >= E.FLOOR_EPISODES and gate["dates"] >= E.FLOOR_DATES
    return dict(family="EN600", stage="expression audit; counts only", indices=out,
                money_gate=dict(required=dict(episodes=10, dates=3), observed_nifty=gate, opened=opened),
                disposition="MONEY_OPENED" if opened else "NOT_OPENED")


def en601(counts, results, table):
    """Every emitted added cue, whatever became of it, from the frozen books."""
    freeze = C.read(E.FREEZE)
    parent = {d: C.read(C.EN584 / "_local" / "benchmark-books" / f"NIFTY-{d}.json")["books"]
              for d in freeze["sessions"]}
    sessions = counts["indices"]["NIFTY"]["sessions"]
    out = {}
    for name, profile in freeze["profiles"].items():
        routes = {}
        for label in ("A", "B"):
            key = freeze["primary"][label]
            ledger, fates = [], Counter()
            traded, parent_active = {}, {}
            for day in freeze["sessions"]:
                book = C.read(E.BOOKS / f"{name}-NIFTY-{day}.json")["books"][key]
                reference = parent[day][f"E03.2_RAW|{key}"]
                parent_active[day] = bool(reference["orders"])
                if book["orders"]:
                    traded[day] = book["realized_net"]
                attempts = {int(a["decision"] // 60): a for a in book["trace"]}
                closed = {c["decision_minute"]: c for c in E.campaigns(book)}
                eligible = {tuple(c) for c in sessions[day].get("eligible", {}).get(name, {}).get("0", [])}
                rows = {r["m"]: r for r in table[f"NIFTY-{day}"]["rows"]}
                for minute, side in profile["events"].get(day, []):
                    item = dict(date=day, minute=minute, side=side, efficiency=rows[minute]["er"],
                                atr_points=rows[minute]["atr"], parent_traded_that_date=parent_active[day])
                    if minute in closed:
                        trade = closed[minute]
                        item.update(fate="FUNDED", contract=trade["contract"], premium=trade["premium"],
                                    exit_reason=trade["exit_reason"], fees=trade["fees"], gross=trade["gross"],
                                    net=trade["net"])
                    elif minute in attempts:
                        item["fate"] = "ORDER_NOT_FILLED"
                    elif (minute, side) not in eligible:
                        item["fate"] = ("NO_OPTION_DATA" if sessions[day]["option_hours"] == "FROM_1200" and minute <= 720
                                        else "NO_ELIGIBLE_CONTRACT")
                    else:
                        item["fate"] = "NOT_SENT_BUSY_COOLDOWN_OR_ORDER_LIMIT"
                    fates[item["fate"]] += 1
                    ledger.append(item)
            funded = [i for i in ledger if i["fate"] == "FUNDED"]
            net = sum(i["net"] for i in funded)
            if net != results["profiles"][name]["scenarios"][key]["net"]:
                raise ValueError(f"Ledger differs from the frozen result: {name} {label}")
            wins = [i["net"] for i in funded if i["net"] > 0]
            losses = [i["net"] for i in funded if i["net"] <= 0]
            parents = [c for day in parent for c in E.campaigns(dict(
                orders=[dict(o, contract="") for o in parent[day][f"E03.2_RAW|{key}"]["orders"]]))]
            parent_wins = [c["net"] for c in parents if c["net"] > 0]
            ordered = sorted(traded.values(), reverse=True)
            routes[label] = dict(
                emitted_cues=len(ledger), fates=dict(fates), eligible_dates=len(freeze["sessions"]),
                net=net, net_per_eligible_date=round(net / len(freeze["sessions"]), 1),
                net_per_funded_trade=round(net / len(funded), 1) if funded else None,
                traded_dates=len(traded),
                traded_dates_without_a_parent_trade=sum(not parent_active[d] for d in traded),
                date_signs=dict(positive=sum(v > 0 for v in traded.values()),
                                negative=sum(v < 0 for v in traded.values()),
                                zero=len(freeze["sessions"]) - sum(v != 0 for v in traded.values())),
                net_on_dates_without_a_parent_trade=sum(v for d, v in traded.items() if not parent_active[d]),
                net_on_parent_trade_dates=sum(v for d, v in traded.items() if parent_active[d]),
                fees=sum(i["fees"] for i in funded),
                fees_as_share_of_absolute_gross_movement=round(
                    sum(i["fees"] for i in funded) / sum(abs(i["gross"]) for i in funded), 4),
                net_without_best_date=net - sum(ordered[:1]), net_without_two_best_dates=net - sum(ordered[:2]),
                win_rate=round(len(wins) / len(funded), 3), mean_win=round(sum(wins) / len(wins), 1),
                mean_loss=round(sum(losses) / len(losses), 1),
                parent_comparison=dict(trades=len(parents), win_rate=round(len(parent_wins) / len(parents), 3),
                                       mean_win=round(sum(parent_wins) / len(parent_wins), 1),
                                       mean_loss=round(sum(c["net"] for c in parents if c["net"] <= 0)
                                                       / (len(parents) - len(parent_wins)), 1),
                                       net=sum(c["net"] for c in parents)),
                ledger=ledger)
        out[name] = routes
    return dict(family="EN601", stage="reuses the frozen EN598/EN599 books; no second score", unit="paise",
                routes=out, not_covered="EN600 opened no route. EN503/EN585 hindsight episodes were not joined.")


def en602(results):
    """The frozen gate, then how much room a fallback could ever have after the parents stop."""
    candidates = {n: dict(passes=p["passes_en602_gate"],
                          nets={k: p["scenarios"][v]["net"] for k, v in C.read(E.FREEZE)["primary"].items()},
                          without_two_best={k: p["scenarios"][C.read(E.FREEZE)["primary"][k]]["net_without_two_best_dates"]
                                            for k in ("A", "B")})
                  for n, p in results["profiles"].items()}
    qualified = [n for n, v in candidates.items() if v["passes"]]
    counts = C.read(E.COUNTS)["indices"]
    return dict(family="EN602", gate_candidates=candidates, qualified=qualified,
                disposition="NOT_OPENED" if not qualified else "OPENED",
                post_parent_window=dict(
                    note="A fallback may only act after both parents stop opening trades at 15:00",
                    late_clone_raw_cues={i: counts[i]["support"]["EN598_LATE"]["raw"]["cue_minutes"] for i in counts},
                    morning_source_note="A morning source acts before the parents and can never use this slot"))


def main(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    counts = C.read(E.COUNTS)
    results = C.read(C.HERE / "EN598-599-results.json")
    table = C.read(C.LOCAL / "table594.json")["dates"]
    first = en600(counts)
    C.write_new(folder / "EN600-results.json", first)
    C.write_new(folder / "EN601-results.json", en601(counts, results, table))
    third = en602(results)
    C.write_new(folder / "EN602-results.json", third)
    for index, item in first["indices"].items():
        print(index, item["by_source"], "rescuable", item["atm_or_itm1_could_express"])
    print("EN600", first["disposition"], "| EN602", third["disposition"], third["qualified"])


if __name__ == "__main__":
    main(sys.argv[1])
