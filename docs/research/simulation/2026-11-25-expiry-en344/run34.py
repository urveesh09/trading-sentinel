"""One offline score after complete pre-money gates. No runtime/provider commands."""
from copy import deepcopy
from dataclasses import replace
from contextlib import contextmanager
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import hashlib,sys,time,importlib.metadata
import round34 as R
import economics34 as EC
import families34 as F
import sources34 as S
import engine34 as E

HERE=R.HERE;CACHE=HERE/'_local/score34';REG=F.registry()
FILES=['PLAN34.md','IMPL34.md','round34.py','families34.py','economics34.py','sources34.py','hooks34.py',
    'make_engine34.py','engine34.py','engine-changes34.json','run34.py','test34.py','verify34.py','source_audit34.py','stress34.py','report34.py']


@contextmanager
def scope(t,s,c):
    m=t.minute_tape24 if getattr(t,'native32',False) else t;old=getattr(t,'scope34',None),getattr(m,'scope34',None)
    t.scope34=m.scope34=s.get('spread27',1)
    mg=c.kind=='REFERENCE' and c.context=='MG' or c.context=='MG'
    ctx=R.Q33.mechanism(F.old_config('MG')) if mg else __import__('contextlib').nullcontext()
    with R.V.Q30.V.V.H28.install():
        with R.V.Q30.V.V.Q27.scope(t,s):
            with ctx:
                try:yield
                finally:t.scope34,m.scope34=old


def engine_run(t,c,s,scenario='adverse',cash=30000,budget=None,**kw):
    if budget is None:budget=R.V.V.OLD.budget0(s)
    if getattr(t,'native32',False):
        arrival=kw.pop('arrival_seconds',1);kw['entry_delay']=arrival+1+int(kw.get('entry_delay',0));kw['sell_delay']=arrival+1+int(kw.get('sell_delay',0))
        if kw.get('add_delay') is not None:kw['add_delay']+=arrival+1
    with scope(t,s,c):
        pm=S.planmap(t,c,s,min(2500,max(0,budget),cash))
        return E.run(t,s,F.signature(s),c.id,scenario,cash,budget,planmap=pm,**kw)


def day(t,c,scenario='adverse',cash=30000,budget=None,**kw):
    return R.V.V.OLD.P18.trim(engine_run(t,c,F.settings(c,getattr(t,'native32',False)),scenario,cash,budget,**kw))


def score_one(book,c,controller='PRIMARY'):
    setting=F.settings(c,bool(book and getattr(book[0],'native32',False)))
    q=R.Q32;old=q.engine_run,q.F.settings,q.F.native_settings
    q.engine_run=engine_run;q.F.settings=lambda cc:deepcopy(setting);q.F.native_settings=lambda cc:deepcopy(setting)
    try:return q.score_one(book,c,controller)
    finally:q.engine_run,q.F.settings,q.F.native_settings=old


def native_books():
    for u in ('NIFTY','NIFTY_PARTIAL','SENSEX'):
        yield u,[R.DATA.load(a,d) for a,d in sorted(R.Q32.native_keys(u),key=lambda z:z[1])]


def jobs(c):
    if F.minute_supported(c):
        for u,b in R.Q32.minute_books().items():
            if u in ('NIFTY','SENSEX'):yield 'MINUTE',u,b
    if c.kind=='REFERENCE' and c.context=='P21':return
    for u,b in native_books():yield 'SECOND',u,b


def counts(workers=1):
    assert not (HERE/'freeze34.json').exists();rows={};source={n:R.sha(HERE/n) for n in FILES}
    for c in REG.values():
        rows[c.id]={}
        for lane,u,b in jobs(c):
            n=Counter();sh=hashlib.sha256()
            for t in b:
                s=F.settings(c,lane=='SECOND')
                with scope(t,s,c):pm=S.planmap(t,c,s,2500)
                z=day(t,c)
                n['plans']+=len(pm);n['colliding_clocks']+=sum(bool(p.get('candidates34')) for p in pm.values())
                n['aux_competing_clocks']+=sum(sum(p.get('role34','P')=='A' for p in [v]+v.get('candidates34',[]))>=2 for v in pm.values())
                n['campaigns']+=len(z['groups']);n['orders']+=len(z['bank']['events'])
                n['win_arms34']+=sum(g.get('state34',{}).get('armed') is not None for g in z['groups'])
                n['reload_campaigns34']+=sum(g.get('role34')=='RELOAD' for g in z['groups'])
                n.update('TRACE:'+e['event'] for e in z['trace'])
                n.update('MECHANISM:'+e['kind'] for g in z['groups'] for e in g.get('mechanisms',[]))
                sh.update(str([(e['side'],e['i'],e['pid'],e['lots']) for e in z['bank']['events']]).encode())
            rows[c.id][lane+'|'+u]=dict(n,shape_hash=sh.hexdigest())
        print('counts',c.id,flush=True)
    assert source=={n:R.sha(HERE/n) for n in FILES},'Source changed during counts'
    R.atomic(HERE/'phase0-34.json',dict(status='PASS',financial_results_inspected=False,source=source,rows=rows))


def parity():
    R.Q33.verify_freeze();p33=R.read(R.P33/'ledger-index33.json');p32=R.read(R.Q32.HERE/'ledger-index32.json');rows=[]
    names={'B':'REF32:EN319:0007','MG':'EN342:0002','S15':'EN340:0001','C10':'CTL32:333:C10','L':'REF32:REF30:REF29:L','P21':'REF32:REF30:REF29:P'}
    for c in [c for c in REG.values() if c.kind=='REFERENCE']:
        for lane,u,b in jobs(c):
            key='|'.join((names[c.context],lane,u,'PRIMARY'));src=p33 if key in p33 else p32;folder=R.Q33.CACHE if key in p33 else R.Q32.CACHE
            z=R.read(folder/src[key]['file']);new=score_one(b,c)
            assert new==z,(c.id,lane,u,'complete record parity')
            rows.append(dict(reference=c.id,lane=lane,index=u,files=1));print('parity',c.id,lane,u,flush=True)
    R.atomic(HERE/'parity34.json',dict(status='PASS',rows=rows))


def prepare():
    assert not (HERE/'freeze34.json').exists();R.Q33.verify_freeze()
    for n in ('test34.json','parity34.json','phase0-34.json','source-audit34.json'):assert R.read(HERE/n)['status']=='PASS'
    source={n:R.sha(HERE/n) for n in FILES};assert R.read(HERE/'phase0-34.json')['source']==source
    R.atomic(HERE/'freeze34.json',R.clean(dict(source=source,receipts={n:R.sha(HERE/n) for n in ('test34.json','parity34.json','phase0-34.json','source-audit34.json')},
        parent=R.sha(R.P33/'freeze33.json'),proposal=R.sha(R.PROPOSAL/'grids34.json'),input=R.sha(R.DATA.DB),
        settings={c.id:F.settings(c) for c in REG.values()},native_settings={c.id:F.settings(c,True) for c in REG.values()},
        python=sys.version,packages={p:importlib.metadata.version(p) for p in ('numpy','pandas','scipy')},prior_head=R.git('rev-parse','HEAD'),
        exposure='All older history and supplied native dates exposed. No new financial34 result read. Extra5–7slots CLOSED.')))


def verify_freeze():
    R.Q33.verify_freeze();z=R.read(HERE/'freeze34.json')
    for n,h in dict(z['source'],**z['receipts']).items():assert R.sha(HERE/n)==h,n
    assert z['input']==R.sha(R.DATA.DB)
    assert z['settings']==R.clean({c.id:F.settings(c) for c in REG.values()})
    assert z['native_settings']==R.clean({c.id:F.settings(c,True) for c in REG.values()})


def worker(cid):
    c=REG[cid];ix={}
    for lane,u,b in jobs(c):
        for ctl in F.controllers(c):
            key='|'.join((cid,lane,u,ctl));name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
            R.atomic(CACHE/name,R.clean(score_one(b,c,ctl)));ix[key]=dict(file=name,sha256=R.sha(CACHE/name))
    return cid,ix


def score(workers=1):
    verify_freeze();assert not (HERE/'started34.json').exists();z=R.read(HERE/'freeze34.json')
    assert not R.git('status','--porcelain','--',*[str(HERE/n) for n in list(z['source'])+list(z['receipts'])+['freeze34.json']])
    R.atomic(HERE/'started34.json',dict(head=R.git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(exist_ok=False);ix={}
    with ProcessPoolExecutor(workers) as p:
        for cid,items in p.map(worker,list(REG)):
            ix.update(items);R.atomic(HERE/'_local/checkpoint34.json',ix);print('scored',cid,flush=True)
    verify_freeze();R.atomic(HERE/'ledger-index34.json',ix);R.atomic(HERE/'completed34.json',dict(status='PASS',files=len(ix)))


if __name__=='__main__':
    action=sys.argv[1];args=[int(sys.argv[2])] if len(sys.argv)>2 else []
    {'counts':counts,'parity':parity,'prepare':prepare,'score':score}[action](*args)
