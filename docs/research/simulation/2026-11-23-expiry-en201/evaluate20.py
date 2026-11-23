"""Frozen descriptive screens for EN201-EN210 (exposed history: a pass is DEVELOPMENT only, never qualification).

The round-18 screen is kept unchanged (support, positive and non-halting wallets, resolved, paired and
wallet gain over the matched comparator, drawdown, latest 40 sessions, entry+1, without the best day,
2-of-3 adjacent neighbours). Family checks added before scoring:
  EN201  beat the WIDE (proportionally widened legacy brakes) control on wallet without more drawdown
  EN202  UPFRONT static sizing (as EN187); PROGRESS/BREAK must also beat the same-arm GAIN cell
  EN205  beat the base staged book (FIT/FIT) on wallet without more drawdown
  EN206  ATM/ATM_BEYOND must beat the same-cap ORIGINAL-contract cell
  EN210  every switched-on component must add paired value against the cell with only it switched off
"""
from collections import Counter
import families20 as F

ACTIVE = ('ADD_FILLED', 'BANK_FILLED', 'DAMAGE_TRIM', 'NET_LEASE_ARM', 'KEEP_INSTEAD_BANK', 'TRANCHE_STOP20', 'AGG_ARM20',
          'COST_SKIP20', 'COST_REDUCED20', 'COST_FILL_SKIP20', 'COST_FILL_REDUCED20', 'HOLD_RETRY20', 'REPRICE_ALLOWED20', 'HOLD_CANCEL20')


def sig(d):
    js = {p['pid']: p['j'] for g in d['groups'] for p in g['positions']}; by = {}
    for g in d['groups']: by.setdefault(g['cid'], [])
    gid = {g['id']: g['cid'] for g in d['groups']}
    for e in d['bank']['events']: by[gid[e['gid']]].append((e['i'], e['side'], js[e['pid']], e['lots'], e['price'], e['fees']))
    return {k: tuple(v) for k, v in by.items()}


def activation(d, cid):
    for g in d['groups']:
        if g['cid'] != cid: continue
        for e in g['mechanisms']:
            k = e['kind']
            if k in ACTIVE or k.startswith('EXIT_NET_') or k.startswith('EXIT_AGG_'): return True
    return False


def pair(a, b):
    assert [d['day'] for d in a] == [d['day'] for d in b]
    dif = []; changes = states = 0; days = set(); years = set(); sd = set(); sy = set()
    for x, y in zip(a, b):
        dif.append(round(x['net'] - y['net'], 2)); xx = sig(x); yy = sig(y); ca = Counter(xx.values()); cb = Counter(yy.values())
        n = max(sum((ca - cb).values()), sum((cb - ca).values())); changes += n
        if n: days.add(x['day']); years.add(x['day'][:4])
        available = cb.copy(); active = 0
        for cid, s in xx.items():
            if available[s]: available[s] -= 1
            elif activation(x, cid): active += 1
        states += active
        if active: sd.add(x['day']); sy.add(x['day'][:4])
    total = round(sum(dif), 2); best = sorted(dif, reverse=True)
    return dict(sum=total, without_best=round(total - max([0., *dif]), 2), without_top2=round(total - sum(max(0, z) for z in best[:2]), 2),
                changed_parents=changes, changed_days=len(days), changed_years=sorted(years), management_states=states, state_days=len(sd),
                state_years=sorted(sy), diffs=dif)


def neighbours(c, cells):
    fam = [n for n in cells if n.family == c.family and n.id != c.id]; out = []
    for n in fam:
        diff = [k for k in c.x if c.x[k] != n.x.get(k)]
        if len(diff) != 1: continue
        key = diff[0]; levels = sorted({z.x[key] for z in fam + [c]}, key=str)
        if all(isinstance(v, (float, int)) and not isinstance(v, bool) for v in levels):
            levels = sorted(levels)
            if abs(levels.index(c.x[key]) - levels.index(n.x[key])) != 1: continue
        out.append(n)
    return out


def management(c):
    """Support kind: activated management states, except allocation-only cells (EN201; EN210 controller alone)."""
    if c.family == 210: return any(c.x[k] for k in ('cost', 'tranche', 'agg'))
    return c.family in F.MANAGEMENT


def beats(a, z):
    return a['wallet']['adverse']['P'] > z['wallet']['adverse']['P'] and a['wallet']['adverse']['liq_dd'] <= z['wallet']['adverse']['liq_dd'] + .005


def flags(a, b, p, management):
    support = (p['management_states'] >= 10 and p['state_days'] >= 10 and len(p['state_years']) >= 2) if management else (p['changed_parents'] >= 20 and len(p['changed_years']) >= 2)
    return dict(support=support, positive=all(a['wallet'][s]['P'] > 0 for s in ('ordinary', 'adverse')),
                no_halt=all(not a['wallet'][s]['halted'] for s in ('ordinary', 'adverse')),
                resolved=all(a['metrics'][s]['unresolved'] == 0 and all(d['result']['unresolved'] == 0 for d in a['wallet'][s]['days']) for s in ('ordinary', 'adverse')),
                paired=p['sum'] > 0, wallet=a['wallet']['adverse']['P'] > b['wallet']['adverse']['P'],
                drawdown=a['wallet']['adverse']['liq_dd'] <= b['wallet']['adverse']['liq_dd'] + .005,
                recent=round(sum(p['diffs'][-40:]), 2) >= 0, delay=pair(a['entry_plus1'], b['entry_plus1'])['sum'] > 0,
                without_best=a['metrics']['adverse']['without_best'] > 0, paired_without_best=p['without_best'] > 0)


def family_checks(c, u, a, records, cells):
    f, x = c.family, c.x; out = {}; extra = {}
    if f == 201:
        z = records[c.id + ':WIDE|' + u]; out['beats_wide'] = beats(a, z)
    if f == 202:
        z = records[c.id + ':UPFRONT|' + u]; pp = pair(a['days']['adverse'], z['days']['adverse'])
        out['static_sizing'] = pp['sum'] > 0 and beats(a, z)
        if x['proof'] != 'GAIN':
            g = next(n for n in cells if n.family == 202 and n.x == dict(x, proof='GAIN')); z = records[g.id + '|' + u]
            pp = pair(a['days']['adverse'], z['days']['adverse']); out['beats_gain_only'] = pp['sum'] > 0 and beats(a, z); extra['vs_gain_only'] = pp
    if f == 205:
        z = records[c.id + ':BASE|' + u]; pp = pair(a['days']['adverse'], z['days']['adverse']); out['beats_base'] = pp['sum'] > 0 and beats(a, z); extra['vs_base'] = pp
    if f == 206 and x['add_contract'] != 'ORIGINAL':
        g = next(n for n in cells if n.family == 206 and n.x == dict(x, add_contract='ORIGINAL')); z = records[g.id + '|' + u]
        pp = pair(a['days']['adverse'], z['days']['adverse']); out['beats_original'] = pp['sum'] > 0 and beats(a, z); extra['vs_original'] = pp
    if f == 210:
        comps = {}
        for k in ('cost', 'tranche', 'agg') + (('controller',) if x['controller'] == 'HEADROOM' else ()):
            if k != 'controller' and not x[k]: continue
            off = dict(x, **({k: 'LEGACY'} if k == 'controller' else {k: False})); n = next(m for m in cells if m.family == 210 and m.x == off)
            z = records[n.id + '|' + u]; pp = pair(a['days']['adverse'], z['days']['adverse']); comps[k] = dict(off=n.id, sum=pp['sum'], without_best=pp['without_best'],
                                                                                                                   changed=pp['changed_parents'], wallet_gain=round(a['wallet']['adverse']['P'] - z['wallet']['adverse']['P'], 2))
        out['components'] = bool(comps) and all(v['sum'] > 0 and v['wallet_gain'] > 0 for v in comps.values()); extra['components'] = comps
    return out, extra


def evaluate(records, reg):
    cells = [c for c in reg if c.kind == 'CELL']; out = {}; passing = []; paired = {}
    for c in cells:
        for u in ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT'):
            key = c.id + '|' + u; bk = c.comparator + '|' + u; a = records[key]; b = records[bk]
            p = pair(a['days']['adverse'], b['days']['adverse']); paired[key] = p
            checks = flags(a, b, p, management(c)); more, extra = family_checks(c, u, a, records, cells); checks.update(more)
            out[key] = dict(role='PRIMARY' if u in ('NIFTY', 'SENSEX') else 'SECONDARY', comparator=bk, paired=p, checks=checks, extra=extra,
                            self_comparison=c.comparator == c.id)
    for c in cells:
        for u in ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT'):
            key = c.id + '|' + u; near = [paired[n.id + '|' + u]['sum'] for n in neighbours(c, cells)]
            checks = out[key]['checks']; checks['neighbours'] = bool(near) and sum(z > 0 for z in near) * 3 >= 2 * len(near)
            passed = all(checks.values()) and not out[key]['self_comparison']; out[key]['passed'] = passed
            out[key]['status'] = ('BASE_ALIAS' if out[key]['self_comparison'] else 'DEVELOPMENT_PASS' if passed else 'INCONCLUSIVE' if not checks['support']
                                  else 'CAPITAL_RISK_TRADEOFF' if checks['paired'] and checks['wallet'] and not checks['drawdown'] else 'FAIL')
            if passed and out[key]['role'] == 'PRIMARY': passing.append(key)
    passing.sort(key=lambda k: (-out[k]['paired']['without_best'], records[k]['wallet']['adverse']['liq_dd'], k))
    nominated = []; seen = set()
    for k in passing:
        path = tuple((d['day'], tuple(sig(d).values())) for d in records[k]['days']['adverse'])
        if path in seen: continue
        seen.add(path); nominated.append(k)
        if len(nominated) == 2: break
    return out, nominated
