"""Independent check of archived EN375 minute-bank decisions and linear model legs."""
from collections import Counter
import math
from unittest.mock import patch

import repair_audit37 as A
from replay37 import HERE, R


def checker(count):
    old = A.H.PLUGINS['WINNER']
    predict = A.H.predict

    def review(t, i, st, g, bids, net, x):
        state = g.get('state36') or {}
        arming = state.get('armed')
        prior_hits = state.get('hits', 0)
        checked = []

        def model(name, tape, features):
            mean, reduced, vintage = predict(name, tape, features)
            if features is not None and vintage is not None and vintage['status'] == 'READY':
                h = vintage['head']
                value = h['intercept'] + math.fsum(
                    min(5., max(-5., (v - m) / d)) * c for v, m, d, c in
                    zip(features, h['med'], h['mad'], h['coef'], strict=True))
                assert math.isclose(value, mean, rel_tol=1e-12, abs_tol=1e-9)
                if reduced is not None:
                    assert math.isclose(value - vintage['cushion'], reduced, rel_tol=1e-12, abs_tol=1e-9)
                checked.append(None if vintage['cushion'] is None else value - vintage['cushion'])
                count['ready_model_reads'] += 1
            else:
                assert mean is None and reduced is None
                checked.append(None)
                count['unavailable_model_reads'] += 1
            return mean, reduced, vintage

        with patch.object(A.H, 'predict', model):
            actual = old(t, i, st, g, bids, net, x)
        now = float(t.minute[i])
        if arming is None and (x.get('control') == 'UNARMED' or net >= x['arm_R'] * g['R']):
            arming = now
        expected = None
        n = sum(p['open'] for p in g['positions'])
        if arming is None:
            assert not checked
        elif x['trigger'] == 'FIXED_HOLD':
            expected = ('HOLD_END36', n) if now - arming >= x['hold'] else None
        else:
            stalled = i >= 4 and t.minute[i - 4] == now - 4 and g['d'] * (t.close[i] - t.close[i - 4]) <= 0
            model_bad = bool(checked and checked[0] is not None and checked[0] < 0)
            condition = {'STALL': stalled, 'BOTH': stalled and model_bad, 'VALUE_NEGATIVE': model_bad}[x['trigger']]
            if prior_hits + 1 >= 2 and condition:
                expected = 'BANK36', n
                count['decisions_with_value_leg_checked'] += int(x['trigger'] in ('VALUE_NEGATIVE', 'BOTH'))
        assert actual == (expected or (None, None)), (t.day, i, expected, actual)
        count['reviews'] += 1
        return actual
    return review


def main():
    A.verify_head_inputs()
    A.Old.load_heads()
    index = R.read(A.ARCHIVE)
    rows = {}
    for case in A.Old.REG.values():
        if case.family != 375 or 'MINUTE' not in case.lanes:
            continue
        for u, b in A.Run.books().items():
            for ctl in A.Old.controllers(case):
                key = f'{case.id}|MINUTE|{u}|{ctl}'
                item = index[key]
                file = A.Old.CACHE / item['file']
                assert R.sha(file) == item['sha256']
                n = Counter()
                with patch.dict(A.H.PLUGINS, {'WINNER': checker(n)}):
                    actual = R.clean(A.Old.score_one(A.Old.calendar_book(u, b), case, ctl))
                assert actual == R.read(file), key
                rows[key] = n
    R.atomic(HERE / 'bank-model-check.json', R.clean(dict(book_records=len(rows), counts=rows,
             scope='Every EN375 minute-policy and controller book. Native seconds excluded. Uses original causal held features but independently checks linear output, arming and persistent decision.')))
    print('EN375 archived minute books independently checked', len(rows), flush=True)


if __name__ == '__main__':
    main()
