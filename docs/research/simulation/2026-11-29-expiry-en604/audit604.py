"""Bounded cache/reference audit. No new policies or outcome pricing."""
from dataclasses import replace
import gc
import sys
import numpy as np

import study604 as S


def audit():
    L7 = S.M.data8.L7
    L7.L5.install()
    L4 = L7.L4
    rules = (L7.E032, L7.E03_ENV)
    chosen = []
    for index, dates in S.scopes().items():
        for year in sorted({d[:4] for d in dates}):
            chosen.append((index, next(d for d in dates if d.startswith(year))))
    outputs, comparisons = {}, 0
    planted, cleared = False, False
    for reverse in (False, True):
        for index, day in (list(reversed(chosen)) if reverse else chosen):
            tape = S.M.session(index, day)
            with S.own_signal_scope(tape):
                own = [np.array(L4.M.directions(tape, rule)).copy() for rule in rules]
            key = index + "-" + day
            hashes = [S.hash_json(row.tolist()) for row in own]
            if key in outputs:
                if hashes != outputs[key]:
                    raise ValueError("Date-order cache isolation failed")
                comparisons += len(rules)
            outputs[key] = hashes
            if not planted:
                rule = rules[0]
                ck = (id(tape),) + tuple(getattr(rule, k) for k in
                     ("setup", "look", "efficiency", "stretch", "start", "end", "confirmation"))
                lab = L4.M.L
                marker = np.full(tape.n, 7, dtype=np.int8)
                lab.CACHE[ck] = marker
                planted = np.array_equal(L4.M.directions(tape, rule), marker)
                with S.own_signal_scope(tape):
                    safe = np.array(L4.M.directions(tape, rule)).copy()
                    cleared = np.array_equal(safe, own[0])
                try:
                    with S.own_signal_scope(tape):
                        L4.M.directions(tape, rules[1])
                        raise RuntimeError("test cleanup")
                except RuntimeError:
                    pass
                if any(isinstance(k, tuple) and k and k[0] == id(tape) for k in lab.CACHE):
                    raise ValueError("Exception left a stale cache entry")
            del tape
            gc.collect()
    if not planted or not cleared:
        raise ValueError("Deterministic collision test did not expose and clear the hazard")
    blocked = []
    for index, day in (("NIFTY", "2026-11-23"), ("SENSEX", "2026-11-19")):
        try:
            S.admitted(index, day)
        except PermissionError:
            blocked.append(index + "-" + day)
        else:
            raise ValueError("Reserved session passed pre-access admission")
    return dict(family="EN604", scope="Bounded direction/cache mechanics, not all historical results",
                witness_dates=outputs, comparisons=comparisons, deterministic_collision_exposed=bool(planted),
                scope_restored_correct_array=bool(cleared), exception_cleanup=True, blocked_before_data=blocked,
                old_studies_not_globally_certified=True, money_scored=False,
                prior_receipts={n:S.digest(S.PRE/n) for n in ("EN596-cache.json", "table-parity.json")})


if __name__ == "__main__":
    value = audit()
    S.result(S.HERE / sys.argv[1], value)
    print("EN604 PASS", len(value["witness_dates"]), "bounded dates; no money")
