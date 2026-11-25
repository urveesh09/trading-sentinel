"""Separate post-learning freeze and score, preserving completed round30 artifacts."""
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
import json,hashlib,sys,time
import packet31 as P
Q=P.Q;HERE=P.HERE;sys.path.insert(0,str(HERE))
import families31 as F
import engine31 as E
import quote_run31 as QUOTE
REG={c.id:c for c in F.registry()}
def active_version():return next((v for v in ('31c','31b','31') if (HERE/('freeze'+v+'.json')).exists()),'31')
CACHE=HERE/('_local/score'+active_version())
FILES=['PLAN31.md','IMPL31.md','families31.py','hooks31.py','packet31.py','make_engine31.py','engine31.py','engine-changes31.json',
       'quote_run31.py','test_packet31.py','test_quote_lifecycle31.py','test_quote_archive31.py','test31.py','run31.py','verify31.py','report31.py','stress31.py','amend31.py']

def engine_run(t,c,s,sig,cid,*a,**kw):
    with Q.V.V.H28.install():
        with Q.V.V.Q27.scope(t,s):return E.run(t,s,sig,cid,*a,planmap=F.planmap(t,c,s),**kw)

def day(t,c,scenario='adverse',budget=None,**kw):
    s=F.settings(c)
    return Q.V.OLD.P18.trim(engine_run(t,c,s,F.signature(c),c.id,scenario,30000,Q.V.OLD.budget0(s) if budget is None else budget,**kw))

def score_one(book,c):
    old=Q.engine_run,Q.F.settings,Q.F.signature
    Q.engine_run=engine_run;Q.F.settings=F.settings;Q.F.signature=F.signature
    try:return Q.score_one(book,c)
    finally:Q.engine_run,Q.F.settings,Q.F.signature=old

def key(cid,u):return cid+'|'+u

def count_worker(cid):
    c=REG[cid];rows={}
    for u in F.cohorts(c):
        cues=campaigns=0;paths=[]
        for t in Q.load()[u]:
            cues+=len(F.planmap(t,c,F.settings(c)));z=day(t,c);campaigns+=len(z['groups'])
            pj={p['pid']:p['j'] for g in z['groups'] for p in g['positions']}
            paths += [(t.day,e['side'],e['i'],pj[e['pid']],e['lots']) for e in z['bank']['events']]
        rows[u]=dict(plans=cues,campaigns=campaigns,shape_hash=hashlib.sha256(json.dumps(paths).encode()).hexdigest())
    return cid,rows

def counts(workers=4):
    assert not (HERE/'freeze31.json').exists();rows={}
    cs=[c for c in REG.values() if c.kind=='CELL' and c.family!=324]
    with ProcessPoolExecutor(workers) as p:
        for cid,r in p.map(count_worker,[c.id for c in cs]):rows[cid]=r;print('counts',cid,flush=True)
    Q.atomic(HERE/'phase0-31.json',dict(status='PASS',financial_results_inspected=False,rows=rows,quote=Q.read(HERE/'quote-counts31.json')))

def prepare():
    assert not (HERE/'freeze31.json').exists();Q.verify_freeze()
    for n in ('phase0-31.json','test31.json','packet-tests31.json','quote-lifecycle-tests31.json','final-quote-source31.json'):assert Q.read(HERE/n)['status']=='PASS'
    z=dict(source={n:Q.sha(HERE/n) for n in FILES},parent=Q.sha(Q.HERE/'freeze30.json'),
           parent_index=Q.sha(Q.HERE/'ledger-index30.json'),effective={c.id:F.settings(c) for c in REG.values()},
           registry=[dict(id=c.id,family=c.family,x=c.x,control=c.control,kind=c.kind) for c in REG.values()],
           receipts={n:Q.sha(HERE/n) for n in ('phase0-31.json','test31.json','packet-tests31.json','quote-lifecycle-tests31.json','final-quote-source31.json')},
           quote_evidence=Q.sha(Q.HERE/'coverage30.json'),prior_head=Q.git('rev-parse','HEAD'),
           exposure='Designed after round30 money; every date exposed. No round31 money inspected before this freeze.')
    Q.atomic(HERE/'freeze31.json',z);print('FREEZE31 ready')

def verify_freeze():
    Q.verify_freeze();path=HERE/('freeze'+active_version()+'.json');z=Q.read(path);assert Q.sha(Q.HERE/'freeze30.json')==z['parent']
    for n,h in dict(z['source'],**z['receipts']).items():assert Q.sha(HERE/n)==h,n
    assert z['effective']==Q.clean({c.id:F.settings(c) for c in REG.values()})
    cov=Q.read(Q.HERE/'coverage30.json');assert Q.sha(Path(cov['packet_cache']['path']))==cov['packet_cache']['sha256']
    if 'reused' in z:
        assert Q.sha(HERE/'reuse31.json')==z['reused'] and Q.sha(HERE/'freeze31.json')==z['first_freeze']
    if 'previous_amendment' in z:assert Q.sha(HERE/'freeze31b.json')==z['previous_amendment']

def quote_payload(z):return Q.V.OLD.P18.trim(z)

def worker(cid):
    c=REG[cid];idx={}
    if c.family==324:
        z,a=QUOTE.run(c.x['delay'],c.x['cap']);name=hashlib.sha256(cid.encode()).hexdigest()[:24]+'.json.gz'
        Q.atomic(CACHE/name,quote_payload(z));return {key(cid,'QUOTE_NIFTY_2026-11-17'):dict(file=name,sha256=Q.sha(CACHE/name))}
    for u in F.cohorts(c):
        k=key(cid,u);name=hashlib.sha256(k.encode()).hexdigest()[:24]+'.json.gz'
        reuse=Q.read(HERE/'reuse31.json') if (HERE/'freeze31b.json').exists() else {}
        if k in reuse:
            src=HERE/'_local/score31'/reuse[k]['file'];assert Q.sha(src)==reuse[k]['sha256'];(CACHE/name).write_bytes(src.read_bytes())
        else:Q.atomic(CACHE/name,Q.clean(score_one(Q.load()[u],c)))
        idx[k]=dict(file=name,sha256=Q.sha(CACHE/name))
    return idx

def score(workers=4):
    version=active_version();f='freeze'+version+'.json';started='started'+version+'.json'
    verify_freeze();assert not (HERE/started).exists();z=Q.read(HERE/f)
    paths=[str(HERE/n) for n in list(z['source'])+list(z['receipts'])+[f]]
    assert not Q.git('status','--porcelain','--',*paths),'Commit first'
    Q.atomic(HERE/started,dict(head=Q.git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(parents=True,exist_ok=False);ix={}
    with ProcessPoolExecutor(workers) as p:
        fs={p.submit(worker,c.id):c.id for c in REG.values()}
        for f in as_completed(fs):ix.update(f.result());Q.atomic(HERE/'_local/checkpoint31.json',ix);print('scored',fs[f],flush=True)
    verify_freeze();Q.atomic(HERE/'ledger-index31.json',dict(sorted(ix.items())));Q.atomic(HERE/'completed31.json',dict(status='PASS',ledgers=len(ix)))

if __name__=='__main__':
    f=sys.argv[1];args=[int(sys.argv[2])] if len(sys.argv)>2 else []
    {'counts':counts,'prepare':prepare,'score':score}[f](*args)
