"""Frozen screens for EN241-EN245: the round-22 entry screen verbatim (evaluate22.flags, robust, legacy), with
round-23 family checks. Designed from exposed round-22 results: a pass is at most a DEVELOPMENT_LEAD.

Family checks:
  EN241  beats the same bars with the OPPOSITE side, a RANDOM side, and the UNGATED central impulse (same exit)
  EN242  the PROTECTED controller's continuous net beats LEGACY at the same cap, and the cell beats its NO_ADD control
  EN243  the reserved cell beats first-arrival (same b) on paired net
  EN244  beats the CONTINUATION side and a RANDOM side on the same bars
  EN245  every switched-on component (size+controller, stream, stream exit) adds paired and continuous value
At most two distinct families are shortlisted.
"""
import families23 as F
import evaluate22 as EV

PRIMARY, COHORTS = EV.PRIMARY, EV.COHORTS
pair, sig, neighbours, flags, robust, legacy, book, worst_decile, path_of = EV.pair, EV.sig, EV.neighbours, EV.flags, EV.robust, EV.legacy, EV.book, EV.worst_decile, EV.path_of
FAMILY = {241: ['OPPOSITE', 'RANDOM', 'UNGATED'], 242: ['NO_ADD'], 244: ['CONTINUATION', 'RANDOM']}


def vs(a, records, key):
    z = records[key]; return pair(a['days']['adverse'], z['days']['adverse']), z


def family_checks(c, u, a, records, cells):
    f, x = c.family, c.x; out = {}; extra = {}
    for k in FAMILY.get(f, []):
        pp, z = vs(a, records, c.id + ':' + k + '|' + u); out['beats_' + k.lower()] = pp['sum'] > 0; extra['vs_' + k.lower()] = pp['sum']
    if f == 242 and x['controller'] != 'LEGACY':
        z = records[F.find(242, dict(x, controller='LEGACY')) + '|' + u]
        out['beats_legacy_continuous'] = a['wallet']['adverse']['P'] > z['wallet']['adverse']['P']
        extra['vs_legacy_continuous'] = round(a['wallet']['adverse']['P'] - z['wallet']['adverse']['P'], 2)
    if f == 243 and x['reserve'] != 'NONE':
        pp, z = vs(a, records, F.find(243, dict(x, reserve='NONE')) + '|' + u); out['beats_first_arrival'] = pp['sum'] > 0; extra['vs_first_arrival'] = pp['sum']
    if f == 245:
        steps = {'size': '2500_LEGACY', 'stream': 'NONE'}; comps = {}
        for k, off in steps.items():
            if x[k] == off: continue
            n = next(m for m in cells if m.family == 245 and m.x == dict(x, **{k: off})); z = records[n.id + '|' + u]
            pp = pair(a['days']['adverse'], z['days']['adverse'])
            comps[k] = dict(off=n.id, sum=pp['sum'], without_top2=pp['without_top2'], wallet_gain=round(a['wallet']['adverse']['P'] - z['wallet']['adverse']['P'], 2), by_year=pp['by_year'])
        if x['stream'] == 'LEASE':
            n = next(m for m in cells if m.family == 245 and m.x == dict(x, stream='EARLY')); z = records[n.id + '|' + u]
            pp = pair(a['days']['adverse'], z['days']['adverse'])
            comps['stream_exit'] = dict(off=n.id, sum=pp['sum'], without_top2=pp['without_top2'], wallet_gain=round(a['wallet']['adverse']['P'] - z['wallet']['adverse']['P'], 2), by_year=pp['by_year'])
        if comps: out['components'] = all(v['sum'] > 0 and v['wallet_gain'] > 0 for v in comps.values())
        extra['components'] = comps
    return out, extra


def evaluate(records, reg):
    cells = [c for c in reg if c.kind == 'CELL']; by = {c.id: c for c in reg}; out = {}; paired = {}
    refs = {F.signature(by['REF23:' + k]) for k in F.REFS}
    for c in cells:
        for u in COHORTS:
            key = c.id + '|' + u; bk = c.comparator + '|' + u; a = records[key]; b = records[bk]
            p = pair(a['days']['adverse'], b['days']['adverse']); paired[key] = p
            # evaluate22.flags reads families22.SUPPORT by family number; round-23 families use their own table.
            EV.F.SUPPORT.setdefault(c.family, F.SUPPORT[c.family])
            checks = flags(c, a, b, p); more, extra = family_checks(c, u, a, records, cells); checks.update(more)
            alias = 'REFERENCE_ALIAS' if F.signature(c) in refs else 'PATH_ALIAS' if path_of(a) == path_of(b) else None
            out[key] = dict(role='PRIMARY' if u in PRIMARY else 'SECONDARY', comparator=bk, paired=p, checks=checks, extra=extra, alias=alias, gate=None,
                            robust=robust(a, b), legacy=legacy(c, a, b, p), book=book(a['days']['adverse']),
                            worst_decile=worst_decile(a['days']['adverse']), comparator_worst_decile=worst_decile(b['days']['adverse']))
    for c in cells:
        for u in COHORTS:
            key = c.id + '|' + u; near = [paired[n.id + '|' + u]['sum'] for n in neighbours(c, cells)]
            checks = out[key]['checks']; checks['neighbours'] = bool(near) and sum(z > 0 for z in near) * 3 >= 2 * len(near)
            passed = all(checks.values()) and not out[key]['alias']; out[key]['passed'] = passed
            out[key]['status'] = (out[key]['alias'] or ('DEVELOPMENT_LEAD' if passed else 'INCONCLUSIVE' if not checks['support']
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
