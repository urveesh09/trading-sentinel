"""Post-score anatomy (not frozen; reads the immutable score only). Writes summary21.json, attribution21.json,
ANATOMY21-tables.md, YEAR21.md and the per-family anatomy block used by ANATOMY21.md."""
from collections import defaultdict
import json
import run21 as Q, families21 as F, evaluate21 as EV

U = ('NIFTY', 'SENSEX')


def yearly(days):
    out = defaultdict(float)
    for d in days: out[d['day'][:4]] += d['net']
    return {k: round(v, 2) for k, v in sorted(out.items())}


def wallet_years(w):
    out = defaultdict(float)
    for r in w['days']: out[r['day'][:4]] += r['result']['net']
    return {k: round(v, 2) for k, v in sorted(out.items())}


def campaigns(d):
    rows = []
    for g in d['groups']:
        if ':' in g['id']: continue
        p = g['positions'][0]; ex = next((m['kind'][5:] for m in g['mechanisms'] if m['kind'].startswith('EXIT_')), None)
        rows.append(('CE' if g['d'] > 0 else 'PE') + '/' + str(p['meta14'].get('sleeve15') or 'LEASE') + '/' + str(ex) + '/adds' + str(len(g['positions']) - 1))
    return rows


def blockage(w):
    from collections import Counter
    c = Counter(z['reason'] for r in w['days'] for z in r['result'].get('diag20', []) if z['kind'] == 'ENTRY_SKIP')
    return dict(c)


def main():
    reg = Q.F.registry(); by = {c.id: c for c in reg}; cells = [c for c in reg if c.kind == 'CELL']
    records = Q.Records(Q.read(Q.HERE / 'ledger-index21.json')); res = Q.read(Q.HERE / 'results21.json'); checks = res['checks']
    summary = {}; attrib = {}
    keys = [c.id + '|' + u for c in cells for u in U] + ['REF21:' + r + '|' + u for r in F.REFS for u in U + ('BOTH',)] + [c.id + '|BOTH' for c in cells]
    for key in keys:
        cid, u = key.split('|'); a = records[key]; w = a['wallet']['adverse']; c = by[cid]; arm = EV.days_of(a, c) if c.kind == 'CELL' else a['days']['adverse']
        row = dict(net=a['metrics']['adverse']['net'], trades=a['metrics']['adverse']['trades'], without_top2=a['metrics']['adverse'].get('without_top2'),
                   by_year=yearly(a['days']['adverse']), wallet=w['P'], wallet_dd=w['liq_dd'], halted=w['halted'], first_halt=w['first_halt'],
                   wallet_by_year=wallet_years(w), wallet_trades=sum(r['result']['trades'] for r in w['days']), blockage=blockage(w),
                   initial_plus1=round(sum(d['net'] for d in a['initial_plus1']), 2), add_plus1=round(sum(d['net'] for d in a['add_plus1']), 2),
                   joint_plus1=round(sum(d['net'] for d in a['entry_plus1']), 2), catastrophe=a['metrics']['catastrophe']['net'],
                   ordinary_wallet=a['wallet']['ordinary']['P'])
        if key in checks:
            k = checks[key]; row.update(status=k['status'], failed=[n for n, v in k['checks'].items() if not v], comparator=k['comparator'],
                                        paired=k['paired']['sum'], paired_without_top2=k['paired']['without_top2'], paired_by_year=k['paired']['by_year'],
                                        changed=k['paired']['changed_parents'], states=k['paired']['management_states'], extra=k['extra'])
            b = records[k['comparator']]; bd = EV.days_of(b, c); rows = []
            for x, y in zip(arm, bd):
                dlt = round(x['net'] - y['net'], 2)
                if dlt or EV.sig(x) != EV.sig(y): rows.append(dict(day=x['day'], delta=dlt, cell=campaigns(x), comparator=campaigns(y)))
            attrib[key] = rows
            row['won'] = round(sum(r['delta'] for r in rows if r['delta'] > 0), 2); row['lost'] = round(sum(r['delta'] for r in rows if r['delta'] < 0), 2)
            row['wins_days'] = sum(r['delta'] > 0 for r in rows); row['loss_days'] = sum(r['delta'] < 0 for r in rows)
        summary[key] = row
    Q.atomic(Q.HERE / 'summary21.json', summary); Q.atomic(Q.HERE / 'attribution21.json', attrib)
    # Every cell table.
    L = ['# Round 21: every cell (adverse fills; paired vs registered comparator)', '',
         'Arm = independent adverse sessions, except EN213 (initial-only one-bar delay). Wallet = continuous adverse. 2026 = full-book independent 2026; Δ2026 = paired 2026.', '',
         '|Cell|Index|Status|Paired|Won|Lost|Without top 2|Δ2026|Full 2026|Wallet|DD|Halts|BOTH wallet|Init+1|Add+1|Joint+1|Failed checks|', '|' + '---|' * 17]
    for c in cells:
        for u in U:
            s = summary[c.id + '|' + u]; bo = summary[c.id + '|BOTH']
            L.append(f"|{c.id} {json.dumps(c.x)}|{u}|{s['status']}|{s['paired']:,.0f}|{s['won']:,.0f}|{s['lost']:,.0f}|{s['paired_without_top2']:,.0f}|{s['paired_by_year'].get('2026', 0):,.0f}|"
                     f"{s['by_year'].get('2026', 0):,.0f}|{s['wallet']:,.0f}|{s['wallet_dd']:,.0f}|{s['halted']}|{bo['wallet']:,.0f}|{s['initial_plus1']:,.0f}|{s['add_plus1']:,.0f}|{s['joint_plus1']:,.0f}|{', '.join(s['failed'])}|")
    (Q.HERE / 'ANATOMY21-tables.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    # Year view.
    Y = ['# Round 21 by year (adverse fills, after fees, independent sessions unless stated)', '',
         '## References', '', '|Book|Index|2023|2024|2025|2026|Total|Without top 2|Wallet|Wallet 2026|DD|Halts|', '|' + '---|' * 12]
    for r in F.REFS:
        for u in U + ('BOTH',):
            s = summary['REF21:' + r + '|' + u]; y = s['by_year']; wy = s['wallet_by_year']
            Y.append(f"|{r}|{u}|{y.get('2023', 0):,.0f}|{y.get('2024', 0):,.0f}|{y.get('2025', 0):,.0f}|{y.get('2026', 0):,.0f}|{s['net']:,.0f}|{s['without_top2']:,.0f}|{s['wallet']:,.0f}|{wy.get('2026', 0):,.0f}|{s['wallet_dd']:,.0f}|{s['halted']}|")
    Y += ['', '## Highest continuous-wallet cell per family (chosen after scoring: descriptive)', '',
          '|Family|Index|Cell|Status|Paired|2023|2024|2025|2026 paired|Full 2026|Wallet|Wallet 2026|BOTH wallet|', '|' + '---|' * 13]
    for f in sorted({c.family for c in cells}):
        for u in U:
            cs = [c for c in cells if c.family == f]; k = max([c.id + '|' + u for c in cs], key=lambda k: (summary[k]['wallet'], k)); s = summary[k]; py = s['paired_by_year']
            Y.append(f"|EN{f}|{u}|{k.split('|')[0]}|{s['status']}|{s['paired']:,.0f}|{py.get('2023', 0):,.0f}|{py.get('2024', 0):,.0f}|{py.get('2025', 0):,.0f}|{py.get('2026', 0):,.0f}|{s['by_year'].get('2026', 0):,.0f}|{s['wallet']:,.0f}|{s['wallet_by_year'].get('2026', 0):,.0f}|{summary[k.split('|')[0] + '|BOTH']['wallet']:,.0f}|")
    (Q.HERE / 'YEAR21.md').write_text('\n'.join(Y) + '\n', encoding='utf-8')
    # Per-family anatomy: every cell's won/lost split, its biggest gain and loss day (vs its registered comparator).
    A = ['# Round 21 anatomy: where every cell won and lost (NIFTY; adverse; vs registered comparator)', '',
         'Won/lost = sum of positive/negative session differences (count of sessions). Biggest = largest single-session gain/loss with the campaign shape (side/sleeve/exit/adds) of cell -> comparator. EN213 is on the initial-only delay arm.', '',
         '|Cell|Settings|Status|Paired|Won (days)|Lost (days)|Δ2026|Biggest gain|Biggest loss|', '|---|---|---|---:|---:|---:|---:|---|---|']
    for c in cells:
        key = c.id + '|NIFTY'; s = summary[key]; rows = sorted(attrib[key], key=lambda r: r['delta'])
        fmt = lambda r: f"{r['day']} {r['delta']:+,.0f} ({'/'.join(r['comparator']) or 'no trade'} -> {'/'.join(r['cell']) or 'no trade'})" if r and r['delta'] else '—'
        A.append(f"|{c.id}|{json.dumps(c.x)}|{s['status']}|{s['paired']:,.0f}|{s['won']:,.0f} ({s['wins_days']})|{s['lost']:,.0f} ({s['loss_days']})|{s['paired_by_year'].get('2026', 0):,.0f}|"
                 f"{fmt(rows[-1] if rows and rows[-1]['delta'] > 0 else None)}|{fmt(rows[0] if rows and rows[0]['delta'] < 0 else None)}|")
    (Q.HERE / 'ANATOMY21-days.md').write_text('\n'.join(A) + '\n', encoding='utf-8')
    print('REPORT DONE', len(summary), len(attrib), flush=True)


if __name__ == '__main__':
    main()
