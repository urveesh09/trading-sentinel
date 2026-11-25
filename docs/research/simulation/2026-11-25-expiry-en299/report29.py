"""Render RESULTS29.md, YEAR29.md, ANATOMY29.md and STAGES29.md from evaluation29.json and phase0-29.json."""
import run29 as Q
import families29 as F
E = Q.read(Q.HERE / 'evaluation29.json') if (Q.HERE / 'evaluation29.json').exists() else None


def m(v): return '—' if v is None else f'{v:,.0f}'


def row(r):
    i = r['independent']; c = r['continuous']; pa = r.get('paired', {}).get('adverse')
    po = r.get('paired', {}).get('ordinary')
    return '| ' + ' | '.join([r['config'] + (f" ({r['control']})" if r['control'] and r['kind'] != 'REFERENCE' else ''),
        m(i['adverse']['net']), m(i['ordinary']['net']), m(i['catastrophe']['net']),
        m(c['adverse']['P']), m(c['ordinary']['P']), m(c.get('catastrophe', {}).get('P')),
        f"{m(c['adverse']['y2026'])} / {m(c['ordinary']['y2026'])}", m(c['adverse']['dd']),
        f"{i['adverse']['campaigns']} ({i['adverse']['won']})", m(i['adverse']['without_top2']), m(r['delays']['entry_plus1']),
        (f"{m(pa['total'])} ({m(pa['ci95'][0])} … {m(pa['ci95'][1])}) / {m(po['total'])}" if pa else '—'), r.get('screen', '')]) + ' |'


HEAD = ('| Config | Adv | Ord | Cat | Cont adv | Cont ord | Cont cat | 2026 cont adv / ord | DD | Campaigns (won) | w/o top 2 | Entry+1 | Paired adv (95%) / ord | Screen |\n'
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---|\n')


def results():
    rows = E['rows']; sf = E['signflip']; out = ['# Round 29 results: EN299–EN313 (all cells, all controls)\n',
        'Rupees after fees, normalized minute contracts, exposed development history.',
        '- Adv / Ord / Cat: independent 30,000 sessions summed. Cont: one chronological wallet from the cohort start (P = total profit incl. vault).',
        '- 2026 cont: the continuous wallet\'s 2026 change. DD: continuous marked drawdown (adverse).',
        '- Paired: cell minus its declared comparator day by day (adverse, 5,000-draw bootstrap), then ordinary total.',
        '- Screen definitions are in evaluate29.py; a lead is a development lead, never a qualification.\n']
    for und in ('NIFTY', 'SENSEX', 'BOTH'):
        refs = [r for r in rows if r['cohort'] == und and r['family'] == 0]
        if refs: out += [f'## References and new controls — {und}\n', HEAD + '\n'.join(row(r) for r in sorted(refs, key=lambda r: r['config'])) + '\n']
    for n in range(299, 314):
        out.append(f'## EN{n}\n')
        for und in ('NIFTY', 'SENSEX', 'BOTH'):
            rs = [r for r in rows if r['family'] == n and r['cohort'] == und]
            if not rs: continue
            z = sf.get(f'{n}|{und}', {})
            out.append(f"**{und}** — comparator {rs[0].get('comparator', '—')}; family-maximum sign-flip p = {z.get('p')}\n")
            out.append(HEAD + '\n'.join(row(r) for r in sorted(rs, key=lambda r: r['config'])) + '\n')
    (Q.HERE / 'RESULTS29.md').write_text('\n'.join(out), encoding='utf-8')


def years():
    rows = E['rows']; out = ['# Round 29 by year (independent adverse / ordinary sessions; continuous 2026)\n']
    keys = ['REF29:L', 'REF29:COST', 'REF29:A50', 'REF29:P', 'REF29:LV2_5000'] + [r['config'] for r in rows if r.get('screen') in ('DEVELOPMENT_LEAD', 'RISK_TRADEOFF') and r['kind'] == 'CELL']
    for und in ('NIFTY', 'SENSEX'):
        out.append(f'## {und}\n\n| Config | 2023 | 2024 | 2025 | 2026 adv | 2026 ord | 2026 cont adv | 2026 cont ord | zero-budget 2026 sessions (ord) |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|')
        for k in dict.fromkeys(keys):
            r = next((r for r in rows if r['config'] == k and r['cohort'] == und), None)
            if not r: continue
            a = r['independent']['adverse']['by_year']; o = r['independent']['ordinary']['by_year']; c = r['continuous']
            out.append(f"| {k} | {m(a.get('2023'))} | {m(a.get('2024'))} | {m(a.get('2025'))} | {m(a.get('2026'))} | {m(o.get('2026'))} | {m(c['adverse']['y2026'])} | {m(c['ordinary']['y2026'])} | {c['ordinary']['zero_budget_2026']} |")
        out.append('')
    (Q.HERE / 'YEAR29.md').write_text('\n'.join(out), encoding='utf-8')


def anatomy():
    rows = E['rows']; out = ['# Round 29 anatomy: where each family won and lost against its comparator (NIFTY, adverse)\n']
    import test29 as T
    for n in range(299, 314):
        rs = [r for r in rows if r['family'] == n and r['cohort'] == 'NIFTY' and r['kind'] == 'CELL' and r.get('paired')]
        if not rs: continue
        cen = next((r for r in rs if r['x'] == T.CENTRAL[n]), rs[0]); best = max(rs, key=lambda r: r['paired']['adverse']['total'])
        for tag, r in (('central', cen), ('best paired', best)) if best['config'] != cen['config'] else (('central = best paired', cen),):
            a = r['anatomy']['adverse']
            out.append(f"## EN{n} {tag}: {r['config']} vs {r['comparator']} (paired {m(r['paired']['adverse']['total'])})\n")
            out.append(f"Saved losers {m(a['saved_losers'])} ({a['n_saved']}), removed winners {m(a['removed_winners'])} ({a['n_removed']}), "
                       f"new winners {m(a['new_winners'])}, new losers {m(a['new_losers'])} ({a['n_new']} new), changed common {m(a['resized'])} ({a['n_resized']}).\n")
            out.append('| Day | Cell | Comparator | Diff | What changed |\n|---|---:|---:|---:|---|')
            for d in sorted(a['days'], key=lambda d: -abs(d['diff']))[:14]:
                out.append(f"| {d['day']} | {m(d['cell'])} | {m(d['comparator'])} | {m(d['diff'])} | " + '; '.join(' '.join(str(v) for v in it) for it in d['items'][:4]) + ' |')
            out.append('')
    (Q.HERE / 'ANATOMY29.md').write_text('\n'.join(out), encoding='utf-8')


def stages():
    z = Q.read(Q.HERE / 'phase0-29.json')['counts']; out = ['# Round 29 phase zero (counts only, before money)\n', '| Config | Cohort | Plans | Campaigns | Changed dates | Max concurrent | Stages |', '|---|---|---:|---:|---:|---:|---|']
    for cid, v in z.items():
        for und, w in v.items():
            out.append(f"| {cid} | {und} | {w['plans']} | {w['campaigns']} | {w['changed_dates']} | {w['max_concurrent']} | " + ', '.join(f'{k}:{n}' for k, n in sorted(w['stages'].items())) + ' |')
    (Q.HERE / 'STAGES29.md').write_text('\n'.join(out), encoding='utf-8')


if __name__ == '__main__':
    stages()
    if E: results(); years(); anatomy()
    print('REPORT29 written')
