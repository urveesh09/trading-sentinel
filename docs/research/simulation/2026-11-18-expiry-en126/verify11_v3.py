"""Verifier v3: normalize JSON tuple/list diagnostics; frozen scoring code/results unchanged."""
from collections import defaultdict
from pathlib import Path
import hashlib,json,time
import numpy as np
import round11
import run11 as R,families11 as F,data11,learn11 as L

HERE=R.HERE


def contrast(a,b):
    lookup={d['day']:d for d in b}; ds=[d['net']-lookup[d['day']]['net'] for d in a]; years=defaultdict(float)
    for d,v in zip(a,ds): years[d['day'][:4]]+=v
    aa={(p['day'],p['m'],p['d']):p for d in a for p in d['parents']}
    bb={(p['day'],p['m'],p['d']):p for d in b if d['day'] in {x['day'] for x in a} for p in d['parents']}
    n=len(aa.keys()^bb.keys())+sum(aa[k]['j']!=bb[k]['j'] or aa[k]['events']!=bb[k]['events'] for k in aa.keys()&bb.keys())
    return round(sum(ds),2),round(sum(ds)-sum(sorted(ds,reverse=True)[:2]),2),dict(years),n


def nomination_checks(A,res,reg):
    pre=json.loads((HERE/'preflight11.json').read_text()); candidates=[]; bad=[]
    for c in reg:
        key=c.id+'|NIFTY'
        if c.kind!='CELL' or key not in A: continue
        row=A[key]; own=A[c.deployable+'|NIFTY']; b0=A['REF:B0|NIFTY']
        ps,p2,ys,n=contrast(row['days']['adverse'],own['days']['adverse'])
        bs,b2,by,_=contrast(row['days']['adverse'],b0['days']['adverse'])
        ed=contrast(row['entry_plus1'],b0['entry_plus1'])[0]
        pp=[p for d in row['days']['ordinary'] for p in d['parents']]; active=len(pp)
        if c.family=='EN127': active=sum(p['runner_start'] is not None for p in pp)
        if c.family=='EN128': active=sum(p['extended'] for p in pp)
        if c.family=='EN133': active=sum(p['tag']=='REENTRY11' for p in pp)
        if c.family=='EN130': active=sum(p['economically_distinct'] for p in pp)
        transport=True
        if c.id+'|SENSEX' in A:
            transport=contrast(A[c.id+'|SENSEX']['days']['adverse'],A[c.deployable+'|SENSEX']['days']['adverse'])[0]>=0
        fixed=True
        if c.family=='EN135':
            fixed=all(row['wallet']['adverse']['P']>A[c.id+':'+v.lower()+'|NIFTY']['wallet']['adverse']['P']
                and contrast(row['days']['adverse'],A[c.id+':'+v.lower()+'|NIFTY']['days']['adverse'])[0]>0 for v in ('B0','NEAR_B0','NEAR_B2'))
        passed=(n>=20 and active>=5 and row['wallet']['adverse']['P']>0 and
            all(row['wallet'][sc]['halted']==0 for sc in ('ordinary','adverse')) and
            ps>0 and p2>=0 and bs>0 and b2>=0 and sum(v>.0001 for v in by.values())>=3 and by.get('2026',0)>=-.0001 and ed>0 and transport and fixed)
        if passed!=res['candidates'][c.id]['passed']: bad.append(c.id)
        if passed: candidates.append((min(p2,b2),row['wallet']['adverse']['liq_dd'],c.id,row['hash']))
    candidates.sort(key=lambda x:(-x[0],x[1],x[2])); unique=[]; hashes=set()
    for _,_,cid,h in candidates:
        if h not in hashes: unique.append(cid); hashes.add(h)
        if len(unique)==2: break
    assert unique==res['nominated'],(unique,res['nominated'])
    assert not bad,bad
    assert len(unique)==len({A[c+'|NIFTY']['hash'] for c in unique})
    return dict(rederived=len(res['candidates']),unique_nominations=unique,mismatches=bad)


def main():
    t0=time.time(); res=json.loads((HERE/'results11.json').read_text()); A=json.loads((HERE/'anatomy11.json').read_text())
    reg=F.registry(); byid={c.id:c for c in reg}; bad=[]; parents=0
    for key,r in A.items():
        for sc,days in r['days'].items():
            assert abs(sum(d['net'] for d in days)-r['metrics'][sc]['net'])<.03,key
            for d in days:
                assert abs(sum(p['net'] for p in d['parents'])-d['net'])<.03,key
                assert d['trades']==len(d['parents'])
                for p in d['parents']:
                    parents+=1; fee=sum(e['fees'] for e in p['events']); sp_lot=65 if key.endswith('|NIFTY') else 20
                    flows=sum((1 if e['side']=='SELL' else -1)*e['price']*e['lots']*sp_lot-e['fees'] for e in p['events'])
                    assert abs(fee-p['fees'])<.03,(key,'fees')
                    assert abs(flows-p['net'])<.04*len(p['events']),(key,'cashflows',flows,p['net'])
                    if not byid[key.rsplit('|',1)[0]].external:
                        assert p['reserve']<=p['room']+.03 and p['lots']<=3
                        assert sum(e['side']=='SELL' for e in p['events'])<=p['lots']
                    assert all(e['i']>=e['decision_i'] for e in p['events'])
        for sc,w in r['wallet'].items():
            assert not w['days'] or abs(sum(d['net'] for d in w['days'])-w['P'])<.05
            assert abs(30000+w['P']-w['swept']-w['wallet'])<.03
        assert r['hash']==res['configs'][key]['hash']
    print('Ledger identities PASS',len(A),'parents',parents,flush=True)
    nom=nomination_checks(A,res,reg)
    B,bindings=data11.load(); frozen=R.verify_freeze(B,bindings,reg)
    sample=[]
    for fam in sorted({c.family for c in reg}):
        ids=sorted(k for k in A if byid[k.rsplit('|',1)[0]].family==fam)
        for u in ('NIFTY','SENSEX'):
            kk=[k for k in ids if k.endswith('|'+u)]
            if kk: sample.extend([kk[0],kk[len(kk)//2],kk[-1]])
    sample=list(dict.fromkeys(sample)); labels=None; cache={}; reruns=[]; representation_normalized=[]
    for key in sample:
        cid,u=key.rsplit('|',1); c=byid[cid]; book=B[u][100:] if c.family=='EN135' else B[u]; models=None
        if c.family=='EN135':
            if labels is None: labels=L.labels(B['NIFTY'])
            h=c.settings['history']
            if h not in cache: cache[h]=L.models_for(B['NIFTY'],labels,h)
            models=cache[h]
        row=R.score_config(book,c,models)
        assert row['hash']==A[key]['hash'],key
        for sc in ('ordinary','adverse'):
            assert row['wallet'][sc]['P']==A[key]['wallet'][sc]['P'],key
        if row['entry_plus1']!=A[key]['entry_plus1']:
            assert R.score8.clean(row['entry_plus1'])==A[key]['entry_plus1'],(key,'actual entry-stress difference')
            representation_normalized.append(dict(key=key,field='entry_plus1',reason='JSON tuple/list representation only'))
        if row['sell_plus1']!=A[key]['sell_plus1']:
            assert R.score8.clean(row['sell_plus1'])==A[key]['sell_plus1'],(key,'actual sell-stress difference')
            representation_normalized.append(dict(key=key,field='sell_plus1',reason='JSON tuple/list representation only'))
        reruns.append(key)
    out=dict(status='PASS',verifier='verify11_v3.py',verifier_sha256=R.source_sha(Path(__file__)),representation_normalized=representation_normalized,frozen_files=len(frozen['files']),ledgers=len(A),financial_parents=parents,
        fresh_reruns=reruns,nomination=nom,seconds=round(time.time()-t0),
        limitations='Same frozen simulator, independent cashflow arithmetic and selection rederivation; all dates studied, no fill/profit qualification.')
    R.write('verification11.json',out); print(json.dumps(dict(status='PASS',ledgers=len(A),reruns=len(reruns),nominated=res['nominated'],seconds=out['seconds'])),flush=True)


if __name__=='__main__': main()
