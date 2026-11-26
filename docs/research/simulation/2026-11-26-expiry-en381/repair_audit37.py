"""Reproduce and audit the EN376–378 repair on the same archived minute data."""
from collections import Counter
from contextlib import contextmanager
import math
import sys
from unittest.mock import patch

import repair37 as Fix
import run37 as Run
from replay37 import HERE, R, P

Old, H = Fix.Old, Fix.H
ARMS = ('ordinary', 'adverse')
ARCHIVE = Old.HERE / 'ledger-index36.json'


@contextmanager
def installed():
    # The old dispatcher stores a function object. Rebinding the module name
    # alone leaves that dispatcher using its original runner.
    with Fix.installed(), patch.dict(H.PLUGINS, {'RUNNER': Fix.supported_runner}):
        yield


def verify_head_inputs():
    expected = R.read(Old.HERE / 'freeze36.json')['inputs']
    paths = [Old.SP.path(name, und)
             for name in ('HEAD:CONT', 'HEAD:CHECK0.5', 'HEAD:CHECK1.0', 'HEAD:ADD0.125', 'HEAD:ADD0.25',
                          'VAL:' + Fix.Labels.V0_POLICY)
             for und in ('NIFTY', 'SENSEX')]
    for path in paths:
        assert R.sha(path) == expected['forecast36/' + path.name], path
    return {p.name: R.sha(p) for p in paths}


def requested():
    return [c for c in Old.REG.values() if c.family in (376, 377, 378)]


def baseline_support():
    ix = R.read(P.HERE / 'ledger-index34.json')
    out = {}
    for u, book in Run.books().items():
        ref = ix[f'REF34:B|MINUTE|{u}|PRIMARY']
        file = P.CACHE / ref['file']
        assert R.sha(file) == ref['sha256']
        z = R.read(file)
        days = [d for d in z['days']['adverse'] if d['groups']]
        dates = [t.day for t in book]
        max_fit = max((sum(d['day'] in dates[max(0, i - 60):max(0, i - 10)] for d in days)
                       for i in range(10, len(dates))), default=0)
        max_cal = max((sum(d['day'] in dates[i - 10:i] for d in days)
                       for i in range(10, len(dates))), default=0)
        out[u] = dict(dates=len(dates), funded_dates=len(days), funded_campaigns=sum(len(d['groups']) for d in days),
                      max_funded_dates_in_fit=max_fit, max_funded_dates_in_calibration=max_cal,
                      fit_required=30, calibration_required=10, archive_sha=ref['sha256'])
    return out


def check_dispatch():
    from types import SimpleNamespace
    t = SimpleNamespace(minute=[800])
    x = dict(checkpoint_gain=.5, retain='MEAN', runner_fraction=.25)
    group = dict(id='fixture', anchor=dict(j=0, entry=10), positions=[dict(open=2)])
    state = dict(runner=None, checkpoint=None)
    st = dict(trace=[])
    orig = H.PLUGINS['RUNNER']
    with patch.object(H, 'state', return_value=state), patch.object(H, 'head', return_value=None), installed():
        assert H.PLUGINS['RUNNER'](t, 0, st, group, {0: 15}, 0, x) == (None, None)
        assert state['checkpoint'] is None and st['trace'][0]['event'] == 'RUNNER_NOT_ADAPTED37'
    assert H.PLUGINS['RUNNER'] is orig


def prepare():
    z = HERE / 'repair-freeze.json'
    assert not z.exists()
    check_dispatch()
    heads = verify_head_inputs()
    Old.load_heads()
    ix = R.read(ARCHIVE)
    rows = {}
    for c in requested():
        for u, b in Run.books().items():
            key = f'{c.id}|MINUTE|{u}|PRIMARY'
            item = ix[key]
            path = Old.CACHE / item['file']
            assert R.sha(path) == item['sha256']
            base = R.read(path)
            candidates = {z['day']: z for z in base['days']['adverse']}
            day = next((d for d, z in candidates.items() if z['groups']), next(iter(candidates)))
            t = next(t for t in b if t.day == day)
            old = Old.day(t, c)
            assert old == candidates[day], (key, day)
            with installed():
                fixed = Old.day(t, c)
            if c.context == Old.V0:
                assert all(g['policy36'] == Fix.Labels.POLICIES[Fix.Labels.V0_POLICY] for g in fixed['groups'])
            rows[key] = dict(day=day, archive_sha=item['sha256'],
                             old_funded=len(old['groups']), intended_funded=len(fixed['groups']))
    R.atomic(z, R.clean(dict(implementation=R.sha(HERE / 'repair37.py'), audit_source=R.sha(HERE / 'repair_audit37.py'),
             input_freeze=R.sha(HERE / 'freeze.json'), archive_index=R.sha(ARCHIVE), head_inputs=heads,
             sample_parity=rows, baseline_support=baseline_support(),
             scope='EN376-378 independent-session minute cases, ordinary and adverse. Old policy and unchanged controls retained.')))
    print(f'Exact selected-day archived parity on {len(rows)} books. Actual runner dispatcher fixture passes.', flush=True)


def verify_linear(original, counters):
    def predict(name, t, x):
        value, reduced, model = original(name, t, x)
        if model is None or model.get('status') != 'READY' or x is None:
            assert value is None and reduced is None
            counters['unsupported_model_reads'] += 1
        else:
            h = model['head']
            forecast = h['intercept'] + math.fsum(
                max(-5., min(5., (a - m) / s)) * w
                for a, m, s, w in zip(x, h['med'], h['mad'], h['coef'], strict=True))
            assert math.isclose(value, forecast, rel_tol=1e-12, abs_tol=1e-9)
            if model['cushion'] is None:
                assert reduced is None
            else:
                assert math.isclose(reduced, forecast - model['cushion'], rel_tol=1e-12, abs_tol=1e-9)
            counters['reconstructed_model_reads'] += 1
        return value, reduced, model
    return predict


def score():
    z = R.read(HERE / 'repair-freeze.json')
    assert z['audit_source'] == R.sha(HERE / 'repair_audit37.py')
    assert z['implementation'] == R.sha(HERE / 'repair37.py')
    assert z['input_freeze'] == R.sha(HERE / 'freeze.json')
    assert z['archive_index'] == R.sha(ARCHIVE) and z['head_inputs'] == verify_head_inputs()
    assert not R.git('status', '--porcelain', '--', str(HERE / 'repair_audit37.py'), str(HERE / 'repair-freeze.json'))
    Run.verify_freeze()
    assert not (HERE / 'repair-results.json').exists()
    Old.load_heads()
    ix = R.read(ARCHIVE)
    rows = {}
    for c in requested():
        for u, b in Run.books().items():
            key = f'{c.id}|MINUTE|{u}|PRIMARY'
            item = ix[key]
            path = Old.CACHE / item['file']
            assert R.sha(path) == item['sha256']
            base = R.read(path)
            tapes = {t.day: t for t in b}
            counter = Counter()
            cases = {}
            for arm in ARMS:
                old_total = new_total = 0.
                changes = []
                for archived in base['days'][arm]:
                    t = tapes[archived['day']]
                    current = Old.day(t, c, arm)
                    assert current == archived, (key, arm, t.day)
                    with installed(), patch.object(H, 'predict', verify_linear(H.predict, counter)):
                        changed = Old.day(t, c, arm)
                    if c.context == Old.V0:
                        assert all(g['policy36'] == Fix.Labels.POLICIES[Fix.Labels.V0_POLICY] for g in changed['groups'])
                    old_total += current['net']
                    new_total += changed['net']
                    if current['bank']['events'] != changed['bank']['events']:
                        changes.append(dict(day=t.day, old=current['net'], intended=changed['net'],
                                            archived_orders=current['bank']['events'], intended_orders=changed['bank']['events']))
                cases[arm] = dict(archived=round(old_total, 2), intended=round(new_total, 2), changed_dates=changes)
            rows[key] = dict(arms=cases, model_checks=counter)
        print('Repaired', c.id, flush=True)
    R.atomic(HERE / 'repair-results.json', R.clean(dict(rows=rows, baseline_support=z['baseline_support'],
             limits='Independent coefficient/cushion arithmetic on supplied held-state features. Training, state feature reconstruction, old EN375 bank decisions and profitability are outside this repair.')))


if __name__ == '__main__':
    {'prepare': prepare, 'score': score}[sys.argv[1]]()
