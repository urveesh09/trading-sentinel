"""Post-score descriptive reports for round 22 (never selections): summary22.json, ANATOMY22-tables.md,
ANATOMY22-days.md, YEAR22.md and Y2026-22.md. Reads the hash-checked ledgers only."""
from collections import Counter
import json, math
import run22 as Q
import families22 as F
import evaluate22 as EV

SC = 'adverse'


def campaigns(d):
    out = []
    for g in d['groups']:
        ev = [e for e in d['bank']['events'] if e['gid'] == g['id']]
        b = [e for e in ev if e['side'] == 'BUY']; s = [e for e in ev if e['side'] == 'SELL']
        net = round(sum(p['net'] for p in g['positions']), 2)
        out.append(dict(cid=g['cid'], d=g['d'], decided=int(g['positions'][0]['decision_i']), lots=sum(e['lots'] for e in b), buys=len(b),
                        net=net, exit=s[-1]['reason'] if s else 'OPEN', entry=g['entry'], label=g['positions'][0].get('meta14', {}).get('entry22')))
    return out


def stats(rec, sc=SC):
    ds = rec['days'][sc]; nets = [d['net'] for d in ds]; fees = sum(e['fees'] for d in ds for e in d['bank']['events']) / 100
    by = {}; camp = Counter(); won = Counter()
    for d in ds:
        y = d['day'][:4]; by[y] = round(by.get(y, 0.) + d['net'], 2)
        for c in campaigns(d): camp[y] += 1; won[y] += c['net'] > 0
    win = sum(v for v in nets if v > 0); loss = -sum(v for v in nets if v < 0); top = sorted(nets, reverse=True)
    w = rec['wallet'][sc]
    return dict(net=round(sum(nets), 2), gross=round(sum(nets) + fees, 2), fees=round(fees, 2), pf=round(win / loss, 3) if loss else None,
                sessions=len(ds), traded=sum(bool(d['groups']) for d in ds), campaigns=sum(camp.values()), winners=sum(won.values()),
                worst=min(nets) if nets else 0., worst_decile=EV.worst_decile(ds), without_top1=round(sum(nets) - max(0, top[0]), 2) if top else 0.,
                without_top2=round(sum(nets) - sum(max(0, z) for z in top[:2]), 2), by_year=by, campaigns_by_year=dict(camp), winners_by_year=dict(won),
                wallet_P=w['P'], spendable=w['wallet'], vault=w['swept'], dd=w['liq_dd'], halted=w['halted'], first_halt=w['first_halt'],
                ordinary_wallet=rec['wallet']['ordinary']['P'], catastrophe=round(sum(d['net'] for d in rec['days']['catastrophe']), 2),
                entry_plus1=round(sum(d['net'] for d in rec['entry_plus1']), 2), initial_plus1=round(sum(d['net'] for d in rec['initial_plus1']), 2),
                sell_plus1=round(sum(d['net'] for d in rec['sell_plus1']), 2), y2026=by.get('2026', 0.), c2026=camp.get('2026', 0), w2026=won.get('2026', 0))


def fmt(v):
    if v is None: return '-'
    if isinstance(v, float): return f'{v:,.0f}'
    return str(v)


def anatomy(a, b):
    """Where the cell won and lost against its comparator, with ticket changes."""
    rows = []; gains = losses = 0.; nwin = nlose = 0; added = removed = 0
    for x, y in zip(a['days'][SC], b['days'][SC]):
        diff = round(x['net'] - y['net'], 2)
        if not diff and EV.sig(x) == EV.sig(y): continue
        ca, cb = campaigns(x), campaigns(y)
        ka = Counter((c['decided'], c['d']) for c in ca); kb = Counter((c['decided'], c['d']) for c in cb)
        added += sum((ka - kb).values()); removed += sum((kb - ka).values())
        if diff > 0: gains += diff; nwin += 1
        elif diff < 0: losses += diff; nlose += 1
        rows.append(dict(day=x['day'], diff=diff, cell=ca, comparator=cb))
    rows.sort(key=lambda r: r['diff'])
    return dict(won_sessions=nwin, won=round(gains, 2), lost_sessions=nlose, lost=round(losses, 2), added_tickets=added, removed_tickets=removed,
                best=rows[-1] if rows else None, worst=rows[0] if rows else None, changed=len(rows), rows=rows)


def shape(cs):
    return '; '.join(f"{'C' if c['d'] > 0 else 'P'}@{c['decided']} {c['lots']}L {c['exit']} {c['net']:+,.0f}" for c in cs) or 'cash'


def main():
    reg = F.registry(); by = {c.id: c for c in reg}; index = Q.read(Q.HERE / 'ledger-index22.json'); records = Q.Records(index)
    res = Q.read(Q.HERE / 'results22.json'); checks = res['checks']; summary = {}; anat = {}
    for c in reg:
        for u in Q.COHORTS:
            key = c.id + '|' + u; a = records[key]; z = stats(a); z['status'] = checks.get(key, {}).get('status', c.kind)
            if key in checks:
                ch = checks[key]; z.update(paired=ch['paired']['sum'], paired_by_year=ch['paired']['by_year'], paired_without_top2=ch['paired']['without_top2'],
                                          failed=[k for k, v in ch['checks'].items() if not v], comparator=ch['comparator'], robust=ch['robust'])
                if u in ('NIFTY', 'SENSEX'):
                    an = anatomy(a, records[ch['comparator']]); anat[key] = {k: v for k, v in an.items() if k != 'rows'}
                    anat[key]['changed_days'] = [dict(day=r['day'], diff=r['diff'], cell=shape(r['cell']), comparator=shape(r['comparator'])) for r in an['rows']]
            summary[key] = z
    Q.atomic(Q.HERE / 'summary22.json', summary); Q.atomic(Q.HERE / 'attribution22.json', anat)
    tables(reg, summary, anat); years(reg, summary); y2026(reg, summary, records); days_md(reg, anat)
    print(json.dumps(dict(event='REPORTED', configs=len(summary))), flush=True)


def tables(reg, S, anat):
    L = ['# Round 22 tables (descriptive; adverse fills, independent sessions unless marked)', '',
         'Paired = cell minus its registered comparator. Wallet = continuous cumulative net P (not spendable cash). DD = marked drawdown.', '']
    for u in ('NIFTY', 'SENSEX', 'BOTH'):
        L += [f'## {u}', '', '| Cell | Status | Net | Paired | w/o best 2 (paired) | 2026 net (camp/won) | 2026 paired | Wallet | DD | Campaigns (won) | Joint +1 | Catastrophe | Failed checks |',
              '|---|---|---:|---:|---:|---|---:|---:|---:|---|---:|---:|---|']
        for c in reg:
            if c.kind != 'CELL': continue
            z = S[c.id + '|' + u]
            L.append(f"| {c.id} {json.dumps(c.x)} | {z['status']} | {fmt(z['net'])} | {fmt(z.get('paired'))} | {fmt(z.get('paired_without_top2'))} | "
                     f"{fmt(z['y2026'])} ({z['c2026']}/{z['w2026']}) | {fmt((z.get('paired_by_year') or {}).get('2026', 0.))} | {fmt(z['wallet_P'])} | {fmt(z['dd'])} | "
                     f"{z['campaigns']} ({z['winners']}) | {fmt(z['entry_plus1'])} | {fmt(z['catastrophe'])} | {', '.join(z.get('failed', []))} |")
        L += ['', f'### {u} controls and references', '', '| Config | Net | 2026 net (camp/won) | Wallet | DD | Campaigns (won) |', '|---|---:|---|---:|---:|---|']
        for c in reg:
            if c.kind == 'CELL': continue
            z = S[c.id + '|' + u]
            L.append(f"| {c.id} | {fmt(z['net'])} | {fmt(z['y2026'])} ({z['c2026']}/{z['w2026']}) | {fmt(z['wallet_P'])} | {fmt(z['dd'])} | {z['campaigns']} ({z['winners']}) |")
        L.append('')
    (Q.HERE / 'ANATOMY22-tables.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def years(reg, S):
    fams = sorted({c.family for c in reg if c.kind == 'CELL'}); L = ['# Round 22 by year (adverse, independent sessions)', '']
    refs = ['REF22:P21', 'REF22:NO_ADD', 'REF22:NATIVE', 'REF22:EN187', 'REF22:PARENT_FIXED']
    for u in ('NIFTY', 'SENSEX', 'BOTH'):
        ys = sorted({y for k, z in S.items() if k.endswith('|' + u) for y in z['by_year']})
        L += [f'## {u}', '', '| Book | ' + ' | '.join(ys) + ' | Total | Campaigns 2026 (won) |', '|---|' + '---:|' * (len(ys) + 2)]
        rows = [(r, S[r + '|' + u]) for r in refs]
        for f in fams:
            best = max((c for c in reg if c.kind == 'CELL' and c.family == f), key=lambda c: S[c.id + '|' + u]['wallet_P'])
            rows.append((f'EN{f} best wallet {best.id}', S[best.id + '|' + u]))
        for name, z in rows:
            L.append(f"| {name} | " + ' | '.join(fmt(z['by_year'].get(y, 0.)) for y in ys) + f" | {fmt(z['net'])} | {z['c2026']} ({z['w2026']}) |")
        L.append('')
    (Q.HERE / 'YEAR22.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def y2026(reg, S, records):
    L = ['# 2026 view (covered sessions: NIFTY to Oct 27, SENSEX to Oct 8)', '',
         'Every cell, adverse independent sessions in 2026: net, campaigns and winners, paired 2026 increment. A less-negative year is not a positive year.', '',
         '| Cell | NIFTY 2026 net | NIFTY camp (won) | NIFTY 2026 paired | SENSEX 2026 net | SENSEX camp (won) | BOTH 2026 net |', '|---|---:|---|---:|---:|---|---:|']
    for c in reg:
        if c.kind == 'CELL' or c.kind == 'REFERENCE':
            n, s, b = (S[c.id + '|' + u] for u in ('NIFTY', 'SENSEX', 'BOTH'))
            L.append(f"| {c.id} | {fmt(n['y2026'])} | {n['c2026']} ({n['w2026']}) | {fmt((n.get('paired_by_year') or {}).get('2026', 0.))} | {fmt(s['y2026'])} | {s['c2026']} ({s['w2026']}) | {fmt(b['y2026'])} |")
    pos = sorted(((S[c.id + '|NIFTY']['y2026'], c.id) for c in reg if c.kind == 'CELL'), reverse=True)[:10]
    L += ['', '## Highest NIFTY 2026 cells', '', *[f'- {cid}: {v:+,.0f}' for v, cid in pos]]
    (Q.HERE / 'Y2026-22.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def days_md(reg, anat):
    L = ['# Round 22 anatomy by cell (NIFTY and SENSEX, adverse, vs registered comparator)', '',
         'Per cell: sessions won/lost against the comparator and by how much, tickets added/removed, and the biggest single gain and loss with the campaign shapes (side@decision bar, lots, exit, campaign net).', '']
    for c in reg:
        if c.kind != 'CELL': continue
        for u in ('NIFTY', 'SENSEX'):
            a = anat.get(c.id + '|' + u)
            if not a: continue
            ch = a['changed_days']; best = ch[-1] if ch else None; worst = ch[0] if ch else None
            L.append(f"- **{c.id} {u}** {json.dumps(c.x)}: won {a['won_sessions']} sessions {a['won']:+,.0f}, lost {a['lost_sessions']} {a['lost']:+,.0f}; "
                     f"tickets +{a['added_tickets']}/-{a['removed_tickets']}"
                     + (f"; best {best['day']} {best['diff']:+,.0f} [{best['cell']}] vs [{best['comparator']}]" if best and best['diff'] > 0 else '')
                     + (f"; worst {worst['day']} {worst['diff']:+,.0f} [{worst['cell']}] vs [{worst['comparator']}]" if worst and worst['diff'] < 0 else ''))
    (Q.HERE / 'ANATOMY22-days.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
