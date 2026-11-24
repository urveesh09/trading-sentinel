"""Separate executable freeze and one financial score for five extra families and EN292 correction."""
from concurrent.futures import ProcessPoolExecutor,as_completed
import hashlib,json,sys,time
import round28 as V
import families28 as F
import signals28 as S
import hooks28 as H
Q=V.Q27;HERE=V.HERE;CACHE=HERE/'_local/score28';read,atomic,sha,clean,git=V.read,V.atomic,V.sha,V.clean,V.git
REG={c.id:c for c in F.registry()}
FILES=['PLAN28.md','round28.py','families28.py','signals28.py','hooks28.py','run28.py','test28.py','verify28.py','report28.py']
def load():return Q.load()
def planmap(t,c):return S.planmap(t,c,F.settings(c))
def engine_run(t,c,s,sig,cid,*a,**kw):
    old=Q.planmap;Q.planmap=lambda t,c:S.planmap(t,c,s)
    try:
        with H.install():return Q.engine_run(t,c,s,sig,cid,*a,**kw)
    finally:Q.planmap=old
def day(t,c,scenario='adverse',cash=30000,budget=10000,**kw):return Q.V.V.P18.trim(engine_run(t,c,F.settings(c),F.signature(c),c.id,scenario,cash,budget,**kw))
def score_one(book,c):
    import engine22 as E22
    s=F.settings(c);old=E22.run
    E22.run=lambda t,settings,sig,cid,*a,**kw:engine_run(t,c,settings,sig,cid,*a,**kw)
    try:return V.V27.V.P22.score_one(book,c,memo=None,setting=s,signature=F.signature(c))
    finally:E22.run=old
def parity():
    Q.verify_freeze();books=load();ix=Q.read(Q.HERE/'ledger-index27.json');rows=[]
    pairs=[('L','REF27:L'),('P','REF27:P'),('COST','EN287:0004'),('HALF','EN291:0006'),('ALL','EN291:0004'),('EARLY15','EN281:0002'),('EARLY2','EN281:0004')]
    for name,oldcid in pairs:
        for und in ('NIFTY','SENSEX'):
            a=clean(score_one(books[und],REG['REF28:'+name]));b=read(Q.CACHE/ix[f'{oldcid}|MINUTE|{und}|LEGACY']['file'])
            assert a==b,(name,und);rows.append(dict(reference=name,underlying=und,exact=True))
    ix26=read(V.V27.PREV/'ledger-index26.json')
    for und in ('NIFTY','SENSEX','BOTH'):
        a=clean(score_one(books[und],REG['REF28:S60L']));b=read(V.V27.Q26.CACHE/ix26[f'REF26:S60L|MINUTE|{und}|LEGACY']['file'])
        assert a==b,('S60L',und);rows.append(dict(reference='S60L',underlying=und,exact=True))
    atomic(HERE/'parity28.json',dict(status='PASS',records=len(rows),rows=rows))
def counts():
    rows={};books=load()
    for c in REG.values():
        if c.family==0:continue
        out={}
        for und in ('NIFTY','SENSEX'):
            plans=campaigns=changed=0;ref=REG[F.comparator(c)]
            for t in books[und]:
                plans+=len(planmap(t,c));a=day(t,c);b=day(t,ref);campaigns+=len(a['groups']);changed+=Q.shapes(a)!=Q.shapes(b)
            out[und]=dict(plans=plans,campaigns=campaigns,changed_dates=changed)
        rows[c.id]=out;print('counts',c.id,flush=True)
    atomic(HERE/'phase0-28.json',dict(status='PASS',financial_results_inspected=False,counts=rows))
def prepare():
    assert not (HERE/'freeze28.json').exists();Q.verify_freeze()
    for n in ('parity28.json','test28.json','phase0-28.json'):assert read(HERE/n)['status']=='PASS'
    atomic(HERE/'freeze28.json',dict(source={n:sha(HERE/n) for n in FILES},receipts={n:sha(HERE/n) for n in ('parity28.json','test28.json','phase0-28.json')},
        prior27=sha(Q.HERE/'freeze27.json'),registry=[F.asdict(c) for c in REG.values()],effective={c.id:F.settings(c) for c in REG.values()},prior_head=git('rev-parse','HEAD'),exposure='All dates exposed; designed from R27 results, development only.'))
def verify_freeze():
    z=read(HERE/'freeze28.json')
    for n,h in z['source'].items():assert sha(HERE/n)==h,n
    for n,h in z['receipts'].items():assert sha(HERE/n)==h,n
    assert sha(Q.HERE/'freeze27.json')==z['prior27'];Q.verify_freeze()
    assert clean([F.asdict(c) for c in REG.values()])==z['registry']
    assert clean({c.id:F.settings(c) for c in REG.values()})==z['effective']
def worker(cid):
    c=REG[cid];books=load();ix={}
    for und in ('NIFTY','SENSEX')+ (('BOTH',) if c.family==292 or c.control in ('P','L','S60L') else ()):
        key=f'{cid}|MINUTE|{und}|LEGACY';name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';atomic(CACHE/name,clean(score_one(books[und],c)));ix[key]=dict(file=name,sha256=sha(CACHE/name))
    return ix
def score():
    verify_freeze();assert not (HERE/'score28-started.json').exists()
    assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES],str(HERE/'freeze28.json'))
    atomic(HERE/'score28-started.json',dict(head=git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(parents=True,exist_ok=True);ix={}
    with ProcessPoolExecutor(2) as p:
        for f in as_completed([p.submit(worker,c.id) for c in REG.values()]):ix.update(f.result());print('scored',len(ix),flush=True)
    atomic(HERE/'ledger-index28.json',ix);verify_freeze()
if __name__=='__main__':{'parity':parity,'counts':counts,'prepare':prepare,'score':score}[sys.argv[1]]()
