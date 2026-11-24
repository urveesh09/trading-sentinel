"""Read-only review of round 21. No scoring search or writes to its receipts."""
from pathlib import Path
from collections import Counter, defaultdict
import gzip, hashlib, json, sys, unittest, zipfile
import numpy as np

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / '2026-11-24-expiry-en211'))
import run21 as Q
import verify21 as VF
import evaluate21 as EV
import regime21 as RG


def save(name, value):
    Q.atomic(HERE / name, value)


def raw_cash(d, lot):
    """Separate event identity, quantities and reserve bounds, not engine cash helpers."""
    b = d['bank']; cash = b['opening']; inv = defaultdict(int)
    for e in b['events']:
        value = round(e['price'] * e['lots'] * lot * 100)
        assert value == e['premium'] and e['lots'] > 0
        if e['side'] == 'BUY':
            inv[e['pid']] += e['lots']; cash -= value + e['fees']
        else:
            assert e['side'] == 'SELL' and inv[e['pid']] >= e['lots']
            inv[e['pid']] -= e['lots']; cash += value - e['fees']
        assert cash == e['cash'] and cash >= 0
    assert cash == b['cash']
    assert cash - b['opening'] == round(d['net'] * 100)
    assert b['max_committed'] <= b['budget']
    assert cash - b['opening'] >= -b['budget']
    for g in d['groups']:
        for p in g['positions']: assert inv[p['pid']] == p['open']


class Archives:
    def __init__(self, index, filename):
        self.index = index
        self.zip = zipfile.ZipFile(Q.HERE / filename)
    def __iter__(self): return iter(self.index)
    def __getitem__(self, key):
        x = self.index[key]; raw = self.zip.read(x['file'])
        assert hashlib.sha256(raw).hexdigest() == x['sha256']
        return json.loads(gzip.decompress(raw))


def own_summary(a):
    ds = a['days']['adverse']; by = defaultdict(int)
    for d in ds: by[d['day'][:4]] += round(d['net'] * 100)
    return dict(net=sum(by.values()) / 100, by_year={k: v / 100 for k, v in by.items()},
                sessions=len(ds), traded_sessions=sum(bool(d['groups']) for d in ds),
                campaigns=sum(len(d['groups']) for d in ds),
                winners=sum(d['net'] > 0 for d in ds),
                continuous_net=a['wallet']['adverse']['P'],
                spendable=a['wallet']['adverse']['wallet'], vault=a['wallet']['adverse']['swept'],
                dd=a['wallet']['adverse']['liq_dd'])


def campaign(t, d, g):
    ev = [e for e in d['bank']['events'] if e['gid'] == g['id']]
    bs = [e for e in ev if e['side'] == 'BUY']; ss = [e for e in ev if e['side'] == 'SELL']
    first = bs[0]; core = g['positions'][0]; k = core['decision_i']; i = core['entry_i']
    x = g['closed_i']
    hist = g['history']
    return dict(day=t.day, cid=g['cid'], side=g['d'], sleeve=core['meta'].get('sleeve15') if 'meta' in core else None,
                decision_minute=float(t.minute[k]), fill_open_minute=float(t.minute[i] - 1),
                strike=float(t.strikes[core['j']]), core_entry=core['entry'],
                core_net=core['net'], total_net=round(sum(p['net'] for p in g['positions']), 2),
                filled_tranches=len(bs), final_exit=ss[-1]['reason'] if ss and 'reason' in ss[-1] else None,
                exit_reasons=[z for z in g['mechanisms'] if z['kind'].startswith('EXIT_')],
                history=hist, maximum_observed_campaign_net=max([float(x[1]) for x in hist if x[1] is not None], default=None),
                index_from_decision_to_last_fill=g['d'] * float(t.close[ss[-1]['i']] - t.close[k]) if ss else None,
                index_from_entryopen_to_exitopen=g['d'] * float(t.o[ss[-1]['i'], 0] - t.o[i, 0]) if ss and hasattr(t, 'o') else None,
                buy_events=bs, sell_events=ss)


def audit():
    Q.verify_freeze(); books, bindings = Q.load(); reg = Q.F.registry(); by = {c.id: c for c in reg}
    import test21
    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test21))
    assert result.wasSuccessful() and result.testsRun == 42
    records = Archives(Q.read(Q.HERE / 'ledger-index21.json'), 'ledgers21.zip')
    meta = Q.read(Q.HERE / 'archive21.json')
    for m in meta.values(): assert Q.sha(Q.HERE / m['zip']) == m['sha256']
    seen = set(); events = marks = rules = wallets = 0
    for key in records:
        fn = records.index[key]['file']
        if fn in seen: continue
        seen.add(fn); cid, u = key.split('|'); s = Q.F.settings(by[cid]); a = records[key]
        ts = {t.und + t.day: t for t in books[u]}
        for sc, ds in a['days'].items():
            assert Q.P18.metric(ds) == a['metrics'][sc]
            for d in ds:
                t = ts[d['und'] + d['day']]; e, m = VF.day(t, d, s)
                raw_cash(d, Q.V.L4.spec_of(t).lot); events += e; marks += m; rules += VF.rules(t, d, s)
        for arm in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1'):
            for d in a[arm]:
                t = ts[d['und'] + d['day']]; e, m = VF.day(t, d, s)
                raw_cash(d, Q.V.L4.spec_of(t).lot); events += e; marks += m; rules += VF.rules(t, d, s)
        for w in a['wallet'].values():
            e, m, n = VF.wallet(ts, w, s); events += e; marks += m; rules += n; wallets += 1
            for row in w['days']: raw_cash(row['result'], Q.V.L4.spec_of(ts[row['und'] + row['day']]).lot)
        if len(seen) % 50 == 0: print('unique records rebuilt', len(seen), flush=True)
    out = Q.read(Q.HERE / 'results21.json'); checks, noms = EV.evaluate(records, reg)
    assert checks == out['checks'] and noms == out['nominated'] == []
    fresh = []
    for cid, u in [('REF21:P21', 'NIFTY'), ('REF21:P21', 'BOTH'), ('REF21:NATIVE', 'NIFTY'),
                   ('EN212:0001', 'NIFTY'), ('EN217:0007', 'NIFTY'), ('EN220:0003', 'NIFTY')]:
        assert Q.clean(Q.score_one(books[u], by[cid])) == records[cid + '|' + u]
        fresh.append(cid + '|' + u); print('fresh exact', fresh[-1], flush=True)
    summaries = {k: own_summary(records[k]) for k in ('REF21:P21|NIFTY', 'REF21:P21|SENSEX',
                   'REF21:P21|BOTH', 'REF21:NATIVE|NIFTY', 'EN212:0001|NIFTY', 'EN217:0007|NIFTY')}
    save('audit22.json', dict(status='PASS',tests=result.testsRun,indexed=len(records.index),unique=len(seen),
         fee_events=events,marks=marks,rules=rules,wallets=wallets,nominees=noms,fresh=fresh,summaries=summaries,
         method='Reused published finance/rule verifier plus separately authored event cash/quantity identity and year sums; six fresh full-record reproductions.'))
    # Test source of the headline direction statistic and reconstruct actual admissions.
    base = records['REF21:P21|NIFTY']; ts = {t.day: t for t in books['NIFTY']}; campaign_rows = []; signal_rows = []
    for d in base['days']['adverse']:
        t = ts[d['day']]
        if not t.day.startswith('2026'): continue
        for g in d['groups']: campaign_rows.append(campaign(t, d, g))
        for i, p in Q.P18.D.plans(t, 'LEASE').items():
            k = int(np.searchsorted(t.minute, t.minute[i] + 12))
            future = float(p['d'] * (t.close[k] - t.close[i])) if k < t.n and t.minute[k] == t.minute[i] + 12 and np.isfinite([t.close[k], t.close[i]]).all() else None
            signal_rows.append(dict(day=t.day,decision_minute=float(t.minute[i]),side=p['d'],
               forward12=future, funded=any(g['positions'][0]['decision_i'] == i for g in d['groups']),
               traces=[e for e in d['trace'] if abs(e['i'] - i) <= 2],
               skips=[e for e in d.get('diag20', []) if abs(e['i'] - i) <= 2]))
    census = RG.census(books)
    assert census == Q.read(Q.HERE / 'regime21.json')['census']
    # Complete admission counts: raw parent direction before pick vs executable plans and funded campaigns.
    funnel = {}
    for u in ('NIFTY','SENSEX'):
        for y in sorted({t.day[:4] for t in books[u]}):
            raw = planned = 0; rawdays = plandays = 0
            for t in books[u]:
                if not t.day.startswith(y): continue
                count = 0; c = Q.P18.D.config('LEASE', t); state = Q.P18.A.E.initial()
                for i in range(t.n - 1):
                    if 780 <= t.minute[i] < 900 and Q.P18.A.P.decision(t, i, c, state, 2500) is not None: count += 1
                raw += count; rawdays += bool(count); p = Q.P18.D.plans(t, 'LEASE'); planned += len(p); plandays += bool(p)
            ds = [d for d in records['REF21:P21|' + u]['days']['adverse'] if d['day'].startswith(y)]
            funnel[u + '|' + y] = dict(raw_parent_bars=raw,raw_parent_days=rawdays,
                picked_plan_bars=planned,picked_plan_days=plandays,funded_campaigns=sum(len(d['groups']) for d in ds),
                funded_days=sum(bool(d['groups']) for d in ds),entry_skip_reasons=dict(Counter(
                    x['reason'] for d in ds for x in d.get('diag20',[]) if x['kind']=='ENTRY_SKIP')))
    save('diagnostics22.json', dict(status='PASS',census=census,admission_funnel=funnel,
         signals2026=signal_rows,campaigns2026=campaign_rows,
         caution='Ten signal direction readings are not seven funded campaign returns. Completed-close extrema are not executable fills. No strategy search performed.'))
    stress = Archives(Q.read(Q.HERE / 'stress21.json')['index'], 'stress21.zip'); stseen=set(); se=sm=sn=0
    for key in stress:
        fn=stress.index[key]['file']
        if fn in stseen: continue
        stseen.add(fn); cid,u,name=key.split('|'); a=stress[key]; s=Q.F.settings(by[cid]); tapes=books[u]
        assert Q.P18.metric(a['days'])==a['metrics']
        for t,d in zip(tapes,a['days']):
            e,m=VF.day(t,d,s);raw_cash(d,Q.V.L4.spec_of(t).lot);se+=e;sm+=m;sn+=VF.rules(t,d,s)
    save('stress-audit22.json',dict(status='PASS',indexed=len(stress.index),unique=len(stseen),fee_events=se,marks=sm,rules=sn,
         archive_files_read_and_hash_checked=len(seen)+len(stseen),scope='All archive members read/decompressed and hash checked; no new archive restoration or 74-record rerun claimed.'))
    print('AUDIT COMPLETE',len(seen),len(stseen),events,marks,rules,flush=True)


if __name__ == '__main__': audit()
