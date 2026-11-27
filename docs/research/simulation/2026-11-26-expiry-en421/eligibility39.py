"""Prior-only EN435 parent eligibility and exact fallback accounting."""
from collections import Counter
import forecast39 as F

import run39 as Run
import receipts39 as O
from action39 import HERE, R


FROZEN_PARENT_LANES = {
    "DIRECTION": ("EN422:0006|ACTIVE", "EN422:0001|ACTIVE"),
    "RANGE": ("EN424:0001", "EN424:0001|OTM_PREMIUM"),
    "PAIR": ("EN428:0001", "ATM_STRADDLE_CONDITIONAL_TIME"),
}
FILL_ARMS = ("ordinary", "adverse")


def directional_history(index, u, ids):
    history = {}
    for id in ids:
        record = O.raw_record(index[f"{u}|{id}"])
        history[id] = {a: {d["day"]: d for d in record[f"INDEPENDENT|{a}"]["rows"]} for a in FILL_ARMS}
    return history


def parent_allows(history, ids, earlier):
    parent, control = (history[x] for x in ids)
    both_funded = sum(all(parent[arm][d]["campaigns"] > 0 for arm in FILL_ARMS) for d in earlier)
    both_positive_new = sum(all(parent[arm][d]["net"] > 0 >= control[arm][d]["net"] for arm in FILL_ARMS)
                            for d in earlier)
    details = []
    for arm in FILL_ARMS:
        actual = [parent[arm][d] for d in earlier]
        base = [control[arm][d] for d in earlier]
        net, matched = (sum(d["net"] for d in rows) for rows in (actual, base))
        changed = sum(O.orders(x) != O.orders(y) for x, y in zip(actual, base))
        okay = net > max(0, matched * 1.20) and changed >= 20 and not any(d["unresolved"] for d in actual)
        details.append(dict(arm=arm, net=net, matched=matched, changed=changed, passed=okay))
    return both_funded >= 20 and both_positive_new >= 10 and all(x["passed"] for x in details), {
        "both_funded_dates": both_funded, "both_new_positive_dates": both_positive_new, "comparison": details,
    }


def gates():
    first = O.effective_index("first")
    structure = O.effective_index("structural")
    forecasts = R.read(HERE / "forecast-index.json")
    outcomes = {}
    for u in ("NIFTY", "SENSEX"):
        scoped = {
            "DIRECTION": directional_history(first, u, FROZEN_PARENT_LANES["DIRECTION"]),
            "RANGE": directional_history(structure, u, FROZEN_PARENT_LANES["RANGE"]),
        }
        dates = sorted(scoped["DIRECTION"][FROZEN_PARENT_LANES["DIRECTION"][0]]["ordinary"])
        pair = forecasts[f"{u}|EN428:0001"]
        pair_path = F.CACHE / pair["file"]
        assert R.sha(pair_path) == pair["sha256"]
        fit_rows = R.read(pair_path)["earlier_date_fits"]
        admitted_dates = {d for fit in fit_rows if fit["admitted"]
                          for d in fit["evaluation"] if fit["calibration"][-1] < d}
        days = {}
        for i, date in enumerate(dates):
            previous = dates[max(0, i - 60):i]
            selected, evidence = [], {}
            for family, histories in scoped.items():
                ids = FROZEN_PARENT_LANES[family]
                allow, support = parent_allows(histories, ids, previous)
                evidence[family] = support
                if allow:
                    selected.append(family)
            if date in admitted_dates:
                raise RuntimeError("The earlier-only admitted pair needs a funded wallet")
            days[date] = dict(earlier=previous, eligible=selected, evidence=evidence, pair="NO_ADMITTED_PRIOR_VINTAGE")
        outcomes[u] = days
    return outcomes


def main():
    gate = gates()
    path = HERE / "integration-admission.json"
    if path.exists():
        raise FileExistsError(path)
    R.atomic(path, dict(parents=FROZEN_PARENT_LANES, trailing_days=60,
                         thresholds=dict(both_funded_dates=20, new_positive_dates_both_fills=10,
                                         improvement_fraction=.20, changed_dates_per_fill=20),
                         prior_only=gate))
    counts = {u: Counter(s for row in days.values() for s in row["eligible"]) for u, days in gate.items()}
    print("Activated prior-only parent dates", counts, flush=True)
    if any(counts.values()):
        raise RuntimeError("Eligible non-B replay needs the registered shared-wallet action solver")
    first = R.read(HERE / "first-index.json")
    controls = R.read(HERE / "first-preflight-v2.json")["B_parity"]
    outcome = {}
    for cell in O.families()[435]["cells"]:
        capital = cell["parameters"]["capital"]
        legacy = capital == "LEGACY_TURNOVER"
        outcome[cell["id"]] = dict(status="NO_NEW_SOURCE", eligible_days={u: 0 for u in gate},
                                  displaced_B_winners=0, exact_legacy_B=legacy,
                                  fallback=controls if legacy else {
                                      u: {k: v for k, v in first[f"{u}|EN421:0005|B"]["metrics"].items()
                                          if k.startswith(("PRIMARY|", "FLOOR20000|"))} for u in gate},
                                  fallback_convention="Exact inherited B" if legacy else
                                  "EN421 one-slot B with FIFO release and six-campaign allowance",
                                  solver_tested=False)
    O.save("EN435", dict(status="NO_NEW_SOURCE", exposure="EXPOSED_DATES", gate_file=path.name,
                          cell_results=outcome, materialized_auxiliary_actions=0))


if __name__ == "__main__":
    main()
