"""Post-score anatomy (never alters results20/ledgers): where each cell won and lost, and by how much.

Writes summary20.json, attribution20.json, ANATOMY20-tables.md and COMPONENTS20.md.
Tickets are campaigns on adverse independent sessions, matched by (session, campaign order).
"""
from collections import Counter, defaultdict
import json
import round20 as V
import families20 as F, evaluate20 as EV
import run20 as Q
LOT = {u: V.L4.SPECS[u].lot for u in ('NIFTY', 'SENSEX')}


def lot(u): return LOT['SENSEX' if u.startswith('SENSEX') else 'NIFTY']


def pnl(p, u): return round(p['net'] - p['entry'] * p['open'] * lot(u), 2)


def campaigns(days, u):
    out = {}
    for d in days:
        sigs = EV.sig(d)
        for cid in sorted({g['cid'] for g in d['groups']}):
            gs = [g for g in d['groups'] if g['cid'] == cid]; ps = [p for g in gs for p in g['positions']]
            core = round(sum(pnl(p, u) for p in ps if p['part'] == 0), 2); add = round(sum(pnl(p, u) for p in ps if p['part'] > 0), 2)
            exits = [m['kind'][5:] for g in gs for m in g['mechanisms'] if m['kind'].startswith('EXIT_')]
            out[(d['day'], cid)] = dict(net=round(core + add, 2), core=core, add=add, adds=sum(p['part'] > 0 for p in ps), sig=sigs.get(cid),
                                        exit=exits[0] if exits else 'NONE', kinds=sorted({m['kind'] for g in gs for m in g['mechanisms']}),
                                        lots=sum(p['lots'] for p in ps if p['part'] == 0), add_lots=sum(p['lots'] for p in ps if p['part'] > 0))
    return out


def wallet_view(w):
    rows = w['days']; traded = sum(r['result']['trades'] > 0 for r in rows)
    blocked = sum(r['budget'] > 0 and r['result']['trades'] == 0 and any(z['kind'] == 'ENTRY_SKIP' and z['reason'] in ('UNAFFORDABLE', 'NO_BUDGET') for z in r['result'].get('diag20', [])) for r in rows)
    by = defaultdict(float)
    for r in rows: by[r['day'][:4]] += r['result']['net']
    return dict(P=w['P'], wallet=w['wallet'], swept=w['swept'], liq_dd=w['liq_dd'], halted=w['halted'], first_halt=w['first_halt'], traded=traded,
                affordability_blocked=blocked, by_year={k: round(v, 2) for k, v in sorted(by.items())})


def summary(a, u):
    m = a['metrics']; c = campaigns(a['days']['adverse'], u)
    return dict(independent=dict(adverse=m['adverse'], ordinary_net=m['ordinary']['net'], catastrophe_net=m['catastrophe']['net'],
                                 entry_plus1=round(sum(d['net'] for d in a['entry_plus1']), 2), sell_plus1=round(sum(d['net'] for d in a['sell_plus1']), 2)),
                wallet=dict(adverse=wallet_view(a['wallet']['adverse']), ordinary=wallet_view(a['wallet']['ordinary'])),
                attribution=dict(campaigns=len(c), core=round(sum(v['core'] for v in c.values()), 2), adds=round(sum(v['add'] for v in c.values()), 2),
                                 add_tranches=sum(v['adds'] for v in c.values()), add_campaigns=sum(v['adds'] > 0 for v in c.values()),
                                 add_winning_campaigns=sum(v['add'] > 0 for v in c.values() if v['adds']),
                                 exits=dict(Counter(v['exit'] for v in c.values()))))


def contrast(a, b, u):
    A = campaigns(a['days']['adverse'], u); B = campaigns(b['days']['adverse'], u); p = EV.pair(a['days']['adverse'], b['days']['adverse'])
    changed = [k for k in A if k in B and A[k]['sig'] != B[k]['sig']]; only_a = [k for k in A if k not in B]; only_b = [k for k in B if k not in A]
    dif = defaultdict(float)
    for d, x, y in zip(a['days']['adverse'], [d['net'] for d in a['days']['adverse']], [d['net'] for d in b['days']['adverse']]): dif[d['day']] = round(x - y, 2)
    yrs = defaultdict(float)
    for k, v in dif.items(): yrs[k[:4]] += v
    days = sorted(((v, k) for k, v in dif.items() if v), reverse=True)
    rows = [dict(day=k[0], cid=k[1], delta=round(A[k]['net'] - B[k]['net'], 2), ref=B[k]['net'], cand=A[k]['net'], ref_exit=B[k]['exit'], cand_exit=A[k]['exit'],
                 core_delta=round(A[k]['core'] - B[k]['core'], 2), add_delta=round(A[k]['add'] - B[k]['add'], 2), cand_adds=A[k]['adds'], ref_adds=B[k]['adds']) for k in changed]
    rows.sort(key=lambda r: -r['delta'])
    return dict(paired=dict((k, p[k]) for k in ('sum', 'without_best', 'without_top2', 'changed_parents', 'changed_days', 'changed_years', 'management_states', 'state_days', 'state_years')),
                tickets=dict(changed=len(changed), changed_delta=round(sum(r['delta'] for r in rows), 2),
                             gain_on_ref_losers=round(sum(r['delta'] for r in rows if r['ref'] < 0), 2), change_on_ref_winners=round(sum(r['delta'] for r in rows if r['ref'] >= 0), 2),
                             core_delta=round(sum(r['core_delta'] for r in rows), 2), add_delta=round(sum(r['add_delta'] for r in rows), 2),
                             added=len(only_a), added_net=round(sum(A[k]['net'] for k in only_a), 2), removed=len(only_b), removed_net=round(sum(B[k]['net'] for k in only_b), 2)),
                by_year={k: round(v, 2) for k, v in sorted(yrs.items())}, best_days=[dict(day=k, delta=v) for v, k in days[:3]],
                worst_days=[dict(day=k, delta=v) for v, k in days[::-1][:3] if v < 0], rows=rows,
                wallet=dict(P=round(a['wallet']['adverse']['P'] - b['wallet']['adverse']['P'], 2), liq_dd=round(a['wallet']['adverse']['liq_dd'] - b['wallet']['adverse']['liq_dd'], 2)))


def money(x): return f'{x:,.0f}'


def main():
    Q.verify_freeze(); reg = F.registry(); by = {c.id: c for c in reg}; records = Q.Records(Q.read(Q.HERE / 'ledger-index20.json'))
    res = Q.read(Q.HERE / 'results20.json'); ph = Q.read(Q.HERE / 'phase0-20.json'); checks = res['checks']
    S = {}; cache = {}; by_file = {}
    def rec(k):
        f = records.index[k]['file']
        if f not in cache:
            if len(cache) > 40: cache.clear()
            cache[f] = records[k]
        return cache[f]
    for key in records:
        f = records.index[key]['file']
        if f not in by_file: by_file[f] = summary(rec(key), key.split('|')[1])
        S[key] = by_file[f]
    attribution = {}
    for c in reg:
        if c.kind != 'CELL': continue
        for u in ('NIFTY', 'SENSEX', 'SENSEX_TRANSPORT'):
            key = c.id + '|' + u; a = rec(key); b = rec(c.comparator + '|' + u); z = dict(vs_comparator=contrast(a, b, u))
            for name, ck in (('vs_no_add', c.id + ':NO_ADD'), ('vs_wide', c.id + ':WIDE'), ('vs_constant', c.id + ':CONSTANT'), ('vs_upfront', c.id + ':UPFRONT'), ('vs_base', c.id + ':BASE')):
                if ck + '|' + u in records: z[name] = contrast(a, rec(ck + '|' + u), u)
            for name, ex in checks[key]['extra'].items():
                if name != 'components': z[name] = {k: ex[k] for k in ('sum', 'without_best', 'without_top2', 'changed_parents', 'management_states', 'changed_years')}
            attribution[key] = z
    Q.atomic(Q.HERE / 'summary20.json', S); Q.atomic(Q.HERE / 'attribution20.json', attribution)
    # ---------- tables
    L = ['# Round 20: every cell, control and reference', '', 'Rupees, modeled, after fees, on already-studied history. Independent = fresh ₹30,000 each session (adverse fills). Continuous = one wallet across sessions with the 50% profit sweep. DD = marked adverse drawdown. Status from the frozen screens; label from phase zero.', '',
         '|Config\\|cohort|Independent adverse|Without best|Without best 2|Ordinary|Catastrophe|Entry+1|Continuous adverse|DD|Halted days|Campaigns|Add tranches|Add P&L|Status|Phase-0|', '|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|']
    for key in sorted(S):
        s = S[key]; i = s['independent']; w = s['wallet']['adverse']; t = s['attribution']; cid = key.split('|')[0]
        L.append(f"|{key.replace('|', chr(92) + '|')}|{money(i['adverse']['net'])}|{money(i['adverse']['without_best'])}|{money(i['adverse']['without_top2'])}|{money(i['ordinary_net'])}|{money(i['catastrophe_net'])}|{money(i['entry_plus1'])}|{money(w['P'])}|{money(w['liq_dd'])}|{w['halted']}|{t['campaigns']}|{t['add_tranches']}|{money(t['adds'])}|{checks.get(key, {}).get('status', by[cid].kind)}|{ph['cells'].get(cid, {}).get('label', '')}|")
    (Q.HERE / 'ANATOMY20-tables.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    C = ['# Round 20 component contrasts (every cell against its matched comparator)', '',
         'Paired = independent adverse sessions, candidate minus comparator. Tickets = campaigns matched by session and campaign order; a changed ticket has a different fill path. Core/add deltas split the changed tickets into the original position and the added tranches.', '']
    for c in [c for c in reg if c.kind == 'CELL']:
        for u in ('NIFTY', 'SENSEX'):
            key = c.id + '|' + u; z = attribution[key]['vs_comparator']; p = z['paired']; tk = z['tickets']; ch = checks[key]
            C.append(f"## {key} — {json.dumps(c.x)} vs {c.comparator.split(':')[-1] if ':' in c.comparator else c.comparator}")
            C.append(f"Status **{ch['status']}**, phase zero {ph['cells'][c.id]['label']}. Failed checks: {', '.join(k for k, v in ch['checks'].items() if not v) or 'none'}.")
            C.append(f"Paired {money(p['sum'])} (without best {money(p['without_best'])}, without best two {money(p['without_top2'])}); {p['changed_parents']} changed campaigns on {p['changed_days']} sessions {p['changed_years']}; activated states {p['management_states']}. By year {z['by_year']}. Wallet Δ {money(z['wallet']['P'])}, DD Δ {money(z['wallet']['liq_dd'])}.")
            C.append(f"Tickets: {tk['changed']} changed (Δ {money(tk['changed_delta'])}: core {money(tk['core_delta'])}, adds {money(tk['add_delta'])}; on comparator losers {money(tk['gain_on_ref_losers'])}, on comparator winners {money(tk['change_on_ref_winners'])}); {tk['added']} added ({money(tk['added_net'])}); {tk['removed']} removed ({money(tk['removed_net'])}).")
            if z['rows']:
                C.append('Best: ' + '; '.join(f"{r['day']} {money(r['delta'])} ({r['ref_exit']}→{r['cand_exit']})" for r in z['rows'][:3]) + '. Worst: ' + '; '.join(f"{r['day']} {money(r['delta'])} ({r['ref_exit']}→{r['cand_exit']})" for r in z['rows'][::-1][:3] if r['delta'] < 0) + '.')
            if 'components' in ch['extra']: C.append('Components: ' + json.dumps(ch['extra']['components']))
            C.append('')
    (Q.HERE / 'COMPONENTS20.md').write_text('\n'.join(C) + '\n', encoding='utf-8')
    print('REPORT20 DONE', len(S), len(attribution), flush=True)


if __name__ == '__main__':
    main()
