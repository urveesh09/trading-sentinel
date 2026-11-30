"""Date-level mean, spread and t of SENSEX CROSS's chosen net, direction edge and cost.

Reads only the committed EN615 cue rows (results615.json, isolated purchases).
No market data, no new price. Paise are converted to rupees.

    python net_t625.py <out.json>
"""
import collections
import json
import math
import pathlib
import statistics
import sys

SRC = pathlib.Path(__file__).resolve().parents[2] / "2026-11-29-expiry-en615/results615.json"


def summary(values):
    v = list(values)
    m, s = statistics.mean(v), statistics.stdev(v)
    return {"dates": len(v), "mean": round(m, 1), "sd": round(s, 1), "t": round(m / (s / math.sqrt(len(v))), 2)}


def main(out):
    rows = json.loads(SRC.read_text(encoding="utf-8"))["cue_rows"]["CROSS|SENSEX"]
    result = {"source": "2026-11-29-expiry-en615/results615.json", "list": "CROSS|SENSEX", "levels": {}}
    for level in ("1", "20", "40"):
        net, edge, cost = (collections.defaultdict(float) for _ in range(3))
        for row in rows:
            iso = row["isolated"][level]
            c, o = iso["CHOSEN"], iso["OPPOSITE"]
            if c.get("filled") and o.get("filled"):
                net[row["day"]] += c["net"] / 100
                edge[row["day"]] += (c["net"] - o["net"]) / 200
                cost[row["day"]] += (c["net"] + o["net"]) / 200
        result["levels"][level] = {"chosen_net": summary(net.values()),
                                   "edge": summary(edge.values()),
                                   "average_of_sides": summary(cost.values())}
    pathlib.Path(out).write_text(json.dumps(result, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1])
