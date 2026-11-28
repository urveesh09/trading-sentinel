"""Attribute admitted and displaced source actions on H's frozen shared wallets."""
from collections import Counter, defaultdict

from docs.research.simulation.expiry_replay.workflow import read, write_new
from retest import MIDDAY, AFTERNOON
from roster import HERE
from summarize import per_campaign, records


def window(clock):
    return "morning" if clock < MIDDAY else "midday" if clock < AFTERNOON else "afternoon"


def compare_windows(current, baseline):
    result = defaultdict(Counter)
    detail = {}
    for date, rows in current.items():
        for cell, both in rows.items():
            if not cell.startswith("all-day|") or date not in baseline:
                continue
            scenario = cell.split("|")[1]
            ref = baseline[date].get("return|"+scenario)
            if ref is None:
                continue
            key = date.split("-")[0]+"|"+scenario
            counts = result[key]
            buys = {(o["decision"],o["token"],o["proxy_open"]) for o in both["orders"] if o["side"]=="BUY"}
            trace = {(r["decision"],r["token"]):r for r in both["trace"]}
            clocks = [r["decision"] for r in both["trace"]]
            for clock in clocks:
                counts["admitted_"+window(clock)]+=1
            for original in per_campaign(ref).values():
                t, token, fill = (original[k] for k in ("clock","token","fill"))
                if (t,token,fill) in buys:
                    reason = "same_fill"
                elif (t,token) in trace:
                    reason = trace[(t,token)]["result"]+"_different_execution"
                elif str(t) not in both["cohort"]:
                    reason = "no_same_clock_source"
                elif token not in {side[2] for side in both["cohort"][str(t)]["sides"].values()
                                   if side[1]==both["cohort"][str(t)]["chosen_strike"]}:
                    reason = "different_token"
                elif sum(x<t for x in clocks)==6:
                    reason = "intent_cap_before_clock"
                else:
                    reason = "source_seen_but_not_admitted"
                counts[reason]+=1
                net=original["net"]
                if reason!="same_fill" and net is not None:
                    counts["displaced_ref_profit" if net>0 else "displaced_ref_loss"]+=net
                detail.setdefault(date+"|"+scenario,[]).append([t,token,net,reason])
    return dict(totals=dict(result),detail=detail)


def native_admissions(current, counts):
    acc=defaultdict(Counter)
    clocks={}
    for date, rows in current.items():
        for cell, book in rows.items():
            if not cell.startswith(("change|","change_opposite|")):
                continue
            key=date.split("-")[0]+"|"+cell
            actual=[r["decision"] for r in book["trace"]]
            meta=acc[key]
            meta["dates"]+=1
            for t in actual:
                meta[str((t//900)*900)]+=1
            clocks[date+"|"+cell]=actual
    count_summary={}
    aliases = counts["alias"]
    for index in ("NIFTY","SENSEX"):
        relevant=[x for k,x in aliases.items() if k.startswith(index+"-")]
        pairs=[abs(r[3]) for x in relevant for r in x["pairs"]]
        count_summary[index]=dict(native=sum(x["native"] for x in relevant),
            minute=sum(x["minute"] for x in relevant), matched=len(pairs),
            exact=sum(x["exact"] for x in relevant), union=sum(x["union"] for x in relevant))
    return dict(counts=count_summary,admission_quarters=dict(acc),admission_clocks=clocks)


if __name__=="__main__":
    current, ref = records("H"), records("F")
    out=compare_windows(current,ref)
    cadence=native_admissions(current,read(HERE/"counts-H.json"))
    write_new(HERE/"window-attribution.json",out)
    write_new(HERE/"event-cadence.json",cadence)
    print("Windows", {k:v for k,v in out["totals"].items() if k.endswith("/1tick/0paise")})
    print("Events",cadence["counts"])
