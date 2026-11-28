"""Read-only attribution of scored EN554-EN563 books against the plain-retest reference."""
from collections import Counter
from statistics import median
import json

import study554 as T
from study554 import DELAYS, HERE, PARENT, PHASES, PROFILES, read, write
import source554 as S

HORIZONS = ("plus60", "plus480", "c0_exit")
MISSES = ("EXPIRED_AT_CHECK", "STALE_AT_CHECK", "ABOVE_CEILING_AT_CHECK", "SHADOWED_BY_LATCH",
          "AFTER_ENTRY_WINDOW", "NONFILL")


def resolve(row, archive):
    return archive[row["reuse"].split("#")[1]] if "reuse" in row else row


class Context:
    def __init__(self):
        spec, tape, arms = T.context()
        self.spec, self.tape, self.arms = spec, tape, arms
        self.src = T.sources_by_fee(tape, arms)
        self.archive = read(PARENT / "EN527-Q.json")
        self.c0_exit = {}

    def c0_clock(self, token, packet, lots, premium, fee_paid, episode, treatment):
        """C0 decision clock of the same purchase (the registered direction horizon)."""
        import book554 as B
        if treatment == "pure5":
            # Pure-fee books keep the base decisions and base buy-fee thresholds.
            fee_paid, treatment = fee_paid - 500, "base"
        key = (token, packet, lots, premium, fee_paid, treatment)
        if key not in self.c0_exit:
            fee = self.arms["extra_fee" if treatment == "adaptive5" else "base"]
            entry = self.tape.row(token, packet)
            thesis = S.Thesis(S.Cue(token, entry.recv, packet, entry.recv, "direction"), episode, 1)
            self.c0_exit[key] = B.manage(self.tape, thesis, entry, lots * fee.lot, premium, fee_paid,
                                         fee, "c0")["decided"]
        return self.c0_exit[key]


def campaigns(ctx, row, treatment):
    lot = ctx.spec.lot_units
    out = []
    for t in row["trace"]:
        if t["result"] == "REFUSED_HIGHER_RESERVE":
            continue
        cue = t["cue"]
        quote = ctx.tape.at(cue["token"], t["decision"])
        base = dict(key=t["key"], episode=t["episode"], token=cue["token"], side=t["side"],
                    lots=t["lots"], decision=t["decision"], time=T.clock_text(t["decision"]),
                    limit=t["limit"], decision_ask=quote.ask[0][0],
                    limit_minus_decision_ask=t["limit"] - quote.ask[0][0], funded=False, pnl=0)
        buys = [o for o in row["orders"] if o["key"] == t["key"] and o["side"] == "BUY"]
        if buys:
            buy, = buys
            sales = [o for o in row["orders"] if o["key"] == t["key"] and o["side"] == "SELL"]
            resolved = sum(o["units"] for o in sales) == buy["units"]
            vwap = buy["premium"] / buy["units"]
            decided = t["exit"]["decided"]
            c0 = ctx.c0_clock(buy["token"], buy["packet"], t["lots"], buy["premium"], buy["fees"],
                              t["episode"], treatment)
            flat = ctx.spec.calendar.flat
            moves = {"plus60": min(t["decision"] + 60, flat), "plus480": min(t["decision"] + 480, flat),
                     "c0_exit": c0}
            base.update(
                funded=True, buy_packet=buy["packet"], buy_recv=buy["recv"], premium=buy["premium"],
                buy_fee=buy["fees"], units=buy["units"], buy_vwap_paise=round(vwap, 4),
                decision_ask_minus_vwap=round(quote.ask[0][0] - vwap, 4),
                pnl=(sum(o["premium"] - o["fees"] for o in sales) - buy["premium"] - buy["fees"]
                     if resolved else None),
                reason=t["exit"]["reason"], exit_decided=decided,
                hold_seconds=(sales[-1]["recv"] - buy["recv"]) if sales else None,
                direction={k: S.signed_move(ctx.tape, t["side"], t["decision"], end)
                           for k, end in moves.items()})
        out.append(base)
    return out


def direction_summary(rows):
    out = {}
    for horizon in HORIZONS:
        known = [c["direction"][horizon] for c in rows if c["funded"] and c["direction"][horizon] is not None]
        out[horizon] = dict(known=len(known), unknown=sum(c["funded"] for c in rows) - len(known),
                            in_thesis_direction=sum(v > 0 for v in known),
                            against=sum(v < 0 for v in known),
                            mean_points=round(sum(known) / len(known), 3) if known else None,
                            median_points=round(median(known), 3) if known else None)
    return out


def metrics(ctx, row, treatment):
    book = campaigns(ctx, row, treatment)
    funded = [c for c in book if c["funded"]]
    resolved = [c["pnl"] for c in funded if c["pnl"] is not None]
    largest = max(resolved, default=None)
    return dict(
        intents=len(book), funded=len(funded), nonfills=len(book) - len(funded),
        pure_refused_intents=row.get("feasibility", {}).get("refused", 0),
        unresolved_lots=row["open_lots"], realized_net=row["realized_net"],
        gross_premium_flow=row["gross_premium_flow"], fees=row["total_fees"], risk_peak=row["risk_peak"],
        drawdown=row["drawdown"], unknown_marks=row["unknown_marks"], cash=row["cash"],
        sweep=row["sweep"], retained_cash=row["retained_cash"],
        winners=sum(v > 0 for v in resolved), losers=sum(v < 0 for v in resolved),
        largest_campaign=largest,
        net_without_largest=None if largest is None else row["realized_net"] - largest,
        max_lots=max((c["lots"] for c in funded), default=0), refusals=row["attempts"],
        reasons=dict(Counter(c["reason"] for c in funded)),
        direction=direction_summary(book), campaigns=book)


def identity(c):
    return (c["token"], c["buy_packet"], c["decision"], c["units"], c["premium"], c["buy_fee"])


def versus(arm, ref):
    a = {c["episode"]: c for c in arm["campaigns"] if c["funded"]}
    b = {c["episode"]: c for c in ref["campaigns"] if c["funded"]}
    common = sorted(a.keys() & b.keys())
    exact = [e for e in common if identity(a[e]) == identity(b[e])]
    equal_units = [e for e in common if e not in exact and a[e]["token"] == b[e]["token"]
                   and a[e]["units"] == b[e]["units"]]
    other = [e for e in common if e not in exact and e not in equal_units]

    def delta(episodes):
        pairs = [(a[e]["pnl"], b[e]["pnl"]) for e in episodes]
        return sum(x - y for x, y in pairs if x is not None and y is not None)

    prices = [round(a[e]["buy_vwap_paise"] - b[e]["buy_vwap_paise"], 4) for e in equal_units]
    return dict(
        whole_book_delta=arm["realized_net"] - ref["realized_net"],
        identical_purchases=len(exact), identical_purchase_delta=delta(exact),
        same_episode_same_token_equal_units=len(equal_units),
        equal_unit_delta=delta(equal_units), equal_unit_price_difference_paise_per_unit=prices,
        cheaper_equal_unit_joins=sum(p < 0 for p in prices), dearer_equal_unit_joins=sum(p > 0 for p in prices),
        same_episode_other_expression=len(other), other_expression_delta=delta(other),
        arm_exclusive=len(a.keys() - b.keys()),
        arm_exclusive_net=sum(a[e]["pnl"] or 0 for e in a.keys() - b.keys()),
        reference_exclusive=len(b.keys() - a.keys()),
        reference_exclusive_net=sum(b[e]["pnl"] or 0 for e in b.keys() - a.keys()))


def cohort_summary(ctx, rows, base_rows=None):
    """Reset one-lot cohorts: one fresh account per cue."""
    books = [campaigns(ctx, row, "base") for row in rows]
    flat = [c for book in books for c in book]
    funded = [c for c in flat if c["funded"]]
    out = dict(cues=len(rows), admitted=len(flat), funded=len(funded),
               not_admitted=len(rows) - len(flat), nonfills=len(flat) - len(funded),
               unresolved=sum(r["open_lots"] for r in rows),
               net=sum(c["pnl"] for c in funded if c["pnl"] is not None),
               fees=sum(r["total_fees"] for r in rows),
               winners=sum((c["pnl"] or 0) > 0 for c in funded),
               losers=sum((c["pnl"] or 0) < 0 for c in funded),
               mean_premium_per_funded=(round(sum(c["premium"] for c in funded) / len(funded))
                                        if funded else None),
               limit_minus_decision_ask=[c["limit_minus_decision_ask"] for c in flat],
               decision_ask_minus_vwap=[c["decision_ask_minus_vwap"] for c in funded],
               direction=direction_summary(flat), campaigns=flat)
    if base_rows is not None:
        base = [c for row in base_rows for c in campaigns(ctx, row, "base")]
        a = {c["episode"]: c for c in funded}
        b = {c["episode"]: c for c in base if c["funded"]}
        common = sorted(a.keys() & b.keys())
        same_token = [e for e in common if a[e]["token"] == b[e]["token"]]
        prices = [round(a[e]["buy_vwap_paise"] - b[e]["buy_vwap_paise"], 4) for e in same_token]
        pairs = [(a[e]["pnl"], b[e]["pnl"]) for e in common]
        out["versus_A"] = dict(
            common_funded=len(common), common_same_token=len(same_token),
            cheaper=sum(p < 0 for p in prices), dearer=sum(p > 0 for p in prices),
            same_price=sum(p == 0 for p in prices), price_difference_paise_per_unit=prices,
            common_net_arm=sum(x for x, y in pairs if x is not None and y is not None),
            common_net_A=sum(y for x, y in pairs if x is not None and y is not None),
            arm_exclusive=len(a.keys() - b.keys()),
            arm_exclusive_net=sum(a[e]["pnl"] or 0 for e in a.keys() - b.keys()),
            A_exclusive=len(b.keys() - a.keys()),
            A_exclusive_net=sum(b[e]["pnl"] or 0 for e in b.keys() - a.keys()))
    return out


def paired_summary(ctx, node, family, scenario_key, archive541):
    out = {}
    base = node["C0"]
    comparisons = {k: v for k, v in node.items() if k not in ("purchases", "EN541_B_reuse", "C0")
                   and not k.startswith("C0|")}
    if family == "EN559":
        comparisons["EN541-B-reused"] = archive541[f"EN527|{scenario_key}|base"]["paired"]["boundary_confirm"]
    for name, rows in comparisons.items():
        reference = node["C0|pure5"] if name.endswith("|pure5") else base
        lines = []
        for (episode, packet, lots), old, new in zip(node["purchases"], reference, rows, strict=True):
            a = [c for c in campaigns(ctx, old, "base") if c["funded"]]
            b = [c for c in campaigns(ctx, new, "base") if c["funded"]]
            first, second = a[0], b[0]
            assert identity(first)[:5] == identity(second)[:5]
            x, y = first["pnl"], second["pnl"]
            label = "UNRESOLVED"
            if x is not None and y is not None:
                label = ("UNCHANGED" if x == y else "RECOVERY_CUT" if x > 0 and y < x else
                         "LOSS_SAVED" if x < 0 and y > x else "LOSS_DEEPENED" if x < 0 else
                         "WINNER_EXTENDED")
            lines.append(dict(episode=episode, lots=lots, c0=x, arm=y,
                              delta=None if x is None or y is None else y - x, label=label,
                              c0_reason=first["reason"], arm_reason=second["reason"],
                              c0_hold=first["hold_seconds"], arm_hold=second["hold_seconds"]))
        usable = [l for l in lines if l["delta"] is not None]
        out[name] = dict(
            purchases=len(lines), resolved=len(usable),
            c0_net=sum(l["c0"] for l in usable), arm_net=sum(l["arm"] for l in usable),
            delta=sum(l["delta"] for l in usable), changed=sum(l["delta"] != 0 for l in usable),
            positive_delta_sum=sum(l["delta"] for l in usable if l["delta"] > 0),
            negative_delta_sum=sum(l["delta"] for l in usable if l["delta"] < 0),
            labels=dict(Counter(l["label"] for l in lines)),
            arm_median_hold=median([l["arm_hold"] for l in usable if l["arm_hold"] is not None])
            if usable else None, rows=lines)
    return out


def phase_summary(ctx, records, reference):
    out = {}
    for group, (_, phases) in PHASES.items():
        arms = [f"EN562-{group}-p{phase:g}" for phase in phases]
        for profile in PROFILES:
            for scenario in DELAYS:
                for treatment in ("base", "pure5", "adaptive5"):
                    rows = [records[f"{arm}|{profile}|{scenario}|{treatment}"] for arm in arms]
                    nets = [r["realized_net"] for r in rows]
                    funded = [sum(o["side"] == "BUY" for o in r["orders"]) for r in rows]
                    ref = reference[f"{profile}|{scenario}|{treatment}"]
                    entry = dict(
                        phases=len(arms), median_net=median(nets), worst_net=min(nets),
                        reference_net=ref["realized_net"],
                        phases_below_reference=sum(n < ref["realized_net"] for n in nets),
                        phases_non_positive=sum(n <= 0 for n in nets),
                        median_funded=median(funded), fewest_funded=min(funded),
                        reference_funded=ref["funded"],
                        open_lots_any_phase=max(r["open_lots"] for r in rows))
                    if treatment != "pure5":
                        counts = [Counter(x["status"] for x in r["schedule"]["log"]) for r in rows]
                        entry["misses"] = {m: dict(median=median(c[m] for c in counts),
                                                   most=max(c[m] for c in counts)) for m in MISSES}
                    out[f"{group}|{profile}|{scenario}|{treatment}"] = entry
    return out


def build():
    ctx = Context()
    out = dict(scope="One exposed NIFTY received-depth expiry; paise unless stated.",
               reference={}, controls={}, families={}, cohorts={}, paired={})
    ref_file = read(HERE / "REF-Q.json")
    reference = {}
    for key, row in ref_file["records"].items():
        _, profile, scenario, treatment = key.split("|")
        reference[f"{profile}|{scenario}|{treatment}"] = metrics(ctx, resolve(row, ctx.archive), treatment)
    out["reference"] = reference
    for arm in ("break", "retest_opposite"):
        for profile in PROFILES:
            for scenario in DELAYS:
                for treatment, stress in (("base", "base"), ("adaptive5", "extra_fee")):
                    row = ctx.archive[f"{arm}|{profile}|{scenario}|{stress}"]
                    value = metrics(ctx, row, treatment)
                    value["versus_reference"] = versus(value, reference[f"{profile}|{scenario}|{treatment}"])
                    out["controls"][f"{arm}|{profile}|{scenario}|{treatment}"] = value
    archive541 = read(PARENT / "EN541-Q.json")
    for family in ("EN555", "EN556", "EN557", "EN558", "EN559", "EN560", "EN561", "EN562"):
        path = HERE / f"{family}-Q.json"
        if not path.exists():
            continue
        data = read(path)
        rows = {}
        for key, row in data["records"].items():
            arm, profile, scenario, treatment = key.split("|")
            value = metrics(ctx, row, treatment)
            value["versus_reference"] = versus(value, reference[f"{profile}|{scenario}|{treatment}"])
            rows[key] = value
        out["families"][family] = rows
        if family in ("EN555", "EN557", "EN558"):
            for key, cohort in data["cohorts"].items():
                arm, scenario = key.split("|")
                base = None if arm == "A" else data["cohorts"][f"A|{scenario}"]
                out["cohorts"][f"{family}|{key}"] = cohort_summary(ctx, cohort, base)
        if family in ("EN559", "EN560", "EN561"):
            for key, node in data["cohorts"].items():
                out["paired"][f"{family}|{key}"] = paired_summary(ctx, node, family, key, archive541)
        if family == "EN562":
            out["EN562_phases"] = phase_summary(ctx, data["records"], reference)
    return out


def table(out):
    """Compact printable rows: arm, one/full, arrival, treatment."""
    lines = []
    for family, rows in out["families"].items():
        if family == "EN562":
            continue
        for key, value in rows.items():
            v = value["versus_reference"]
            lines.append((key, value["funded"], value["intents"], value["realized_net"] / 100,
                          v["whole_book_delta"] / 100, value["fees"] / 100, value["risk_peak"] / 100,
                          value["unresolved_lots"]))
    return lines


def main(argument=None):
    out = build()
    write(HERE / "attribution.json", out)
    for key, value in out["reference"].items():
        print("REF", key, value["funded"], value["realized_net"] / 100, value["fees"] / 100,
              value["risk_peak"] / 100)
    for line in table(out):
        print(*line)
    for key, value in out.get("EN562_phases", {}).items():
        print("EN562", key, "median", value["median_net"] / 100, "worst", value["worst_net"] / 100,
              "ref", value["reference_net"] / 100, "funded", value["median_funded"], value["fewest_funded"])
