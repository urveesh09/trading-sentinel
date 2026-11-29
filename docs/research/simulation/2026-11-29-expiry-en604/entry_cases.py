"""One row per cue: what each frozen book did with it. Standard library; reads ledgers only.

    python -B entry_cases.py <new-receipt.json>
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
FILLS = {"normal": "0.25|1|0|0", "strict": "0.25|1|0|1"}


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def clock(seconds):
    return f"{seconds // 3600:02d}:{seconds % 3600 // 60:02d}:{seconds % 60:02d}"


def outcome(book, decision, actionable):
    """FUNDED, NONFILL, NOT_SENT (slot, cooldown, budget or order limit) or NOT_ACTIONABLE."""
    attempt = [a for a in book["trace"] if a["decision"] == decision]
    if not attempt:
        return dict(result="NOT_SENT" if decision in actionable else "NOT_ACTIONABLE")
    orders = [o for o in book["orders"] if o["decision"] == decision and o["side"] == "BUY"]
    if not orders:
        return dict(result=attempt[0]["result"])
    pair = [o for o in book["orders"] if o["key"] == orders[0]["key"]]
    buy, sale = pair
    return dict(result="FUNDED", contract=buy["contract"], fill=clock(buy["proxy_open"]),
                net=sale["premium"] - sale["fees"] - buy["premium"] - buy["fees"], exit=sale["reason"])


def run():
    results = load("money-results.json")
    counts = load("money-counts.json")["sessions"]
    phase = load("EN605-results.json")["sessions"]
    cross = load("EN608-counts.json")["sessions"]
    books = {}
    for name, expected in results["book_hashes"].items():
        raw = (HERE / "_local" / "money-books" / name).read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise ValueError("Money ledger changed " + name)
        books[name[:-5]] = json.loads(raw)["books"]
    nifty, sensex, sums = [], [], defaultdict(int)
    for key, session in sorted(phase.items()):
        if session["index"] != "NIFTY":
            continue
        later = {(e["episode_start"], e["side"]): e for e in session["profiles"]["PHASE2"]}
        for event in session["profiles"]["PHASE1"]:
            consensus = later.get((event["episode_start"], event["side"]))
            row = dict(day=session["day"], side=event["side"], union_clock=clock(event["clock"]),
                       union_votes=event["phases"],
                       consensus_clock=consensus and clock(consensus["clock"]),
                       consensus_wait_seconds=consensus and consensus["clock"] - event["clock"])
            for fill, scenario in FILLS.items():
                actionable = counts[key]["actionable"]
                row[fill] = dict(union=outcome(books[key]["PHASE1|" + scenario], event["clock"],
                                               set(actionable["PHASE1|0"])))
                if consensus:
                    row[fill]["consensus"] = outcome(books[key]["PHASE2|" + scenario], consensus["clock"],
                                                     set(actionable["PHASE2|0"]))
                for book, cell in row[fill].items():
                    sums["NIFTY", fill, book] += cell.get("net", 0)
            nifty.append(row)
    for key, session in sorted(cross.items()):
        capped = {(e["clock"], e["strike"], e["right"]) for e in session["profiles_by_fee"]["0"]["CROSS1250"]}
        for event in session["profiles_by_fee"]["0"]["CROSS_OPEN"]:
            row = dict(day=session["day"], decision=clock(event["clock"]), side=event["side"],
                       strike=event["strike"], right=event["right"], mark=event["mark"],
                       kept_by_old_cap=(event["clock"], event["strike"], event["right"]) in capped)
            for fill, scenario in FILLS.items():
                row[fill] = {}
                for label, profile in (("chosen", "CROSS_OPEN"), ("opposite", "CROSS_OPPOSITE")):
                    cell = outcome(books[key][profile + "|" + scenario], event["clock"],
                                   set(counts[key]["actionable"][profile + "|0"]))
                    row[fill][label] = cell
                    sums["SENSEX", fill, label] += cell.get("net", 0)
            sensex.append(row)
    # Every rupee in these four profile books must be explained by the rows above.
    names = dict(union="PHASE1", consensus="PHASE2", chosen="CROSS_OPEN", opposite="CROSS_OPPOSITE")
    for (index, fill, book), total in sums.items():
        if total != results["summaries"][index][names[book] + "|" + FILLS[fill]]["net"]:
            raise ValueError(f"Case rows do not reconcile: {index} {fill} {book}")
    shapes = {}
    for fill in FILLS:
        tally = Counter()
        for r in nifty:
            union, consensus = r[fill]["union"], r[fill].get("consensus")
            if consensus is None:
                tally["episode_removed_by_consensus:" + union["result"]] += 1
                continue
            tally["kept_episode_waited_" + str(r["consensus_wait_seconds"]) + "s"] += 1
            if union["result"] == consensus["result"] == "FUNDED":
                same = (union["contract"], union["fill"]) == (consensus["contract"], consensus["fill"])
                tally["both_funded_same_contract_and_fill" if same else "both_funded_changed"] += 1
            else:
                tally[f"union_{union['result']}_consensus_{consensus['result']}"] += 1
        shapes[fill] = dict(sorted(tally.items()))
    return dict(scope="Per-cue outcomes from frozen ledgers; amounts in paise after modeled fees",
                nifty_phase_episodes=nifty, sensex_cross_cues=sensex, nifty_consensus_shapes=shapes,
                reconciled_profile_totals=len(sums),
                money_sha256=sha256((HERE / "money-results.json").read_bytes()).hexdigest())


if __name__ == "__main__":
    value = run()
    Path(HERE / sys.argv[1]).open("x", encoding="utf-8", newline="\n").write(
        json.dumps(value, indent=1, sort_keys=True) + "\n")
    print("nifty", len(value["nifty_phase_episodes"]), "sensex", len(value["sensex_cross_cues"]),
          "reconciled", value["reconciled_profile_totals"])
    for fill, tally in value["nifty_consensus_shapes"].items():
        print(fill, tally)
