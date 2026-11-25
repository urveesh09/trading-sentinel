"""Every ledger checked by separately written paise finance/mark/controller code."""
from collections import Counter
import subprocess,sys
import numpy as np
import run33 as R
from verify32 import records


def main():
    R.verify_freeze();ix=R.V.read(R.HERE/'ledger-index33.json');n=Counter();fits=[]
    minute=None;native={};parity=[]
    parent=R.V.read(R.P32/'ledger-index32.json')
    for key,item in ix.items():
        cid,lane,u,ctl=key.split('|');c=R.REG[cid];p=R.CACHE/item['file'];assert R.V.sha(p)==item['sha256'];z=R.V.read(p)
        if lane=='MINUTE' and minute is None:minute={(t.und,t.day):t for u,b in R.Q.minute_books().items() if u in ('NIFTY','SENSEX') for t in b}
        if cid not in R.OWN and key in parent:
            old=R.V.read(R.Q.CACHE/parent[key]['file']);assert z==old,(key,'reference');parity.append(key)
        for arm,d in records(z):
            tk=d['und'],d['day']
            if lane=='SECOND':
                if tk not in native:native[tk]=R.Q.DATA.load(*tk)
                t=native[tk];ev,marks=R.V24.finance(t,d)
            else:
                t=minute[tk];ev=R.V29.finance(t,d);_,marks=R.V29.VF.finance(t,d)
            n['days']+=1;n['fee_events']+=ev;n['marks']+=marks
            s=R.native_settings(c) if lane=='SECOND' else R.settings(c);pm=R.S.planmap(t,R.mapped(c),s)
            for g in d['groups']:
                a=g['positions'][0];assert a['decision_i'] in pm and pm[a['decision_i']]['d']==g['d'];n['plan_checks']+=1
                for e in d['bank']['events']:
                    if e['side']=='BUY' and e['pid']==a['pid']:
                        cap=s.get('limit26',{}).get('cap',pm[a['decision_i']]['r'].chase)
                        limit=R.V.L4.E.down(R.V.L4.ask_of(float(t.q[a['decision_i'],a['j'],3]))*(1+min(cap,.01) if lane=='SECOND' else 1+cap))
                        assert e['price']<=limit+1e-8;n['limit_checks']+=1
                if c.id in R.OWN and c.family in (339,342):
                    i,j=a['decision_i'],a['j'];W=c.x['window'] if c.family==339 else 10;decay=c.x['decay'] if c.family==339 else 'MIN_NEGATIVE'
                    pred=R.response(t,i,j,W,decay)
                    if pred is None:continue
                    m=t.minute_tape24 if lane=='SECOND' else t;k=R.Q.DATA.minute_index(t,i) if lane=='SECOND' else i
                    dx=np.diff(m.close[k-W-1:k]);dp=np.diff(m.q[k-W-1:k,j,3]);ok=np.isfinite(dx)&np.isfinite(dp);dx,dp=dx[ok],dp[ok]
                    b=float(np.linalg.lstsq(dx[:,None],dp,rcond=None)[0][0]);sg=float(np.std(dx,ddof=1));v=np.clip((t.close[i]-m.close[k-3])/3,-3*sg,3*sg)
                    zz=2*(b*v+(0 if decay=='ZERO' else min(0,float(np.median(dp-b*dx)))))
                    assert abs(pred-zz)<1e-7;fits.append((cid,tk,i,j))
            assert d['bank']['budget']<=1000000
        s=R.native_settings(c) if lane=='SECOND' else R.settings(c)
        if ctl=='LEGACY':s['risk21']=None;s.get('r29',{}).pop('risk29',None)
        for w in z['wallet'].values():n['wallet_days']+=R.V29.wallet(w,s);n['wallet_paths']+=1
        n['files']+=1
        if n['files']%20==0:print('rebuilt',n['files'],flush=True)
    fresh=[]
    for f in range(339,344):
        cs=[c for c in R.OWN.values() if c.family==f]
        for c in (cs[0],cs[-1]):
            for u in ('NIFTY','SENSEX'):
                lane='MINUTE' if f in (339,343) else 'SECOND';key='|'.join((c.id,lane,u,'PRIMARY'));z=R.V.read(R.CACHE/ix[key]['file'])
                d=next((d for d in z['days']['adverse'] if d['groups']),z['days']['adverse'][0])
                subprocess.run([sys.executable,'-B',__file__,'one',c.id,lane,u,d['day']],check=True,capture_output=True,text=True)
                fresh.append(dict(config=c.id,lane=lane,index=u,day=d['day']))
    R.V.atomic(R.HERE/'verification33.json',dict(status='PASS',**n,full_reference_parity=parity,fit_checks=len(fits),fresh_process=fresh,
        limits='Independent finance/marks/wallet and least-squares arithmetic. Policy code/old data helpers reused;not independently established exchange fills.'))
    print('VERIFY33 PASS',dict(n),'fits',len(fits))


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,lane,u,date=sys.argv[2:];ix=R.V.read(R.HERE/'ledger-index33.json');z=R.V.read(R.CACHE/ix['|'.join((cid,lane,u,'PRIMARY'))]['file'])
        t=R.Q.DATA.load(u,date) if lane=='SECOND' else next(t for t in R.Q.minute_books()[u] if t.day==date)
        original=next(d for d in z['days']['adverse'] if d['day']==date);assert R.V.clean(R.day(t,R.REG[cid]))==R.V.clean(original)
    else:main()
