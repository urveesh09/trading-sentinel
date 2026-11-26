"""Independent replay accounting and report generation over sealed round-37 ledgers."""
from collections import Counter, defaultdict
import math
import numpy as np

import run37 as Run
from replay37 import HERE, R, P


def fee(spec, price, lots, buy):
    rate = spec.buy_rate if buy else spec.sell_rate
    return round(round(spec.order + price * lots * spec.lot * rate, 2) * 100)


def verify_day(t, day, arm):
    spec = R.L4.spec_of(t)
    cash = day['opening']
    inventory = defaultdict(int)
    bought = {}
    capacity = defaultdict(int)
    committed = fixed = escrow = 0
    opportunity = {r['i']: r for r in day['opportunities']}
    orders = day['orders']
    share = .05 if arm == 'participation_05' else .20
    for e in orders:
        i, j, lots, price = e['i'], e['j'], e['lots'], e['price']
        buy = e['side'] == 'BUY'
        assert 0 <= e['decision_i'] < i < t.n and lots > 0 and price > 0
        assert e['contract'] == t.symbols[j] == e['action']['contract_id']
        premium = round(price * lots * spec.lot * 100)
        charges = fee(spec, price, lots, buy)
        assert (premium, charges) == (e['premium'], e['fees'])
        row = t.q[i, j]
        assert np.isfinite(row).all()
        capacity[i, j] += lots
        assert capacity[i, j] <= int(row[4] * share) // spec.lot
        raw = row[1 if buy else 2] if arm == 'catastrophe' else row[0]
        half = R.L4.E.half(raw)
        slip = half * (1 if arm == 'ordinary' else 2)
        if arm not in ('ordinary', 'catastrophe'):
            slip += max(.05, raw * .01)
        calc = R.L4.E.up(raw + slip) if buy else R.L4.E.down(raw - slip)
        if arm == 'spread_plus_half':
            extra = R.L4.E.half(row[0])
            calc = R.L4.E.up(calc + extra) if buy else R.L4.E.down(calc - extra)
        assert abs(calc - price) < 1e-7, (t.day, arm, calc, e)
        pid = e['pid']
        if buy:
            offer = opportunity[e['decision_i']]
            assert offer['event_id'] == e['action']['decision_event_id'] and offer['j'] == j
            assert price <= offer['limit'] and i - e['decision_i'] <= 2
            if arm == 'initial_plus1':
                assert i - e['decision_i'] == 2
            assert t.kinds[j] == offer['side']
            assert pid not in bought
            cash -= premium + charges
            inventory[pid] += lots
            bought[pid] = e
            committed += premium + charges
            escrow += lots * (round(spec.order * 100) + 1)
        else:
            assert bought[pid]['j'] == j and inventory[pid] >= lots
            inventory[pid] -= lots
            fixed += round(spec.order * 100)
            escrow -= lots * (round(spec.order * 100) + 1)
            cash += premium - charges
        assert cash == e['cash'] and cash >= 0
        assert 0 <= committed + fixed + escrow <= day['commitment'] <= day['budget'] <= 1_000_000
    unresolved = sum(qty > 0 for qty in inventory.values())
    writeoff = sum(qty * bought[pid]['price'] * spec.lot for pid, qty in inventory.items())
    assert abs(writeoff - day['writeoff']) <= .011
    assert len(bought) <= 2 and unresolved == day['unresolved']
    assert cash == day['cash'] and (cash - day['opening']) == round(day['net'] * 100)
    return len(orders)


def series(days):
    values = [d['net'] for d in days]
    gross = sum((1 if e['side'] == 'SELL' else -1) * e['premium'] for d in days for e in d['orders']) / 100
    fees = sum(e['fees'] for d in days for e in d['orders']) / 100
    years = defaultdict(float)
    for d in days:
        years[d['day'][:4]] += d['net']
    tail = sorted(values)[:max(1, math.ceil(.1 * len(values)))]
    top = sorted(values, reverse=True)
    return dict(net=round(sum(values), 2), gross=round(gross, 2), fees=round(fees, 2), years=dict(years),
                funded_days=sum(bool(d['orders']) for d in days), losing_days=sum(v < 0 for v in values),
                expected_shortfall=sum(tail) / len(tail), unresolved=sum(d['unresolved'] for d in days),
                without_best_2=round(sum(top[2:]), 2),
                buys=sum(e['side'] == 'BUY' for d in days for e in d['orders']),
                exits=dict(Counter(e['reason'] for d in days for e in d['orders'] if e['side'] == 'SELL')),
                common_calendar_net=round(sum(values[40:]), 2),
                nonfills=sum(d.get('activity', {}).get('not_filled', 0) for d in days))


def references():
    index = R.read(P.HERE / 'ledger-index34.json')
    out = {}
    for u in Run.books():
        out[u] = {}
        for name in ('B', 'L', 'P21'):
            key = f'REF34:{name}|MINUTE|{u}|PRIMARY'
            row = index[key]
            path = P.CACHE / row['file']
            assert R.sha(path) == row['sha256'], key
            z = R.read(path)
            out[u][name] = dict(days={arm: {d['day']: d for d in z['days'][arm]} for arm in ('ordinary', 'adverse')},
                               metrics={arm: dict(net=z['wallet'][arm]['P'],
                                               independent=round(sum(d['net'] for d in z['days'][arm]), 2),
                                               net_2026=round(sum(d['net'] for d in z['days'][arm] if d['day'].startswith('2026')), 2))
                                        for arm in ('ordinary', 'adverse')})
    return out


def paired_fills(ordinary, adverse):
    def campaigns(days):
        out = {}
        for d in days:
            by = defaultdict(list)
            for e in d['orders']:
                by[e['pid']].append(e)
            for orders in by.values():
                entry = orders[0]
                action = entry['action']
                key = d['day'], action['decision_event_id'], entry['contract'], entry['lots']
                out[key] = sum((e['premium'] if e['side'] == 'SELL' else -e['premium']) - e['fees'] for e in orders) / 100
        return out
    a, b = campaigns(ordinary), campaigns(adverse)
    shared = a.keys() & b.keys()
    return dict(common=len(shared), ordinary_only=len(a.keys() - shared), adverse_only=len(b.keys() - shared),
                common_ordinary_net=round(sum(a[k] for k in shared), 2),
                common_adverse_net=round(sum(b[k] for k in shared), 2),
                ordinary_only_net=round(sum(a[k] for k in a.keys() - shared), 2),
                adverse_only_net=round(sum(b[k] for k in b.keys() - shared), 2))


def verify_wallet(w):
    total = swept = peak = worst = 0.
    for row in w['rows']:
        assert row['spent'] <= row['budget'] <= 10000
        assert round(sum((1 if e['side'] == 'SELL' else -1) * e['premium'] - e['fees'] for e in row['events']) / 100, 2) == row['net']
        worst = max(worst, peak - total - min(0, row['marked_worst']))
        total = round(total + row['net'], 2)
        peak = max(peak, total)
        swept = max(swept, math.floor(max(0, round(total * 100)) * .5) / 100)
    assert (total, swept, round(30000 + total - swept, 2), round(worst, 2)) == (
        w['P'], w['swept'], w['cash'], w['marked_drawdown'])


def main():
    Run.verify_freeze()
    index = R.read(HERE / 'ledger-index.json')
    ref = references()
    tapes = {u: {t.day: t for t in b} for u, b in Run.books().items()}
    results = {}
    checks = Counter()
    for key, item in index.items():
        if 'reuse' in item:
            continue
        path = Run.LEDGERS / item['file']
        assert R.sha(path) == item['sha256']
        book = R.read(path)
        u = book['underlying']
        stats = {}
        for arm, lane in book['arms'].items():
            days = lane['days']
            assert [d['day'] for d in days] == list(tapes[u])
            for d in days:
                checks['orders'] += verify_day(tapes[u][d['day']], d, arm)
                checks['days'] += 1
            stats[arm] = series(days)
            if arm in ('ordinary', 'adverse'):
                b = ref[u]['B']['days'][arm]
                stats[arm]['new_positive_dates'] = [d['day'] for d in days if d['net'] > 0 and not b[d['day']]['groups']]
                stats[arm]['new_losing_dates'] = [d['day'] for d in days if d['net'] < 0 and not b[d['day']]['groups']]
            for ctl, w in lane.get('wallets', {}).items():
                verify_wallet(w)
                checks['wallets'] += 1
                stats[arm][ctl] = {k: v for k, v in w.items() if k != 'rows'}
        results[key] = dict(arms=stats, paired=paired_fills(book['arms']['ordinary']['days'], book['arms']['adverse']['days']))
        checks['unique_ledgers'] += 1
    for key, item in index.items():
        if 'reuse' in item:
            results[key] = dict(reuse=item['reuse'])
    R.atomic(HERE / 'results.json', R.clean(dict(
        checks=checks, books=results, references={u: {n: z['metrics'] for n, z in v.items()} for u, v in ref.items()},
        verification_scope='Independent normalized tariff, fill price/volume, sealed buy limit/TTL, cash and inventory; wallet arithmetic. Does not independently reconstruct every safety decision or exchange queue.')))
    print(dict(checks), flush=True)


if __name__ == '__main__':
    main()
