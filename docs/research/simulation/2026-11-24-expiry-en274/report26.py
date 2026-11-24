"""Post-score descriptive reports for round 26: RESULTS26.md (all cells), ANATOMY26-days.md (central cells),
from results26.json and the hash-checked ledgers. Never a selection."""
import round26 as V
import run26 as Q
import families26 as F
import evaluate26 as EV
RP = EV.RP; HERE = V.HERE


def f(v):
    if v is None: return '–'
    if isinstance(v, float): return f'{v:,.0f}'
    return str(v)


def main():
    res = Q.read(HERE / 'results26.json'); cells = res['cells']; reg = Q.reg(); R = EV.Records()
    L = ['# Round 26 results (minute cohorts, adverse fills, independent sessions; paired = cell − comparator)', '']
    for fam in sorted(F.AXES):
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            rows = [(cid, r) for cid, r in cells.items() if r['family'] == fam and 'minute_' + u in r]
            if not rows: continue
            L += [f'## EN{fam} — {u} (comparator {F.comparator(reg[rows[0][0]])})', '',
                  '| Config | Net | Comparator | Paired | 95% CI | 2026 paired | Before / after 20 Nov 2024 | +1 entry | +1 sell | Wallet (base) | DD (base) | Campaigns (won) | Label |',
                  '|---|---:|---:|---:|---|---:|---|---:|---:|---|---|---|---|']
            for cid, r in rows:
                m = r['minute_' + u]; b = m['bootstrap']; g = r['regime_' + u]
                L.append(f"| {cid} {r['x']}{' ' + r['control'] if r['control'] else ''} | {f(m['cell']['net'])} | {f(m['base']['net'])} | {f(m['paired'])} | "
                         f"{f(b.get('lo'))} … {f(b.get('hi'))} | {f(m['paired_2026'])} | {f(g['before'])} / {f(g['after'])} | {f(m['paired_entry_plus1'])} | "
                         f"{f(m['paired_sell_plus1'])} | {f(m['wallet'])} ({f(m['wallet_base'])}) | {f(m['dd'])} ({f(m['dd_base'])}) | "
                         f"{m['cell']['campaigns']} ({m['cell']['winners']}) | {m['label']} |")
            L.append('')
            for k, v in res['family_nulls'].items():
                if k == f'EN{fam}|{u}' and v: L += [f"Family-maximum sign-flip null: best paired {f(v['observed_max'])}, null 95th percentile {f(v['null_95'])}, p = {v['p']}.", '']
            ctl = [(cid, r) for cid, r in rows if any(k.startswith('vs_') for k in r)]
            for cid, r in ctl:
                for k, v in r.items():
                    if k.startswith('vs_') and u in v: L.append(f"- {cid} vs its {k[3:]} control ({u}): paired {f(v[u]['paired'])} (95% {f(v[u]['lo'])} … {f(v[u]['hi'])})")
            if ctl: L.append('')
    L += ['## Walk-forward cap choice (each year uses only earlier years; base = 8% chase = 0)', '']
    for w in res['walk_forward']:
        L.append(f"- EN{'274' if 'stream_exit' in w['fixed'] else '275'} {w['fixed']} {w['cohort']}: out-of-sample paired total {f(w['total'])}; "
                 + '; '.join(f"{z['year']} → {z['chosen_x']} {f(z['oos_paired'])}" for z in w['rows']))
    L += ['', '## References', '', '| Reference | Cohort | Net | 2026 | Traded (won) expiries | Wallet | DD | Before / after 20 Nov 2024 |', '|---|---|---:|---:|---|---:|---:|---|']
    for cid, r in cells.items():
        if r['kind'] != 'REFERENCE': continue
        for u in ('NIFTY', 'SENSEX', 'BOTH'):
            s = r.get('stats_' + u)
            if s: L.append(f"| {cid} | {u} | {f(s['net'])} | {f(s['y2026'])} | {s['traded']} ({s['winners']}) | {f(s['wallet_P'])} | {f(s['dd'])} | {f(r['regime_' + u]['before'])} / {f(r['regime_' + u]['after'])} |")
    (HERE / 'RESULTS26.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    D = ['# Round 26 anatomy of the pre-registered central cells (every changed session vs comparator)', '']
    for n, x in F.CENTRAL.items():
        c = reg[F.find(n, x)]
        for u in ('NIFTY', 'SENSEX'):
            a = R[f'{c.id}|MINUTE|{u}|LEGACY']; b = R[f'{F.comparator(c)}|MINUTE|{u}|LEGACY']; an = RP.anatomy(a, b)
            D += [f"## {c.id} {x} — {u}: won {an['won_sessions']} sessions (+{f(an['won'])}), lost {an['lost_sessions']} ({f(an['lost'])}); "
                  f"tickets added {an['added_tickets']}, removed {an['removed_tickets']}", '']
            D += [f"- {z['day']} {z['diff']:+,.0f}: cell {RP.shape(z['cell'])} | comparator {RP.shape(z['comparator'])}" for z in an['rows']]
            D.append(''); R.drop()
    (HERE / 'ANATOMY26-days.md').write_text('\n'.join(D) + '\n', encoding='utf-8')
    print('written RESULTS26.md, ANATOMY26-days.md; leads', res['leads'])


if __name__ == '__main__': main()
