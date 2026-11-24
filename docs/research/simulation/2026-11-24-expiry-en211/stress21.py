"""Registered secondary stress panel (selection rule fixed before scoring; no tuning after).

Per family and primary index: first, middle and last cells and the highest continuous-adverse-wallet cell,
each with its comparator, plus nominees and their comparators. Nine cases from rounds 18/20. Independent
fresh-wallet adverse sessions, not a second chronological grid. Every ledger is financially reconstructed
and every round-21 rule is rechecked.
"""
import hashlib, time
import round21 as V
import families21 as F, engine21 as E, verify21 as VF
import run21 as Q
CASES = {'entry2': dict(entry_delay=2), 'exit2': dict(sell_delay=2), 'tick_minus2': dict(ticks=-2), 'tick_minus1': dict(ticks=-1),
         'tick_plus1': dict(ticks=1), 'tick_plus2': dict(ticks=2), 'capacity01': dict(participation_override=.01),
         'capacity05': dict(participation_override=.05), 'capacity10': dict(participation_override=.1)}


def keys(records, reg, out):
    by = {c.id: c for c in reg}; ks = []
    for f in sorted({c.family for c in reg if c.kind == 'CELL'}):
        cs = [c for c in reg if c.kind == 'CELL' and c.family == f]
        for u in ('NIFTY', 'SENSEX'):
            best = max([c.id + '|' + u for c in cs], key=lambda k: (records[k]['wallet']['adverse']['P'], k)).split('|')[0]
            for c in (cs[0], cs[len(cs) // 2], cs[-1], by[best]): ks += [c.id + '|' + u, c.comparator + '|' + u]
    for k in out['nominated']: ks += [k, out['checks'][k]['comparator']]
    return list(dict.fromkeys(ks))


def main():
    Q.verify_freeze(); books, _ = Q.load(); reg = F.registry(); by = {c.id: c for c in reg}
    records = Q.Records(Q.read(Q.HERE / 'ledger-index21.json')); out = Q.read(Q.HERE / 'results21.json'); sample = keys(records, reg, out)
    folder = Q.HERE / '_local/stress21'; folder.mkdir(parents=True, exist_ok=True); start = Q.HERE / 'stress21-started.json'
    if start.exists(): assert Q.read(start)['keys'] == sample
    else: Q.atomic(start, dict(keys=sample, cases=CASES, utc=time.time(), head=Q.git('rev-parse', 'HEAD')))
    index = {}; events = marks = checks = 0; memo = {}
    for n, key in enumerate(sample):
        cid, u = key.split('|'); c = by[cid]; s = F.settings(c); budget = Q.budget0(s)
        for name, kw in CASES.items():
            full = key + '|' + name; sigkey = u + '|' + F.signature(c) + '|' + name
            if sigkey in memo: index[full] = dict(index[memo[sigkey]], alias=memo[sigkey]); continue
            p = folder / (hashlib.sha256(full.encode()).hexdigest()[:24] + '.json.gz')
            if p.exists(): a = Q.read(p)
            else:
                days = [V.P18.trim(E.run_day(t, c, 'adverse', 30000, budget, **kw)) for t in books[u]]
                a = dict(days=days, metrics=V.P18.metric(days)); Q.atomic(p, a)
            for t, d in zip(books[u], a['days']): e, m = VF.day(t, d, s); events += e; marks += m; checks += VF.rules(t, d, s)
            index[full] = dict(file=p.name, sha256=Q.sha(p), metrics=a['metrics']); memo[sigkey] = full
        print('stress verified', n + 1, len(sample), key, flush=True)
    Q.atomic(Q.HERE / 'stress21.json', dict(status='PASS', index=index, keys=sample, cases=CASES, fee_events_checked=events, marks_checked=marks, rule_rechecks=checks,
             interpretation='Registered sample panel of independent adverse sessions; not a full chronological grid or prospective qualification'))
    print('STRESS21 PASS', len(sample), len(index), flush=True)


if __name__ == '__main__':
    main()
