"""Corrected separately frozen Nov17 intention-level quote check; never claims exchange fills."""
from pathlib import Path
import hashlib,json,sys,time,unittest
import numpy as np
import run24 as Q
import data24 as D
import signals24 as S
import clock24 as C

HERE=Q.HERE
LAB=HERE.parent/'2026-11-18-expiry-en41'
sys.path.insert(0,str(LAB))
import tr01 as T
DAY='2026-11-17'
SOURCES=['DEPTH_PLAN24.md','DEPTH_ERRATA24.md','depth24.py','depth24b.py']

def walk(px,qty,lots,lot=65,limit=float('inf')):
    """Independent whole-lot walk; never infer quantity from a print or price alone."""
    levels=[(float(p),int(q)) for p,q in zip(px,qty) if np.isfinite(p) and p>0 and q>0 and p<=limit]
    n=min(int(lots),sum(q for _,q in levels)//lot)
    left=n*lot;cost=0.
    for p,q in levels:
        z=min(left,q);cost+=z*p;left-=z
        if not left:break
    return n,(cost/(n*lot) if n else None)

def snapshot(a,at,arrival):
    assert at==arrival,'All styles use their own actual arrival'
    recv=T.ist_seconds(a['recv']);first=int(np.searchsorted(recv,arrival,side='left'))
    for k in range(first,len(recv)):
        if recv[k]>arrival+2:break
        exch=(int(a['exch'][k])+19800)%86400
        if 0<=recv[k]-exch<=2:return k,'FRESH'
    return None,'NO_FRESH_PACKET_WITHIN_2S'

def cache_path():
    paths=list((LAB/'_local').glob('tr01-2026-11-17-*.npz'))
    assert len(paths)==1,'Require audited cache identity,never pick the latest'
    return paths[0]

class Mechanics(unittest.TestCase):
    def test_tiny_depth(self):self.assertEqual(walk([10],[1],1),(0,None))
    def test_lot_rounding(self):self.assertEqual(walk([10,11],[30,100],2),(2,1400/130))
    def test_limit(self):self.assertEqual(walk([10,12],[65,100],2,limit=11),(1,10.))
    def test_no_future_quote(self):
        # Receipts13:00:00 and13:00:03; an order arriving13:00:01 may wait up to2s.
        sec=46800;epoch=1794873600
        a={'recv':np.array([(epoch+sec-19800)*10**9,(epoch+sec+3-19800)*10**9]),
           'exch':np.array([epoch+sec-19800,epoch+sec+3-19800])}
        self.assertEqual(snapshot(a,sec+1,sec+1)[1],'FRESH')
        self.assertEqual(snapshot(a,sec+3,sec+3)[1],'FRESH')
        self.assertEqual(snapshot(a,sec+6,sec+6)[1],'NO_FRESH_PACKET_WITHIN_2S')

def tests():
    r=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    Q.atomic(HERE/'depthb-test24.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun))
    assert r.wasSuccessful()

def freeze():
    Q.verify_freeze();assert Q.read(HERE/'depthb-test24.json')['status']=='PASS'
    assert not (HERE/'depthb-freeze24.json').exists()
    binding=T.verify() # Hash every original chunk against the recorder manifest.
    old=Q.read(LAB/'freeze5b.json')
    for day in T.DAYS:
        for k in ('manifest_sha256','instruments_sha256','events_sha256'):
            assert binding[day][k]==old['export'][day][k],(day,k)
    prior=Q.read(HERE.parent/'2026-11-18-expiry-review-en56/packet-verification.json')
    assert prior,'Independent raw/cache audit is required;cache is not an unaudited source'
    Q.atomic(HERE/'depthb-freeze24.json',dict(source={n:Q.source_sha(HERE/n) for n in SOURCES},
        test=Q.sha(HERE/'depthb-test24.json'),parent=Q.sha(HERE/'freeze24.json'),
        decoder=Q.sha(LAB/'tr01.py'),cache=str(cache_path().resolve()),cache_sha=Q.sha(cache_path()),
        export=binding,prior_independent_audit=Q.sha(HERE.parent/'2026-11-18-expiry-review-en56/packet-verification.json'),
        context='One already studied expiry;intention-level bounded execution,not strategy P&L.'))
    print('DEPTH FROZEN,raw manifest verified',flush=True)

def verify():
    f=Q.read(HERE/'depthb-freeze24.json')
    for n,h in f['source'].items():assert Q.source_sha(HERE/n)==h
    assert Q.sha(cache_path())==f['cache_sha'] and Q.sha(HERE/'freeze24.json')==f['parent']
    assert Q.sha(LAB/'tr01.py')==f['decoder']
    assert Q.sha(HERE/'depthb-test24.json')==f['test']

def run():
    verify();assert not Q.git('status','--porcelain','--',*[str(HERE/n) for n in SOURCES+['depthb-freeze24.json','depthb-test24.json']])
    assert not (HERE/'depthb-started24.json').exists()
    Q.atomic(HERE/'depthb-started24.json',dict(head=Q.git('rev-parse','HEAD'),utc=time.time()))
    Q.load();t=D.load_native('NIFTY',DAY);sp=Q.V.L4.spec_of(t)
    ins=T.instruments(DAY);mapping={(float(r['strike']),r['type']):r for r in ins
           if r['underlying']=='NIFTY' and r['expiry']==DAY and r['type'] in ('CE','PE')}
    out=[];reads={};verified=0
    with np.load(cache_path(),allow_pickle=False) as z:
        for poll in (1,5,10,30):
            events=S.trend(t,W=10,age=300,poll=poll)[0]
            for i,e in events.items():
                p=S.make(t,i,e['d'],'DEPTH24');base=dict(poll=poll,i=i,decision=C.seconds(t,i))
                pick=D.original_pick(t,i,p,2500,30000) if p is not None else None
                if pick is None:out.append(dict(base,status='NO_CONTRACT'));continue
                j=int(pick['j']);kind='CE' if int(t.kinds[j])==1 else 'PE'
                instrument=mapping.get((float(t.strikes[j]),kind))
                if instrument is None:out.append(dict(base,status='NOT_RECORDED',strike=float(t.strikes[j]),kind=kind));continue
                assert instrument['lot_size']==sp.lot
                tok=instrument['token'];prefix=str(tok)+'_'
                if prefix+'recv' not in z:out.append(dict(base,status='NO_PACKETS',token=tok));continue
                if tok not in reads:reads[tok]={k:z[prefix+k] for k in ('recv','exch','bp','bq','ap','aq')}
                a=reads[tok];limit=float(pick['limit']);want=3
                # Maximum affordable whole lots at the immutable limit,including inherited reserve fees.
                import risk17 as R
                want=R.fit(sp,limit,250000,3000000,want)
                for style,wait in [('MARKET',0),('NO_PASSIVE_ACK1',6),('NO_PASSIVE_ACK5',10)]:
                    arrival=base['decision']+1+wait;k,reason=snapshot(a,arrival,arrival)
                    row=dict(base,style=style,arrival=arrival,read_bound=arrival+2,token=tok,j=j,limit=limit,requested=want,status=reason)
                    if k is not None:
                        n,px=walk(a['ap'][k],a['aq'][k],want,sp.lot,limit)
                        one,opx=walk(a['ap'][k],a['aq'][k],1,sp.lot,limit)
                        assert arrival<=float(T.ist_seconds(a['recv'][k]))<=arrival+2
                        row.update(packet=k,lots=n,average=px,one_lot=one,one_average=opx,
                                   received=float(T.ist_seconds(a['recv'][k])),asks=a['ap'][k].tolist(),quantity=a['aq'][k].tolist())
                        # Independent expansion by individual shares,not the production walk.
                        individual=[float(v) for v,q in zip(a['ap'][k],a['aq'][k]) if np.isfinite(v) and 0<v<=limit for _ in range(int(q))]
                        assert n==min(want,len(individual)//sp.lot)
                        if n:assert abs(px-sum(individual[:n*sp.lot])/(n*sp.lot))<1e-9
                        verified+=1
                    out.append(row)
    Q.atomic(HERE/'depthb-results24.json',dict(status='PASS',intent_observations=out,walks_rebuilt=verified,
        qualified=False,financial_comparison='UNAVAILABLE:passive queue and cancellation acknowledgements not observed',
        limitations='Same intents can overlap;no portfolio or actual-fill P&L. First eligible packet must be received after arrival.'))
    verify();print('DEPTH COMPLETE',len(out),'observations',verified,'depth walks',flush=True)

if __name__=='__main__':{'test':tests,'freeze':freeze,'run':run}[sys.argv[1]]()
