"""Frozen screens for EN226-EN240. All history is exposed: a pass is at most a DEVELOPMENT_LEAD for a separately
frozen prospective study, never qualification.

New entry screen (FAMILIES_EN226_EN240.md, fixed before scoring), on independent ADVERSE sessions against the
registered matched comparator:
  support        ENTRY: >=30 funded campaigns over >=20 sessions and >=2 years (the cell's own book);
                 MANAGEMENT (EN234, EN235): >=10 changed management states on >=10 sessions over >=2 years;
                 ALLOCATION (EN238): >=20 changed funded campaigns over >=2 years
  paired         positive paired increment over the comparator
  continuous     positive continuous adverse net (the cell's own chronological wallet)
  drawdown       marked drawdown AND mean worst-decile session loss no worse than the comparator's
  recent40 / latest_year   last-40-session and covered-2026 paired increments >= 0
  without_top2   paired increment still positive after removing its two best improvement days
  neighbours     >= 2/3 of one-step parameter neighbours have positive paired increments
  active         the continuous book keeps >= 90% of the independent campaigns
  resolved       no unresolved inventory
  family checks  each family's matched controls (see FAMILY)
Robustness (reported, not gating): joint one-bar delay and catastrophe-fill paired increments.
The round-21 screen is recomputed verbatim on the same pairs as a LEGACY comparison.
Statuses: NOT_TESTABLE (EN231 on SENSEX: no OI), SUPPORT_LIMITED (learned cells on SENSEX: 3 test sessions),
REFERENCE_ALIAS / PATH_ALIAS (settings or ticket path equal to a reference / the comparator), INCONCLUSIVE
(support), CAPITAL_RISK_TRADEOFF (paired and continuous positive but drawdown worse), FAIL, DEVELOPMENT_LEAD.
At most two distinct mechanisms (families) are shortlisted.
"""
import math
import families22 as F
import evaluate21 as EV21

PRIMARY = ('NIFTY', 'SENSEX')
COHORTS = ('NIFTY', 'SENSEX', 'BOTH')
sig, pair, neighbours = EV21.sig, EV21.pair, EV21.neighbours
FAMILY = {226: ['ONE_LOT'], 227: ['OPPOSITE', 'RANDOM', 'MOMENTUM'], 228: ['FIRST', 'DELAY'], 229: ['CONTINUATION', 'PULLBACK', 'RANDOM'],
          230: ['NOCOST', 'RAW'], 231: ['UNCENTERED'], 232: ['RANDOM'], 233: ['MEAN_ONLY', 'SIGN_ONLY'], 234: ['UNCOND'],
          235: ['MATCHED', 'RANDOM']}


def worst_decile(days):
    v = sorted(d['net'] for d in days); n = max(1, math.ceil(.1 * len(v)))
    return round(sum(v[:n]) / n, 2)


def book(days):
    camps = sum(len({g['cid'] for g in d['groups']}) for d in days); s = [d for d in days if d['groups']]
    return dict(campaigns=camps, sessions=len(s), years=sorted({d['day'][:4] for d in s}))


def trades(days): return sum(d['trades'] for d in days)


def flags(c, a, b, p):
    w = a['wallet']['adverse']; wb = b['wallet']['adverse']; A = a['days']['adverse']; B = b['days']['adverse']; kind = F.SUPPORT[c.family]
    me = book(A)
    if kind == 'ENTRY': support = me['campaigns'] >= 30 and me['sessions'] >= 20 and len(me['years']) >= 2
    elif kind == 'MANAGEMENT': support = p['management_states'] >= 10 and p['state_days'] >= 10 and len(p['state_years']) >= 2
    else: support = p['changed_parents'] >= 20 and len(p['changed_years']) >= 2
    return dict(support=support, paired=p['sum'] > 0, continuous=w['P'] > 0,
                drawdown=w['liq_dd'] <= wb['liq_dd'] + .005 and worst_decile(A) >= worst_decile(B) - .005,
                recent40=round(sum(p['diffs'][-40:]), 2) >= 0, latest_year=p['by_year'].get('2026', 0.) >= 0,
                without_top2=p['without_top2'] > 0,
                active=sum(r['result']['trades'] for r in w['days']) >= .9 * trades(A),
                resolved=all(a['metrics'][s]['unresolved'] == 0 and all(d['result']['unresolved'] == 0 for d in a['wallet'][s]['days']) for s in ('ordinary', 'adverse')))


def robust(a, b):
    return dict(delay_joint=pair(a['entry_plus1'], b['entry_plus1'])['sum'], initial_only=pair(a['initial_plus1'], b['initial_plus1'])['sum'],
                bad_fill=pair(a['days']['catastrophe'], b['days']['catastrophe'])['sum'], ordinary=pair(a['days']['ordinary'], b['days']['ordinary'])['sum'])


def vs(a, records, key):
    z = records[key]; pp = pair(a['days']['adverse'], z['days']['adverse']); return pp, z


def family_checks(c, u, a, records, cells):
    f, x = c.family, c.x; out = {}; extra = {}
    for k in FAMILY.get(f, []):
        pp, z = vs(a, records, c.id + ':' + k + '|' + u); out['beats_' + k.lower()] = pp['sum'] > 0; extra['vs_' + k.lower()] = pp['sum']
    if f == 233:
        pp, z = vs(a, records, f"CTRL22:UNCOND233_H{x['H']}|{u}"); out['beats_unconditional'] = pp['sum'] > 0; extra['vs_unconditional'] = pp['sum']
    if f == 234:
        for h in (3, 6, 12):
            pp, z = vs(a, records, f'CTRL22:FIXED234_H{h}|{u}'); out[f'beats_fixed{h}'] = pp['sum'] > 0; extra[f'vs_fixed{h}'] = pp['sum']
    if f == 235:
        pp, z = vs(a, records, 'REF22:NO_ADD|' + u); out['beats_no_add'] = pp['sum'] > 0; extra['vs_no_add'] = pp['sum']
    if f == 238:
        pp, z = vs(a, records, 'CTRL22:UNRESERVED238|' + u); out['beats_unreserved'] = pp['sum'] > 0; extra['vs_unreserved'] = pp['sum']
    if f == 239:
        for name, key in (('trend_alone', F.find(227, F.CENTRAL[227])), ('rotation_alone', 'CTRL22:EN230_CENTRAL'),
                          ('no_hysteresis', f"CTRL22:NOHYST239_b{x['b']}"), ('mix', 'CTRL22:MIX239')):
            pp, z = vs(a, records, key + '|' + u); out['beats_' + name] = pp['sum'] > 0; extra['vs_' + name] = pp['sum']
    if f == 240:
        off = dict(contract='ORIGINAL', adds='FLAT', exit='TEMPLATE'); on = {k: v for k, v in x.items() if v != off[k]}; comps = {}
        for k in on:
            n = next(m for m in cells if m.family == 240 and m.x == dict(x, **{k: off[k]})); z = records[n.id + '|' + u]
            pp = pair(a['days']['adverse'], z['days']['adverse'])
            comps[k] = dict(off=n.id, sum=pp['sum'], without_top2=pp['without_top2'], changed=pp['changed_parents'],
                            wallet_gain=round(a['wallet']['adverse']['P'] - z['wallet']['adverse']['P'], 2), by_year=pp['by_year'])
        if comps: out['components'] = all(v['sum'] > 0 and v['wallet_gain'] > 0 for v in comps.values())
        extra['components'] = comps
    return out, extra


def legacy(c, a, b, p):
    """The round-21 screen verbatim (management support counting, wallet, halts, delay, bad fill)."""
    w = a['wallet']['adverse']; wb = b['wallet']['adverse']; full = a['days']['adverse']
    return dict(support=p['management_states'] >= 10 and p['state_days'] >= 10 and len(p['state_years']) >= 2,
                positive=all(a['wallet'][s]['P'] > 0 for s in ('ordinary', 'adverse')),
                no_halt=all(not a['wallet'][s]['halted'] for s in ('ordinary', 'adverse')),
                active=sum(r['result']['trades'] for r in w['days']) >= .9 * trades(full),
                paired=p['sum'] > 0, wallet=w['P'] > wb['P'], drawdown=w['liq_dd'] <= wb['liq_dd'] + .005,
                recent40=round(sum(p['diffs'][-40:]), 2) >= 0, latest_year=p['by_year'].get('2026', 0.) >= 0,
                delay_joint=pair(a['entry_plus1'], b['entry_plus1'])['sum'] > 0,
                bad_fill=pair(a['days']['catastrophe'], b['days']['catastrophe'])['sum'] > 0,
                without_top2=round(sum(d['net'] for d in full) - sum(sorted([max(0, d['net']) for d in full], reverse=True)[:2]), 2) > 0,
                paired_without_top2=p['without_top2'] > 0)


def path_of(rec): return tuple((d['day'], tuple(sig(d).values())) for d in rec['days']['adverse'])


def evaluate(records, reg):
    cells = [c for c in reg if c.kind == 'CELL']; by = {c.id: c for c in reg}; out = {}; paired = {}
    refs = {F.signature(by['REF22:' + k]) for k in F.REFS}
    for c in cells:
        for u in COHORTS:
            key = c.id + '|' + u; bk = c.comparator + '|' + u; a = records[key]; b = records[bk]
            p = pair(a['days']['adverse'], b['days']['adverse']); paired[key] = p
            checks = flags(c, a, b, p); more, extra = family_checks(c, u, a, records, cells); checks.update(more)
            alias = ('REFERENCE_ALIAS' if F.signature(c) in refs else 'PATH_ALIAS' if path_of(a) == path_of(b) else None)
            gate = ('NOT_TESTABLE' if c.family in F.OI and u in ('SENSEX',) else
                    'SUPPORT_LIMITED' if c.family in F.LEARNED and u == 'SENSEX' else None)
            out[key] = dict(role='PRIMARY' if u in PRIMARY else 'SECONDARY', comparator=bk, paired=p, checks=checks, extra=extra, alias=alias, gate=gate,
                            robust=robust(a, b), legacy=legacy(c, a, b, p), book=book(a['days']['adverse']),
                            worst_decile=worst_decile(a['days']['adverse']), comparator_worst_decile=worst_decile(b['days']['adverse']))
    for c in cells:
        for u in COHORTS:
            key = c.id + '|' + u; near = [paired[n.id + '|' + u]['sum'] for n in neighbours(c, cells)]
            checks = out[key]['checks']; checks['neighbours'] = bool(near) and sum(z > 0 for z in near) * 3 >= 2 * len(near)
            passed = all(checks.values()) and not out[key]['alias'] and not out[key]['gate']; out[key]['passed'] = passed
            out[key]['status'] = (out[key]['gate'] or out[key]['alias'] or ('DEVELOPMENT_LEAD' if passed else 'INCONCLUSIVE' if not checks['support']
                                  else 'CAPITAL_RISK_TRADEOFF' if checks['paired'] and checks['continuous'] and not checks['drawdown'] else 'FAIL'))
    passing = [k for k, v in out.items() if v['passed'] and v['role'] == 'PRIMARY']
    passing.sort(key=lambda k: (-out[k]['paired']['without_top2'], records[k]['wallet']['adverse']['liq_dd'], k))
    nominated = []; families = set()
    for k in passing:
        f = by[k.split('|')[0]].family
        if f in families: continue
        families.add(f); nominated.append(k)
        if len(nominated) == 2: break
    return out, nominated
