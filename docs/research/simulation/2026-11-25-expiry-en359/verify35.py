"""Separate finance/marks/wallet arithmetic,labels,source filters and fresh runs."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,ThreadPoolExecutor
import math,subprocess,sys
import run35 as Q
import labels35 as L
import source_audit34b as A
from verify32 import records
from verify24 import finance as native_finance
import verify29 as V29


def independent_coefficient(data,u,day,x):
    if 'fixed' in x:return float(x['fixed'])
    dates=sorted(d for d in data['dates'][u] if d<day)[-x['window']:]
    points=[(r['predictions']['10|MIN_NEGATIVE|2'],r['labels']['2']['move']) for r in data['rows']
        if r['lane']=='MINUTE' and r['und']==u and r['day'] in dates and r['labels']['2'] is not None
        and r['predictions']['10|MIN_NEGATIVE|2'] is not None]
    if len(points)<x['minimum']:return None
    ss=math.fsum(p*p for p,y in points)
    return None if ss<=0 else min(1.,max(0.,math.fsum(p*y for p,y in points)/(ss+x['prior']*ss/len(points))))


def worker(job):
    key,item=job;cid,lane,u,ctl=key.split('|');c=Q.REG[cid];path=Q.CACHE/item['file']
    assert Q.R.sha(path)==item['sha256'];z=Q.R.read(path);n=Counter()
    if lane=='MINUTE':tapes={(t.und,t.day):t for uu,b in Q.R.P.R.Q32.minute_books().items() if uu in ('NIFTY','SENSEX') for t in b}
    else:tapes={(a,d):Q.R.P.R.DATA.load(a,d) for a,d in Q.R.P.R.Q32.native_keys(u)}
    s=Q.F.settings(c,lane=='SECOND')
    if ctl=='LEGACY':s['risk21']=None;s.get('r29',{}).pop('risk29',None)
    if c.kind!='REFERENCE':assert z['effective35']==Q.R.clean(s)
    for arm,d in records(z):
        t=tapes[d['und'],d['day']]
        if lane=='SECOND':ev,marks=native_finance(t,d)
        else:ev=V29.finance(t,d);_,marks=V29.VF.finance(t,d);n['capacity_cells']+=V29.depth(t,d)
        n['days']+=1;n['fee_events']+=ev;n['marks']+=marks;assert d['bank']['budget']<=1000000
        if c.kind=='REFERENCE':continue
        cap=min(2500,d['bank']['budget']/100,d['bank']['opening']/100);proxy=Q.F.proxy(c)
        with Q.R.P.scope(t,s,proxy):pm=Q.H.planmap(t,proxy,s,cap)
        for g in d['groups']:
            p=g['positions'][0];i=p['decision_i'];assert i in pm,(key,d['day'],arm,'source absent')
            options=[pm[i]]+pm[i].get('candidates34',[])
            pp=next((p0 for p0 in options if p0['d']==g['d'] and (p0.get('j') is None or p0['j']==p['j'])
                and p0.get('role34','P')==g.get('role34','P')),None)
            assert pp is not None;n['source_checks']+=1
            if pp.get('frozen34'):
                assert pp['j']==p['j']
                for e in p['events']:
                    if e['side']=='BUY':assert e['price']<=pp['limit']+1e-8;n['sealed_buy_limits']+=1
            if c.family==361 and c.x['one_lot']:assert g['original_lots']==1 and len(g['positions'])==1
            if c.family==363:
                independent=independent_coefficient(L.getdata(),t.und,t.day,c.x['calibration'])
                actual=L.learned(t.und,t.day,c.x['calibration'])['value']
                assert independent is not None and actual is not None and abs(independent-actual)<1e-12
                m,k=Q.R.P.EC.minute(t,i);pred=A.forecast(m,k,p['j']);price=Q.R.P.EC.prices(m,k,p['j'])
                assert pred is not None and price is not None and independent*pred*price['lot']>=1.5*price['cost']-1e-7
                assert all(d0<t.day for d0 in L.learned(t.und,t.day,c.x['calibration'])['training_dates']);n['calibration_checks']+=1
            if g.get('deadline35'):
                dl=g['deadline35'];fill=Q.R.P.E.C24.open_minute(t,p['entry_i']);source=float(t.minute[i])
                assert abs(dl['at']-((source if dl['anchor']=='SOURCE' else fill)+dl['H']))<1e-8
                for pos in g['positions']:
                    for e in pos['events']:
                        if (e.get('reason') or '').startswith('DEADLINE_'):
                            assert float(t.minute[e['decision_i']])+1e-8>=dl['at'];n['deadline_checks']+=1
        r=s.get('r35') or {};seen=set()
        if lane=='SECOND' and r.get('clock')=='ELAPSED':
            for e in d['trace']:
                if e['event'] in ('NATIVE_REVIEW35','FAST_REVIEW35'):
                    token=(e['event'],e['gid'],e['i']);assert token not in seen;seen.add(token)
                    assert (int(t.seconds24[e['i']])-r['phase'])%r['period']==0;n['inner_reviews']+=1
    for w in z['wallet'].values():n['wallet_days']+=V29.wallet(w,s);n['wallet_paths']+=1
    n['files']=1;return dict(n)


def labels():
    data=L.getdata();tapes={('MINUTE',u,t.day):t for u,b in Q.R.P.R.Q32.minute_books().items() if u in ('NIFTY','SENSEX') for t in b}
    for u,b in Q.R.P.native_books():
        for t in b:tapes['NATIVE_MINUTE',u,t.day]=t.minute_tape24
    n=Counter()
    for row in data['rows']:
        t=tapes[row['lane'],row['cohort'],row['day']];i,j=row['i'],row['j'];assert t.symbols[j]==row['symbol']
        for W in (10,30):
            for decay in ('ZERO','MIN_NEGATIVE'):
                alt=A.forecast(t,i,j,W,decay!='ZERO')
                for H in (1,2,4):
                    pred=row['predictions'][f'{W}|{decay}|{H}']
                    assert (pred is None and alt is None) or (pred is not None and alt is not None and abs(pred-alt*H/2)<1e-6)
                    n['forecasts']+=1
        for H in (1,2,4):
            lab=row['labels'][str(H)]
            if lab is None:continue
            bid=Q.R.P.R.V.L4.bid_of(float(t.q[i+H,j,3]));assert abs(lab['move']-(bid-row['bid']))<1e-8
            n['labels']+=1
    return dict(n)


def fresh(job):
    cid,lane,u,ctl,date=job
    subprocess.run([sys.executable,'-B',__file__,'one',cid,lane,u,ctl,date],check=True,capture_output=True,text=True)
    return dict(config=cid,lane=lane,index=u,controller=ctl,day=date)


def main(workers=1):
    Q.verify_freeze();assert Q.R.read(Q.HERE/'diagnostics35.json')['status']=='PASS'
    ix=Q.R.read(Q.HERE/'ledger-index35.json');n=Counter();checkpoint=Q.HERE/'_local/verify-checkpoint35.json'
    done=Q.R.read(checkpoint) if checkpoint.exists() else {};version=Q.R.sha(Q.HERE/'verify35.py')
    assert all(v['checker']==version and v['sha256']==ix[k]['sha256'] for k,v in done.items())
    pending=[(k,v) for k,v in ix.items() if k not in done]
    with ProcessPoolExecutor(workers) as pool:
        for (key,item),stats in zip(pending,pool.map(worker,pending)):
            done[key]=dict(checker=version,sha256=item['sha256'],stats=stats);Q.R.atomic(checkpoint,done)
            if len(done)%20==0:print('rebuilt35',len(done),flush=True)
    for v in done.values():n.update(v['stats'])
    lab=labels();bridge=Q.R.read(Q.HERE/'bridge-index35.json');bn=0
    for item in bridge.values():
        p=Q.HERE/'_local/bridge35'/item['file'];assert Q.R.sha(p)==item['sha256'];spec=item['specification']
        for u,ds in Q.R.read(p).items():
            for rec in ds:
                d=rec['result'];t=Q.R.P.R.DATA.load(d['und'],d['day'])
                if spec['execution']=='MINUTE':V29.finance(t.minute_tape24,d);V29.VF.finance(t.minute_tape24,d)
                else:native_finance(t,d)
                bn+=1
    samples=[]
    for family in range(360,366):
        cs=[c for c in Q.REG.values() if c.kind=='CELL' and c.family==family]
        for c in (cs[0],cs[-1]):
            lane='MINUTE' if Q.F.minute_supported(c) else 'SECOND'
            for u in ('NIFTY','SENSEX'):
                for ctl in Q.F.controllers(c):
                    key='|'.join((c.id,lane,u,ctl));z=Q.R.read(Q.CACHE/ix[key]['file'])
                    d=next((d for d in z['days']['adverse'] if d['groups']),z['days']['adverse'][0]);samples.append((c.id,lane,u,ctl,d['day']))
    with ThreadPoolExecutor(2) as pool:fresh_rows=list(pool.map(fresh,samples))
    Q.R.atomic(Q.HERE/'verification35.json',dict(status='PASS',**n,label_audit=lab,bridge_days=bn,fresh_process=fresh_rows,
        scope='Independent inherited cash/fees/marks/wallets;separate scalar calibration and forecast/endpoint arithmetic;shared source/picker/fee primitives disclosed'))
    print('VERIFY35 PASS',dict(n),'labels',lab,'bridge',bn,'fresh',len(fresh_rows))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,lane,u,ctl,date=sys.argv[2:];c=Q.REG[cid];ix=Q.R.read(Q.HERE/'ledger-index35.json')
        z=Q.R.read(Q.CACHE/ix['|'.join((cid,lane,u,ctl))]['file']);old=next(d for d in z['days']['adverse'] if d['day']==date)
        t=Q.R.P.R.DATA.load(u,date) if lane=='SECOND' else next(t for t in Q.R.P.R.Q32.minute_books()[u] if t.day==date)
        s=Q.F.settings(c,lane=='SECOND')
        if ctl=='LEGACY':s['risk21']=None;s.get('r29',{}).pop('risk29',None)
        actual=Q.R.P.R.V.V.OLD.P18.trim(Q.engine_run(t,Q.F.proxy(c),s));assert Q.R.clean(actual)==Q.R.clean(old)
    else:main(int(sys.argv[1]) if len(sys.argv)>1 else 1)
