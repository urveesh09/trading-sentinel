"""Audit new EN614 books and byte-equivalent reused control records separately."""
from collections import Counter
from dataclasses import replace
import sys
import study604 as S
from verify604 import cash
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules
from docs.research.simulation.expiry_replay.engine import Settings


def verify():
    r=S.read(S.HERE/'EN614-results.json');c=S.read(S.HERE/'EN614-counts.json')
    n=Counter()
    for name,sha in r['book_hashes'].items():
        path=S.LOCAL/'en614-books'/name
        if S.digest(path)!=sha:raise ValueError('EN614 member changed')
        row=S.read(path);key=name[:-5]
        tape=S.make_tape('SENSEX',row['day']);spec=tape.spec
        for label,book in row['books'].items():
            profile,d,t,fee,b=label.split('|')
            d,t,fee,b=float(d),int(t),int(fee),bool(int(b))
            tape.spec=replace(spec,tariff=replace(spec.tariff,fixed=spec.tariff.fixed+fee))
            audit_bars(tape,Settings(d,ttl=60),BarRules(60,t,no_better_than_last=b),book)
            cash(book,spec.tariff.lot)
            if label in row['reused']:
                old=row['reused'][label]
                if S.digest(S.ROOT/old['path'])!=old['sha256']:raise ValueError('Reused source changed')
                expected=S.read(S.ROOT/old['path'])['books'][old['book']]
                if book!=expected:raise ValueError('Claimed alias is not identical')
                n['reused_books']+=1;n['reused_orders']+=len(book['orders'])
            else:
                n['new_books']+=1;n['new_orders']+=len(book['orders'])
            allowed={e['clock']:e for e in c['sessions'][key]['profiles'][profile]}
            for attempt in book['trace']:
                if attempt['decision'] not in allowed:raise ValueError('Vetoed cue was traded')
                e=allowed[attempt['decision']]
                m=tape.options[attempt['token']]
                if m['strike']!=e['strike'] or m['type']!=e['right']:raise ValueError('Physical leg changed')
                n['source_attempts']+=1
    if (n['new_books'],n['reused_books'])!=(r['replayed_books'],r['reused_books']):
        raise ValueError('EN614 count mismatch')
    return dict(family='EN614',checked=dict(n),external_validator=False,
                scope='Shared raw-fill audit plus same-author cash/cue/reuse reconstruction',
                result_sha256=S.digest(S.HERE/'EN614-results.json'))


if __name__=='__main__':
    out=verify();S.result(S.HERE/sys.argv[1],out);print(out['checked'])
