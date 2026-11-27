"""Read-only predecessor audit and analytic detection bounds; no strategy scoring."""
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OLD = HERE.with_name("2026-11-27-expiry-en486")
CADENCE = HERE.with_name("2026-11-27-expiry-en476") / "cadence43.json"
GATE = HERE.with_name("2026-11-27-expiry-en446") / "repair41.py"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render():
    sys.path.insert(0, str(OLD))
    import inference44 as original
    import numpy as np

    gate_source = GATE.read_text(encoding="utf-8")
    learning_source = (OLD / "learning44.py").read_text(encoding="utf-8")
    assert 'v["campaigns"] >= 10' in gate_source
    assert 'v["funded_dates"] >= 5' in gate_source
    assert 'choice[:,1:] = -1' in learning_source
    assert 'verify = slice(start-10,start)' in learning_source
    counts = {}
    for name, row in read(CADENCE).items():
        mask = [int(n > 0) for n in row["funded"]]
        every = [sum(mask[k:k+10]) for k in range(len(mask)-9)]
        used = [sum(mask[k-10:k]) for k in range(45, len(mask), 5)]
        counts[name] = dict(total_dates=len(mask), source_eligible=sum(mask),
                            max_any_ten=max(every), max_used_ten=max(used),
                            max_campaigns_per_source_date=1,
                            minimum_required_campaigns=10,
                            campaign_threshold_attainable=max(used) >= 10)
        assert not counts[name]["campaign_threshold_attainable"]

    bets = tuple(original.BET)
    threshold = 1 / original.LEVEL

    def upper(maximum, n):
        return math.fsum((1 + fraction * maximum) ** n for fraction in bets) / len(bets)

    bounds = {}
    for label, maximum in (("MODERATE_ALT", .065), ("RARE_ALT", .40)):
        rows = {}
        for n in (25, 36, 200):
            independent = upper(maximum, n)
            actual = float(np.exp(original.e_logs(np.full((1, n), maximum)))[0, -1])
            assert math.isclose(independent, actual, rel_tol=2e-12)
            rows[str(n)] = dict(even_all_maximum_wins=independent,
                                predecessor_implementation=actual,
                                crossing_possible=independent >= threshold)
        first = next(n for n in range(1, 2001) if upper(maximum, n) >= threshold)
        bounds[label] = dict(max_cash_normalized_return=maximum,
                             observations=rows, first_all_maximum_crossing=first)
    assert bounds["MODERATE_ALT"]["first_all_maximum_crossing"] == 261
    assert bounds["RARE_ALT"]["first_all_maximum_crossing"] == 45
    assert not bounds["MODERATE_ALT"]["observations"]["200"]["crossing_possible"]

    summary, inputs = {}, [CADENCE, GATE, Path(original.__file__), OLD / "learning44.py",
                          OLD / "delivery44.json", OLD / "verification44.json",
                          OLD / "quote44.json", OLD / "recorded44.json"]
    for index in ("NIFTY", "SENSEX"):
        for source in ("B", "L", "P21"):
            path = OLD / f"economic-{index}-{source}.json"
            inputs.append(path)
            receipt = read(path)
            summary[index + "|" + source] = {
                arm: {key: receipt["lanes"]["RAW_UNITS|BASE"][arm]["PRIMARY"][key]
                      for key in ("net", "net_2026", "gross", "fees", "filled_dates",
                                  "campaigns", "without_top")}
                for arm in ("ordinary", "adverse")}
            for arm, row in summary[index + "|" + source].items():
                assert row["gross"] - row["fees"] == row["net"]

    delivery = read(OLD / "delivery44.json")
    outcomes = Counter(status for row in delivery["families"].values() for status in row["cells"].values())
    assert len(delivery["families"]) == 15 and sum(outcomes.values()) == 45
    quote = read(OLD / "quote44.json")
    quotes = {key: {field: row[field] for field in ("net_paise", "campaigns", "unresolved")}
              for key, row in quote["results"].items() if "|SOURCE_LIMIT|" in "|" + key + "|"}
    return dict(baseline="4a27b175", predecessor_family_count=15, predecessor_contrasts=45,
                statuses=dict(outcomes), gate_capacity=counts,
                cash_evidence=dict(bets=bets, threshold=threshold, worlds=bounds,
                    scope="Exact attainable cash-mixture bounds, not new market profits or full-pipeline FPR"),
                economic_units="integer paise; dated charge/volume proxies; PRIMARY controller",
                economic=summary, source_limit_quotes=quotes,
                independently_reopened_inputs={p.relative_to(ROOT).as_posix(): digest(p) for p in inputs},
                limitations=["No new strategy score", "No independent reconstruction of all market signals",
                    "No full synthetic resimulation or claim of universal error rate",
                    "Analytic impossibility applies to stated frozen masks, rule and support maxima"])


if __name__ == "__main__":
    result = render()
    path = HERE / "review45.json"
    serialized = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if path.exists():
        assert read(path) == json.loads(serialized), "Retain the old receipt; create a versioned correction"
    else:
        path.write_text(serialized, encoding="utf-8", newline="\n")
    print("15 predecessor families; 45 dispositions; six sparse gate bounds; six cash bounds independently checked")
