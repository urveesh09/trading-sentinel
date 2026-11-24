"""Frozen descriptive screens for EN212-EN224 (exposed history: a pass is DEVELOPMENT only, never qualification).

Common screen (fixed before scoring), against the registered comparator on independent ADVERSE sessions:
  support          management: >=10 activated changed states on >=10 sessions over >=2 years;
                   allocation (EN218): >=20 changed funded campaigns over >=2 years
  positive/no_halt both continuous wallets positive; no budget-zero day
  active           continuous adverse wallet keeps >=90% of the independent adverse campaigns (economic activity)
  resolved         no unresolved inventory
  paired, wallet, drawdown   paired gain > 0; wallet gain > 0; marked DD not higher
  recent40, latest_year       last 40 paired sessions >= 0; 2026 paired sessions >= 0
  delay_joint, bad_fill       paired gain > 0 under the joint one-bar delay and under catastrophe fills
  without_top2, paired_without_top2   full book and paired gain still positive without the best two days
  neighbours       >= 2/3 of one-step neighbours have positive paired gain
EN213 (rescue) is registered on the INITIAL-ONLY delay arm (support, paired, without_top2, recent, latest year):
the rescue acts only when an initial order is rejected; its zero-delay wallet must merely not be worse.
Family checks: EN212 ATM beats same-arm SAME (comparator) and NO_ADD; EN213 beats KEEP_LIMIT; EN214 beats
PREMIUM_ONLY and WHOLE; EN215 beats BANK_ALL and KEEP_ALL; EN216 beats UNCONDITIONAL; EN217 beats the 0.25R
parent; EN218 beats the matched HEADROOM controller on wallet without more DD; EN220 every switched-on
component adds paired and wallet value against the cell with only it switched off.
Cells whose effective settings equal the parent P21 (or LEAD18/NO_ADD) are REFERENCE_ALIAS: previously seen,
never nominated. At most two unique-path nominees.
"""
from collections import Counter
import families21 as F

ACTIVE = ('ADD_FILLED', 'BANK_FILLED', 'DAMAGE_TRIM', 'NET_LEASE_ARM', 'KEEP_INSTEAD_BANK', 'TRANCHE_STOP20', 'AGG_ARM20',
          'COST_SKIP20', 'COST_REDUCED20', 'COST_FILL_SKIP20', 'COST_FILL_REDUCED20', 'HOLD_RETRY20', 'REPRICE_ALLOWED20', 'HOLD_CANCEL20',
          'RESCUE_FILLED21', 'THESIS_STOP21', 'BANK_ARM21', 'TAIL_KEEP21', 'FLOOR_ARM21', 'TARGET21', 'CHASE21')
PRIMARY = ('NIFTY', 'SENSEX')
COHORTS = ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT')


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
    by_year = {}
    for x, v in zip(a, dif): by_year[x['day'][:4]] = round(by_year.get(x['day'][:4], 0.) + v, 2)
    return dict(sum=total, without_best=round(total - max([0., *dif]), 2), without_top2=round(total - sum(max(0, z) for z in best[:2]), 2),
                changed_parents=changes, changed_days=len(days), changed_years=sorted(years), management_states=states, state_days=len(sd),
                state_years=sorted(sy), by_year=by_year, diffs=dif)


def neighbours(c, cells):
    fam = [n for n in cells if n.family == c.family and n.id != c.id]; out = []
    for n in fam:
        diff = [k for k in c.x if c.x[k] != n.x.get(k)]
        if len(diff) != 1: continue
        key = diff[0]
        if key == 'unit': continue          # EN217 units are not comparable neighbours
        levels = sorted({z.x[key] for z in fam + [c] if all(z.x.get(q) == c.x.get(q) for q in c.x if q != key)}, key=str)
        if all(isinstance(v, (float, int)) and not isinstance(v, bool) for v in levels):
            levels = sorted(levels)
            if abs(levels.index(c.x[key]) - levels.index(n.x[key])) != 1: continue
        out.append(n)
    return out


def management(c): return c.family not in F.ALLOCATION


def trades(days): return sum(d['trades'] for d in days)


def beats(a, z):
    return a['wallet']['adverse']['P'] > z['wallet']['adverse']['P'] and a['wallet']['adverse']['liq_dd'] <= z['wallet']['adverse']['liq_dd'] + .005


def arm(c): return 'initial_plus1' if c.family in F.DELAY_PRIMARY else None


def days_of(rec, c): return rec[arm(c)] if arm(c) else rec['days']['adverse']


def flags(c, a, b, p):
    w = a['wallet']['adverse']; wb = b['wallet']['adverse']
    support = (p['management_states'] >= 10 and p['state_days'] >= 10 and len(p['state_years']) >= 2) if management(c) else (p['changed_parents'] >= 20 and len(p['changed_years']) >= 2)
    wallet = w['P'] >= wb['P'] if c.family in F.DELAY_PRIMARY else w['P'] > wb['P']
    full = days_of(a, c)
    return dict(support=support, positive=all(a['wallet'][s]['P'] > 0 for s in ('ordinary', 'adverse')),
                no_halt=all(not a['wallet'][s]['halted'] for s in ('ordinary', 'adverse')),
                active=sum(r['result']['trades'] for r in w['days']) >= .9 * trades(a['days']['adverse']),
                resolved=all(a['metrics'][s]['unresolved'] == 0 and all(d['result']['unresolved'] == 0 for d in a['wallet'][s]['days']) for s in ('ordinary', 'adverse')),
                paired=p['sum'] > 0, wallet=wallet, drawdown=w['liq_dd'] <= wb['liq_dd'] + .005,
                recent40=round(sum(p['diffs'][-40:]), 2) >= 0, latest_year=p['by_year'].get('2026', 0.) >= 0,
                delay_joint=pair(a['entry_plus1'], b['entry_plus1'])['sum'] > 0,
                bad_fill=pair(a['days']['catastrophe'], b['days']['catastrophe'])['sum'] > 0,
                without_top2=round(sum(d['net'] for d in full) - sum(sorted([max(0, d['net']) for d in full], reverse=True)[:2]), 2) > 0,
                paired_without_top2=p['without_top2'] > 0)


def vs(a, records, key, c):
    z = records[key]; pp = pair(days_of(a, c), days_of(z, c)); return pp, z


def family_checks(c, u, a, records, cells):
    f, x = c.family, c.x; out = {}; extra = {}
    if f == 212 and x['add_contract'] == 'ATM':
        pp, z = vs(a, records, c.id + ':NO_ADD|' + u, c); out['beats_no_add'] = pp['sum'] > 0 and beats(a, z); extra['vs_no_add'] = pp['sum']
    if f == 213:
        pp, z = vs(a, records, c.id + ':KEEP_LIMIT|' + u, c); out['beats_keep_limit'] = pp['sum'] > 0; extra['vs_keep_limit'] = pp['sum']
    if f == 214:
        for k in ('PREMIUM_ONLY', 'WHOLE'):
            pp, z = vs(a, records, c.id + ':' + k + '|' + u, c); out['beats_' + k.lower()] = pp['sum'] > 0; extra['vs_' + k.lower()] = pp['sum']
    if f == 215:
        for k in ('BANK_ALL', 'KEEP_ALL'):
            pp, z = vs(a, records, c.id + ':' + k + '|' + u, c); out['beats_' + k.lower()] = pp['sum'] > 0; extra['vs_' + k.lower()] = pp['sum']
    if f == 216:
        pp, z = vs(a, records, c.id + ':UNCONDITIONAL|' + u, c); out['beats_unconditional'] = pp['sum'] > 0; extra['vs_unconditional'] = pp['sum']
    if f == 217:
        pp, z = vs(a, records, c.id + ':P21|' + u, c); out['beats_p21'] = pp['sum'] > 0 and beats(a, z); extra['vs_p21'] = pp['sum']
    if f == 218:
        z = records[c.id + ':HEADROOM_MATCHED|' + u]; out['beats_matched_headroom'] = beats(a, z)
        extra['vs_headroom_wallet'] = round(a['wallet']['adverse']['P'] - z['wallet']['adverse']['P'], 2)
    if f == 220:
        off = dict(first_arm_R=.5, add_contract='SAME', controller='LEGACY'); on = {k: v for k, v in x.items() if v != off[k]}; comps = {}
        for k in on:
            n = next(m for m in cells if m.family == 220 and m.x == dict(x, **{k: off[k]})); z = records[n.id + '|' + u]
            pp = pair(a['days']['adverse'], z['days']['adverse'])
            comps[k] = dict(off=n.id, sum=pp['sum'], without_top2=pp['without_top2'], changed=pp['changed_parents'],
                            wallet_gain=round(a['wallet']['adverse']['P'] - z['wallet']['adverse']['P'], 2), by_year=pp['by_year'])
        out['components'] = bool(comps) and all(v['sum'] > 0 and v['wallet_gain'] > 0 for v in comps.values()); extra['components'] = comps
    return out, extra


def evaluate(records, reg):
    cells = [c for c in reg if c.kind == 'CELL']; by = {c.id: c for c in reg}; out = {}; passing = []; paired = {}
    refs = {F.signature(by['REF21:' + k]) for k in ('P21', 'LEAD18', 'NO_ADD')}
    for c in cells:
        for u in COHORTS:
            key = c.id + '|' + u; bk = c.comparator + '|' + u; a = records[key]; b = records[bk]
            p = pair(days_of(a, c), days_of(b, c)); paired[key] = p
            checks = flags(c, a, b, p); more, extra = family_checks(c, u, a, records, cells); checks.update(more)
            alias = 'BASE_ALIAS' if F.signature(c) == F.signature(by[c.comparator]) else 'REFERENCE_ALIAS' if F.signature(c) in refs else None
            out[key] = dict(role='PRIMARY' if u in PRIMARY else 'SECONDARY', comparator=bk, arm=arm(c) or 'adverse', paired=p, checks=checks, extra=extra, alias=alias)
    for c in cells:
        for u in COHORTS:
            key = c.id + '|' + u; near = [paired[n.id + '|' + u]['sum'] for n in neighbours(c, cells)]
            checks = out[key]['checks']; checks['neighbours'] = bool(near) and sum(z > 0 for z in near) * 3 >= 2 * len(near)
            passed = all(checks.values()) and not out[key]['alias']; out[key]['passed'] = passed
            out[key]['status'] = (out[key]['alias'] or ('DEVELOPMENT_PASS' if passed else 'INCONCLUSIVE' if not checks['support']
                                  else 'CAPITAL_RISK_TRADEOFF' if checks['paired'] and checks['wallet'] and not checks['drawdown'] else 'FAIL'))
            if passed and out[key]['role'] == 'PRIMARY': passing.append(key)
    passing.sort(key=lambda k: (-out[k]['paired']['without_top2'], records[k]['wallet']['adverse']['liq_dd'], k))
    nominated = []; seen = set()
    for k in passing:
        path = tuple((d['day'], tuple(sig(d).values())) for d in records[k]['days']['adverse'])
        if path in seen: continue
        seen.add(path); nominated.append(k)
        if len(nominated) == 2: break
    return out, nominated
