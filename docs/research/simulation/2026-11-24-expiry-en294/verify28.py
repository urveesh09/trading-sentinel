"""Independent integer money/mark reconstruction and fresh-process checks, including corrected family."""
import sys,time,subprocess
import numpy as np
import run28 as Q
import families28 as F
import verify27c as VC
V=VC.OLD
def verify():
    Q.verify_freeze();ix=Q.read(Q.HERE/'ledger-index28.json');books=Q.load();ts={(t.und,t.day):t for u in ('NIFTY','SENSEX') for t in books[u]};events=marks=days=0;fresh=[]
    for key,item in ix.items():
        p=Q.CACHE/item['file'];assert Q.sha(p)==item['sha256'];r=Q.read(p);c=Q.REG[key.split('|')[0]]
        for ds in list(r['days'].values())+[r[n] for n in ('entry_plus1','sell_plus1','initial_plus1','add_plus1')]:
            for d in ds:
                t=ts[d['und'],d['day']];events+=V.finance(t,d);_,m=V.VF.finance(t,d);marks+=m;days+=1
                if c.family==294:
                    for g in d['groups']:
                        p0=g['positions'][0];j=p0['j'];i=p0['decision_i'];raw=float(t.q[i,j,3]);L4=Q.V.V27.L4
                        anchor=L4.ask_of(raw) if c.x['anchor']=='ASK' else L4.E.up(raw+2*L4.E.half(raw)+max(.05,.01*raw))
                        assert p0['entry']<=L4.E.down(anchor*(1+c.x['chase']))+1e-8
        for w in r['wallet'].values():
            assert abs(w['wallet']+w['swept']-30000-w['P'])<=.021
            for wd in w['days']:
                t=ts[wd['und'],wd['day']];events+=V.finance(t,wd['result']);_,m=V.VF.finance(t,wd['result']);marks+=m;days+=1
    for c in [F.central(n) for n in range(294,299)]+[next(c for c in Q.REG.values() if c.family==292 and not c.control)]:
        k=c.id+'|MINUTE|NIFTY|LEGACY';r=Q.read(Q.CACHE/ix[k]['file']);d=next((d for d in r['days']['adverse'] if d['groups']),r['days']['adverse'][0])
        subprocess.run([sys.executable,'-B',__file__,'one',c.id,d['und'],d['day']],check=True,capture_output=True,text=True)
        fresh.append(dict(config=c.id,day=d['day'],exact=True,fresh_process=True))
    Q.atomic(Q.HERE/'verification28.json',dict(status='PASS',files=len(ix),fee_events=events,marks=marks,day_reconstructions=days,fresh_process=fresh,scope='Integer money/inventory/marks, reference parity, prefix/restart, anchor bound; not an independent complete second implementation of every signal.'))
    print('VERIFY28 PASS',len(ix),events,marks)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='one':
        cid,und,date=sys.argv[2:];t=next(t for t in Q.load()[und] if t.day==date);ix=Q.read(Q.HERE/'ledger-index28.json');r=Q.read(Q.CACHE/ix[cid+'|MINUTE|'+und+'|LEGACY']['file'])
        old=next(d for d in r['days']['adverse'] if d['day']==date);assert Q.clean(Q.day(t,Q.REG[cid]))==Q.clean(old);print('fresh PASS')
    else:verify()
