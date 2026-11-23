"""Eight pre-registered parameter permutations; reuse unchanged18 lifecycle."""
from pathlib import Path
from dataclasses import asdict
from itertools import product
import hashlib,json,sys,time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-11-23-expiry-en186-corrected'))
import run18 as P
import evaluate18 as EV
import verify18 as V
F=P.F;read,atomic,sha,source_sha,clean,git=P.read,P.atomic,P.sha,P.source_sha,P.clean,P.git
CACHE=HERE/'_local/score19'

def registry():
    out=[]
    for n,(cap,gain,arm) in enumerate(product((5000,10000),(2.,4.),(.5,1.)),1):
        cid=f'EN196X:{n:04d}';x=dict(add_cap=cap,gain_fraction=gain,first_arm_R=arm)
        out.append(F.Config(cid,196,x,comparator=cid+':NO_ADD'))
        for label in ('NO_ADD','FIXED_ADD','SMALL_CAP'):
            out.append(F.Config(cid+':'+label,196,dict(x,add_cap=2500) if label=='SMALL_CAP' else dict(x),
                control='' if label=='SMALL_CAP' else label,kind='CONTROL'))
    assert len(out)==32;return out

def sources():return {**{'corrected18/'+k:p for k,p in P.sources().items()},'corrected18/freeze':P.HERE/'freeze18.json',**{n:HERE/n for n in ('PLAN19.md','run19.py','test19.py')}}

def prepare():
    import unittest,test19
    assert not (HERE/'score19-started.json').exists();P.verify_freeze()
    suite=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(test19));assert suite.wasSuccessful()
    f=dict(files={k:source_sha(p) for k,p in sources().items()},registry=[asdict(c) for c in registry()],
        effective={c.id:F.settings(c) for c in registry()},source18_freeze_sha=sha(P.HERE/'freeze18.json'),tests=suite.testsRun,
        main_financial_results_reviewed=False,reason='Structural whole-lot/gain cap and rigid per-add amount,not P&L feedback',
        extra_screen='Beat same settings SMALL_CAP independently and in wallet,without greater marked DD;primary18 screens also apply',
        joint_nomination_limit=2)
    assert not (HERE/'freeze19.json').exists();atomic(HERE/'freeze19.json',f);print('EXTRA8 FROZEN',suite.testsRun,flush=True)

def verify_freeze():
    P.verify_freeze();f=read(HERE/'freeze19.json')
    for k,p in sources().items():assert source_sha(p)==f['files'][k],k
    assert clean([asdict(c) for c in registry()])==f['registry']

class Records:
    def __init__(self,index):self.index=index
    def __iter__(self):return iter(self.index)
    def __len__(self):return len(self.index)
    def __getitem__(self,key):
        p=CACHE/self.index[key]['file'];assert sha(p)==self.index[key]['sha256'];return read(p)

def evaluate(records):
    checks,_=EV.evaluate(records,registry());passing=[]
    for c in registry():
        if c.kind!='CELL':continue
        for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
            key=c.id+'|'+u;a=records[key];b=records[c.id+':SMALL_CAP|'+u];pair=EV.pair(a['days']['adverse'],b['days']['adverse']);z=checks[key]
            z['checks']['small_cap']=pair['sum']>0 and a['wallet']['adverse']['P']>b['wallet']['adverse']['P'] and a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd']+.005
            z['passed']=all(z['checks'].values());z['small_cap_pair']=pair
            z['status']='DEVELOPMENT_PASS' if z['passed'] else 'INCONCLUSIVE' if not z['checks']['support'] else 'FAIL'
            if z['passed'] and u!='SENSEX_TRANSPORT':passing.append(key)
    passing.sort(key=lambda k:(-checks[k]['paired']['without_best'],records[k]['wallet']['adverse']['liq_dd'],k));nom=[];seen=set()
    for key in passing:
        path=tuple((d['day'],tuple(EV.sig(d).values())) for d in records[key]['days']['adverse'])
        if path in seen:continue
        seen.add(path);nom.append(key)
        if len(nom)==2:break
    return checks,nom

def score():
    verify_freeze();assert not git('status','--porcelain','--',str(HERE/'run19.py'),str(HERE/'test19.py'),str(HERE/'PLAN19.md'),str(HERE/'freeze19.json'))
    CACHE.mkdir(parents=True,exist_ok=True)
    if not (HERE/'score19-started.json').exists():atomic(HERE/'score19-started.json',dict(head=git('rev-parse','HEAD'),utc=time.time()))
    statefile=CACHE/'state.json';s=read(statefile) if statefile.exists() else dict(index={},aliases={});books,_=P.load();reg=registry()
    for n,c in enumerate(reg):
        for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
            key=c.id+'|'+u
            if key in s['index']:continue
            sig=u+'|'+F.signature(c)
            if sig in s['aliases']:s['index'][key]=s['index'][s['aliases'][sig]]
            else:
                a=P.score_one(books[u],c);name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';atomic(CACHE/name,a)
                s['index'][key]=dict(file=name,sha256=sha(CACHE/name));s['aliases'][sig]=key
            atomic(statefile,s)
        print('extra8 progress',n+1,len(reg),flush=True)
    records=Records(s['index']);checks,noms=evaluate(records);atomic(HERE/'ledger-index19.json',s['index']);atomic(HERE/'results19.json',dict(checks=checks,nominated=noms))
    atomic(HERE/'ledgers19.json.gz',{k:records[k] for k in records});atomic(HERE/'archive19.json',dict(sha256=sha(HERE/'ledgers19.json.gz'),ledgers=len(records)))
    print('EXTRA8 COMPLETE',len(records),noms,flush=True)

def verify():
    verify_freeze();books,_=P.load();records=Records(read(HERE/'ledger-index19.json'));by={c.id:c for c in registry()};events=marks=0
    for key in records:
        cid,u=key.split('|');a=records[key];tapes={t.day:t for t in books[u]}
        streams=[*a['days'].values(),a['entry_plus1'],a['sell_plus1'],*[[r['result'] for r in w['days']] for w in a['wallet'].values()]]
        for ds in streams:
            for d in ds:e,m=V.day(tapes[d['day']],d);events+=e;marks+=m
        assert clean(P.score_one(books[u],by[cid]))==a,key
        print('extra8 fresh verified',key,flush=True)
    checks,noms=evaluate(records);out=read(HERE/'results19.json');assert checks==out['checks'] and noms==out['nominated']
    assert sha(HERE/'ledgers19.json.gz')==read(HERE/'archive19.json')['sha256']
    atomic(HERE/'verification19.json',dict(status='PASS',ledgers=len(records),fee_events=events,marks=marks,all_records_fresh_rerun=True,nominated=noms))
    print('EXTRA8 VERIFY PASS',flush=True)

if __name__=='__main__':{'prepare':prepare,'score':score,'verify':verify}[sys.argv[1]]()
