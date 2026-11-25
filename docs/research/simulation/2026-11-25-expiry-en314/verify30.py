"""Rebuild every monetary event, mark and wallet, and independently recheck new entry timing."""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import json,subprocess,sys
import numpy as np
import run30 as Q
import families30 as F
import signals30 as S
import verify29 as OLD

def independent_level(t,W,a):
    out={};state=0;streak=0;side=0;below=0
    for i in range(21,t.n-1):
        if not 780<=t.minute[i]<=900:continue
        if any(abs(t.minute[i]-t.minute[i-n]-n)>1e-7 for n in (W,3,21)):streak=below=0;side=0;continue
        xx=t.close[i-W:i+1];rr=np.diff(t.close[i-21:i]);ff=t.f[i-3:i+1,3]
        if not (np.isfinite(xx).all() and np.isfinite(rr).all() and np.isfinite(ff).all()) or not np.mean(rr**2)>0:
            streak=below=0;side=0;continue
        den=sum(abs(np.diff(xx)))
        if den==0:streak=below=0;side=0;continue
        er=abs(xx[-1]-xx[0])/den;d=1 if xx[-1]>xx[0] else -1 if xx[-1]<xx[0] else 0
        if not d:streak=below=0;side=0;continue
        if state:
            below=below+1 if er<a-.15 else 0
            if below>=2 or d!=state:state=streak=side=0
        if state:continue
        good=er>=a and d*(ff[-1]-ff[0])>0
        streak=streak+1 if good and side==d else 1 if good else 0;side=d if good else 0
        if streak>=2:out[i]=d;state=d;streak=below=0
    return out

def verify_sources(books):
    """A second implementation covers EN314 and all fixed EN314 integration decisions.
    Other source generators receive complete causal perturbation tests, plus per-event predicate checks below.
    This boundary is explicit: no claim of an independent complete duplicate of all four state machines.
    """
    checks=0
    for u in ('NIFTY','SENSEX'):
        for t in books[u]:
            for W in (5,10,15):
                for a in (.45,.60):
                    x=dict(window_minutes=W,entry_ER=a)
                    assert independent_level(t,W,a)==S.level(t,x)[0],(u,t.day,W,a)
                    checks+=1
            for n in (315,316,317):
                cs=[c for c in Q.REG.values() if c.family==n and c.kind=='CELL']
                for c in cs:
                    ev,logs=S.events(t,n,c.x)
                    for i,d in ev.items():
                        assert 780<=t.minute[i]<=900 and i<t.n-1
                        if n==315:
                            x=t.close[i-10:i+1];den=np.abs(np.diff(x)).sum()
                            assert den>0 and abs(x[-1]-x[0])/den>=.45
                            assert d*(t.f[i,3]-t.f[i-3,3])>0
                        if n==317:
                            N=c.x['confirmation_bars']
                            for k in range(i-N+1,i+1):assert d*(t.f[k,3]-t.f[k-3,3])>0
                        checks+=1
    return checks

def records(r):
    for sc,ds in r['days'].items():
        for d in ds:yield sc,d
    for k in ('entry_plus1','sell_plus1','initial_plus1','add_plus1'):
        for d in r[k]:yield k,d
    for sc,w in dict(r['wallet'],**r.get('wallet29',{})).items():
        for row in w['days']:yield 'W|'+sc,row['result']

def verify_one(job):
    k,item=job;books=Q.load();ts={(t.und,t.day):t for u in ('NIFTY','SENSEX') for t in books[u]}
    p=Q.CACHE/item['file'];assert Q.sha(p)==item['sha256'];rec=Q.read(p);c=Q.REG[k.rsplit('|',1)[0]];s=F.settings(c);tot=Counter()
    for arm,d in records(rec):
        t=ts[d['und'],d['day']]
        tot['fee_events']+=OLD.finance(t,d);_,marks=OLD.VF.finance(t,d);tot['marks']+=marks
        tot['depth_cells']+=OLD.depth(t,d);tot['days']+=1
        # Verify actual filled entries belong to their regenerated, causal plan; side and decision match.
        pm=S.planmap(t,c,s)
        for g in d['groups']:
            p0=g['positions'][0];i=p0['decision_i'];assert i in pm and pm[i]['d']==g['d'],(k,t.day,i)
            tot['filled_plan_checks']+=1
        if c.family in (314,315,316,317) or s.get('r30',{}).get('standalone'):assert len(d['groups'])<=2
        if s.get('r30',{}).get('auxiliary') or c.family==320:
            spans=OLD.spans(t,d)
            for i in range(t.n):
                live=[z for z in spans if z[0]<=i<z[1]]
                assert len(live)<=2 and max(Counter(z[2] for z in live).values(),default=0)<=1
            tot['concurrent_days']+=1
        if c.family==320 and c.x['quota']=='FIXED_ALL_DAY':
            which={g['id']:g.get('stream22','P') for g in d['groups']};sp=Q.V.L4.spec_of(t);spend=Counter()
            for e in d['bank']['events']:
                if e['side']=='BUY':spend[which[e['gid']]]+=Q.V.R.reserve(sp,e['price'],e['lots'])
            assert max(spend.values(),default=0)<=500000
    for w in dict(rec['wallet'],**rec.get('wallet29',{})).values():tot['wallet_days']+=OLD.wallet(w,s);tot['wallet_paths']+=1
    tot['files']=1;return dict(tot)

def main(workers=4):
    Q.verify_freeze();ix=Q.read(Q.HERE/'ledger-index30.json');tot=Counter()
    with ProcessPoolExecutor(workers) as p:
        for n,r in enumerate(p.map(verify_one,ix.items()),1):
            tot.update(r)
            if n%25==0:print('rebuilt',n,flush=True)
    source_checks=verify_sources(Q.load());fresh=[]
    for family in list(range(314,318))+[319,320,321,322,323]:
        cs=[c for c in Q.REG.values() if c.family==family and c.kind=='CELL' and F.available(c)[0]]
        for c in (cs[0],cs[-1]):
            for und in ('NIFTY','SENSEX'):
                key=Q.keyname(c.id,und);r=Q.read(Q.CACHE/ix[key]['file'])
                d=next((d for d in r['days']['adverse'] if d['groups']),r['days']['adverse'][0])
                cmd=[sys.executable,'-B',__file__,'one',c.id,und,d['day']]
                subprocess.run(cmd,check=True,capture_output=True,text=True)
                fresh.append(dict(config=c.id,underlying=und,day=d['day'],exact=True))
    Q.atomic(Q.HERE/'verification30.json',dict(status='PASS',**tot,source_checks=source_checks,fresh_process=fresh,
        independent_scope='Frozen verify29 independent integer fee/inventory/mark/controller reconstruction rerun on every ledger; independently coded EN314 source; per-event EN315/317 predicates; all four sources causality tested. EN316 residual and complete other state machines are not independently duplicated.'))
    print('VERIFY30 PASS',dict(tot),'source checks',source_checks,flush=True)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,u,date=sys.argv[2:];ix=Q.read(Q.HERE/'ledger-index30.json');r=Q.read(Q.CACHE/ix[Q.keyname(cid,u)]['file']);c=Q.REG[cid]
        old=next(d for d in r['days']['adverse'] if d['day']==date);t=next(t for t in Q.load()[u] if t.day==date)
        assert Q.clean(Q.day(t,c))==Q.clean(old);print('fresh PASS')
    else:main(int(sys.argv[1]) if len(sys.argv)>1 else 4)
