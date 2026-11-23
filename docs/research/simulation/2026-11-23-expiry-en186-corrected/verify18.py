"""Independent paise/lot/fee/quote-mark/wallet reconstruction and fresh reruns."""
from collections import defaultdict
import run18 as Q
import risk17 as R
import families17 as F
import numpy as np

def day(t,d):
    sp=Q.V.L4.spec_of(t);bank=d['bank'];cash=bank['opening'];premium=buyfees=sellfixed=variable=escrow=0;lots=defaultdict(int);pmap={p['pid']:p for g in d['groups'] for p in g['positions']};fees=defaultdict(int);pnets=defaultdict(int);events=bank['events'];at=0;worst=0
    assert d['und']==t.und and d['day']==t.day
    for e in events:
        assert e['lots']>=1 and isinstance(e['lots'],int);p=pmap[e['pid']];qty=e['lots']*sp.lot
        expected=int(round(round(sp.order+e['price']*qty*(sp.buy_rate if e['side']=='BUY' else sp.sell_rate),2)*100))
        assert expected==e['fees'] and e['i']>=e['decision_i']+1
        value=int(round(e['price']*qty*100));assert value==e['premium'];fees[e['pid']]+=expected
        if e['side']=='BUY':
            assert lots[e['pid']]==0;lots[e['pid']]+=e['lots'];premium+=value;buyfees+=expected;escrow+=e['lots']*(int(round(sp.order*100))+1);cash-=value+expected;pnets[e['pid']]-=expected
            assert e['i']==p['entry_i'] and e['price']==p['entry'];assert t.minute[e['i']]-1<p['rule11']['end']
        else:
            assert lots[e['pid']]>=e['lots'];lots[e['pid']]-=e['lots'];fixed=int(round(sp.order*100));sellfixed+=fixed;variable+=expected-fixed;escrow-=e['lots']*(fixed+1);cash+=value-expected
            pnets[e['pid']]+=int(round((e['price']-p['entry'])*qty*100))-expected
            assert t.minute[e['i']]-1<930
        assert cash==e['cash'] and cash>=0 and premium+buyfees+sellfixed+escrow<=bank['budget']
    assert (cash,premium,buyfees,sellfixed,variable,escrow)==tuple(bank[k] for k in ('cash','premium','buy_fees','sell_fixed','sell_variable','escrow'))
    assert bank['pending']==0 and bank['max_committed']<=bank['budget']
    for pid,p in pmap.items():assert lots[pid]==p['open'] and fees[pid]==int(round(p['fees']*100)) and abs(pnets[pid]-int(round(p['net']*100)))<=1
    assert round((cash-bank['opening'])/100,2)==d['net'] and cash-bank['opening']>=-bank['budget']
    # Reconstruct inventory/cash at each recorded mark, without using the engine marker.
    inventory=defaultdict(int);c=bank['opening']
    for m in d['marks']:
        while at<len(events) and events[at]['i']<=m['i']:
            e=events[at];sign=1 if e['side']=='BUY' else -1;inventory[e['pid']]+=sign*e['lots'];c+=-e['premium']-e['fees'] if sign==1 else e['premium']-e['fees'];at+=1
        values=[]
        for col in (2,3):
            val=c
            for pid,n in inventory.items():
                if not n:continue
                raw=t.q[m['i'],pmap[pid]['j'],col]
                if np.isfinite(raw) and raw>0:
                    bid=Q.V.L4.bid_of(float(raw));value=int(round(bid*n*sp.lot*100));fee=int(round(round(sp.order+bid*n*sp.lot*sp.sell_rate,2)*100));val+=value-fee
            values.append(val-bank['opening'])
        assert values==[m['low'],m['close']] and c==m['cash'];worst=min(worst,values[0])
        value=c;fresh=True
        for pid,n in inventory.items():
            if not n:continue
            j=pmap[pid]['j'];raw=t.q[m['i'],j,3];volume=t.q[m['i'],j,4]
            if not np.isfinite([raw,volume]).all() or raw<=0 or volume*.2<sp.lot:fresh=False;continue
            bid=Q.V.L4.bid_of(float(raw));value+=int(round(bid*n*sp.lot*100))-int(round(round(sp.order+bid*n*sp.lot*sp.sell_rate,2)*100))
        assert value-bank['opening']==m['decision'] and fresh==m['decision_fresh']
    assert R.rupees(worst)==d['marked_worst']
    return len(events),len(d['marks'])

def main():
    Q.verify_freeze();books,_=Q.load();reg=F.registry();by={c.id:c for c in reg};records=Q.Records(Q.read(Q.HERE/'ledger-index18.json'));events=marks=wallets=0
    for key in records:
        cid,u=key.split('|');c=by[cid];tapes={t.day:t for t in books[u]};a=records[key]
        for sc,days in a['days'].items():
            assert Q.metric(days)==a['metrics'][sc]
            for d in days:e,m=day(tapes[d['day']],d);events+=e;marks+=m
        for ds in (a['entry_plus1'],a['sell_plus1']):
            for d in ds:e,m=day(tapes[d['day']],d);events+=e;marks+=m
        settings=F.settings(c)
        for sc,w in a['wallet'].items():
            P=peak=W=DD=0.;carry=False
            for row in w['days']:
                cash=round(30000+P-W,2);budget,scale=R.allowance(settings,R.paise(cash),peak-P)
                if carry:budget=0
                assert row['budget']==R.rupees(budget) and row['scale']==scale and row['result']['bank']['opening']==R.paise(cash)
                assert row['carry_block']==carry
                d=row['result'];e,m=day(tapes[d['day']],d);events+=e;marks+=m
                DD=max(DD,peak-P-min(0,d['marked_worst']));P=round(P+d['net'],2);peak=max(peak,P);W=R.rupees(R.sweep(R.paise(P),R.paise(W),settings['sweep']));assert (P,W)==(row['P'],row['W'])
                carry=carry or d['unresolved']>0
            assert (P,W,round(30000+P-W,2),round(DD,2))==(w['P'],w['swept'],w['wallet'],w['liq_dd']);wallets+=1
    out=Q.read(Q.HERE/'results18.json');checks,noms=__import__('evaluate18').evaluate(records,reg);assert checks==out['checks'] and noms==out['nominated']
    samples=[]
    for f in range(186,201):
        cs=[c for c in reg if c.kind=='CELL' and c.family==f]
        for u in ('NIFTY','SENSEX'):
            for c in (cs[0],cs[len(cs)//2],cs[-1]):samples.append(c.id+'|'+u)
            keys=[c.id+'|'+u for c in cs];samples.append(max(keys,key=lambda k:records[k]['wallet']['adverse']['P']))
    samples.extend(noms);samples=list(dict.fromkeys(samples))
    for key in samples:
        cid,u=key.split('|');assert Q.clean(Q.score_one(books[u],by[cid]))==records[key],key;print('reproduced',key,flush=True)
    for part in Q.read(Q.HERE/'archives18.json')['parts']:assert Q.sha(Q.HERE/part['file'])==part['sha256']
    Q.atomic(Q.HERE/'verification18.json',dict(status='PASS',ledgers=len(records),fee_events=events,marked_paths=marks,wallet_paths=wallets,fresh_reruns=samples,nominated=noms,source_sha=Q.source_sha(__file__)))
    print('VERIFICATION17 PASS',len(records),events,marks,flush=True)

if __name__=='__main__':main()
