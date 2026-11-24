"""Offline runner: parity -> count-only -> committed source freeze -> one score. No providers."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from contextlib import contextmanager
import hashlib,json,sys,time
import numpy as np
import round27 as V
import families27 as F
import signals27 as S
import execution27 as EX
import engine27 as E
HERE=V.HERE;CACHE=HERE/'_local/score27';read,atomic,sha,clean,git=V.read,V.atomic,V.sha,V.clean,V.git
REG={c.id:c for c in F.registry()}
FILES=['PLAN27.md','IMPLEMENTATION27.md','round27.py','families27.py','signals27.py','hooks27.py','execution27.py','quote_contract27.py','engine27.py','engine-changes27.json','run27.py','test27.py','verify27.py','report27.py','stress27.py']

def load():return V.Q26.load()
def natives():return V.V.Q25.natives()
def planmap(t,c):
    s=F.settings(c)
    return S.base(t,s) if c.family==0 else S.sig(t,c,s)

@contextmanager
def scope(t,s):
    import inventory24 as I
    old=I.execute
    if s.get('r27') or s.get('spread27'):
        I.execute=lambda t,i,j,side,scenario,want,used,participation=.2,ticks=0:EX.execute(old,t,i,j,side,scenario,want,used,participation,ticks,s)
    try:
        with V.R24.native_scope(t):yield
    finally:I.execute=old

def engine_run(t,c,s,sig,cid,*a,**kw):
    if V.C.native(t):
        kw['entry_delay']=kw.get('entry_delay',0)+2;kw['sell_delay']=kw.get('sell_delay',0)+2
        if kw.get('add_delay') is not None:kw['add_delay']+=2
    with scope(t,s):return E.run(t,s,sig,cid,*a,planmap=planmap(t,c),**kw)

def day(t,c,scenario='adverse',cash=30000,budget=10000,**kw):
    return V.V.P18.trim(engine_run(t,c,F.settings(c),F.signature(c),c.id,scenario,cash,budget,**kw))

def score_one(book,c,protected=False):
    import engine22 as E22
    s=F.settings(c)
    if protected:s=dict(s,risk21=dict(kind='PROTECTED',F0=22000,ratchet=.25))
    old=E22.run;E22.run=lambda t,settings,sig,cid,*a,**kw:engine_run(t,c,settings,sig,cid,*a,**kw)
    try:return V.V.P22.score_one(book,c,memo=None,setting=s,signature=json.dumps(s,sort_keys=True,default=str))
    finally:E22.run=old

def parity():
    V.Q26.verify_freeze();books=load();rows=[]
    ix=read(V.PREV/'ledger-index26.json')
    for name,oldcid in [('L','EN275:0005'),('T','REF26:TL60'),('P','REF26:P21'),('S60','REF26:S60')]:
        c=REG['REF27:'+name]
        for und in ('NIFTY','SENSEX'):
            k=f'{oldcid}|MINUTE|{und}|LEGACY';a=clean(score_one(books[und],c));b=read(V.Q26.CACHE/ix[k]['file'])
            assert a==b,(name,und);rows.append(dict(reference=name,underlying=und,exact=True));print('parity',name,und,flush=True)
    atomic(HERE/'parity27.json',dict(status='PASS',records=len(rows),rows=rows))

def shapes(z):
    return [(e['side'],e['i'],e.get('decision_i'),e.get('j'),e['lots'],e.get('reason')) for e in z['bank']['events']]

def count_worker(cid):
    c=REG[cid];books=load();out={}
    for label,book in [('MINUTE_NIFTY',books['NIFTY']),('MINUTE_SENSEX',books['SENSEX'])]:
        ok,reason=F.feasible(c,'MINUTE')
        if not ok:out[label]=dict(status='UNAVAILABLE',reason=reason);continue
        n=changed=dates=0;paths=[];plans=0;ref=REG[F.comparator(c)]
        for t in book:
            plans+=len(planmap(t,c));z=day(t,c);b=day(t,ref);a=shapes(z);bb=shapes(b)
            n+=len(z['groups']);changed+=max(len(set(a)-set(bb)),len(set(bb)-set(a)));dates+=a!=bb;paths.append(a)
        out[label]=dict(status='COUNTS_ONLY',plans=plans,campaigns=n,changed_events=changed,changed_dates=dates,path_hash=hashlib.sha256(json.dumps(paths).encode()).hexdigest())
    if c.family==282:
        out['NATIVE']={t.und+' '+t.day:dict(plans=len(planmap(t,c)),campaigns=len(day(t,c)['groups'])) for t in natives()}
    return cid,out

def counts(workers=2):
    assert not (HERE/'freeze27.json').exists()
    before={n:sha(HERE/n) for n in FILES if (HERE/n).exists()};rows={}
    with ProcessPoolExecutor(workers) as pool:
        fs=[pool.submit(count_worker,c.id) for c in REG.values() if c.family]
        for f in as_completed(fs):cid,z=f.result();rows[cid]=z;print('count',cid,flush=True)
    text=json.dumps(rows);assert not any('"'+s+'"' in text for s in ['net','price','cash','fees'])
    assert before=={n:sha(HERE/n) for n in FILES if (HERE/n).exists()},'Source changed during counts; retain attempt and rerun'
    atomic(HERE/'phase0-27.json',dict(status='PASS',financial_results_inspected=False,counts=rows))

def prepare():
    assert not (HERE/'freeze27.json').exists()
    for n in ['parity27.json','test27.json','phase0-27.json','quote-mechanics27.json']:assert read(HERE/n)['status']=='PASS'
    files={n:sha(HERE/n) for n in FILES}
    files.update({'prior_freeze26':sha(V.PREV/'freeze26.json'),'proposal_grid':sha(HERE.parent/'2026-11-24-expiry-en279-proposal/family-grids27.json')})
    load();natives()
    imported={str(__import__('pathlib').Path(m.__file__).resolve()):sha(__import__('pathlib').Path(m.__file__).resolve()) for m in list(sys.modules.values())
              if getattr(m,'__file__',None) and str(__import__('pathlib').Path(m.__file__).resolve()).startswith(str(HERE.parent)) and str(m.__file__).endswith('.py')}
    atomic(HERE/'freeze27.json',dict(source=files,imported_sources=imported,receipts={n:sha(HERE/n) for n in ['parity27.json','test27.json','phase0-27.json','quote-mechanics27.json']},
           registry=[F.asdict(c) for c in REG.values()],effective={c.id:F.settings(c) for c in REG.values()},prior_head=git('rev-parse','HEAD'),exposure='All existing data exposed development, no holdout.',python=sys.version))

def verify_freeze():
    f=read(HERE/'freeze27.json')
    for n in FILES:assert sha(HERE/n)==f['source'][n],n
    for n,h in f['receipts'].items():assert sha(HERE/n)==h,n
    for n,h in f['imported_sources'].items():assert sha(__import__('pathlib').Path(n))==h,n
    assert sha(V.PREV/'freeze26.json')==f['source']['prior_freeze26']
    assert sha(HERE.parent/'2026-11-24-expiry-en279-proposal/family-grids27.json')==f['source']['proposal_grid']
    assert clean([F.asdict(c) for c in REG.values()])==f['registry']
    assert clean({c.id:F.settings(c) for c in REG.values()})==f['effective']
    V.Q26.verify_freeze()

def worker(cid):
    c=REG[cid];books=load();out={}
    for und in ['NIFTY','SENSEX']+(['BOTH'] if c.family==292 or c.control in ('P','L','S60') else []):
        ok,reason=F.feasible(c,'MINUTE')
        if not ok:continue
        for prot in ([False,True] if c.family==293 else [False]):
            k=f'{cid}|MINUTE|{und}|'+('PROTECTED' if prot else 'LEGACY');filename=hashlib.sha256(k.encode()).hexdigest()[:24]+'.json.gz'
            atomic(CACHE/filename,clean(score_one(books[und],c,prot)));out[k]=dict(file=filename,sha256=sha(CACHE/filename))
    if c.family==282 or c.id=='REF27:L':
        for t in natives():
            k=f'{cid}|NATIVE_DAY|{t.und}|{t.day}|LEGACY';filename=hashlib.sha256(k.encode()).hexdigest()[:24]+'.json.gz'
            atomic(CACHE/filename,clean(score_one([t],c)));out[k]=dict(file=filename,sha256=sha(CACHE/filename))
    return out

def score(workers=2):
    verify_freeze();assert not (HERE/'score27-started.json').exists()
    assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES],str(HERE/'freeze27.json')),'Commit source freeze first'
    atomic(HERE/'score27-started.json',dict(head=git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(exist_ok=True,parents=True);index={}
    with ProcessPoolExecutor(workers) as pool:
        for f in as_completed([pool.submit(worker,c.id) for c in REG.values()]):index.update(f.result());print('scored ledgers',len(index),flush=True)
    atomic(HERE/'ledger-index27.json',index);verify_freeze()

if __name__=='__main__':{'parity':parity,'counts':counts,'prepare':prepare,'score':score}[sys.argv[1]]()
