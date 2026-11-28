"""Compact family totals and path attribution from sealed session ledgers."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

from docs.research.simulation.expiry_replay.workflow import committed, digest, read, write_new
from roster import HERE, LOCAL
from study import STUDIES

R = "return"


def records(batch):
    source = HERE/f"freeze-{batch}.json"
    source_hash = digest(source)
    count = read(HERE/f"counts-{batch}.json")
    committed(source)
    out = {}
    for day, arms in count["cases"].items():
        path = LOCAL/f"books-{batch}/{day}.json"
        row = read(path)
        if row["freeze"] != source_hash or row["session"] != day:
            raise ValueError("Book identity disagrees with committed freeze")
        expected = {f"{arm}|{case}" for arm in arms for case in read(source)["scenarios"]}
        if set(row["books"]) != expected:
            raise ValueError("Missing or extra scenario in a book")
        out[day] = row["books"]
    return out


def summarize(daily):
    fees = sum(v["total_fees"] for v in daily.values())
    whole = {d:v["realized_net"] for d,v in daily.items() if not v["open_lots"]}
    raw = sum(r["realized_net"] for r in daily.values())
    distribution = sorted(whole.values(), reverse=True)
    filled = {d for d,v in daily.items() if any(o["side"]=="BUY" for o in v["orders"])}
    group = defaultdict(Counter)
    for day, value in daily.items():
        year = day.split("-",1)[1][:4]
        group[year]["dates"] += 1
        group[year]["funded_dates"] += day in filled
        group[year]["realized"] += value["realized_net"]
        group[year]["unresolved"] += value["open_lots"]
    actions = Counter()
    for book in daily.values():
        actions.update(book["attempts"])
    costs = [book["total_fees"] for book in daily.values()]
    campaigns = sum(r["closed_campaigns"] for r in daily.values())
    sells = sum(o["side"]=="SELL" for book in daily.values() for o in book["orders"])
    bought = sum(o["side"]=="BUY" for book in daily.values() for o in book["orders"])
    return dict(realized=raw, closed_net=sum(whole.values()), fees=fees, funded=len(filled),
                bought=bought, campaigns=campaigns, dates=len(daily), uncovered_days=[],
                unresolved=[d for d,v in daily.items() if v["open_lots"]],
                wins=sum(v>0 for v in whole.values()), losses=sum(v<0 for v in whole.values()),
                worst=min(whole.items(), key=lambda z:z[1], default=None),
                best=max(whole.items(), key=lambda z:z[1], default=None),
                minus_best=sum(distribution[1:]), minus_two=sum(distribution[2:]),
                by_year=dict(group), refusal=dict(actions),
                support="SUPPORTED_PILOT" if len(filled)>=3 and campaigns>=10 else "INSUFFICIENT_FUNDED_SUPPORT",
                break_even_incremental_round_trip=max(0,round(sum(whole.values())/sells)) if sells else None,
                max_drawdown=max((b["drawdown"] for b in daily.values()),default=0),
                peak_risk=max((b["risk_peak"] for b in daily.values()),default=0),
                observed_marks=sum(b["observed_marks"] for b in daily.values()),
                stale_or_unusable_marks=sum(b["stale_or_unusable_marks"] for b in daily.values()))


def per_campaign(book):
    orders = defaultdict(dict)
    for x in book["orders"]:
        orders[x["key"]][x["side"]] = x
    output = {}
    for intent in book["trace"]:
        key = intent["key"]
        pair = orders.get(key, {})
        if "BUY" not in pair:
            continue
        a = pair["BUY"]
        b = pair.get("SELL")
        cohort = book["cohort"].get(str(a["decision"]))
        if cohort is None:
            raise ValueError("Purchased order lacks causal cohort metadata")
        output[intent["anchor"]] = dict(
            buy=a["premium"], units=a["units"], paid_fee=a["fees"],
            token=a["token"], clock=a["decision"], fill=a["proxy_open"],
            sell=None if b is None else b["premium"],
            fees=a["fees"]+(b["fees"] if b else 0),
            net=None if b is None else b["premium"]-a["premium"]-a["fees"]-b["fees"],
            cohort=cohort)
    return output


def paired(left, right):
    paired_days = sorted(set(left)&set(right))
    observed = [(d,left[d]["realized_net"],right[d]["realized_net"]) for d in paired_days
                if not(left[d]["open_lots"] or right[d]["open_lots"])]
    day_deltas = {d:a-b for d,a,b in observed}
    common, left_only, right_only = [], 0, 0
    near, both = [], 0
    for date in paired_days:
        a,b = (per_campaign(z[date]) for z in (left,right))
        left_only += len(a.keys()-b.keys())
        right_only += len(b.keys()-a.keys())
        for anchor in a.keys()&b.keys():
            x,y = a[anchor],b[anchor]
            both += 1
            if x["net"] is None or y["net"] is None:
                continue
            common.append((x,y))
            if x["cohort"]["near"] and y["cohort"]["near"] and x["cohort"]["same_strike"] and y["cohort"]["same_strike"]:
                near.append((date,x["net"]-y["net"]))
    md = sum(a["net"]-b["net"] for a,b in common)
    return dict(intersection_days=len(paired_days), paired_days=len(observed), paired_net=sum(day_deltas.values()),
                unresolved_days=sorted(set(paired_days)-set(day_deltas)),
                delta_days=day_deltas,
                new_profit=[d for d,a,b in observed if a>0 and b<=0],
                new_loss=[d for d,a,b in observed if a<0 and b>=0],
                common_buys=both, common_closed=len(common), common_net_delta=md,
                common_fees_delta=sum(a["fees"]-b["fees"] for a,b in common),
                common_buy_premium_delta=sum(a["buy"]-b["buy"] for a,b in common),
                common_same_token=sum(a["token"]==b["token"] for a,b in common),
                left_only=left_only, right_only=right_only,
                near_same_strike=dict(count=len(near), dates=len({d for d,_ in near}),
                                      net_delta=sum(net for _,net in near) if len(near)>=10
                                      and len({d for d,_ in near})>=3 else None))


def split_by_arm(books):
    result = defaultdict(dict)
    for date, rows in books.items():
        for cell, row in rows.items():
            arm, scenario = cell.split("|")
            index = date.split("-")[0]
            result[index, arm, scenario][date] = row
    return result


def emit(batch):
    current = records(batch)
    universes = split_by_arm(current)
    control = universes if batch=="F" else split_by_arm(records("F"))
    count = read(HERE/f"counts-{batch}.json")
    manifest = {date:digest(LOCAL/f"books-{batch}/{date}.json") for date in current}
    write_new(HERE/f"ledgers-{batch}.json",dict(freeze=digest(HERE/f"freeze-{batch}.json"), files=manifest))
    for family, arms in STUDIES[batch].items():
        out = defaultdict(dict)
        for key, session_results in sorted(universes.items()):
            index, arm, scenario = key
            if arm not in arms:
                continue
            ref = control.get((index,R,scenario))
            same_clock = {"opposite":"return", "failure_opposite":"failure_same",
                          "change_opposite":"change", "in":"out"}.get(arm)
            alt = universes.get((index,same_clock,scenario))
            stats = summarize(session_results)
            stats["per_date"] = {day:dict(net=r["realized_net"], buys=sum(o["side"]=="BUY" for o in r["orders"]),
                                           fees=r["total_fees"], open_lots=r["open_lots"])
                                 for day,r in session_results.items()}
            if ref is not None and arm!=R:
                stats["versus_return"] = paired(session_results,ref)
            if alt is not None and same_clock != R:
                stats["same_clock_control"] = paired(session_results,alt)
            out[index][f"{arm}|{scenario}"] = stats
        support = {index:{arm:info[arm] for arm in arms} for index,info in count["support"].items()}
        write_new(HERE/f"{family}-results.json",dict(family=family, batch=batch, support=support, results=dict(out),
                  fidelity="TRADE_BAR_PROXY", money_books_files=f"ledgers-{batch}.json"))
        compact = {i:{k:[r["realized"]/100,r["campaigns"],r["funded"]] for k,r in cells.items()
                      if k.endswith("/1tick/0paise")} for i,cells in out.items()}
        print(family, compact)


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("batch", choices=sorted(STUDIES))
    emit(p.parse_args().batch)
