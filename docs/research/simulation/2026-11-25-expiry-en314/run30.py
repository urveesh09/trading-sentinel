"""Offline pipeline: counts/parity/tests -> committed executable freeze -> single score."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from collections import Counter
from contextlib import contextmanager
import hashlib,json,sys,time
from pathlib import Path
import round30 as V
import families30 as F
import signals30 as S
import engine30 as E

HERE=V.HERE; CACHE=HERE/'_local/score30'
read,atomic,sha,clean,git=V.read,V.atomic,V.sha,V.clean,V.git
REG={c.id:c for c in F.registry()}
FILES=['PLAN30.md','IMPL30.md','round30.py','families30.py','signals30.py','hooks30.py','make_engine30.py','engine30.py',
       'engine-changes30.json','run30.py','test30.py','verify30.py','report30.py','stress30.py','evidence30.py']

BOOKS=None
def load():
    global BOOKS
    if BOOKS is None:BOOKS=V.OLD.load()
    return BOOKS

def engine_run(t,c,s,sig,cid,*a,**kw):
    pm=S.planmap(t,c,s)
    with V.V.H28.install():
        with V.V.Q27.scope(t,s):return E.run(t,s,sig,cid,*a,planmap=pm,**kw)

def day(t,c,scenario='adverse',cash=30000,budget=None,**kw):
    s=F.settings(c)
    if budget is None:budget=V.OLD.budget0(s)
    return V.OLD.P18.trim(engine_run(t,c,s,F.signature(c),c.id,scenario,cash,budget,**kw))

def score_one(book,c):
    s=F.settings(c);sig=F.signature(c); memo={}
    if c.kind=='REFERENCE':
        old=V.OLD.engine_run
        cc=V.OLD.REG[c.control]
        V.OLD.engine_run=lambda t,unused,settings,signature,cid,*a,**kw:engine_run(t,c,settings,signature,cid,*a,**kw)
        try:return V.OLD.score_one(book,cc)
        finally:V.OLD.engine_run=old
    def run(t,sc,budget,cash=30000,**kw):
        key=(t.und,t.day,sc,V.R.paise(budget),tuple(sorted(kw.items())))
        if key not in memo:memo[key]=day(t,c,sc,30000,budget,**kw)
        return V.OLD.P18.translate(memo[key],cash)
    def path(sc):
        P=peak=W=DD=0.; rows=[];carry=False;state=V.K.new_state()
        for t in book:
            cash=round(30000+P-W,2);D0,scale=V.OLD.allowance(s,V.R.paise(cash),peak-P,state)
            if carry:D0=0
            d=run(t,sc,V.R.rupees(D0),cash)
            DD=max(DD,peak-P-min(0,d['marked_worst']));P=round(P+d['net'],2);peak=max(peak,P)
            W=V.R.rupees(V.R.sweep(V.R.paise(P),V.R.paise(W),s['sweep']))
            row=dict(day=t.day,und=t.und,P=P,W=W,scale=scale,budget=V.R.rupees(D0),carry_block=carry,result=d)
            if s.get('risk21'):row['floor21']=V.R.rupees(state['floor'])
            rows.append(row);carry=carry or d['unresolved']>0
        return dict(P=P,swept=W,wallet=round(30000+P-W,2),liq_dd=round(DD,2),halted=sum(d['budget']==0 for d in rows),
                    first_halt=next((d['day'] for d in rows if d['budget']==0),None),days=rows)
    B=V.OLD.budget0(s)
    out=dict(days={sc:[run(t,sc,B) for t in book] for sc in ('ordinary','adverse','catastrophe')},
             wallet={sc:path(sc) for sc in ('ordinary','adverse','catastrophe')})
    for key,kw in [('entry_plus1',dict(entry_delay=1)),('initial_plus1',dict(entry_delay=1,add_delay=0)),
                   ('add_plus1',dict(entry_delay=0,add_delay=1)),('sell_plus1',dict(sell_delay=1))]:
        out[key]=[run(t,'adverse',B,**kw) for t in book]
    out['metrics']={sc:V.OLD.P18.metric(ds) for sc,ds in out['days'].items()}
    return out

def keyname(cid,u):return cid+'|'+u

def count_worker(cid):
    c=REG[cid];s=F.settings(c);books=load();out={}
    ok,why=F.available(c)
    for u in F.cohorts(c):
        if not ok:out[u]=dict(status='UNAVAILABLE',reason=why);continue
        rows=[];ev=plans=filled=0;signal_hash=hashlib.sha256();shape_hash=hashlib.sha256()
        for t in books[u]:
            pm=S.planmap(t,c,s);plans+=len(pm)
            signal_hash.update(json.dumps([(int(i),int(p['d'])) for i,p in pm.items()]).encode())
            z=day(t,c);filled+=len(z['groups'])
            sh=[(e['side'],e['i'],e['lots'],e['pid']) for e in z['bank']['events']]
            shape_hash.update(json.dumps(sh).encode())
            if pm:rows.append(dict(day=t.day,plans=len(pm),filled_campaigns=len(z['groups'])))
        out[u]=dict(status='COUNTS_ONLY',plans=plans,filled_campaigns=filled,dates=len(rows),
                    signal_hash=signal_hash.hexdigest(),action_shape_hash=shape_hash.hexdigest(),rows=rows)
    return cid,out

def counts(workers=4):
    assert not (HERE/'freeze30.json').exists()
    out={}
    with ProcessPoolExecutor(workers) as pool:
        jobs=[pool.submit(count_worker,c.id) for c in REG.values() if c.kind=='CELL']
        for f in as_completed(jobs):k,z=f.result();out[k]=z;print('count',k,flush=True)
    atomic(HERE/'phase0-30.json',dict(status='PASS',financial_results_inspected=False,rows=out))

def parity_worker(job):
    cid,u=job;c=REG[cid];got=clean(score_one(load()[u],c))
    ix=read(V.PREV/'ledger-index29.json');item=ix[V.OLD.keyname(c.control,u)];expected=read(V.OLD.CACHE/item['file'])
    assert sha(V.OLD.CACHE/item['file'])==item['sha256']
    assert got==expected,(cid,u,'record mismatch')
    return dict(config=cid,cohort=u,byte_equivalent=True)

def parity(workers=4):
    V.OLD.verify_freeze();rows=[]
    jobs=[(c.id,u) for c in REG.values() if c.kind=='REFERENCE' for u in F.cohorts(c)
          if V.OLD.keyname(c.control,u) in read(V.PREV/'ledger-index29.json')]
    with ProcessPoolExecutor(workers) as p:
        for r in p.map(parity_worker,jobs):rows.append(r);print('parity',r['config'],r['cohort'],flush=True)
    atomic(HERE/'parity30.json',dict(status='PASS',rows=rows))

def prepare():
    assert not (HERE/'freeze30.json').exists()
    V.OLD.verify_freeze();V.V.Q28.verify_freeze();V.V.Q27.verify_freeze()
    for n in ('test30.json','parity30.json','phase0-30.json','coverage30.json'):assert read(HERE/n)['status']=='PASS'
    freeze=dict(source={n:sha(HERE/n) for n in FILES},prior29=sha(V.PREV/'freeze29.json'),
                proposal=sha(V.PROPOSAL/'family-grids30.json'),registry=clean([F.asdict(c) for c in REG.values()]),
                effective=clean({c.id:F.settings(c) for c in REG.values()}),
                receipts={n:sha(HERE/n) for n in ('test30.json','parity30.json','phase0-30.json','coverage30.json')},
                prior_head=git('rev-parse','HEAD'),exposure='All historical sessions exposed development; no new financial scores inspected before this freeze.')
    atomic(HERE/'freeze30.json',freeze);print('FREEZE30 ready')

def verify_freeze():
    V.OLD.verify_freeze();V.V.Q28.verify_freeze();V.V.Q27.verify_freeze();z=read(HERE/'freeze30.json')
    assert sha(V.PREV/'freeze29.json')==z['prior29'] and sha(V.PROPOSAL/'family-grids30.json')==z['proposal']
    for k,h in dict(z['source'],**z['receipts']).items():assert sha(HERE/k)==h,k
    assert z['effective']==clean({c.id:F.settings(c) for c in REG.values()})
    assert z['registry']==clean([F.asdict(c) for c in REG.values()])

def worker(cid):
    c=REG[cid];ok,why=F.available(c)
    if not ok:return cid,{},why
    books=load();ix={}
    for u in F.cohorts(c):
        k=keyname(cid,u);name=hashlib.sha256(k.encode()).hexdigest()[:24]+'.json.gz'
        atomic(CACHE/name,clean(score_one(books[u],c)));ix[k]=dict(file=name,sha256=sha(CACHE/name))
    return cid,ix,''

def score(workers=4):
    verify_freeze();assert not (HERE/'started30.json').exists()
    z=read(HERE/'freeze30.json');paths=[str(HERE/n) for n in list(z['source'])+list(z['receipts'])+['freeze30.json']]
    assert not git('status','--porcelain','--',*paths),'Commit freeze first'
    atomic(HERE/'started30.json',dict(head=git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(parents=True,exist_ok=False)
    ix={};missing={}
    with ProcessPoolExecutor(workers) as pool:
        fs=[pool.submit(worker,c.id) for c in REG.values()]
        for f in as_completed(fs):
            cid,items,why=f.result();ix.update(items)
            if why:missing[cid]=why
            atomic(HERE/'_local/checkpoint30.json',dict(index=ix,unavailable=missing))
            print('scored',cid,len(items),flush=True)
    verify_freeze();atomic(HERE/'ledger-index30.json',dict(sorted(ix.items())));atomic(HERE/'unavailable30.json',missing)
    atomic(HERE/'completed30.json',dict(status='PASS',ledgers=len(ix),index_sha=sha(HERE/'ledger-index30.json')))

if __name__=='__main__':
    cmd=sys.argv[1];args=[int(sys.argv[2])] if len(sys.argv)>2 else []
    {'parity':parity,'counts':counts,'prepare':prepare,'score':score}[cmd](*args)
