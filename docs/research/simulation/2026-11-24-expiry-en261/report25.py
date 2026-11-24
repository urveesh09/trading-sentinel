"""Post-score descriptive reports (never selections): ANATOMY25-tables.md, ANATOMY25-days.md, Y2026-25.md,
NATIVE25.md and summary25.json, from the hash-checked ledgers and results25.json."""
import json
import round25 as V
import run25 as Q
import families25 as F
import evaluate25 as EV
RP = EV.RP; HERE = V.HERE; SC = 'adverse'


def f(v):
    if v is None: return '–'
    if isinstance(v, bool): return 'yes' if v else 'no'
    if isinstance(v, float): return f'{v:,.0f}'
    return str(v)


def name(c):
    x = ', '.join(f'{k}={v}' for k, v in c.x.items())
    return f"{c.id} ({x}{'; ' + c.control if c.control else ''})"


def main():
    res = Q.read(HERE / 'results25.json'); cells = res['cells']; reg = {c.id: c for c in F.registry()}; R = EV.Records()
    lines = ['# Round 25 anatomy tables (adverse fills, independent sessions; paired = cell − its base)', '']
    days_md = ['# Round 25 changed sessions (minute NIFTY/SENSEX, every changed day of each cell vs its base)', '']
    y26 = ['# 2026 view, round 25', '', 'Minute cohorts: 2026 net of the cell, its base, and the paired change. Native: the three exposed sessions are all 2026.', '']
    nat_md = ['# Native three-session results (exposed development; descriptive only)', '',
              '| Config | NIFTY 17 Nov | SENSEX 19 Nov | NIFTY 23 Nov | Combined account | Base combined |', '|---|---:|---:|---:|---:|---:|']
    summary = {}
    for fam in sorted({c.family for c in reg.values()}):
        if fam == 0: continue
        for u in ('NIFTY', 'SENSEX'):
            rows = [(cid, r) for cid, r in cells.items() if r['family'] == fam and 'minute_' + u in r]
            if not rows: continue
            lines += [f'## EN{fam} — minute {u}', '', '| Config | Net | Base | Paired | 95% CI of paired | 2026 paired | +1 entry | +1 sell | Wallet | DD | Changed | Label |',
                      '|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|']
            for cid, r in rows:
                m = r['minute_' + u]; b = m['bootstrap']
                lines.append(f"| {name(reg[cid])} | {f(m['cell']['net'])} | {f(m['base']['net'])} | {f(m['paired'])} | {f(b.get('lo'))} … {f(b.get('hi'))} | "
                             f"{f(m['paired_2026'])} | {f(m['paired_entry_plus1'])} | {f(m['paired_sell_plus1'])} | {f(m['wallet'])} | {f(m['dd'])} | {f(m['changed'])} | {m['label']} |")
                summary.setdefault(cid, {})[u] = dict(net=m['cell']['net'], paired=m['paired'], p2026=m['paired_2026'], label=m['label'])
            lines.append('')
            nl = {k: v for k, v in res['family_nulls'].items() if k.startswith(f'EN{fam}@') and k.endswith('|' + u)}
            for k, v in nl.items():
                if v: lines.append(f"Family-maximum sign-flip null {k}: observed best paired {f(v['observed_max'])}, null 95th percentile {f(v['null_95'])}, p = {v['p']}.")
            lines.append('')
            for cid, r in rows:
                c = reg[cid]; k = f'{cid}|MINUTE|{u}|LEGACY'; kb = f'REF25:{c.base}|MINUTE|{u}|LEGACY'
                if k not in R or c.kind != 'CELL': continue
                an = RP.anatomy(R[k], R[kb]); R.drop()
                days_md += [f"## {name(c)} — {u}: won {an['won_sessions']} sessions (+{f(an['won'])}), lost {an['lost_sessions']} ({f(an['lost'])}); "
                            f"tickets added {an['added_tickets']}, removed {an['removed_tickets']}", '']
                for row in an['rows'][:6] + an['rows'][-6:] if len(an['rows']) > 12 else an['rows']:
                    days_md.append(f"- {row['day']} {row['diff']:+,.0f}: cell {RP.shape(row['cell'])} | base {RP.shape(row['comparator'])}")
                days_md.append('')
        y26 += [f'## EN{fam}', '', '| Config | Cohort | 2026 net | Base 2026 | Paired 2026 | 2026 campaigns (won) |', '|---|---|---:|---:|---:|---|']
        for cid, r in cells.items():
            if r['family'] != fam or r['kind'] != 'CELL': continue
            for u in ('NIFTY', 'SENSEX'):
                m = r.get('minute_' + u)
                if m: y26.append(f"| {name(reg[cid])} | {u} | {f(m['cell']['y2026'])} | {f(m['base']['y2026'])} | {f(m['paired_2026'])} | {m['cell']['c2026']} ({m['cell']['w2026']}) |")
            n = r.get('native')
            if n:
                parts = ' / '.join(f"{k.split()[0][0]}{k.split()[1][-2:]} {v['net']:+,.0f}" for k, v in n.items() if k != 'combined')
                y26.append(f"| {name(reg[cid])} | NATIVE | {f(sum(v['net'] for k, v in n.items() if k != 'combined'))} | "
                           f"{f(sum(v['base'] for k, v in n.items() if k != 'combined'))} | {f(sum(v['paired'] for k, v in n.items() if k != 'combined'))} | {parts} |")
        y26.append('')
        for cid, r in cells.items():
            n = r.get('native')
            if r['family'] != fam or not n: continue
            g = lambda k: f(n.get(k, {}).get('net')) + (f" ({n[k]['paired']:+,.0f})" if k in n else '')
            nat_md.append(f"| {name(reg[cid])} | {g('NIFTY 2026-11-17')} | {g('SENSEX 2026-11-19')} | {g('NIFTY 2026-11-23')} | "
                          f"{f(n.get('combined', {}).get('P'))} | {f(n.get('combined', {}).get('base'))} |")
            summary.setdefault(cid, {})['native'] = {k: v['net'] if k != 'combined' else v['P'] for k, v in n.items()}
    refs = res['references']
    y26 += ['## References', '', '| Reference | Cohort | Net | 2026 net | 2026 campaigns (won) | Wallet | DD |', '|---|---|---:|---:|---|---:|---:|']
    for k, v in refs.items():
        if '|MINUTE|' in k: y26.append(f"| {k.split('|')[0]} | {k.split('|')[2]} | {f(v['net'])} | {f(v['y2026'])} | {v['c2026']} ({v['w2026']}) | {f(v['wallet_P'])} | {f(v['dd'])} |")
    for nm, body in (('ANATOMY25-tables.md', lines), ('ANATOMY25-days.md', days_md), ('Y2026-25.md', y26), ('NATIVE25.md', nat_md)):
        (HERE / nm).write_text('\n'.join(body) + '\n', encoding='utf-8')
    Q.atomic(HERE / 'summary25.json', dict(cells=summary, references=refs, leads=res['leads']))
    print('reports written; leads', res['leads'])


if __name__ == '__main__': main()
