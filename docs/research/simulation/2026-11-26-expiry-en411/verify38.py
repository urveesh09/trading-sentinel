"""Separate arithmetic, fill-proxy and rule-trace reconstruction; no hook reuse."""
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import gzip
import json
import math
import sys
import zipfile

import numpy as np
import round38 as Q
import run38 as Run


def half(p):return .025 if p<10 else .05 if p<50 else .1 if p<100 else .525
def up(p):return round(math.ceil(round(p/.05,6))*.05,2)
def down(p):return round(math.floor(round(p/.05,6))*.05,2)
def charge(s,p,n,buy):return round(round(s.order+p*n*s.lot*(s.buy_rate if buy else s.sell_rate),2)*100)


def held(t,row,i,gid):
    s=Q.R.L4.spec_of(t);cash=0;qty=Counter();js={}
    for e in row['orders']:
        if e['gid']!=gid or e['i']>i:continue
        buy=e['side']=='BUY'
        qty[e['pid']]+=e['lots'] if buy else -e['lots'];js[e['pid']]=e['j']
        cash+=(-e['premium'] if buy else e['premium'])-e['fees']
    for pid,n in qty.items():
        if not n:continue
        raw=t.q[i,js[pid],3]
        if not np.isfinite(raw):return None
        price=down(raw-half(raw))
        cash+=round(price*n*s.lot*100)-charge(s,price,n,False)
    return round(cash/100,2)


def joint(t,i,d,w):
    return bool(i>=w and t.minute[i]-t.minute[i-w]==w and
                np.isfinite([t.close[i],t.close[i-w],t.f[i,3],t.f[i-w,3]]).all() and
                d*(t.close[i]-t.close[i-w])>0 and d*(t.f[i,3]-t.f[i-w,3])>0)


def verify_day(t,row,arm):
    s=Q.R.L4.spec_of(t);cash=row['opening'];inv=Counter();entries={};used=Counter();commit=fixed=escrow=0
    counts=Counter()
    for e in row['orders']:
        i,j,n,p=e['i'],e['j'],e['lots'],e['price'];buy=e['side']=='BUY'
        assert i>e['decision_i'] and n>0 and n==int(n) and p>0
        assert e['contract']==t.symbols[j]
        raw=t.q[i,j]
        assert np.isfinite(raw).all()
        used[i,j]+=n
        assert used[i,j]<=int(raw[4]*(.05 if arm=='participation_05' else .2))//s.lot
        base=float(raw[1 if buy else 2] if arm=='catastrophe' else raw[0])
        slip=half(base)*(1 if arm=='ordinary' else 2)
        if arm not in ('ordinary','catastrophe'):slip+=max(.05,base*.01)
        expected=up(base+slip) if buy else down(base-slip)
        if arm=='spread_plus_half':expected=up(expected+half(raw[0])) if buy else down(expected-half(raw[0]))
        assert abs(expected-p)<1e-6,(arm,t.day,expected,p)
        fee=charge(s,p,n,buy);premium=round(p*n*s.lot*100)
        assert (fee,premium)==(e['fees'],e['premium'])
        if buy:
            assert e['pid'] not in entries
            inv[e['pid']]+=n;entries[e['pid']]=e
            cash-=premium+fee;commit+=premium+fee;escrow+=n*(round(s.order*100)+1)
        else:
            assert inv[e['pid']]>=n
            inv[e['pid']]-=n;cash+=premium-fee;fixed+=round(s.order*100);escrow-=n*(round(s.order*100)+1)
        assert cash==e['cash'] and cash>=0
        assert 0<=commit+fixed+escrow<=row['commitment']<=row['budget']<=1000000
        counts['orders']+=1
    assert cash==row['cash'] and cash-row['opening']==round(row['net']*100)
    assert sum(n>0 for n in inv.values())==row['unresolved']
    assert abs(sum(n*entries[pid]['price']*s.lot for pid,n in inv.items())-row['writeoff'])<.011
    # Full-premium-zero bound: past cash receipts do not create new daily risk authority.
    assert row['net']>=-row['budget']/100-.001
    for e in row['trace']:
        tag=e['event'];i=e['i']
        if tag=='DAMAGE_CHECK38':
            k=e['origin'];d=e['side']
            reversal=bool(np.isfinite([t.close[z] for z in (k,i-1,i)]+[t.f[z,3] for z in (k,i-1,i)]).all() and
                          all(d*(t.close[z]-t.close[k])<0 and d*(t.f[z,3]-t.f[k,3])<0 for z in (i-1,i)))
            assert e['reversal']==reversal and e['opposing']==joint(t,i,-d,3)
            assert abs(held(t,row,i,e['gid'])-e['net'])<.011
            assert e['hit']==(reversal and joint(t,i,-d,3) and e['net']<=-e['debt']*e['R'])
        elif tag=='EXTEND_CHECK38':
            er=[]
            if i>=3 and t.minute[i]-t.minute[i-3]==3:
                for v in (t.close[i-3:i+1],t.f[i-3:i+1,3]):
                    if not np.isfinite(v).all():er=[];break
                    den=abs(np.diff(v)).sum();er.append(abs(v[-1]-v[0])/den if den else 0.)
            calc=min(er) if len(er)==2 else None
            assert calc==e['er']
            if e['net'] is not None:assert abs(held(t,row,i,e['gid'])-e['net'])<.011
            assert e['permit']==bool(e['net'] is not None and e['net']>.25*e['R'] and calc is not None and calc>=e['threshold'] and joint(t,i,e['side'],3))
        elif tag=='TAIL_BANK38':
            assert e['lots']>=2 and e['net']>=e['gain']*e['R']
            assert abs(held(t,row,i,e['gid'])-e['net'])<.011
            assert e['floor']==.25*e['net'] and 0<e['deadline']-t.minute[i]<=8
        elif tag=='AGE_CHECK38':
            k=e['origin'];d=e['side'];s0=e['sigma'];xo=float(t.x[i,0]);fo=float(t.f[i,0])
            assert e['age']==t.minute[i]-t.minute[k] and e['x_open']==xo and e['f_open']==fo
            assert e['drop']==(e['age']>e['max_age'] or e['damage'])
            assert s0 is None or s0>0
        elif tag=='LOCK_CHECK38':
            permit=e['side']!=e['lock_side'] or t.minute[i]>=e['lock_until'] or np.isfinite(t.close[i]) and e['lock_side']*t.close[i]>e['lock_level']
            assert e['permit']==bool(permit)
        counts['rule_'+tag]+=1
    return counts


def wallet(rows,stats):
    total=peak=swept=worst=0.;carry=False
    for row in rows:
        assert row['opening']==round((30000+total-swept)*100)
        if carry:assert row['budget']==0
        assert row['budget']<=min(1000000,row['opening']//3)
        worst=max(worst,peak-total-min(0,row['marked_worst']))
        total=round(total+row['net'],2);peak=max(peak,total)
        swept=max(swept,math.floor(max(0,total)*50+1e-8)/100)
        carry=carry or bool(row['unresolved'])
    assert (round(total,2),round(swept,2),round(30000+total-swept,2),round(worst,2))==(stats['net'],stats['vault'],stats['cash'],stats['marked_drawdown'])


def rerun_one(args):
    cid,u,arm=args;book=Q.Run.books()[u];stored=Run.read_case(cid,u)
    reference=Run.read_case('B',u)['independent'] if cid!='B' else None
    c=Q.REG[cid]
    selection=Run.select_prior(c,u,book)[0] if c.family==420 and c.x['profile'].startswith('PRIOR') else None
    rows,_=Q.simulate(book,c,arm,reference=reference,selections=selection)
    assert Q.clean(rows)==stored['independent'][arm],args
    return args


def main(workers):
    Run.guard();index=Q.read(Q.HERE/'ledger-index.json')
    books={u:{t.day:t for t in b} for u,b in Q.Run.books().items()};counts=Counter()
    for key,item in index.items():
        path=Q.LOCAL/'ledgers'/item['file'];assert Q.sha(path)==item['sha256']
        z=Q.read(path);u=z['underlying']
        for arm,rows in z['independent'].items():
            assert [d['day'] for d in rows]==list(books[u])
            for d in rows:counts.update(verify_day(books[u][d['day']],d,arm));counts['days']+=1
            assert Q.metrics(rows)==item['summary'][arm]['independent']
        for arm,ctls in z['wallets'].items():
            for ctl,rows in ctls.items():
                for d in rows:counts.update(verify_day(books[u][d['day']],d,arm));counts['wallet_days']+=1
                wallet(rows,item['summary'][arm]['wallets'][ctl]);counts['wallets']+=1
        for n,e in enumerate(z['selection']):
            assert e['prior_end'] is None or e['prior_end']<e['day']
            assert e['chosen']=='B' or e['changed_dates']>=4
        counts['ledgers']+=1
    jobs=[('B','NIFTY','ordinary')]+[(f'EN{f}:0001','NIFTY','adverse') for f in range(411,421)]+[
        ('EN420:0003','NIFTY','initial_plus1'),('EN420:0004','SENSEX','ordinary'),('EN416:0004','NIFTY','catastrophe')]
    with ProcessPoolExecutor(max_workers=workers,max_tasks_per_child=1) as pool:
        reruns=list(pool.map(rerun_one,jobs,chunksize=1))
    dest=Q.LOCAL/'round38-ledgers.zip';assert not dest.exists()
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_STORED) as archive:
        for item in index.values():archive.write(Q.LOCAL/'ledgers'/item['file'],item['file'])
    with zipfile.ZipFile(dest) as archive:
        for item in index.values():
            data=archive.read(item['file']);assert sha256(data).hexdigest()==item['sha256']
            restored=json.loads(gzip.decompress(data))
            assert restored['id']==item['id'] and restored['underlying']==item['underlying']
    Q.atomic(Q.HERE/'verification.json',dict(status='PASS',counts=counts,fresh_process_reruns=reruns,
        archive=dict(file=str(dest.relative_to(Q.HERE)),sha256=Q.sha(dest),members=len(index),restored_and_decoded=len(index)),
        scope='Separate financial, proxy-fill, capacity and recorded rule-condition reconstruction; fresh full-path reruns. Original B safety/feature calculations inherited, not independently reimplemented. No real depth or exchange-order evidence.'))
    print('Verification PASS',dict(counts),flush=True)


if __name__=='__main__':main(int(sys.argv[1]) if len(sys.argv)>1 else 3)
