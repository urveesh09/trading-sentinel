"""Independent paise cash/fees/marks/controller rebuild and packet-depth fill audit."""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import subprocess,sys,math
import numpy as np
import run31 as Q
import verify29 as OLD
import verify30 as V30

def quoted(z):
    native,arrays,mapping=Q.QUOTE.inputs();t=native;stats=Counter();sp=Q.Q.V.L4.spec_of(t)
    stats['fee_events']+=OLD.finance(t,z)
    # Independently expand each consumed depth snapshot in execution order.
    debits=Counter()
    for f in z['quote31']['fills']:
        assert f['arrival']<=f['recv']<=f['arrival']+2 and f['recv']<=f['recognized'] and 0<=f['recv']-f['exch']<=2
        a=arrays[f['token']];k=f['packet'];price=a['ap'][k] if f['side']=='BUY' else a['bp'][k];qty=a['aq'][k] if f['side']=='BUY' else a['bq'][k]
        left=f['lots']*sp.lot;value=0
        for j,(px,n) in enumerate(zip(price,qty)):
            if not np.isfinite(px) or px<=0 or n<=0:continue
            key=f"{f['token']}:{k}:{f['side']}:{j}";take=min(left,max(0,int(n)-debits[key]));debits[key]+=take;left-=take;value+=take*px
            if left==0:break
        assert left==0 and abs(value/(f['lots']*sp.lot)-f['price'])<1e-8
        stats['packet_fills']+=1
    # Zero-valued bookkeeping keys may be present in the production walker.
    assert {k:v for k,v in debits.items() if v}=={k:v for k,v in z['quote31']['debits'].items() if v}
    positions={p['pid']:p for g in z['groups'] for p in g['positions']};inv=Counter();cash=z['bank']['opening'];events=iter(z['bank']['events']);current=next(events,None)
    for m in z['marks']:
        i=m['i']
        while current is not None and current['i']<=i:
            n=current['lots'];inv[current['pid']]+=n if current['side']=='BUY' else -n;cash=current['cash'];current=next(events,None)
        value=cash;now=float(t.seconds24[i])
        for pid,n in inv.items():
            if n<=0:continue
            p=positions[pid];tok=mapping.get(p['j'])
            if tok is None:continue
            a=arrays[tok];k=int(np.searchsorted(a['recv'],now,side='right')-1)
            if k<0 or not 0<=now-a['exch'][k]<=2:continue
            # One-lot executable-bid mark, explicitly the adapter's declared mark basis.
            left=sp.lot;v=0
            for px,q in zip(a['bp'][k],a['bq'][k]):
                if not np.isfinite(px) or px<=0 or q<=0:continue
                use=min(left,int(q));v+=use*px;left-=use
                if left==0:break
            if left:continue
            bid=v/sp.lot;fee=round(round(sp.order+bid*n*sp.lot*sp.sell_rate,2)*100)
            value+=round(bid*n*sp.lot*100)-fee
        assert m['cash']==cash and m['low']==value-z['bank']['opening'] and m['close']==m['low']
        stats['marks']+=1
    return dict(stats)

def exit_checks(t,d,c):
    cfg=Q.F.settings(c).get('r31',{});x=cfg.get('exit31');checks=0
    groups={g['id']:g for g in d['groups']}
    if not x:return 0
    for ev in d['trace']:
        if ev['event']!='EXIT_INTENT' or ev.get('reason') not in ('BANK_ALL29','HOLD_VALUE29'):continue
        i=ev['i'];g=groups[ev['gid']];a=g['positions'][0];j=a['j']
        if ev['reason']=='BANK_ALL29':
            W=x['W'];assert g['d']*(t.close[i]-t.close[i-W])<=0 and g['d']*(t.close[i-1]-t.close[i-1-W])<=0
            assert np.nanmax(t.q[a['entry_i']:i+1,j,1])>=2*a['entry']
        else:
            b=OLD.bid(t,i,j);fit=OLD.ols(t,i,j);assert b is not None and fit is not None
            beta,res,_=fit;sd=float(np.std(res,ddof=1));pred=2*(beta*(t.close[i]-t.close[i-3])/3+min(0,float(np.median(res))))
            qty=sum((e['lots'] if e['side']=='BUY' else -e['lots']) for e in d['bank']['events'] if e['i']<=i and e['gid']==g['id'])*Q.Q.V.L4.spec_of(t).lot
            sp=Q.Q.V.L4.spec_of(t);lb=(pred-x['u']*sd*math.sqrt(2))*qty-(Q.Q.V.L4.fee(sp,max(0,b+pred),qty,False)-Q.Q.V.L4.fee(sp,b,qty,False))
            assert lb<1e-6
        checks+=1
    return checks

def worker(job):
    k,item=job;p=Q.CACHE/item['file'];assert Q.Q.sha(p)==item['sha256'];r=Q.Q.read(p);cid,u=k.rsplit('|',1);c=Q.REG[cid];tot=Counter()
    if c.family==324:tot.update(quoted(r));tot['files']=1;return dict(tot)
    books=Q.Q.load();ts={(t.und,t.day):t for und in ('NIFTY','SENSEX') for t in books[und]};s=Q.F.settings(c)
    for arm,d in V30.records(r):
        t=ts[d['und'],d['day']];tot['fee_events']+=OLD.finance(t,d);_,n=OLD.VF.finance(t,d);tot['marks']+=n
        tot['depth_cells']+=OLD.depth(t,d);tot['days']+=1;tot['exit_predicates']+=exit_checks(t,d,c)
        pm=Q.F.planmap(t,c,s)
        for g in d['groups']:
            a=g['positions'][0];assert a['decision_i'] in pm and pm[a['decision_i']]['d']==g['d'];tot['plan_checks']+=1
    for w in r['wallet'].values():tot['wallet_days']+=OLD.wallet(w,s);tot['wallet_paths']+=1
    tot['files']=1;return dict(tot)

def main(workers=4):
    Q.verify_freeze();ix=Q.Q.read(Q.HERE/'ledger-index31.json');total=Counter()
    with ProcessPoolExecutor(workers) as p:
        for n,r in enumerate(p.map(worker,ix.items()),1):
            total.update(r)
            if n%20==0:print('rebuilt',n,flush=True)
    fresh=[]
    for family in range(325,329):
        cs=[c for c in Q.REG.values() if c.family==family and c.kind=='CELL']
        for c in (cs[0],cs[-1]):
            for u in ('NIFTY','SENSEX'):
                r=Q.Q.read(Q.CACHE/ix[Q.key(c.id,u)]['file']);d=next((d for d in r['days']['adverse'] if d['groups']),r['days']['adverse'][0])
                subprocess.run([sys.executable,'-B',__file__,'one',c.id,u,d['day']],check=True,capture_output=True,text=True);fresh.append(dict(config=c.id,underlying=u,day=d['day']))
    Q.Q.atomic(Q.HERE/'verification31.json',dict(status='PASS',**total,fresh_process=fresh,
        scope='Separate old integer fee/inventory/marks/controller checker; independently expanded packet fills and one-lot executable-bid marks; necessary exit predicates. Full new exit state machine still additionally covered by center parity and restart tests.'))
    print('VERIFY31 PASS',dict(total))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,u,date=sys.argv[2:];c=Q.REG[cid];ix=Q.Q.read(Q.HERE/'ledger-index31.json');r=Q.Q.read(Q.CACHE/ix[Q.key(cid,u)]['file'])
        t=next(t for t in Q.Q.load()[u] if t.day==date);old=next(d for d in r['days']['adverse'] if d['day']==date)
        assert Q.Q.clean(Q.day(t,c))==Q.Q.clean(old)
    else:main(int(sys.argv[1]) if len(sys.argv)>1 else 4)
