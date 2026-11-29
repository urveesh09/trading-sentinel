"""Replacement for EN604's date-order comparison, on witnesses that actually signal.

EN604-results.json compared ten arrays that were all zero, so a signal leaked
between those dates could not have been seen. Here each witness carries a signal,
the arrays differ between dates, and one date's real array is planted under
another tape's key. No money.

    python -B audit604_signals.py <new-receipt.json>
"""
import gc
import sys

import numpy as np

import study604 as S


def run():
    L7 = S.M.data8.L7
    L7.L5.install()
    L4 = L7.L4
    rules = dict(E032=L7.E032, E03_ENV=L7.E03_ENV)

    def own(tape, rule):
        with S.own_signal_scope(tape):
            return np.array(L4.M.directions(tape, rule)).copy()

    # First chronological date per index and year on which each rule is not silent.
    witnesses, scanned, silent_scanned = {}, 0, 0
    for index, dates in S.scopes().items():
        for year in sorted({d[:4] for d in dates}):
            wanted = set(rules)
            for day in (d for d in dates if d.startswith(year)):
                tape = S.M.session(index, day)
                scanned += 1
                arrays = {name: own(tape, rule) for name, rule in rules.items()}
                silent_scanned += not any(a.any() for a in arrays.values())
                found = {name for name in wanted if arrays[name].any()}
                if found:
                    witnesses[index, day] = {name: S.hash_json(a.tolist()) for name, a in arrays.items()}
                    wanted -= found
                del tape
                gc.collect()
                if not wanted:
                    break
    for name in rules:
        distinct = {row[name] for row in witnesses.values()}
        if len(distinct) < 2:
            raise ValueError("Witness arrays cannot expose a date swap: " + name)
    # Reverse date order with the two rules interleaved, then forward again.
    comparisons, nonzero_comparisons = 0, 0
    order = list(witnesses)
    for sequence, names in ((order[::-1], ("E03_ENV", "E032")), (order, ("E032", "E03_ENV", "E032"))):
        for index, day in sequence:
            tape = S.M.session(index, day)
            for name in names:
                array = own(tape, rules[name])
                if S.hash_json(array.tolist()) != witnesses[index, day][name]:
                    raise ValueError(f"Date or rule order changed a signal: {index} {day} {name}")
                comparisons += 1
                nonzero_comparisons += bool(array.any())
            del tape
            gc.collect()
    # The real hazard: another date's real, non-empty array sits under this tape's key.
    planted = None
    for name, rule in rules.items():
        donors = [(k, row) for k, row in witnesses.items() if row[name] != S.hash_json([0] * 375)]
        (first, row_a), (second, row_b) = donors[0], next(d for d in donors[1:] if d[1][name] != donors[0][1][name])
        donor = S.M.session(*first)
        foreign = own(donor, rule)
        victim = S.M.session(*second)
        key = (id(victim),) + tuple(getattr(rule, k) for k in
                                    ("setup", "look", "efficiency", "stretch", "start", "end", "confirmation"))
        L4.M.L.CACHE[key] = foreign
        served = np.array(L4.M.directions(victim, rule))
        guarded = own(victim, rule)
        if S.hash_json(served.tolist()) != row_a[name] or S.hash_json(guarded.tolist()) != row_b[name]:
            raise ValueError("Planted real-signal collision did not behave as stated " + name)
        planted = (planted or []) + [dict(rule=name, donor="-".join(first), victim="-".join(second),
                                          unguarded_returned_donor_signal=True, guarded_returned_own=True)]
        L4.M.L.CACHE.pop(key, None)
    return dict(family="EN604", scope="Non-vacuous replacement for the witness-date comparison; bounded witnesses only",
                original_receipt_all_witnesses_silent=True, scanned_dates=scanned,
                silent_dates_among_scanned=silent_scanned,
                witnesses={f"{i}-{d}": v for (i, d), v in witnesses.items()},
                comparisons=comparisons, comparisons_with_a_signal=nonzero_comparisons,
                planted_real_signal=planted, money_scored=False,
                still_unaudited="Older date-by-date studies and the native P21 archive")


if __name__ == "__main__":
    value = run()
    S.result(S.HERE / sys.argv[1], value)
    print("witnesses", len(value["witnesses"]), "scanned", value["scanned_dates"], "comparisons",
          value["comparisons"], "with signal", value["comparisons_with_a_signal"], "planted", len(value["planted_real_signal"]))
