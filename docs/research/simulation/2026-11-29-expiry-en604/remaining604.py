"""Registered EN604-613 analyses that were still open at the owner stop.

No new policy, threshold, target or nominee. `effects` and `alias` and `gate`
only read frozen ledgers. `null` is EN607's registered selection diagnosis: it
replays each already-frozen union episode alone, in memory, and shuffles the
consensus label within date. These rules were committed before any output.

    python -B remaining604.py effects|null|alias|gate <new-receipt.json>
"""
from collections import Counter, defaultdict
from copy import copy
from itertools import combinations
from math import comb
import sys

import study604 as S

PRIMARY = ("0.25|1|0|0", "0.25|1|0|1", "0.25|1|500|1", "3|3|500|1")
CAP_RUPEES = 1250


def trades(book, day):
    """Closed campaigns of one book, with gross price movement and both fees."""
    grouped = defaultdict(list)
    for order in book["orders"]:
        grouped[order["key"]].append(order)
    out = []
    for orders in grouped.values():
        if len(orders) != 2:
            continue
        buy, sale = orders
        out.append(dict(day=day, decision=buy["decision"], contract=buy["contract"], entry=buy["proxy_open"],
                        gross=sale["premium"] - buy["premium"], fees=buy["fees"] + sale["fees"],
                        net=sale["premium"] - buy["premium"] - buy["fees"] - sale["fees"]))
    return out


def money(rows):
    daily = defaultdict(int)
    for r in rows:
        daily[r["day"]] += r["net"]
    ranked = sorted(daily.values(), reverse=True)
    years = defaultdict(int)
    for day, value in daily.items():
        years[day[:4]] += value
    net = sum(ranked)
    return dict(trades=len(rows), dates=len(daily), wins=sum(r["net"] > 0 for r in rows),
                gross=sum(r["gross"] for r in rows), fees=sum(r["fees"] for r in rows), net=net,
                net_without_best_date=net - sum(ranked[:1]), net_without_two_best_dates=net - sum(ranked[:2]),
                worst_date=min(ranked, default=0), best_date=max(ranked, default=0),
                net_by_year=dict(sorted(years.items())))


def cue_key(event):
    return event["clock"], float(event["strike"]), event["right"]


def classify(capped, expanded, within_cap):
    """Cue-level effect of removing the source ceiling under once-per-strike state."""
    old = {cue_key(e): e for e in capped}
    new = {cue_key(e): e for e in expanded}
    if any(not within_cap(e) for e in capped):
        raise ValueError("A capped-source cue exceeds the cap under the same dated economics")
    added = [new[k] for k in new.keys() - old.keys()]
    displaced = []
    for key in old.keys() - new.keys():
        clock, strike, right = key
        earlier = any(k[1] == strike and k[2] == right and k[0] < clock for k in new)
        same_minute = any(k[0] == clock for k in new)
        displaced.append(dict(clock=clock, strike=strike, right=right,
                              reason="STRIKE_ALREADY_USED_EARLIER" if earlier else
                              "OTHER_CONTRACT_CHOSEN_SAME_MINUTE" if same_minute else "UNEXPLAINED"))
    return dict(same=sorted(old.keys() & new.keys()),
                added_above_cap=sorted(cue_key(e) for e in added if not within_cap(e)),
                added_within_cap=sorted(cue_key(e) for e in added if within_cap(e)),
                displaced=sorted(displaced, key=lambda r: r["clock"]))


def reserve_test(spec):
    """The source's own affordability expression at the cue's known mark."""
    L4 = S.M.data8.L7.L4

    def within(event):
        return L4.reserve(spec, L4.ask_of(event["mark"]), 1) <= CAP_RUPEES

    return within


def sensex_books():
    results = S.read(S.HERE / "money-results.json")
    for name, expected in sorted(results["book_hashes"].items()):
        if not name.startswith("SENSEX-"):
            continue
        path = S.LOCAL / "money-books" / name
        if S.digest(path) != expected:
            raise ValueError("Money ledger changed " + name)
        yield name[:-5], S.read(path)


def effects():
    counts = S.read(S.HERE / "EN608-counts.json")["sessions"]
    actionable = S.read(S.HERE / "money-counts.json")["sessions"]
    within = {}
    for tape, spec, _ in S.M.panels("SENSEX"):
        for fee in ("0", "500"):
            dated = copy(spec)
            object.__setattr__(dated, "order", spec.order + int(fee) / 100)
            within[(tape.day, fee)] = reserve_test(dated)
    ledgers = dict(sensex_books())
    cues = {}
    for fee in ("0", "500"):
        total = Counter()
        reasons = Counter()
        dates = defaultdict(set)
        for key, session in counts.items():
            dated = session["profiles_by_fee"][fee]
            row = classify(dated["CROSS1250"], dated["CROSS_OPEN"], within[(session["day"], fee)])
            for name in ("same", "added_above_cap", "added_within_cap", "displaced"):
                total[name] += len(row[name])
                if row[name]:
                    dates[name].add(session["day"])
            reasons.update(r["reason"] for r in row["displaced"])
            total["expanded"] += len(dated["CROSS_OPEN"])
            total["expanded_within_cap"] += sum(within[(session["day"], fee)](e) for e in dated["CROSS_OPEN"])
        cues[fee] = dict(counts=dict(total), dates={k: len(v) for k, v in dates.items()},
                         displaced_reasons=dict(reasons))
    campaign_effects, cap_groups, support = {}, {}, {}
    scenarios = sorted({label.split("|", 1)[1] for book in ledgers.values() for label in book["books"]})
    for scenario in scenarios:
        fee = scenario.split("|")[2]
        sets = defaultdict(list)
        groups = defaultdict(list)
        tallies = defaultdict(Counter)
        for key, ledger in ledgers.items():
            day, session = ledger["day"], counts[key]
            events = session["profiles_by_fee"][fee]["CROSS_OPEN"]
            retained = {e["clock"]: within[(day, fee)](e) for e in events}
            old = {(r["decision"], r["contract"]): r for r in trades(ledger["books"]["CROSS1250|" + scenario], day)}
            new = {(r["decision"], r["contract"]): r for r in trades(ledger["books"]["CROSS_OPEN|" + scenario], day)}
            for k in old.keys() & new.keys():
                sets["same_under_1250"].append(old[k])
                sets["same_expanded"].append(new[k])
            sets["only_1250"] += [old[k] for k in old.keys() - new.keys()]
            sets["only_expanded"] += [new[k] for k in new.keys() - old.keys()]
            for side in ("CROSS_OPEN", "CROSS_OPPOSITE"):
                book = ledger["books"][side + "|" + scenario]
                for r in trades(book, day):
                    group = "within_cap" if retained[r["decision"]] else "above_cap"
                    groups[side + ":" + group].append(r)
                tally = tallies[side]
                tally["source_cues"] += len(events)
                tally["actionable"] += len(actionable[key]["actionable"][side + "|" + fee])
                tally["orders_sent"] += len(book["trace"])
                tally["unfilled"] += sum(a["result"] == "NONFILL" for a in book["trace"])
                tally["closed_trades"] += len(trades(book, day))
            clocks = {side: set(actionable[key]["actionable"][side + "|" + fee])
                      for side in ("CROSS_OPEN", "CROSS_OPPOSITE")}
            tallies["asymmetry"]["only_chosen_actionable"] += len(clocks["CROSS_OPEN"] - clocks["CROSS_OPPOSITE"])
            tallies["asymmetry"]["only_opposite_actionable"] += len(clocks["CROSS_OPPOSITE"] - clocks["CROSS_OPEN"])
        campaign_effects[scenario] = {k: money(v) for k, v in sorted(sets.items())}
        cap_groups[scenario] = {k: money(v) for k, v in sorted(groups.items())}
        support[scenario] = {k: dict(v) for k, v in tallies.items()}
    return dict(family="EN608/EN609", scope="Registered attribution on frozen ledgers; no replay, no new ceiling",
                cap_rupees_is_the_archived_source_value=CAP_RUPEES, cue_effects_by_fee=cues,
                campaign_effects=campaign_effects, cap_groups=cap_groups, direction_support=support,
                primary_scenarios=list(PRIMARY), money_sha256=S.digest(S.HERE / "money-results.json"),
                limit="Whole-book groups, not isolated cues: slot, cooldown and daily-order state affect who fills")


def label_distribution(by_date):
    """by_date: [(values, labelled_count)] -> {labelled sum: assignments}, shuffling within each date."""
    totals = {0: 1}
    for values, k in by_date:
        step = Counter(sum(c) for c in combinations(values, k))
        if sum(step.values()) != comb(len(values), k):
            raise ValueError("Incomplete enumeration")
        grown = Counter()
        for a, na in totals.items():
            for b, nb in step.items():
                grown[a + b] += na * nb
        totals = grown
    return dict(totals)


def permutation(rows):
    """rows: [(day, value, labelled)]. Exact within-date label shuffle."""
    days = defaultdict(list)
    for day, value, labelled in rows:
        days[day].append((value, labelled))
    observed = sum(v for _, v, flag in rows if flag)
    chosen = sum(flag for _, _, flag in rows)
    distribution = label_distribution([([v for v, _ in r], sum(f for _, f in r)) for _, r in sorted(days.items())])
    assignments = sum(distribution.values())
    others = len(rows) - chosen
    if not chosen or not others:
        raise ValueError("Both labels are required")
    rest = sum(v for _, v, _ in rows) - observed
    return dict(episodes=len(rows), labelled=chosen, dates=len(days),
                dates_with_both_labels=sum(0 < sum(f for _, f in r) < len(r) for r in days.values()),
                observed_labelled_sum=observed, labelled_mean=observed / chosen, other_mean=rest / others,
                assignments=assignments,
                share_at_least_observed=sum(n for s, n in distribution.items() if s >= observed) / assignments,
                share_at_most_observed=sum(n for s, n in distribution.items() if s <= observed) / assignments)


def null():
    import money606 as E
    from docs.research.simulation.expiry_replay.audit import audit_bars
    from docs.research.simulation.expiry_replay.bar_replay import BarRules, simulate
    from docs.research.simulation.expiry_replay.engine import Settings
    E.verify_freeze()
    sessions = S.read(S.HERE / "EN605-results.json")["sessions"]
    stored = S.read(S.HERE / "money-results.json")["book_hashes"]
    out, parity = {}, 0
    for scenario in ("0.25|1|0|0", "0.25|1|0|1"):
        delay, ticks, _, no_better = scenario.split("|")
        settings = Settings(float(delay), ttl=60)
        rules = BarRules(60, int(ticks), no_better_than_last=bool(int(no_better)))
        rows, episodes = [], []
        for key, session in sorted(sessions.items()):
            if session["index"] != "NIFTY" or not session["profiles"]["PHASE1"]:
                continue
            day = session["day"]
            consensus = {(e["episode_start"], e["side"]) for e in session["profiles"]["PHASE2"]}
            union = session["profiles"]["PHASE1"]
            if not consensus <= {(e["episode_start"], e["side"]) for e in union}:
                raise ValueError("A consensus episode is missing from the union " + key)
            tape = S.make_tape("NIFTY", day)
            path = S.LOCAL / "money-books" / (key + ".json")
            if S.digest(path) != stored[path.name]:
                raise ValueError("Money ledger changed " + key)
            whole = S.read(path)["books"]["PHASE1|" + scenario]
            first = None
            for event in union:
                book = simulate(tape, settings, rules, E.entry(tape, "PHASE1", [event]), period=60,
                                entry_period=10, entry_phase=1)
                audit_bars(tape, settings, rules, book)
                if book["open_lots"]:
                    raise ValueError("Unresolved isolated episode")
                labelled = (event["episode_start"], event["side"]) in consensus
                rows.append((day, book["realized_net"], labelled))
                episodes.append(dict(day=day, clock=event["clock"], side=event["side"], consensus=labelled,
                                     funded=bool(book["orders"]), net=book["realized_net"]))
                if first is None and book["trace"]:
                    # Before any other intent, the isolated and whole-book orders must be the same.
                    first = book
                    n = len(book["orders"])
                    mine = [(o["proxy_open"], o["decision"], o["premium"], o["fees"]) for o in book["orders"]]
                    theirs = [(o["proxy_open"], o["decision"], o["premium"], o["fees"]) for o in whole["orders"][:n]]
                    if mine != theirs:
                        raise ValueError("Isolated first intent differs from the whole book " + key)
                    parity += 1
        out[scenario] = dict(result=permutation(rows), episodes=episodes,
                             funded_labelled=sum(e["funded"] and e["consensus"] for e in episodes),
                             funded_other=sum(e["funded"] and not e["consensus"] for e in episodes))
    return dict(family="EN607", scope="Selection diagnosis on isolated union episodes at their union cue clock",
                label="Union episode later reached two phase votes (hindsight label, diagnostic only)",
                method="Exact enumeration of every within-date relabelling; replaces the proposed seeded sample",
                scenarios=out, first_intent_parity_checks=parity, nominee=None,
                limit="Isolated fresh accounts cannot be added into a wallet; no p-value is promoted")


def alias():
    """EN611: is 'P21, else E03 now' the same cue stream as E03?"""
    sessions = S.read(S.BASE / "benchmark-counts.json")["NIFTY"]["sessions"]
    reported = S.read(S.HERE / "EN611-results.json")["results"]
    money_rows = S.read(S.BASE / "EN584-results.json")["benchmark"]["NIFTY"]
    totals = Counter()
    outside, buys = [], dict(P21=set(), E03=set())
    for day, session in sorted(sessions.items()):
        totals["dates"] += 1
        if session.get("disposition", "COVERED") != "COVERED":
            totals["uncovered_dates"] += 1
        e03 = {(int(c), int(d)) for c, d in session["clocks"]["E03.2_RAW"]}
        p21 = {(int(c), int(d)) for c, d in session["clocks"]["P21_ARCHIVED_THESIS"]}
        clash = {c for c, _ in p21} & {c for c, d in e03 if (c, -d) in p21}
        if clash:
            raise ValueError("Opposite sides at one minute " + day)
        totals["e03_cues"] += len(e03)
        totals["p21_cues"] += len(p21)
        totals["e03_only_cues"] += len(e03 - p21)
        totals["union_equals_e03_dates"] += (e03 | p21) == e03
        outside += [[day, c, d] for c, d in sorted(p21 - e03)]
        if session.get("disposition") != "COVERED":
            continue
        path = S.BASE / "_local" / "benchmark-books" / f"NIFTY-{day}.json"
        books = S.read(path)["books"]
        for label, name in (("P21", "P21_ARCHIVED_THESIS"), ("E03", "E03.2_RAW")):
            for order in books[name + "|0.25|1|0|0"]["orders"]:
                if order["side"] == "BUY":
                    buys[label].add((day, order["token"], order["proxy_open"], order["premium"], order["fees"]))
    differences = {}
    for scenario, row in reported.items():
        a = money_rows["E03.2_RAW|" + scenario]["daily_net_paise"]
        b = money_rows["P21_ARCHIVED_THESIS|" + scenario]["daily_net_paise"]
        extra = {d: a[d] - b[d] for d in a if a[d] != b[d]}
        if extra != row["daily"]:
            raise ValueError("EN611 daily contributions differ " + scenario)
        differences[scenario] = sum(extra.values())
    proven = not outside and totals["union_equals_e03_dates"] == totals["dates"]
    return dict(family="EN611", disposition="ALIAS_OF_NORMALIZED_E03" if proven else "NOT_AN_ALIAS",
                cue_totals=dict(totals), p21_cues_outside_e03=outside, primary_a_buys=dict(
                    p21=len(buys["P21"]), e03=len(buys["E03"]), p21_inside_e03=len(buys["P21"] & buys["E03"])),
                extra_net_paise=differences, source_counts_sha256=S.digest(S.BASE / "benchmark-counts.json"),
                limit="Normalized one-lot archive identity; says nothing about native P21 paid adds")


def eligible(screen):
    """EN612 opening rule for one standalone auxiliary. screen: {scenario: (net, ex_two)}."""
    checks = {
        "positive_in_both_fills_and_plus5": all(screen["nets"][k] > 0 for k in screen["nets"]),
        "positive_without_two_best_dates": all(screen["without_best_two"][k] > 0 for k in screen["nets"]),
        "at_least_three_funded_dates": screen["funded_dates"] >= 3,
        "no_unresolved_lots": screen["unresolved"] == 0,
    }
    return dict(screen, checks=checks, passes=all(checks.values()))


def decide(screens):
    """EN606 for NIFTY, EN608 for SENSEX; EN611 only substitutes for a failed EN606."""
    judged = {name: eligible(row) for name, row in screens.items()}
    opened = [n for n in ("EN606", "EN608") if judged[n]["passes"]]
    if not judged["EN606"]["passes"] and judged["EN611"]["passes"]:
        opened.append("EN611")
    en612 = "OPEN_JOINT_WALLET_PILOT" if opened else "NOT_OPENED_NO_ELIGIBLE_AUXILIARY"
    # EN613 needs a supported real combined book, which only an opened and run EN612 can create.
    en613 = "WAITING_FOR_EN612" if opened else "NOT_OPENED_DEPENDENCY"
    return dict(candidates=judged, opened_by=opened, EN612=en612, EN613=en613)


def gate():
    summaries = S.read(S.HERE / "money-results.json")["summaries"]
    keys = PRIMARY[:3]
    screens = {}
    for name, index, profile in (("EN606", "NIFTY", "PHASE2"), ("EN608", "SENSEX", "CROSS_OPEN")):
        rows = {k: summaries[index][profile + "|" + k] for k in keys}
        screens[name] = dict(index=index, source=profile,
                             nets={k: r["net"] for k, r in rows.items()},
                             without_best_two={k: r["net_without_two_best_dates"] for k, r in rows.items()},
                             funded_dates=min(r["traded_dates"] for r in rows.values()),
                             unresolved=max(r["unresolved"] for r in rows.values()))
    extra = S.read(S.HERE / "EN611-results.json")["results"]
    screens["EN611"] = dict(index="NIFTY", source="E03_ONLY_NORMALIZED_COMPLEMENT",
                            nets={k: extra[k]["net"] for k in keys},
                            without_best_two={k: extra[k]["without_best_two"] for k in keys},
                            funded_dates=min(extra[k]["dates"] for k in keys), unresolved=0)
    return dict(family="EN612/EN613", rule="Proposal opening gate applied to saved receipts; no combined book was run",
                **decide(screens), money_sha256=S.digest(S.HERE / "money-results.json"),
                en611_sha256=S.digest(S.HERE / "EN611-results.json"), new_money_scored=False)


if __name__ == "__main__":
    command, target = sys.argv[1], sys.argv[2]
    value = dict(effects=effects, null=null, alias=alias, gate=gate)[command]()
    S.result(S.HERE / target, value)
    print(command, "written", target)
