"""Generate one independently auditable outcome receipt per registered family."""
from collections import defaultdict
from pathlib import Path

import entry40 as Entry
import forecast40 as F
import wallet40 as W
from core40 import A, FAMILIES, HERE, R
from run39 import reference

SOURCES = {
    "EN436": "entry-index.json",
    "EN437": "entry-index.json",
    "EN438": "recovery-index.json",
    "EN439": "forecast-index.json",
    "EN440": "adaptive-index.json",
    "EN441": "adaptive-index.json",
    "EN442": "roll-and-wallet-index.json",
    "EN443": "information-index.json",
    "EN444": "forecast-index.json",
    "EN445": "integration-index.json",
}
VERDICTS = {
    "EN436": ("ECONOMIC_FAIL", "Smaller attainable targets paid on some dates. Robust after-cost improvements over the matched half-premium control did not survive concentration and fill checks."),
    "EN437": ("ECONOMIC_FAIL", "Intrinsic-time confirmation expanded decision coverage. Later fillable moves did not cover paid losses across both fills."),
    "EN438": ("ECONOMIC_FAIL", "Residual recovery reached fixed-contract and non-atomic pair economics. Every primary cell lost in at least one fill arm, so no funded pair schedule was opened."),
    "EN439": ("ECONOMIC_FAIL", "All primary chronological fits ran. No window passed both prior sequential wallet gates."),
    "EN440": ("ECONOMIC_FAIL", "Deterministic routing ran. The positive SENSEX B-clock case is an ITM2 alias and loses its ordinary gain after two winners. Learned route calibration support was unreachable."),
    "EN441": ("INCONCLUSIVE_SUPPORT", "NIFTY had four reachable windows per fill; SENSEX had none. A joint-arm learned keep policy was never enabled."),
    "EN442": ("ECONOMIC_FAIL", "Both sides of non-atomic replacements were confirmed by the same FIFO journal. All rolled primary books lost under both fills."),
    "EN443": ("ECONOMIC_FAIL", "Six NIFTY historical information arms fit and failed their sequential economics gates. Publication-age proof and valid SENSEX OI were unavailable."),
    "EN444": ("ECONOMIC_FAIL", "All primary chronological history and pooling lanes fit. Changed shadow rankings did not pass the earlier-date funding rule."),
    "EN445": ("ECONOMIC_FAIL", "An auxiliary was eligible on one NIFTY expiry with no B decision clocks and reduced net under both fills. The ranked lane reverted to B; displacement by simultaneous intent remains untested."),
}


def attribution(rows, base):
    a = {x["day"]: x["net"] for x in rows}
    b = {}
    remaining = 0
    for x in base:
        now = round(x["P"]*100)
        b[x["day"]] = now-remaining
        remaining = now
    assert a.keys() == b.keys()
    return dict(
        positive_only_here=[d for d, y in a.items() if y > 0 >= b[d]],
        negative_only_here=[d for d, y in a.items() if y < 0 <= b[d]],
        positive_only_in_B=[d for d, y in b.items() if y > 0 >= a[d]],
        changed_net_dates=sum(a[d] != b[d] for d in a),
        both_positive=sum(a[d] > 0 and b[d] > 0 for d in a),
        net_difference_from_B=sum(a.values())-sum(b.values()),
        note="Separate wallet books on the same requested dates. This is date attribution, not shared causation.")


def receipts():
    dest = HERE/"family-results"
    dest.mkdir(exist_ok=True)
    baselines = {u: reference(u)["wallet"] for u in ("NIFTY", "SENSEX")}
    audited = R.read(HERE/"verification.json")
    assert audited["status"] == "PASS"
    for family, source in SOURCES.items():
        index = R.read(HERE/source)
        ids = {v["id"] for v in FAMILIES[family]}
        suffix = family[2:]
        registered, controls, dates = {}, {}, {}
        for k, v in index.items():
            if k in ids or any(c in k and not k.endswith(("CONTROL", "RANDOM", "REVERSE", "NO_COST")) for c in ids):
                registered[k] = v
            elif ("CTL"+suffix+"_" in k or ("EN436:" in k and family == "EN436" and k.endswith("OTM_CONTROL"))
                  or (family == "EN437" and ("EN437:" in k and k.count("|") == 2))):
                controls[k] = v
        assert all(any(c in k for k in registered) for c in ids), family
        if family in ("EN436", "EN437", "EN440"):
            for key, rec in registered.items():
                u = key.split("|")[0]
                raw = R.read(HERE/"_local"/rec["file"])
                node = raw if family != "EN440" else raw["paths"]
                for arm in F.ARMS:
                    run = node.get("PRIMARY|"+arm)
                    if run:
                        dates[key+"|"+arm] = attribution(run["days"], baselines[u][arm]["days"])
        elite = {u: {a: {k: b[a][k] for k in ("P", "liq_dd", "wallet")}
                    for a in F.ARMS} for u, b in baselines.items()}
        status, verdict = VERDICTS[family]
        R.atomic(dest/(family+".json"), dict(family=family, status=status, verdict=verdict,
                                             primary_count=len(ids), ids=sorted(ids), cases=registered,
                                             controls={k: {f: v[f] for f in ("file", "sha256")} for k, v in controls.items()},
                                             source=source, source_sha256=R.sha(HERE/source),
                                             dates_vs_exact_B=dates, exact_B_primary_rupees=elite,
                                             research_only=True, input_fidelity="BAR_LIFECYCLE_EXPOSED"))


if __name__ == "__main__":
    receipts()
