"""Separate integer fee/inventory/mark/wallet reconstruction and source predicates."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import subprocess,sys
import numpy as np
import run32 as Q
import verify24 as V24
import verify29 as V29
from verify30 import records as old_records


def records(z):
    for sc,ds in z['days'].items():
        for d in ds:yield sc,d
    for name,ds in z.items():
        if name.startswith('arrival_') or name in ('entry_plus1','sell_plus1','initial_plus1','add_plus1'):
            for d in ds:yield name,d
    for sc,w in z['wallet'].items():
        for row in w['days']:yield 'W|'+sc,row['result']


def worker(job):
    key,item=job;cid,lane,u,controller=key.split('|');c=Q.REG[cid];p=Q.CACHE/item['file']
    assert Q.V.sha(p)==item['sha256'];z=Q.V.read(p);tot=Counter()
    if lane=='MINUTE':ts={(t.und,t.day):t for uu,book in Q.minute_books().items() if uu in ('NIFTY','SENSEX') for t in book}
    else:ts={(a,d):Q.DATA.load(a,d) for a,d in Q.native_keys(None if u=='BOTH' else u)}
    for arm,d in records(z):
        t=ts[d['und'],d['day']]
        if lane=='SECOND':ev,m=V24.finance(t,d);tot['marks']+=m;tot['fee_events']+=ev
        else:
            tot['fee_events']+=V29.finance(t,d);_,m=V29.VF.finance(t,d);tot['marks']+=m;tot['depth_cells']+=V29.depth(t,d)
        assert d['bank']['budget']<=1000000
        s=Q.F.native_settings(c) if lane=='SECOND' else Q.F.settings(c);pm=Q.S.planmap(t,c,s)
        for g in d['groups']:
            a=g['positions'][0];assert a['decision_i'] in pm and pm[a['decision_i']]['d']==g['d'];tot['plan_checks']+=1
            if c.family==338:
                stream=g.get('stream32','P')
                if stream=='AUX32':assert not len(g['positions'])>1,'Auxiliary must not add'
            for e in d['bank']['events']:
                if e['side']=='BUY' and e['pid']==a['pid']:
                    plan=pm[a['decision_i']];j=a['j'];raw=float(t.q[a['decision_i'],j,3])
                    cap=s.get('limit26',{}).get('cap',plan['r'].chase)
                    limit=Q.V.L4.E.down(Q.V.L4.ask_of(raw)*(1+(min(cap,.01) if lane=='SECOND' else cap)))
                    if 'origin32' in plan:limit=plan['limit']
                    assert e['price']<=limit+1e-8,(key,d['day'],arm,'initial capped price')
                    tot['limit_checks']+=1
        tot['days']+=1
    s=Q.F.native_settings(c) if lane=='SECOND' else Q.F.settings(c)
    if controller=='LEGACY':s['risk21']=None;s.get('r29',{}).pop('risk29',None)
    for w in z['wallet'].values():tot['wallet_days']+=V29.wallet(w,s);tot['wallet_paths']+=1
    tot['files']=1
    return dict(tot)


def main(workers=1):
    Q.verify_freeze();ix=Q.V.read(Q.HERE/'ledger-index32.json');total=Counter()
    with ProcessPoolExecutor(workers) as p:
        for n,r in enumerate(p.map(worker,ix.items()),1):
            total.update(r)
            if n%20==0:print('rebuilt',n,flush=True)
    fresh=[]
    for family in range(329,339):
        cs=[c for c in Q.REG.values() if c.kind=='CELL' and c.family==family]
        for c in (cs[0],cs[-1]):
            lane='MINUTE' if family in (333,336) else 'SECOND'
            for u in ('NIFTY','SENSEX'):
                key='|'.join((c.id,lane,u,'PRIMARY'));z=Q.V.read(Q.CACHE/ix[key]['file'])
                d=next((d for d in z['days']['adverse'] if d['groups']),z['days']['adverse'][0])
                subprocess.run([sys.executable,'-B',__file__,'one',c.id,lane,u,d['day']],check=True,capture_output=True,text=True)
                fresh.append(dict(config=c.id,lane=lane,index=u,day=d['day']))
    Q.V.atomic(Q.HERE/'verification32.json',dict(status='PASS',**total,fresh_process=fresh,
        scope='Old separately written paise finance/marks/controller checker and per-intent causality checks;source future-perturbation tests. Not a wholly independent duplicate of every policy state machine or broker execution.'))
    print('VERIFY32 PASS',dict(total))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,lane,u,date=sys.argv[2:];c=Q.REG[cid];ix=Q.V.read(Q.HERE/'ledger-index32.json');z=Q.V.read(Q.CACHE/ix['|'.join((cid,lane,u,'PRIMARY'))]['file'])
        t=Q.DATA.load(u,date) if lane=='SECOND' else next(t for t in Q.minute_books()[u] if t.day==date)
        original=next(d for d in z['days']['adverse'] if d['day']==date)
        assert Q.V.clean(Q.day(t,c))==Q.V.clean(original)
    else:main(int(sys.argv[1]) if len(sys.argv)>1 else 1)
