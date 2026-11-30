"""EN625 exposure ledger for the 42 older SENSEX expiries (metadata and saved results only).

Reads committed study files, never market rows:
* presence625.json (this folder) for the 42 dates with a >= 40-contract option panel;
* EN161 round activity-map14.json for the 24 SENSEX_TRANSPORT dates;
* EN161 round tails14.json for EN166:0004 (CROSS's capped ancestor) on those dates;
* EN564 roster.json for the exposure label of each SENSEX date;
* the C1 register and the NIFTY expiry list of the economics coverage (shared dates).

    python exposure625.py <out.json>
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SIM = HERE.parents[1]


def load(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def main(out):
    presence = load(HERE / "presence625.json")["older_sensex"]
    panel = sorted(d for d, v in presence.items() if v["option_1minute_contracts"] >= 40)
    activity = load(SIM / "2026-11-21-expiry-en161/activity-map14.json")
    transport = sorted(activity["EN163:0001|SENSEX_TRANSPORT"].keys())
    tails = (SIM / "2026-11-21-expiry-en161/tails14.json").read_text(encoding="utf-8")
    m = re.search(r'"EN166:0004\|SENSEX_TRANSPORT":\{"exit_net":(\{[^}]*\}),"five_x":\d+,"funded":\d+,"parents":(\d+)', tails)
    ancestor = {"exit_net": json.loads(m.group(1)), "trades": int(m.group(2))}
    ancestor["net"] = round(sum(ancestor["exit_net"].values()), 2)
    roster = load(SIM / "2026-11-28-expiry-en564/roster.json")
    rows = roster if isinstance(roster, list) else next(v for v in roster.values() if isinstance(v, list))
    labels = {r["date"]: r.get("status") for r in rows if isinstance(r, dict) and r.get("index") == "SENSEX"}
    c1 = set(load(SIM / "expiry_replay/protected-sessions.json")["c1"])
    nifty = set(load(SIM / "2026-11-27-expiry-en476/economics-coverage43.json")["days"]["NIFTY"])
    shared = sorted(d for d in panel if d in nifty)
    g2 = sorted(set(transport) | set(shared))
    g1 = [d for d in panel if d not in g2]
    result = {
        "panel_dates": panel,
        "panel_count": len(panel),
        "missing_same_day_option_panel": sorted(set(presence) - set(panel)),
        "G1_never_scored_by_an_EN_option_rule": g1,
        "G2_transport_or_shared_with_a_NIFTY_expiry": g2,
        "transport_dates_EN136_to_EN211": transport,
        "shared_with_NIFTY_expiry": shared,
        "EN166_0004_capped_ancestor_on_transport_dates": ancestor,
        "EN564_roster_labels": {d: labels.get(d) for d in panel},
        "in_C1": sorted(d for d in panel if d in c1),
        "note": "Index minutes and single-strike one-second option rows of these dates were downloaded "
                "earlier by other programmes; EN564 labels them UNKNOWN_EXPOSURE. Request 12 says the "
                "newly acquired older SENSEX values stay sealed pending research authorisation.",
    }
    pathlib.Path(out).write_text(json.dumps(result, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
