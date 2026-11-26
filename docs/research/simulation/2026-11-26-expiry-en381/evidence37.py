"""Supplementary frozen-ledger checks, candidacy limits, and archive restore."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import math
import shutil
import sys
import zipfile

import numpy as np
import replay37 as L
import run37 as Run
import verify37 as Verify
from replay37 import HERE, R, P


def new_archives():
    sources = {
        'core': ('ledger-index.json', Run.LEDGERS),
        'double-spread': ('double-spread-results.json', HERE / '_local/double-spread'),
        'volume': ('volume-results.json', HERE / '_local/volume'),
        'morning': ('morning-results.json', HERE / '_local/morning'),
        'book': ('book-results.json', HERE / '_local/book'),
        'residual': ('residual-results.json', HERE / '_local/residual'),
        'portfolio': ('portfolio-results.json', HERE / '_local/portfolio-v2'),
        'action-labels': ('action-label-index.json', HERE / '_local/action-labels-v2'),
        'action-forecasts': ('forecast-results.json', HERE / '_local/action-forecasts'),
    }
    for bundle, (index, folder) in sources.items():
        p = HERE / index
        if not p.exists():
            continue
        source = R.read(p)
        if bundle == 'action-forecasts':
            folder = HERE / '_local' / source.get('local', 'action-forecasts')
            source = source['index']
        for key, item in source.items():
            if 'file' in item:
                target = folder / item['file']
                yield bundle, key, target, item['sha256']
    if (HERE / 'portfolio-results.json').exists():
        folder = HERE / '_local/portfolio-v2'
        for u in ('NIFTY', 'SENSEX'):
            target = folder / f'{u}-pair-inputs.json.gz'
            yield 'portfolio-calibration', u, target, R.sha(target)


def archive():
    result = HERE / 'archive-restore.json'
    dest = HERE / '_local/round37-ledgers.zip'
    assert not dest.exists() and not result.exists()
    inputs = list(new_archives())
    size = sum(p.stat().st_size for _, _, p, _ in inputs)
    assert size < Run.GIB and shutil.disk_usage(HERE).free >= 12 * Run.GIB
    with zipfile.ZipFile(dest, 'x', compression=zipfile.ZIP_STORED) as out:
        for bundle, key, p, h in inputs:
            assert R.sha(p) == h, key
            out.write(p, f'{bundle}/{p.name}')
    checked = Counter()
    representative = {}
    with zipfile.ZipFile(dest, 'r') as z:
        for bundle, key, p, h in inputs:
            name = f'{bundle}/{p.name}'
            calc = sha256(z.read(name)).hexdigest()
            assert calc == h, name
            checked[bundle] += 1
            if bundle not in representative:
                restore = HERE / '_local/restore' / bundle
                restore.mkdir(parents=True, exist_ok=False)
                restored = restore / p.name
                restored.write_bytes(z.read(name))
                assert R.sha(restored) == h and R.read(restored) == R.read(p)
                representative[bundle] = name
    R.atomic(result, dict(sha256=R.sha(dest), bytes=dest.stat().st_size, counts=checked, sample_restore=representative,
                          status='PASS', local=dest.relative_to(HERE).as_posix()))
    print('Archive restored and verified', sum(checked.values()), 'members', flush=True)


def proxy_bid(raw):
    h = .025 if raw < 10 else .05 if raw < 50 else .1 if raw < 100 else .525
    return round(math.floor(round((raw - h) / .05, 6)) * .05, 2)


def marks(t, d):
    orders = d['orders']
    count = 0
    cash = d['opening']
    inv = Counter()
    j_by_pid = {}
    worst = 0
    for i, low, close in d['marks']:
        while count < len(orders) and orders[count]['i'] <= i:
            e = orders[count]
            direction = 1 if e['side'] == 'BUY' else -1
            inv[e['pid']] += direction * e['lots']
            j_by_pid[e['pid']] = e['j']
            cash -= direction * e['premium'] + e['fees']
            count += 1
        for col, observed in ((2, low), (3, close)):
            balance = cash
            for pid, quantity in inv.items():
                raw = t.q[i, j_by_pid[pid], col]
                if quantity > 0 and np.isfinite(raw) and raw > 0:
                    sp = R.L4.spec_of(t)
                    bid = proxy_bid(float(raw))
                    balance += round(bid * quantity * sp.lot * 100) - Verify.fee(sp, bid, quantity, False)
            assert balance - d['opening'] == observed, (t.day, i, col)
        worst = min(worst, low)
    assert abs(worst / 100 - d['marked_worst']) <= .01
    return len(d['marks'])


def pick_reason(t, row):
    i, side = row['i'], row['side']
    plan = R.EC.raw_plan(t, i, side, 'AUDIT37')
    if plan is None:
        return 'SIGNAL_PRICE_OR_PICKER_WARMUP'
    sp, rule = R.L4.spec_of(t), plan['r']
    j = np.flatnonzero((t.kinds == side) & (side * (t.strikes - t.close[i]) > 0) & (abs(t.strikes - t.close[i]) <= sp.pre))
    if not len(j):
        return 'NO_RECORDED_OTM_STRIKE_IN_RANGE'
    cl, vol = t.q[i, j, 3], t.q[i, j, 4]
    observed = np.isfinite(cl) & (cl > 0)
    if not observed.any():
        return 'NO_OBSERVED_QUOTE'
    band = observed & (cl >= rule.premium_low * sp.pscale) & (cl <= rule.premium_high * sp.pscale)
    if not band.any():
        return 'NO_CONTRACT_IN_INHERITED_PREMIUM_BAND'
    capacity = np.isfinite(vol) & (vol * .2 >= sp.lot)
    if not (band & capacity).any():
        return 'NO_OBSERVED_WHOLE_LOT_CAPACITY'
    prices = [R.L4.E.down(R.L4.ask_of(float(cl[k])) * 1.01) for k in np.flatnonzero(band & capacity)]
    if all(R.L4.reserve(sp, price, 1) > 2500 for price in prices):
        return 'FULL_PREMIUM_RESERVE_CAP'
    return 'OTHER_ORIGINAL_PICKER_FILTER'


def audited():
    index = R.read(HERE / 'ledger-index.json')
    tapes = {u: {t.day: t for t in book} for u, book in Run.books().items()}
    proof, rejects, by_case = Counter(), defaultdict(Counter), {}
    for key, info in index.items():
        if 'reuse' in info:
            continue
        book = R.read(Run.LEDGERS / info['file'])
        assert R.sha(Run.LEDGERS / info['file']) == info['sha256']
        u = book['underlying']
        cases = {}
        for arm in ('ordinary', 'adverse'):
            slot = book['arms'][arm]
            zero = []
            for d in slot['days']:
                t = tapes[u][d['day']]
                proof['low_and_close_mark_pairs'] += marks(t, d)
                for r in d['opportunities']:
                    if r['status'] == 'NO_ORIGINAL_PICK':
                        rejects[u][pick_reason(t, r)] += 1
                total_premium_fees = sum(o['premium'] + o['fees'] for o in d['orders'] if o['side'] == 'BUY')
                assert total_premium_fees <= d['commitment'] <= d['budget']
                zero.append(-total_premium_fees / 100)
            cases[arm] = dict(worst_day_all_purchased_premium_zero=min(zero), sum_all_purchased_premium_zero=round(sum(zero), 2))
        by_case[key] = cases
        proof['ledgers'] += 1
    R.atomic(HERE / 'mark-and-risk-verification.json', R.clean(dict(checks=proof, original_picker_diagnostics=rejects,
        zero_premium=by_case, scope='Source slice 1. The full-loss scenario zeros every funded buy and writes off incurred buy fees. It makes no assertion of historical execution.')))
    print(dict(proof), flush=True)


def opportunity():
    from label37 import CACHE
    ix = R.read(HERE / 'action-label-index.json')
    results = {}
    for key, val in ix.items():
        p = CACHE / val['file']
        assert R.sha(p) == val['sha256']
        rows = [x for x in R.read(p)['actions'] if x['grid']]
        result = {}
        for arm in ('ordinary', 'adverse'):
            source = [(x, x['outcomes']['H20'][arm]) for x in rows]
            wins = [(x, z) for x, z in source if z['net'] > 0]
            best = max(wins, key=lambda a: a[1]['net'], default=None)
            result[arm] = dict(actions=len(source), unfilled=sum(z['label'] == 'NOT_FILLED' for x, z in source),
                               positive=len(wins), best=None if best is None else dict(net=best[1]['net'],
                               minute=best[0]['minute'], side=best[0]['side'], contract=best[0]['contract']))
        results[key] = result
    R.atomic(HERE / 'opportunity-gap.json', R.clean(dict(rows=results,
             scope='Hindsight upper bound for a single one-lot H20 action on the fixed three-minute clock. Uses only original 2500-cap candidates. Unknown/absent picks are outside the bound.')))


def support():
    reference = Verify.references()
    data = {}
    for u, book in Run.books().items():
        data[u] = {}
        for name in ('B', 'L'):
            days = [t.day for t in book]
            got = reference[u][name]['days']
            stats = {}
            for arm, rows in got.items():
                fund = {d for d, r in rows.items() if r['groups']}
                stats[arm] = dict(funded=len(fund),
                    best_50_fit_funded=max(len(fund.intersection(days[max(0, i - 60):i - 10])) for i in range(10, len(days))),
                    best_10_cal_funded=max(len(fund.intersection(days[i - 10:i])) for i in range(10, len(days))))
            data[u][name] = stats
    b = R.read(HERE / 'book-results.json')
    fixed = {}
    for f in L.proposal():
        if f['id'] != 'EN408':
            continue
        for c in f['cells']:
            cap = c['parameters']['campaign_cap']
            cell = 'EN407:0005' if cap == 2500 else 'EN407:0006'
            for u in data:
                for name in ('B', 'L'):
                    source = f'{u}|{cell}|{name}|MATCHED_CONTRACT'
                    rec = b[source]['summary']
                    fixed[f"{u}|{name}|{c['id']}"] = dict(
                        status='FIXED_CONTROL' if c['parameters']['allocation'] == 'FIXED' else 'UNSUPPORTED_FIXED_FALLBACK',
                        matched_407_control=source, ordinary=rec['ordinary']['net'], adverse=rec['adverse']['net'],
                        reason='Same-domain funds support or quantity-labelled estimates required before adaptation.')
    R.atomic(HERE / 'domain-support.json', R.clean(dict(earlier_date_book_support=data, en408=fixed,
        en406=dict(status='B_DOMAIN_NO_ADD', note='B reachable marginal states can occur only on the funded B dates. New source marginal training remains unverified.'),
        fit_required=dict(independent_dates=30, actions=300, calibration_dates=10))))


if __name__ == '__main__':
    {'audit': audited, 'archive': archive, 'opportunity': opportunity, 'support': support}[sys.argv[1]]()
