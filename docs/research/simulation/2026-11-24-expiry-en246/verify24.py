"""Separate event/cash/fee/inventory/capacity/clock/mark/wallet reconstruction.

Does not use engine bank totals as their own proof. Signal checks are independent local predicates
where stated; whole policy parity and future-perturbation tests supplement them, not exchange evidence.
"""
from collections import defaultdict
from pathlib import Path
import hashlib,json,math,subprocess,sys,time
import numpy as np
import round24 as V
import run24 as Q
import families24 as F
import data24 as D
import clock24 as C

def fee(sp,price,n,buy):
    return round((round(sp.order+price*n*sp.lot*(sp.buy_rate if buy else sp.sell_rate),2))*100)

def finance(t,d):
    sp=V.L4.spec_of(t);b=d['bank'];cash=b['opening'];inv=defaultdict(int);js={};event_count=0;observed=defaultdict(int)
    for e in b['events']:
        n=e['lots'];assert isinstance(n,int) and n>0 and e['price']>0
        j=e.get('j',js.get(e['pid']));assert j is not None
        js[e['pid']]=j
        premium=round(e['price']*n*sp.lot*100);expected=fee(sp,e['price'],n,e['side']=='BUY')
        assert e['premium']==premium and e['fees']==expected,(t.day,e)
        if e['side']=='BUY':cash-=premium+expected;inv[e['pid']]+=n
        else:
            assert e['side']=='SELL' and inv[e['pid']]>=n;cash+=premium-expected;inv[e['pid']]-=n
        assert cash==e['cash'] and cash>=0
        if C.native(t):
            assert t.raw_seconds24[e['i']]>=C.seconds(t,e['decision_i'])+1,(t.day,e)
            row=t.execution_q24[e['i'],j];assert np.isfinite(row).all()
            observed[e['i'],j]+=n
            assert observed[e['i'],j]<=int(row[4]*.2)//sp.lot
            assert t.raw_seconds24[e['i']]<55800,'No fill after assumed15:30 expiry sale boundary'
        event_count+=1
    assert cash==b['cash'] and round((cash-b['opening'])/100,2)==d['net']
    assert b['max_committed']<=b['budget'] and cash-b['opening']>=-b['budget']
    for g in d['groups']:
        for p in g['positions']:assert inv[p['pid']]==p['open']
    # Reconstruct marks incrementally from executed events, known observations and fee rates.
    ordered=sorted(b['events'],key=lambda e:e['i']);ptr=0;cash=b['opening'];inv=defaultdict(int);js={};count=0
    for mark in d['marks']:
        i=mark['i']
        while ptr<len(ordered) and ordered[ptr]['i']<=i:
            e=ordered[ptr];js[e['pid']]=e.get('j',js.get(e['pid']));sign=1 if e['side']=='BUY' else -1
            inv[e['pid']]+=sign*e['lots'];cash+=-e['premium']-e['fees'] if sign==1 else e['premium']-e['fees'];ptr+=1
        assert cash==mark['cash']
        for field,col in [('low',2),('close',3)]:
            value=cash
            for pid,n in inv.items():
                if not n:continue
                raw=t.q[i,js[pid],col]
                if np.isfinite(raw) and raw>0:
                    price=V.L4.E.down(float(raw)-V.L4.E.half(float(raw)))
                    value+=round(price*n*sp.lot*100)-fee(sp,price,n,False)
            assert value-b['opening']==mark[field],(t.day,i,field,value-b['opening'],mark[field])
        count+=1
    return event_count,count

def local_rules(t,d,c):
    sp=V.L4.spec_of(t);checks=0
    for g in d['groups']:
        p=g['positions'][0];i=p['decision_i'];side=g['d']
        if c.family!=0:assert p['entry_i']>i
        if c.family==246:
            m=t.minute_tape24 if C.native(t) else t
            k=int(np.searchsorted(m.minute,t.minute[i]-1/60+1e-7)-1) if C.native(t) else i
            if c.control not in ('OLD_STATE',) and c.x['policy']=='CURRENT_MATCH':
                assert side*(m.close[k]-m.close[k-10])>0 and side*(m.f[k,3]-m.f[k-10,3])>0;checks+=1
        if c.family==251 and C.native(t):
            v=D.feature_view(t,c.x['age']);assert v.xage24[i]<=c.x['age']
            if c.x['info']=='INDEX_FUTURES':assert v.fage24[i]<=c.x['age']
            checks+=1
        for event in g['mechanisms']:
            if event['kind']=='STRESS_SIZE24':
                assert 0<=event['allowed']<=event['requested']
                q=event['allowed']
                buys=[e for e in d['bank']['events'] if e['side']=='BUY' and e['gid']==g['id'] and e['decision_i']==event['i']]
                if buys:assert sum(e['lots'] for e in buys)<=q
                assert side*event['beta']>0;checks+=1
            if event['kind']=='FAILURE24':
                cfg=F.settings(c).get('failure24');assert cfg and c.control!='OFF'
                if c.control!='TIME':assert event['core_net']<=-.25*g['R']+.011
                assert C.seconds(t,event['i'])-event['since'] >= (0 if c.control=='INSTANT' else cfg['confirm']);checks+=1
        if c.family in (255,260) and g.get('stream22')=='N':
            assert len(g['positions'])==1
            for e in d['bank']['events']:
                if e['gid']==g['id'] and e['side']=='BUY' and t.minute[e['decision_i']]<870 and c.control!='UNRESERVED':
                    intent=next(z for z in d['trace'] if z['event']=='BUY_INTENT' and z['gid']==g['id'])
                    assert intent['reservation']<=max(0,d['bank']['budget']-250000);checks+=1
    assert len(d['groups'])<=F.settings(c).get('campaign_limit24',2)
    assert sum(e['event']=='BUY_INTENT' for e in d['trace'])<=6
    return checks

def wallet(tapes,w,c,protected):
    K=V.P22.K;s=F.settings(c)
    if protected:s=dict(s,risk21=dict(kind='PROTECTED',F0=22000,ratchet=.25))
    state=K.new_state();P=peak=swept=dd=0.;carry=False;events=marks=rules=0
    for row in w['days']:
        t=tapes[row['und']+row['day']];d=row['result'];cash=round(30000+P-swept,2)
        budget,_=K.allowance(s,round(cash*100),peak-P,state)
        if carry:budget=0
        assert d['bank']['opening']==round(cash*100) and d['bank']['budget']==budget
        e,m=finance(t,d);events+=e;marks+=m;rules+=local_rules(t,d,c)
        dd=max(dd,peak-P-min(0,d['marked_worst']));P=round(P+d['net'],2);peak=max(peak,P)
        swept=max(swept,math.floor(max(round(P*100),0)*s['sweep'])/100)
        assert row['P']==P and row['W']==swept
        carry=carry or d['unresolved']>0
    assert w['P']==P and w['swept']==swept and w['wallet']==round(30000+P-swept,2) and w['liq_dd']==round(dd,2)
    return events,marks,rules

def get_book(parts):
    if parts[1]=='MINUTE':return Q.load()[parts[2]]
    if parts[1]=='SECOND_DEV':return [D.load_native('NIFTY','2026-11-17')]
    if parts[1]=='SECOND_COMBINED':return [D.load_native('NIFTY','2026-11-17'),D.load_native('SENSEX','2026-11-19',allow_reserved=True),D.load_native('NIFTY','2026-11-23',allow_reserved=True)]
    return [D.load_native(parts[2],parts[3],allow_reserved=True)]

def fresh(key):
    code=(f"import sys,json,hashlib;sys.path.insert(0,r'{Q.HERE}');import run24 as Q,families24 as F,verify24 as VF;"
          f"key={key!r};p=key.split('|');c={{c.id:c for c in F.registry()}}[p[0]];"
          "a=Q.clean(Q.score_one(VF.get_book(p),c,protected=p[-1]=='PROTECTED'));"
          "print(hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest())")
    p=subprocess.run([sys.executable,'-B','-c',code],cwd=HERE,capture_output=True,text=True)
    assert p.returncode==0,p.stderr[-2500:]
    return p.stdout.strip().splitlines()[-1]

def main():
    Q.verify_freeze();idx=Q.read(HERE/'ledger-index24.json');reg={c.id:c for c in F.registry()}
    count=events=marks=rules=0;t0=time.time();seen=set()
    for key,v in idx.items():
        if v['file'] in seen:continue
        seen.add(v['file']);assert Q.sha(Q.CACHE/v['file'])==v['sha256'];a=Q.read(Q.CACHE/v['file'])
        p=key.split('|');c=reg[p[0]];book=get_book(p);ts={t.und+t.day:t for t in book}
        for scenario,ds in a['days'].items():assert V.P18.metric(ds)==a['metrics'][scenario]
        for ds in list(a['days'].values())+[a[x] for x in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')]:
            for d in ds:
                t=ts[d['und']+d['day']];e,m=finance(t,d);events+=e;marks+=m;rules+=local_rules(t,d,c)
        for w in a['wallet'].values():
            e,m,r=wallet(ts,w,c,p[-1]=='PROTECTED');events+=e;marks+=m;rules+=r
        count+=1
        if count%100==0:print('verified',count,'seconds',round(time.time()-t0),flush=True)
    # Fixed first/middle/last cell per family on the known development session; no winner selection.
    sample=[]
    for f in F.AXES:
        ids=[c.id for c in reg.values() if c.family==f and c.kind=='CELL']
        for j in (0,len(ids)//2,len(ids)-1):
            k=ids[j]+'|SECOND_DEV|NIFTY|LEGACY'
            if k in idx:sample.append(k)
    sample += [k for k in idx if '|RESERVED_ONCE|' in k and k.startswith(F.find(247,F.CENTRAL[247])+'|')]
    reruns=[]
    for key in sorted(set(sample)):
        a=Q.read(Q.CACHE/idx[key]['file']);h=hashlib.sha256(json.dumps(a,sort_keys=True).encode()).hexdigest()
        assert fresh(key)==h,key;reruns.append(key);print('fresh identical',key,flush=True)
    out=dict(status='PASS',files=count,indexed=len(idx),fee_events=events,marks=marks,local_predicate_checks=rules,
             fresh_process_reruns=reruns,seconds=round(time.time()-t0),
             limits='Separate financial reconstruction; selected local rule predicates and causal prefix tests. Not a separately coded full exchange/order-queue simulator.')
    Q.atomic(Q.HERE/'verification24.json',out);print('VERIFIED',count,flush=True)

HERE=Q.HERE
if __name__=='__main__':main()
