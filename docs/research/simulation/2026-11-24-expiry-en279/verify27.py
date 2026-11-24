"""Independent ledger and predicate reconstruction; not the execution engine's own assertions."""
from collections import defaultdict
import json,time,subprocess,sys
import numpy as np
import run27 as Q
import families27 as F
import signals27 as S
import verify24 as VF
V=Q.V

def finance(t,d):
    sp=V.L4.spec_of(t);b=d['bank'];cash=b['opening'];inventory=defaultdict(int);contracts={};n=0
    for e in b['events']:
        qty=e['lots']*sp.lot;assert isinstance(e['lots'],int) and e['lots']>0
        premium=round(e['price']*qty*100)
        fee=round(round(sp.order+e['price']*qty*(sp.buy_rate if e['side']=='BUY' else sp.sell_rate),2)*100)
        assert e['premium']==premium and e['fees']==fee,(t.day,e)
        if e['side']=='BUY':cash-=premium+fee;inventory[e['pid']]+=e['lots'];contracts[e['pid']]=e['j']
        else:
            assert inventory[e['pid']]>=e['lots'];cash+=premium-fee;inventory[e['pid']]-=e['lots']
        assert cash==e['cash'] and cash>=0
        assert e['i']>e['decision_i']
        if V.C.native(t):assert t.raw_seconds24[e['i']]>=V.C.seconds(t,e['decision_i'])+1
        n+=1
    assert cash==b['cash'] and round((cash-b['opening'])/100,2)==d['net']
    assert b['max_committed']<=b['budget'] and cash-b['opening']>=-b['budget']
    for g in d['groups']:
        for p in g['positions']:assert inventory[p['pid']]==p['open']
    return n

def predicates(t,d,c):
    sp=V.L4.spec_of(t);checks=0
    for g in d['groups']:
        p=g['anchor'];i=p['decision_i'];j=p['j']
        if c.family and not c.control.startswith('CAP8') and not (c.family==292 and g.get('stream22')!='N'):
            ref=V.L4.ask_of(float(t.q[i,j,3]));assert p['entry']<=V.L4.E.down(ref*1.01)+1e-8,(c.id,t.day,'cap')
            checks+=1
        if c.family==281:
            m=S.minute(t);k=S.idx(t,i)
            # Independent implementation of the CUSUM recurrence up to this selected decision.
            sx,sf=V.G.sig(m);xp=xm=fp=fm=0.;block=-1e9;direction=None;found=False
            for k0 in range(1,k+1):
                tm=m.minute[k0]
                if tm<780:continue
                a=[m.close[k0],m.close[k0-1],m.f[k0,3],m.f[k0-1,3],sx[k0],sf[k0]]
                if not np.isfinite(a).all() or m.minute[k0]-m.minute[k0-1]!=1:xp=xm=fp=fm=0.;continue
                zx=(a[0]-a[1])/a[4];zf=(a[2]-a[3])/a[5]
                xp=max(0,xp+zx-.25);xm=max(0,xm-zx-.25);fp=max(0,fp+zf-.25);fm=max(0,fm-zf-.25)
                if tm<block:continue
                up=min(xp,fp)>=c.x['h'];dn=min(xm,fm)>=c.x['h']
                if up==dn:continue
                direction=1 if up else -1;xp=xm=fp=fm=0.;block=tm+5
                if k0==k:assert direction==g['d'];checks+=1;found=True
            assert found,(c.id,t.day,k,'not a causal CUSUM event')
        if c.family==290:
            for e in d['bank']['events']:
                if e.get('reason')=='NONRESPONSE27' and e['gid']==g['id']:
                    assert t.minute[e['decision_i']]-g['entry_minute']>=c.x['checkpoint_minutes'];checks+=1
        if c.control.endswith('ONE_LOT'):assert all(p['lots']<=1 for p in g['positions'])
    return checks

def verify():
    Q.verify_freeze();start=time.time();ix=Q.read(Q.HERE/'ledger-index27.json');books=Q.load();tapes={(t.und,t.day):t for u in ('NIFTY','SENSEX') for t in books[u]}
    events=checks=days=marks=0;fresh=[]
    for k,item in ix.items():
        p=Q.CACHE/item['file'];assert Q.sha(p)==item['sha256'];r=Q.read(p);c=Q.REG[k.split('|')[0]]
        for ds in list(r['days'].values())+[r[n] for n in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')]:
            for d in ds:
                key=d['und'],d['day']
                if key not in tapes:tapes[key]=V.V.D24.load_native(*key,allow_reserved=True)
                t=tapes[key];events+=finance(t,d);checks+=predicates(t,d,c);days+=1
                _,nm=VF.finance(t,d);marks+=nm
        for w in r['wallet'].values():
            assert abs(w['wallet']+w['swept']-30000-w['P'])<=.021
            for wd in w['days']:
                t=tapes[wd['und'],wd['day']];events+=finance(t,wd['result']);days+=1
                _,nm=VF.finance(t,wd['result']);marks+=nm
    # Re-run a funded day for each financially supported family, not just a cached score.
    for family in range(279,294):
        c=F.central(family)
        if not F.feasible(c,'MINUTE')[0]:continue
        key=c.id+'|MINUTE|NIFTY|LEGACY'
        if key not in ix:continue
        r=Q.read(Q.CACHE/ix[key]['file']);d=next((d for d in r['days']['adverse'] if d['groups']),r['days']['adverse'][0])
        actual=Q.day(tapes[d['und'],d['day']],c);assert Q.clean(actual)==Q.clean(d)
        subprocess.run([sys.executable,'-B',__file__,'one',c.id,d['und'],d['day']],check=True,capture_output=True,text=True)
        fresh.append(dict(config=c.id,date=d['day'],exact=True,fresh_process=True))
    Q.atomic(Q.HERE/'verification27.json',dict(status='PASS',files=len(ix),fee_events=events,marks=marks,day_reconstructions=days,rule_checks=checks,fresh_daily_reruns=fresh,seconds=round(time.time()-start,2),limits='Signals independently reconstructed for EN281; other entries covered by prefix tests and local cost predicates, not a second complete signal engine.'))
    print('VERIFY PASS',len(ix),events,checks,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,und,date=sys.argv[2:];t=next(t for t in Q.load()[und] if t.day==date);ix=Q.read(Q.HERE/'ledger-index27.json')
        r=Q.read(Q.CACHE/ix[cid+'|MINUTE|'+und+'|LEGACY']['file']);old=next(d for d in r['days']['adverse'] if d['day']==date)
        assert Q.clean(Q.day(t,Q.REG[cid]))==Q.clean(old);print('fresh PASS',cid,date)
    else:verify()
