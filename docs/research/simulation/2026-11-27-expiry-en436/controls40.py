"""Run the predeclared residual-off, fixed-hold and fresh-milestone controls."""
from collections import Counter, defaultdict
from dataclasses import replace
from unittest.mock import patch
import argparse

import adaptive40 as Adaptive
import core40 as C
import entry40 as Entry
import roll40 as Roll
import wallet40 as W
from core40 import A, HERE, R

FREEZE = HERE/"supplemental-controls-freeze.json"
OUTPUT = HERE/"supplemental-controls.json"
LABEL = W.label


def primary_paths(book, plans):
    return {arm: W.path(book, plans, arm, A.MANDATES["PRIMARY"])["metrics"]
            for arm in ("ordinary", "adverse")}


def after_cost_attempts(book, candidates):
    result = {}
    for arm in ("ordinary", "adverse"):
        facts = [LABEL(t, a, arm) for t in book for a in candidates[t.day]]
        n = len(facts)
        result[arm] = dict(actions=n, filled=sum(o.filled is not None for o in facts),
                           net=sum(o.net for o in facts),
                           exits=Counter(o.reason for o in facts))
    return result


def residual_off():
    idx = R.read(HERE/"recovery-index.json")
    results = {}
    for u, book in C.books().items():
        for cell in ("EN438:0001", "EN438:0003"):
            rec = idx[f"{u}|{cell}"]
            f = HERE/"_local"/rec["file"]
            assert R.sha(f) == rec["sha256"]
            outcome = R.read(f)
            covered = {date for _, dates, arm, _ in outcome["windows"] if arm == "ACTUAL" for date in dates}
            rows = [t for t in book if t.day in covered]
            by = {t.day: Entry.plans(t, Entry.Case("CTL438_UNDERLYING_ONLY", source="EVENT"))[0]
                  for t in rows}
            underlying = after_cost_attempts(rows, by)
            results[f"{u}|{cell}"] = dict(tested_dates=len(rows), source_only=underlying,
                                          actual_residual=rec["economics"]["ACTUAL"])
    return results


def held_controls():
    results = {}
    for u, book in C.books().items():
        by = {t.day: Entry.plans(t, Entry.Case("CTL441", source="EVENT"))[0] for t in book}
        for name, h in (("ORIGINAL", 20), ("FIXED_H20", 20), ("FIXED_H40", 40), ("UNCONDITIONAL_KEEP_H10", 10),
                        ("UNCONDITIONAL_KEEP_H20", 20)):
            def bound(t, action, arm):
                if name == "ORIGINAL":
                    return LABEL(t, action, arm)
                if name.startswith("FIXED"):
                    return LABEL(t, replace(action, horizon=h, multiple=10_000), arm)
                base = LABEL(t, action, arm)
                if base.reason in ("TARGET", "TIME") and base.filled is not None and base.sold is not None:
                    y = Adaptive.hold_label(t, action, base, base.decision, h, arm)
                    if y is not None:
                        return y[1]
                return base
            with patch.object(W, "label", bound):
                results[f"{u}|{name}"] = primary_paths(book, by)
    return results


def fresh_milestone():
    original = R.read(HERE/"roll-and-wallet-index.json")
    out = {}
    def destination_policy(t, a, arm):
        return Roll.otm(t, a, arm) if a.contract == "ORIGINAL_OTM" else LABEL(t, a, arm)
    for u, book in C.books().items():
        tapes = {t.day: t for t in book}
        for cell in C.FAMILIES["EN442"]:
            contract = cell["parameters"]["roll"].split("_TO_")[1]
            key = f"{u}|{cell['id']}"
            z = original[key]
            path = HERE/"_local"/z["file"]
            assert R.sha(path) == z["sha256"]
            raw = R.read(path)
            measures = {}
            for arm in ("ordinary", "adverse"):
                by = defaultdict(list)
                count = 0
                for day in raw[f"CLOSE_WITHOUT_REPLACEMENT|{arm}"]["days"]:
                    day_acts = {d[0]: d[3] for d in day["decisions"] if d[2] == "BUY_INTENT"}
                    for o in day["orders"]:
                        if o["kind"] == "SELL" and o["reason"] == "ROLL_SALE":
                            old = C.Action(**day_acts[o["key"]])
                            new = Roll.destination(tapes[day["day"]], old, contract, o["bar"], "ACTIVE")
                            count += 1
                            if new is not None:
                                by[day["day"]].append(replace(new, vintage="ROLL_DESTINATION"))
                with patch.object(W, "label", destination_policy):
                    result = W.path(book, by, arm, None, "FIFO_LOT")["metrics"]
                measures[arm] = dict(confirmed_milestones=count, eligible=sum(map(len, by.values())),
                                     fresh_cash_reference=result)
            out[key] = measures
    return out


def prepare():
    assert not FREEZE.exists()
    R.atomic(FREEZE, dict(files={"controls40.py": R.sha(HERE/"controls40.py")},
                         parents={p: R.sha(HERE/p) for p in ("recovery-index.json", "roll-and-wallet-index.json",
                                                              "adaptive-freeze.json", "entry-freeze-v2.json")},
                         definitions=["Matched test-fold dates for EN438 single residual-off",
                                      "EN441 pure safety-and-deadline 20/40 plus unconditional extra 10/20",
                                      "EN442 destination after same observed sale clocks, fresh independent reset cash"],
                         policy_selection="Controls only, frozen proposal unchanged."))


def score():
    z = Entry.guard(FREEZE)
    assert all(R.sha(HERE/p) == sha for p, sha in z["parents"].items())
    assert not OUTPUT.exists()
    result = dict(EN438=residual_off(), EN441=held_controls(), EN442=fresh_milestone())
    assert len(result["EN438"]) == 4 and len(result["EN441"]) == 10 and len(result["EN442"]) == 12
    R.atomic(OUTPUT, result)
    print("Three matched control groups completed", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=("prepare", "score"))
    (prepare if parser.parse_args().phase == "prepare" else score)()
