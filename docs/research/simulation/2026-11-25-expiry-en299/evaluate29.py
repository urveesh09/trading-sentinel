"""Evaluation of the single round-29 score (declared before money; run once after verification).

For every configuration and cohort: independent sessions (ordinary/adverse/catastrophe), continuous wallets (all three),
2026 both ways, by-year, best-two-day removal, campaigns/winners/fees, delay arms; paired day differences against the
declared comparator with a 5,000-draw day bootstrap; a 2,000-draw sign-flip family-maximum null; changed-campaign
anatomy; and the screen below. All of it is development evidence on exposed history, never a qualification.

Screen (development only), against the comparator, adverse unless stated:
  INERT             no changed date in any scenario
  DEVELOPMENT_LEAD  paired > 0 with bootstrap 95% lower > 0; ordinary paired > 0; continuous adverse and ordinary
                    wallet P >= comparator; continuous 2026 >= comparator in both models; net without the best two days
                    >= comparator's; marked DD <= 1.25 x comparator; entry+1 total >= comparator's
  RISK_TRADEOFF     paired > 0 in both models but a drawdown, delay, 2026 or concentration condition fails
  NOT_BETTER        otherwise
"""
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
import numpy as np
import run29 as Q
import families29 as F
LOT = {'NIFTY': 65, 'SENSEX': 20}


def camp(d):
    out = {}
    for g in d['groups']:
        k = (g['cid'], g['positions'][0]['decision_i'], g['d'])
        v = sum(p['net'] - p['entry'] * p['open'] * LOT[d['und']] for p in g['positions'])
        lots = sum(p['lots'] for p in g['positions'])
        a = out.setdefault(g['cid'], dict(i=g['positions'][0]['decision_i'], d=g['d'], pnl=0., lots=0, role=g.get('role29') or g.get('stream29') or g.get('stream22') or ''))
        a['pnl'] += v; a['lots'] += lots
    return list(out.values())


def summary(ds):
    nets = [d['net'] for d in ds]; c = [x for d in ds for x in camp(d)]
    by = defaultdict(float)
    for d in ds: by[d['day'][:4]] += d['net']
    top = sorted(nets, reverse=True)
    return dict(net=round(sum(nets), 2), by_year={k: round(v, 2) for k, v in sorted(by.items())}, y2026=round(by.get('2026', 0.), 2),
                funded_days=sum(1 for d in ds if d['groups']), campaigns=len(c), won=sum(x['pnl'] > 0 for x in c), lost=sum(x['pnl'] <= 0 for x in c),
                win_pnl=round(sum(x['pnl'] for x in c if x['pnl'] > 0), 2), loss_pnl=round(sum(x['pnl'] for x in c if x['pnl'] <= 0), 2),
                fees=round(sum(e['fees'] for d in ds for e in d['bank']['events']) / 100, 2), without_top2=round(sum(nets) - sum(top[:2]), 2),
                best_day=round(top[0], 2) if top else 0., worst_day=round(min(nets), 2) if nets else 0.,
                max_committed=max([d['bank']['max_committed'] for d in ds] or [0]) / 100, unresolved=sum(d['unresolved'] for d in ds))


def path(w):
    rows = w['days']; P25 = next((r['P'] for r in reversed(rows) if r['day'] < '2026'), 0.)
    zero26 = sum(1 for r in rows if r['day'] >= '2026' and r['budget'] == 0)
    return dict(P=w['P'], wallet=w['wallet'], vault=w['swept'], dd=w['liq_dd'], halted=w['halted'], first_halt=w['first_halt'],
                y2026=round(w['P'] - P25, 2), zero_budget_2026=zero26)


def anatomy(a, b):
    """Cell a vs comparator b, day by day: saved losers, removed winners, new trades, resized common trades."""
    out = dict(saved_losers=0., removed_winners=0., new_winners=0., new_losers=0., resized=0., n_saved=0, n_removed=0, n_new=0, n_resized=0, days=[])
    for x, y in zip(a, b):
        assert x['day'] == y['day']
        ca = {(c['i'], c['d']): c for c in camp(x)}; cb = {(c['i'], c['d']): c for c in camp(y)}
        if x['net'] == y['net'] and ca.keys() == cb.keys(): continue
        row = dict(day=x['day'], diff=round(x['net'] - y['net'], 2), cell=round(x['net'], 2), comparator=round(y['net'], 2), items=[])
        for k, c in cb.items():
            if k not in ca:
                if c['pnl'] > 0: out['removed_winners'] -= c['pnl']; out['n_removed'] += 1; row['items'].append(('REMOVED_WINNER', k[0], round(c['pnl'], 2)))
                else: out['saved_losers'] -= c['pnl']; out['n_saved'] += 1; row['items'].append(('SAVED_LOSER', k[0], round(c['pnl'], 2)))
        for k, c in ca.items():
            if k not in cb:
                out['new_winners' if c['pnl'] > 0 else 'new_losers'] += c['pnl']; out['n_new'] += 1; row['items'].append(('NEW', k[0], round(c['pnl'], 2), c['role']))
            elif abs(c['pnl'] - cb[k]['pnl']) > .005:
                out['resized'] += c['pnl'] - cb[k]['pnl']; out['n_resized'] += 1; row['items'].append(('CHANGED', k[0], round(c['pnl'] - cb[k]['pnl'], 2), c['lots'], cb[k]['lots']))
        out['days'].append(row)
    for k in ('saved_losers', 'removed_winners', 'new_winners', 'new_losers', 'resized'): out[k] = round(out[k], 2)
    return out


def boot(diff, seed=29):
    rng = np.random.default_rng(seed); n = len(diff)
    if not n or not np.any(diff): return [0., 0.]
    s = rng.integers(0, n, size=(5000, n)); m = diff[s].sum(1)
    return [round(float(np.percentile(m, 2.5)), 2), round(float(np.percentile(m, 97.5)), 2)]


def one(job):
    cid, und = job; ix = Q.read(Q.HERE / 'ledger-index29.json'); c = Q.REG[cid]
    r = Q.read(Q.CACHE / ix[Q.keyname(cid, und)]['file'])
    out = dict(config=cid, family=c.family, control=c.control, kind=c.kind, x=c.x, cohort=und,
               independent={sc: summary(ds) for sc, ds in r['days'].items()},
               continuous={sc: path(w) for sc, w in list(r['wallet'].items()) + list(r.get('wallet29', {}).items())},
               delays={k: round(sum(d['net'] for d in r[k]), 2) for k in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1')})
    for k, ds in r.get('delay29', {}).items(): out['delays']['delay29|' + k] = summary(ds)
    out['diag29'] = dict(sorted(__import__('collections').Counter(e['kind'] for d in r['days']['adverse'] for e in d.get('diag29', [])).items()))
    ref = Q.comparator(c) if c.kind != 'REFERENCE' else None
    if ref and ref != cid and Q.keyname(ref, und) in ix:
        b = Q.read(Q.CACHE / ix[Q.keyname(ref, und)]['file']); out['comparator'] = ref; pr = {}
        for sc in ('ordinary', 'adverse', 'catastrophe'):
            diff = np.array([x['net'] - y['net'] for x, y in zip(r['days'][sc], b['days'][sc])])
            pr[sc] = dict(total=round(float(diff.sum()), 2), ci95=boot(diff), changed_days=int(np.count_nonzero(np.abs(diff) > .005)))
        out['paired'] = pr; out['paired_days_adverse'] = [round(x['net'] - y['net'], 2) for x, y in zip(r['days']['adverse'], b['days']['adverse'])]
        out['anatomy'] = dict(adverse=anatomy(r['days']['adverse'], b['days']['adverse']), ordinary=anatomy(r['days']['ordinary'], b['days']['ordinary']))
        bi = {sc: summary(ds) for sc, ds in b['days'].items()}; bc = {sc: path(w) for sc, w in list(b['wallet'].items()) + list(b.get('wallet29', {}).items())}
        bd = round(sum(d['net'] for d in b['entry_plus1']), 2)
        out['comparator_independent'] = bi; out['comparator_continuous'] = bc; out['comparator_entry_plus1'] = bd
        changed = sum(v['changed_days'] for v in pr.values())
        a, o = pr['adverse'], pr['ordinary']
        core = a['total'] > 0 and a['ci95'][0] > 0 and o['total'] > 0
        rest = (out['continuous']['adverse']['P'] >= bc['adverse']['P'] and out['continuous']['ordinary']['P'] >= bc['ordinary']['P']
                and out['continuous']['adverse']['y2026'] >= bc['adverse']['y2026'] and out['continuous']['ordinary']['y2026'] >= bc['ordinary']['y2026']
                and out['independent']['adverse']['without_top2'] >= bi['adverse']['without_top2']
                and out['continuous']['adverse']['dd'] <= 1.25 * max(bc['adverse']['dd'], 1) and out['delays']['entry_plus1'] >= bd)
        out['screen'] = 'INERT' if not changed else 'DEVELOPMENT_LEAD' if core and rest else 'RISK_TRADEOFF' if a['total'] > 0 and o['total'] > 0 else 'NOT_BETTER'
    return out


def signflip(rows):
    out = {}
    fam = defaultdict(list)
    for r in rows:
        if r.get('paired_days_adverse') and r['kind'] == 'CELL': fam[(r['family'], r['cohort'])].append(np.array(r['paired_days_adverse']))
    rng = np.random.default_rng(2029)
    for (f, und), ds in fam.items():
        M = np.vstack(ds); obs = float(M.sum(1).max())
        if not np.any(M): out[f'{f}|{und}'] = dict(p=None, observed_max=0.); continue
        s = rng.choice([-1, 1], size=(2000, M.shape[1])); null = (s @ M.T).max(1)
        out[f'{f}|{und}'] = dict(p=round(float((null >= obs).mean()), 4), observed_max=round(obs, 2), cells=len(ds))
    return out


def main():
    Q.verify_freeze(); assert (Q.HERE / 'verification29.json').exists()
    jobs = [(c.id, u) for c in Q.REG.values() for u in F.cohorts(c)]
    with ProcessPoolExecutor(10) as p: rows = list(p.map(one, jobs))
    Q.atomic(Q.HERE / 'evaluation29.json', dict(rows=rows, signflip=signflip(rows)))
    print('EVALUATE29', len(rows))


if __name__ == '__main__': main()
