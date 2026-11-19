"""Fresh-process exact reruns and independent fees/cashflow identities."""
from pathlib import Path
import gzip,json,hashlib,sys
import numpy as np
import round12
import run12 as R,data12 as D,families12 as F,learn12 as L

def check_parent(p,lot):
    if 'children' in p:
        for ch in p['children']:check_parent(ch,lot)
        assert abs(p['net']-sum(ch['net'] for ch in p['children']))<.011;return
    buys=[e for e in p['events'] if e['side']=='BUY'];sells=[e for e in p['events'] if e['side']=='SELL']
    assert len(buys)>=1 and sum(e['lots'] for e in sells)<=p['lots']
    assert all(e['i']>e['decision_i'] or 'fill_second' in e for e in sells)
    assert all(e['fill_second']>=e['decision_second'] for e in sells if 'fill_second' in e)
    fees=round(sum(e['fees'] for e in p['events']),2);assert abs(fees-p['fees'])<.011
    expected=round(sum(e['price']*e['lots']*lot for e in sells)-sum(e['price']*e['lots']*lot for e in buys)-fees,2)
    assert abs(expected-p['net'])<.035,(expected,p['net'])
    assert p['reserve']<=p['room']+.025
    assert len(sells)<=p['lots']

def main():
    R.verify_freeze();results=json.loads((R.HERE/'results12.json').read_text())
    with gzip.open(R.HERE/'anatomy12.json.gz','rt',encoding='utf-8') as f:records=json.load(f)
    n=0
    for key,r in records.items():
        lot=65 if key.endswith('|NIFTY') else 20
        for sc,days in r['days'].items():
            assert R.metrics(days)==r['metrics'][sc]
            for d in days:
                assert round(sum(p['net'] for p in d['parents']),2)==d['net']
                for p in d['parents']:check_parent(p,lot);n+=1
        for w in r['wallet'].values():
            P=W=peak=0.
            for d in w['days']:
                assert d['scale']==R.E.lab9.scale_of(peak-P)
                P=round(P+d['net'],2);peak=max(peak,P);W=round(max(W,.5*max(0.,P)),2)
                assert P==d['P'] and W==d['W']
            assert w['P']==P and w['swept']==W and w['wallet']==round(30000+P-W,2)
    B,_=D.load();reg=F.registry();by={c.id:c for c in reg};chosen=[];labels=None;cache={}
    for fam in range(136,146):
        candidates=[k for k in records if k.startswith('EN'+str(fam)+':') and by[k.split('|')[0]].kind=='CELL']
        for key in candidates[::max(1,len(candidates)//3)][:3]:chosen.append(key)
    chosen+=['REF:S|NIFTY','REF:T|NIFTY','REF:B0|NIFTY','REF:B1|SENSEX']
    for key in chosen:
        cid,u=key.split('|');c=by[cid];book=R.build_book(B,c,u);models=None
        if c.family in ('EN141','EN144'):
            if labels is None:labels=L.label_data(B['NIFTY'])
            models=L.build_models(book,c,labels)
            if c.family=='EN144':book=book[60:]
            else:
                first=next((t.day for t in book if models[t.day] is not None),None)
                if first:book=[t for t in book if t.day>=first]
        fresh=R.score_config(book,c,models);saved=records[key]
        for field in ('days','metrics','wallet','entry_plus1','sell_plus1','seconds_delay','hash'):
            assert R.clean(fresh[field])==saved[field],(key,field)
        print('verified',key,flush=True)
    checks,nominated=R.nomination(records,reg)
    assert R.clean(checks)==results['checks'] and nominated==results['nominated']
    receipt=dict(status='PASS',ledgers=len(records),parent_identities=n,sampled_reruns=chosen,nominated=nominated,
        financial_verification='independent event cashflows and wallet transitions; sampled simulator reruns are not a second execution model',
        source_hash=R.source_sha(Path(__file__)))
    R.write('verification12.json',receipt);print(json.dumps(receipt),flush=True)

if __name__=='__main__':main()
