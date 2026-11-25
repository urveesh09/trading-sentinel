# Version34b checker-only recovery;original source/logs retained.
"""Independent paise finance/marks/wallets plus source,role and frozen-price checks."""
from collections import Counter
import subprocess,sys
import run34 as Q
import source_audit34 as A
from verify32 import records
from verify24 import finance as native_finance
import verify29 as V29


def worker(job):
    key,item=job;cid,lane,u,controller=key.split('|');c=Q.REG[cid]
    p=Q.CACHE/item['file'];assert Q.R.sha(p)==item['sha256'];z=Q.R.read(p);n=Counter()
    ts={}
    if lane=='MINUTE':ts={(t.und,t.day):t for uu,b in Q.R.Q32.minute_books().items() if uu in ('NIFTY','SENSEX') for t in b}
    else:ts={(a,d):Q.R.DATA.load(a,d) for a,d in Q.R.Q32.native_keys(u)}
    for arm,d in records(z):
        t=ts[d['und'],d['day']]
        if lane=='SECOND':ev,marks=native_finance(t,d)
        else:ev=V29.finance(t,d);_,marks=V29.VF.finance(t,d);n['capacity_cells']+=V29.depth(t,d)
        n['days']+=1;n['fee_events']+=ev;n['marks']+=marks
        s=Q.F.settings(c,lane=='SECOND');cap=min(2500,d['bank']['budget']/100,d['bank']['opening']/100)
        with Q.scope(t,s,c):pm=Q.S.planmap(t,c,s,cap)
        for g in d['groups']:
            pos=g['positions'][0];i=pos['decision_i'];assert i in pm,(key,d['day'],arm,'missing source')
            options=[pm[i]]+pm[i].get('candidates34',[])
            matched=[p for p in options if p['d']==g['d'] and (p.get('j') is None or p['j']==pos['j']) and p.get('role34','P')==g.get('role34','P')]
            assert matched,(key,d['day'],arm,'direction/contract/role');plan=matched[0];n['source_checks']+=1
            if plan.get('frozen34'):
                assert pos['j']==plan['j'];n['sealed_contracts']+=1
                if plan.get('one_lot34'):assert g['original_lots']==1
                for e in pos['events']:
                    if e['side']=='BUY':
                        assert e['price']<=plan['limit']+1e-8;n['limits']+=1
                        if c.family==345:
                            assert t.raw_seconds24[e['i']]-t.seconds24[i]<=plan['validity34'];n['deadlines']+=1
                m,k=Q.EC.minute(t,i);j=pos['j'];H=2 if c.control=='RANDOM_SIDE' else c.x.get('horizon_minutes',2)
                if c.family==351:
                    for W,pred in zip((10,30),plan['models34']):
                        alt=A.forecast(m,k,j,W,False);assert alt is not None and abs(pred-alt)<1e-6;n['fit_checks']+=1
                elif plan.get('edge34') is not None:
                    pred=plan['edge34']['pred'];alt=A.forecast(m,k,j)
                    assert alt is not None and abs(pred-alt*H/2)<1e-6;n['fit_checks']+=1
            if g.get('role34') in ('A','RELOAD'):assert len(g['positions'])==1,'Aux/reload must not inherit paid adds'
            if g.get('role34')=='RELOAD':
                old=[a for a in d['groups'] if a['closed_i'] is not None and a['closed_i']<i and sum(p['net'] for p in a['positions'])>0 and any(e.get('reason')=='BANK_ALL29' for p in a['positions'] for e in p['events'])]
                assert old,'Reload before actual profitable bank';last=max(old,key=lambda a:a['closed_i'])
                assert float(t.minute[i])>=float(t.minute[last['closed_i']])+c.x['reload_wait_minutes'];n['reloads']+=1
        if c.kind!='REFERENCE':
            for role in ('P','A','RELOAD'):assert sum(g.get('role34','P')==role for g in d['groups'])<=2
        assert d['bank']['budget']<=1000000
    s=Q.F.settings(c,lane=='SECOND')
    if controller=='LEGACY':s['risk21']=None;s.get('r29',{}).pop('risk29',None)
    for w in z['wallet'].values():n['wallet_days']+=V29.wallet(w,s);n['wallet_paths']+=1
    n['files']=1;return dict(n)


def main(workers=1):
    Q.verify_freeze();ix=Q.R.read(Q.HERE/'ledger-index34.json');n=Counter()
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(workers) as p:
        for i,z in enumerate(p.map(worker,ix.items()),1):
            n.update(z)
            if i%20==0:print('rebuilt',i,flush=True)
    fresh=[]
    for family in range(344,359):
        cs=[c for c in Q.REG.values() if c.kind=='CELL' and c.family==family]
        for c in (cs[0],cs[-1]):
            lane='MINUTE' if Q.F.minute_supported(c) else 'SECOND'
            for u in ('NIFTY','SENSEX'):
                for ctl in Q.F.controllers(c):
                    key='|'.join((c.id,lane,u,ctl));z=Q.R.read(Q.CACHE/ix[key]['file'])
                    d=next((d for d in z['days']['adverse'] if d['groups']),z['days']['adverse'][0])
                    subprocess.run([sys.executable,'-B',__file__,'one',c.id,lane,u,ctl,d['day']],check=True,capture_output=True,text=True)
                    fresh.append(dict(config=c.id,lane=lane,index=u,controller=ctl,day=d['day']))
    Q.R.atomic(Q.HERE/'verification34b.json',dict(status='PASS',**n,fresh_process=fresh,
        scope='Separately written inherited integer finance/marks/wallet and independent fit arithmetic;new source maps independently audited before money. Shared original picker/fee contract/policy primitives remain;not broker execution proof.'))
    print('VERIFY34 PASS',dict(n))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,lane,u,ctl,date=sys.argv[2:];c=Q.REG[cid];ix=Q.R.read(Q.HERE/'ledger-index34.json');z=Q.R.read(Q.CACHE/ix['|'.join((cid,lane,u,ctl))]['file'])
        original=next(d for d in z['days']['adverse'] if d['day']==date)
        t=Q.R.DATA.load(u,date) if lane=='SECOND' else next(t for t in Q.R.Q32.minute_books()[u] if t.day==date)
        s=Q.F.settings(c,lane=='SECOND')
        if ctl=='LEGACY':s['risk21']=None;s.get('r29',{}).pop('risk29',None)
        actual=Q.R.V.V.OLD.P18.trim(Q.engine_run(t,c,s))
        assert Q.R.clean(actual)==Q.R.clean(original)
    else:main(int(sys.argv[1]) if len(sys.argv)>1 else 1)
