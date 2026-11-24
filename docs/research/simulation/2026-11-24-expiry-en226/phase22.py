"""Phase zero for round 22: activation counts only (no money is read or written).

For every non-learned configuration on NIFTY and SENSEX independent adverse sessions it counts raw admission
episodes, intents, fills (funded campaigns), sessions, years, lots, contract-coverage skips, stream skips,
addition sizing / zero-lot events, picker modes and sessions whose ticket path differs from the comparator.
Learned families (EN233 / EN234 / EN240) report candidate rows and post-warm-up sessions only: their models
need money labels, which exist only at score time. Exit reasons are not counted (they reveal outcomes).
The receipt is asserted to contain no money field.
"""
from collections import Counter
import json, math
import numpy as np
import round22 as V
import run22 as Q
import families22 as F, signals22 as G, plans22 as PL, engine22 as E

MONEY = ('net', 'cash', 'premium', 'fee', 'price', 'wallet', 'pnl', 'profit', 'loss', 'reserve')


def path(d):
    """Money-free ticket identity per campaign: (decision bar, side, contract, lots) of every buy."""
    gid = {g['id']: g for g in d['groups']}
    return tuple(sorted((e['decision_i'], gid[e['gid']]['d'], e['j'], e['lots']) for e in d['bank']['events'] if e['side'] == 'BUY'))


def counts(book, c, s):
    sig = F.signature(c); out = Counter(); years = set(); days = set(); lots = Counter(); episodes = 0; epdays = 0; paths = []
    for t in book:
        pm = PL.planmap(t, s) if s.get('entry22') else V.P18.D.plans(t, s['parent'])
        episodes += len(pm); epdays += bool(pm)
        d = E.run(t, s, sig, c.id, 'adverse')
        b = [e for e in d['bank']['events'] if e['side'] == 'BUY']
        out['intents'] += sum(1 for e in d['trace'] if e['event'] == 'BUY_INTENT')
        out['rejects'] += sum(1 for e in d['trace'] if e['event'] == 'BUY_REJECT')
        out['funded_campaigns'] += len({g['cid'] for g in d['groups']})
        out['buys'] += len(b)
        for e in b: lots[int(e['lots'])] += 1
        for g in d['groups']:
            for m in g['mechanisms']:
                if m['kind'] in ('ADD_SIZE22', 'ADD_ZERO22', 'ADD_FILLED', 'ADD_CONTEXT_MISSING22', 'ADD_MATCHED_MISSING22', 'PICK22', 'EXIT_POLICY22'): out[m['kind']] += 1
        for x in d.get('diag22', []): out[x['kind'] + ':' + x.get('reason', '')] += 1
        for x in d.get('diag20', []):
            if x['kind'] == 'ENTRY_SKIP': out['ENTRY_SKIP20:' + x['reason']] += 1
        if d['groups']: days.add(t.day); years.add(t.day[:4])
        paths.append(path(d))
    return dict(episodes=episodes, episode_days=epdays, sessions=len(days), years=sorted(years), lots=dict(sorted(lots.items())),
                **dict(sorted(out.items()))), paths


def label(c, z, changed):
    if c.family in F.LEARNED: return 'LEARNED_COUNTS_ONLY'
    kind = F.SUPPORT.get(c.family, 'ENTRY')
    if z['funded_campaigns'] == 0: return 'NOT_IDENTIFIED'
    if kind == 'ENTRY':
        ok = z['funded_campaigns'] >= 30 and z['sessions'] >= 20 and len(z['years']) >= 2
    elif kind == 'ALLOCATION':
        ok = changed['sessions'] >= 20 and len(changed['years']) >= 2
    else:
        ok = changed['sessions'] >= 10 and len(changed['years']) >= 2
    if not changed['sessions']: return 'PATH_ALIAS'
    return 'ACTIVE' if ok else 'BELOW_SUPPORT_FLOOR'


def main():
    books, _, _ = Q.load(); assert G.CAL, 'calibrate first'
    reg = F.registry(); by = {c.id: c for c in reg}; out = {}; paths = {}
    order = [c for c in reg if c.family not in F.LEARNED and not (c.kind == 'CONTROL' and c.family == 0 and
             any(k in c.id for k in ('233', '234', 'EN227_WARM', 'NOADD_WARM')))]
    for c in order:
        s = F.settings(c)
        for u in Q.PRIMARY:
            z, p = counts(books[u], c, s); out[c.id + '|' + u] = z; paths[c.id + '|' + u] = p
        print(json.dumps(dict(config=c.id, nifty=out[c.id + '|NIFTY']['funded_campaigns'], sensex=out[c.id + '|SENSEX']['funded_campaigns'])), flush=True)
    labels = {}
    for c in order:
        if c.kind != 'CELL': continue
        for u in Q.PRIMARY:
            k = c.id + '|' + u; bk = c.comparator + '|' + u
            if bk in paths:
                diff = [t.day for t, a, b in zip(books[u], paths[k], paths[bk]) if a != b]
                changed = dict(sessions=len(diff), years=sorted({d[:4] for d in diff}))
            else: changed = dict(sessions=None, years=[])
            out[k]['changed_vs_comparator'] = changed
            labels[k] = label(c, out[k], changed) if changed['sessions'] is not None else 'COMPARATOR_LEARNED'
    learned = {}
    for u in Q.PRIMARY:
        rows = [len(G.candidates(t)) for t in books[u]]; post = [r for t, r in zip(books[u], rows) if t.sess22 >= 60]
        learned[u] = dict(candidate_rows=sum(rows), candidate_sessions=sum(r > 0 for r in rows), post_warmup_sessions=sum(t.sess22 >= 60 for t in books[u]),
                          post_warmup_rows=sum(post), episodes=sum(len(G.union_episodes(t)) for t in books[u]))
    for c in reg:
        if c.family in F.LEARNED and c.kind == 'CELL':
            for u in Q.PRIMARY: labels[c.id + '|' + u] = 'LEARNED_COUNTS_ONLY' if u == 'NIFTY' else 'SUPPORT_LIMITED'
        if c.family in F.OI and c.kind == 'CELL': labels[c.id + '|SENSEX'] = 'NOT_TESTABLE'
    receipt = dict(status='PASS', financial_results_inspected=False, counts=out, labels=labels, learned=learned,
                   not_testable=dict(EN236='needs recorded quote packets on scored sessions (packets21.json: none)', EN237='same; sampled depth packets absent'),
                   tally=dict(Counter(labels.values())))
    text = json.dumps(receipt)
    for k in MONEY:
        assert f'"{k}"' not in text.lower(), k
    Q.atomic(Q.HERE / 'phase0-22.json', receipt); write_md(receipt, reg)
    print(json.dumps(dict(event='PHASE0', tally=receipt['tally'])), flush=True)


def write_md(z, reg):
    L = ['# Phase zero (round 22): activation counts only', '',
         'Counts on independent adverse sessions; no money was read. Labels were fixed before scoring.', '',
         'Entry support floor: >=30 funded campaigns over >=20 sessions and >=2 years. Management: >=10 changed sessions over',
         '>=2 years. Allocation (EN238): >=20 changed sessions over >=2 years. Learned cells: candidate counts only.', '',
         '| Cell | NIFTY campaigns / sessions | NIFTY changed sessions | NIFTY label | SENSEX campaigns | SENSEX label |', '|---|---:|---:|---|---:|---|']
    for c in reg:
        if c.kind != 'CELL': continue
        n = z['counts'].get(c.id + '|NIFTY'); s = z['counts'].get(c.id + '|SENSEX')
        ch = (n or {}).get('changed_vs_comparator', {}).get('sessions')
        L.append(f"| {c.id} {json.dumps(c.x)} | {n['funded_campaigns'] if n else '-'} / {n['sessions'] if n else '-'} | {ch if ch is not None else '-'} | "
                 f"{z['labels'].get(c.id + '|NIFTY')} | {s['funded_campaigns'] if s else '-'} | {z['labels'].get(c.id + '|SENSEX')} |")
    L += ['', '## Learned-family candidate counts', '', '```', json.dumps(z['learned'], indent=1), '```', '', f"Tally: {json.dumps(z['tally'])}", '',
          'EN236 / EN237: NOT_TESTABLE (no recorded quote packets on scored sessions).']
    (Q.HERE / 'PHASE0-22.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
