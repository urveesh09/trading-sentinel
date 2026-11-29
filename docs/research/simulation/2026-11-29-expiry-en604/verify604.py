"""Independent cash/position arithmetic plus the shared independently written raw-fill audit."""
from collections import Counter
from dataclasses import replace
from copy import deepcopy
import sys
import study604 as S
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bar_replay import BarRules
from docs.research.simulation.expiry_replay.engine import Settings


def cash(book,lot):
    balance=book['opening']
    held={}
    realized=fees=0
    for order in book['orders']:
        if order['units']!=lot:raise ValueError('Not one physical lot')
        if not order['decision']<order['proxy_open'] or order['arrival']>order['proxy_open']:
            raise ValueError('Unsupported execution clock')
        cost=order['premium']+order['fees']
        if order['side']=='BUY':
            if order['key'] in held:raise ValueError('Repeated inventory')
            held[order['key']]=cost
            balance-=cost
        else:
            if order['key'] not in held:raise ValueError('Phantom sale')
            proceeds=order['premium']-order['fees']
            realized+=proceeds-held.pop(order['key'])
            balance+=proceeds
        fees+=order['fees']
        if balance!=order['cash'] or balance<0 or order['risk']>1_000_000:
            raise ValueError('Cash/risk mismatch')
    if (balance,realized,fees,len(held))!=(book['cash'],book['realized_net'],book['total_fees'],book['open_lots']):
        raise ValueError('Final money/position mismatch')


def verify():
    results=S.read(S.HERE/'money-results.json')
    freeze=S.read(S.HERE/'money-freeze.json')
    phase=S.read(S.HERE/'EN605-results.json')['sessions']
    cross=S.read(S.HERE/'EN608-counts.json')['sessions']
    source=phase|cross
    checked=Counter()
    planted=False
    for name,expected in results['book_hashes'].items():
        path=S.LOCAL/'money-books'/name
        if S.digest(path)!=expected:raise ValueError('Archive member changed')
        file=S.read(path)
        key=name[:-5]
        session=source[key]
        tape=S.make_tape(file['index'],file['day'])
        spec=tape.spec
        for label,book in file['books'].items():
            profile,delay,ticks,fee,nblp=label.split('|')
            d,t,f,b=float(delay),int(ticks),int(fee),bool(int(nblp))
            tape.spec=replace(spec,tariff=replace(spec.tariff,fixed=spec.tariff.fixed+f))
            audit_bars(tape,Settings(d,ttl=60),BarRules(60,t,no_better_than_last=b),book)
            cash(book,spec.lot)
            if file['index']=='NIFTY':
                delay_seconds=int(profile[5:]) if profile.startswith('DELAY') else 0
                base='PHASE1' if delay_seconds else profile
                events={e['clock']+delay_seconds:e for e in session['profiles'][base]}
            else:
                base='CROSS_OPEN' if profile=='CROSS_OPPOSITE' else profile
                events={e['clock']:e for e in session['profiles_by_fee'][fee][base]}
            for attempt in book['trace']:
                at=attempt['decision']
                if at not in events or not 780*60<=at<900*60:
                    raise ValueError('Attempt not emitted by the causal afternoon source')
                e=events[at]
                if e.get('end',at)>at:raise ValueError('Future source feature')
                meta=tape.options[attempt['token']]
                side=-e['side'] if profile=='CROSS_OPPOSITE' else e['side']
                if meta['type']!=('CE' if side==1 else 'PE'):
                    raise ValueError('Wrong right')
                if profile.startswith('CROSS') and meta['strike']!=e['strike']:
                    raise ValueError('CROSS forced strike lost')
                checked['source_attempts']+=1
            checked['books']+=1
            checked['orders']+=len(book['orders'])
            if not planted and book['orders']:
                bad=deepcopy(book);bad['orders'][0]['cash']+=1
                try:cash(bad,spec.lot)
                except ValueError:planted=True
                else:raise ValueError('One-paisa corruption not caught')
    if checked['books']!=results['book_count']:raise ValueError('Incomplete financial audit')
    return dict(scope='Shared independent raw-fill audit plus separately written same-author arithmetic/source binding',
                checked=dict(checked),one_paisa_corruption_caught=planted,external_validator=False,
                score_sha256=S.digest(S.HERE/'money-results.json'),freeze_sha256=S.digest(S.HERE/'money-freeze.json'))


if __name__=='__main__':
    out=verify();S.result(S.HERE/sys.argv[1],out);print(out['checked'])
