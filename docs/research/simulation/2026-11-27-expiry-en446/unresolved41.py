"""Check the absence of permitted sales for every open minute-lane writeoff."""
from collections import Counter

from audit41 import ARM_NAMES, Old, arm_at, close_predicate, walks
from common41 import HERE, OUT, R, sha, tapes
from action41 import C


def main():
    target = HERE / "unresolved-verification.json"
    assert not target.exists()
    panel = tapes()
    checked = Counter()
    example = []
    receipt = R.read(HERE / "verification.json")["files"]
    for index in ("repair", "deterministic", "learn", "learn-stress", "session", "wait",
                  "held", "policy", "integration-follow"):
        rows = R.read(HERE / (index+"-index.json"))
        if index in ("deterministic", "integration-follow"):
            rows = rows["rows"]
        for name, info in rows.items():
            u = name.split("|")[0]
            file = OUT / info["file"]
            if index == "learn-stress" and not any(w["unresolved"] for w in info["metrics"].values()):
                continue
            assert sha(file) == receipt[file.name] == info["sha256"]
            for keys, days, _ in walks(R.read(file)):
                arm = arm_at(keys)
                for d in days:
                    if not d["unresolved"]:
                        continue
                    t = panel[u, d["day"]]
                    spec = C.R.L4.spec_of(t)
                    if d["orders"] and "side" in d["orders"][0]:
                        checked["legacy_open_outside_price_scope"] += d["unresolved"]
                        continue
                    a = {r[0]: r[3] for r in d["decisions"] if r[2] == "BUY_INTENT"}
                    exit_checks = {r[0]: r[1] for r in d["decisions"] if r[2] == "UNRESOLVED"}
                    live = {}
                    for o in d["orders"]:
                        if o["kind"] == "BUY":
                            live[o["key"]] = o
                        else:
                            del live[o["key"]]
                    assert len(live) == d["unresolved"]
                    for key, start in live.items():
                        orig = a[key]
                        flat = orig.get("flat", 914)
                        decision = exit_checks.get(key)
                        if decision is None:
                            assert not any(close_predicate(t, orig, start["bar"], k, start["gross"]+start["fee"], spec)
                                           for k in range(start["bar"], t.n))
                            checked["missing_decision_tail"] += 1
                            continue
                        delay = int(arm == "sale_delay")
                        options = [k for k in range(decision+1, t.n)
                                   if t.minute[decision]+delay <= t.minute[k]-1 <= flat and
                                   Old.price(t, k, orig["j"], False, arm, decision) is not None]
                        assert not options, (name, d["day"], options)
                        checked["no_legal_sale"] += 1
                        if name == "SENSEX|EN450:0006" and arm == "sale_delay":
                            example.append(dict(date=t.day, booked_loss_paid=start["gross"]+start["fee"],
                                                decision=int(t.minute[decision]), flat=flat,
                                                first_permitted_arrival=int(t.minute[decision])+delay))
    R.atomic(target, dict(counts=checked, sensex_40m_sale_delay=example,
                          scope="All open minute-lane tranches; legacy fee/cash was already covered."))
    print(checked, example, flush=True)


if __name__ == "__main__":
    main()
