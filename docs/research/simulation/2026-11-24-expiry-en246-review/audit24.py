"""Offline review only. Never writes inherited receipts or performs a strategy search."""
from collections import defaultdict
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / '2026-11-24-expiry-en241'))
import run23 as Q23
import run22 as Q22
import families22 as F22
import families23 as F23
import verify21 as VF


def save(name, obj):
    (HERE / name).write_text(json.dumps(obj, indent=2, sort_keys=True), encoding='utf-8')


def identity(d, lot):
    b = d['bank']; cash = b['opening']; pos = defaultdict(int)
    for e in b['events']:
        assert e['lots'] > 0 and isinstance(e['lots'], int)
        premium = round(e['price'] * e['lots'] * lot * 100)
        assert premium == e['premium']
        if e['side'] == 'BUY':
            pos[e['pid']] += e['lots']; cash -= premium + e['fees']
        else:
            assert e['side'] == 'SELL' and pos[e['pid']] >= e['lots']
            pos[e['pid']] -= e['lots']; cash += premium - e['fees']
        assert cash == e['cash'] and cash >= 0
    assert cash == b['cash'] and cash - b['opening'] == round(d['net'] * 100)
    assert b['max_committed'] <= b['budget'] and cash - b['opening'] >= -b['budget']
    for g in d['groups']:
        for p in g['positions']: assert pos[p['pid']] == p['open']


def summary(a):
    ds = a['days']['adverse']; yr = defaultdict(int)
    for d in ds: yr[d['day'][:4]] += round(d['net'] * 100)
    w = a['wallet']['adverse']
    assert round((w['wallet'] + w['swept'] - 30000 - w['P']) * 100) == 0
    positive = sorted((d['net'] for d in ds if d['net'] > 0), reverse=True)
    return dict(net=sum(yr.values()) / 100, years={k: v / 100 for k, v in yr.items()},
                sessions=len(ds), traded_days=sum(bool(d['groups']) for d in ds),
                winning_days=sum(d['net'] > 0 for d in ds), campaigns=sum(len(d['groups']) for d in ds),
                without_best_two=round(sum(yr.values()) / 100 - sum(positive[:2]), 2),
                continuous_net=w['P'], spendable=w['wallet'], vault=w['swept'],
                total_equity=round(w['wallet'] + w['swept'], 2), drawdown=w['liq_dd'],
                halted=w['halted'], first_halt=w['first_halt'])


def main():
    started = time.time(); receipts = {}
    # Run the original mechanics programs without --receipt; they exit normally and leave old evidence intact.
    for Q, n in ((Q22, 22), (Q23, 23)):
        Q.verify_freeze()
        p = subprocess.run([sys.executable, '-B', str(Q.HERE / f'test{n}.py')],
                           cwd=str(Q.HERE), capture_output=True, text=True)
        assert p.returncode == 0, p.stdout + p.stderr
        receipts[n] = dict(exit_code=p.returncode, output=(p.stdout + p.stderr)[-2500:])
    books = Q23.load()[0]
    totals = {}; selected = {}; reruns = []; evaluations = {}
    for Q, F, n in ((Q22, F22, 22), (Q23, F23, 23)):
        index = Q.read(Q.HERE / f'ledger-index{n}.json'); records = Q.Records(index)
        reg = {c.id: c for c in F.registry()}; seen = set(); events = marks = wallets = 0
        for key in index:
            z = index[key]
            if z['file'] in seen: continue
            seen.add(z['file']); a = records[key]; cid, u = key.split('|'); s = F.settings(reg[cid])
            ts = {t.und + t.day: t for t in books[u]}
            for sc, ds in a['days'].items(): assert Q.P18.metric(ds) == a['metrics'][sc]
            arms = list(a['days'].values()) + [a[x] for x in ('entry_plus1', 'sell_plus1', 'initial_plus1', 'add_plus1')]
            for ds in arms:
                for d in ds:
                    t = ts[d['und'] + d['day']]; identity(d, Q.V.L4.spec_of(t).lot)
                    e, m = VF.day(t, d, s); events += e; marks += m
            for w in a['wallet'].values():
                e, m, _ = VF.wallet(ts, w, s); events += e; marks += m; wallets += 1
                for row in w['days']:
                    t = ts[row['und'] + row['day']]; identity(row['result'], Q.V.L4.spec_of(t).lot)
            if len(seen) % 100 == 0: print('financial records checked', n, len(seen), 'seconds', round(time.time() - started), flush=True)
        import importlib
        EV = importlib.import_module(f'evaluate{n}')
        checks, noms = EV.evaluate(records, list(reg.values())); res = Q.read(Q.HERE / f'results{n}.json')
        assert Q.clean(checks) == res['checks'] and noms == res['nominated'] == []
        evaluations[n] = dict(rederived=True, nominees=noms)
        totals[n] = dict(indexed=len(index), unique=len(seen), fee_events=events, marks=marks, wallets=wallets)
        ids = (['REF22:P21', 'REF22:PARENT_FIXED', 'EN227:0003', 'EN239:0008'] if n == 22 else
               ['REF23:P21', 'EN241:0003', 'EN241:0006', 'EN242:0006', 'EN243:0006', 'EN245:0006'])
        for cid in ids:
            for u in ('NIFTY', 'SENSEX', 'BOTH'):
                if cid + '|' + u in index: selected[cid + '|' + u] = summary(records[cid + '|' + u])
        # Complete-record reproduction, not a second search; two controls and four substantive paths.
        ids_fresh = ['REF22:P21', 'EN227:0003'] if n == 22 else ['EN241:0003', 'EN242:0006', 'EN243:0006']
        for cid in ids_fresh:
            assert Q.clean(Q.score_one(books['NIFTY'], reg[cid])) == records[cid + '|NIFTY']
            reruns.append(cid + '|NIFTY'); print('fresh exact', reruns[-1], flush=True)
        if n == 23:
            cid = 'EN243:0006'; assert Q.clean(Q.score_one(books['BOTH'], reg[cid])) == records[cid + '|BOTH']
            reruns.append(cid + '|BOTH')
        save('_local/audit24-progress.json', dict(totals=totals, summaries=selected, reruns=reruns, evaluations=evaluations))
    Q23.verify_freeze()
    save('audit24.json', dict(status='PASS', totals=totals, summaries=selected, fresh_complete_records=reruns,
         mechanics=receipts, evaluations=evaluations, seconds=round(time.time() - started),
         method='All local indexed ledger hashes checked; unique financial records checked with reused VF.day/wallet plus independently authored cash/whole-lot/year identities. Six complete records rerun. Original screens rederived. Published independent signal rechecks/parity receipts reviewed but not all rerun. No stress panel or new strategy score.'))
    print('AUDIT PASS', totals, flush=True)


if __name__ == '__main__': main()
