"""Offline counts/tests/freeze/one score;completed main books remain controls."""
from copy import deepcopy
from contextlib import nullcontext
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib,sys,time
import round35 as R
import families35 as F
import hooks35 as H
import labels35 as L
import polling34b as POLL

HERE=R.HERE;CACHE=HERE/'_local/score35';REG=F.REG
FILES=['PLAN35.md','SOURCES35.md','offline35.py','round35.py','families35.py','labels35.py','hooks35.py',
    'run35.py','test35.py','verify35.py','diagnostics35.py','stress35.py','report35.py']


def engine_run(t,c,s,scenario='adverse',cash=30000,budget=None,**kw):
    r=s.get('r35') or {};period=r.get('period',1);phase=r.get('phase',0)
    poll=POLL.polling(period,phase) if getattr(t,'native32',False) and period>1 else nullcontext()
    with H.install():
        with poll:return R.P.engine_run(t,c,s,scenario,cash,budget,**kw)


def day(t,c,scenario='adverse',cash=30000,budget=None,override=None,**kw):
    s=F.settings(c,getattr(t,'native32',False))
    if override:s['r35'].update(override)
    return R.P.R.V.V.OLD.P18.trim(engine_run(t,F.proxy(c),s,scenario,cash,budget,**kw))


def score_one(book,c,controller='PRIMARY',override=None):
    s=F.settings(c,bool(book and getattr(book[0],'native32',False)))
    if override:s['r35'].update(override)
    q=R.P.R.Q32;old=q.engine_run,q.F.settings,q.F.native_settings
    q.engine_run=engine_run;q.F.settings=lambda unused:deepcopy(s);q.F.native_settings=lambda unused:deepcopy(s)
    try:
        out=q.score_one(book,F.proxy(c),controller)
        if c.kind!='REFERENCE':
            effective=deepcopy(s)
            if controller=='LEGACY':effective['risk21']=None;effective.get('r29',{}).pop('risk29',None)
            out['effective35']=R.clean(effective)
        return out
    finally:q.engine_run,q.F.settings,q.F.native_settings=old


def jobs(c):
    if F.minute_supported(c):
        for u,b in R.P.R.Q32.minute_books().items():
            if u in ('NIFTY','SENSEX'):yield 'MINUTE',u,b
    if c.kind=='REFERENCE' and c.base=='REF34:P21':return
    for u,b in R.P.native_books():yield 'SECOND',u,b


def counts(workers=1):
    assert not (HERE/'freeze35.json').exists();sources={n:R.sha(HERE/n) for n in FILES};out={}
    for c in REG.values():
        if c.kind=='REFERENCE':continue
        rows={}
        for lane,u,b in jobs(c):
            n=Counter();shape=hashlib.sha256()
            for t in b:
                s=F.settings(c,lane=='SECOND');p=F.proxy(c)
                with R.P.scope(t,s,p):pm=H.planmap(t,p,s,2500)
                d=day(t,c);n['plans']+=len(pm);n['campaigns']+=len(d['groups']);n['orders']+=len(d['bank']['events'])
                n.update('TRACE:'+e['event'] for e in d['trace'])
                n.update('EXIT:'+e.get('reason','') for g in d['groups'] for p in g['positions'] for e in p['events'] if e['side']=='SELL')
                shape.update(str([(e['side'],e['i'],e['pid'],e['lots']) for e in d['bank']['events']]).encode())
            rows[lane+'|'+u]=dict(n,shape_hash=shape.hexdigest())
        out[c.id]=rows;print('counts35',c.id,flush=True)
    assert sources=={n:R.sha(HERE/n) for n in FILES}
    R.atomic(HERE/'phase0-35.json',dict(status='PASS',source=sources,rows=out,performance_summaries_inspected=False))


def parity():
    R.P.verify_freeze();source={n:R.sha(HERE/n) for n in FILES};parent=R.read(R.P34/'ledger-index34.json');rows=[]
    # Every complete shipped research reference in34,plus the fixed EC2 source.
    ids=['REF34:B','REF34:MG','REF34:S15','REF34:C10','REF34:L','REF34:P21','EN344:0004']
    for cid in ids:
        c=REG[cid]
        for lane,u,b in jobs(c):
            for ctl in F.controllers(c):
                key='|'.join((cid,lane,u,ctl));old=R.read(R.P.CACHE/parent[key]['file']);new=score_one(b,c,ctl)
                assert old==new,(key,'complete default-off book');rows.append(key);print('parity35',key,flush=True)
    assert source=={n:R.sha(HERE/n) for n in FILES},'Source changed during parity'
    R.atomic(HERE/'parity35.json',dict(status='PASS',source=source,complete_books=len(rows),keys=rows))


def prepare():
    assert not (HERE/'freeze35.json').exists();R.P.verify_freeze()
    parent=R.read(R.P34/'acceptance34.json');assert parent['status']=='PASS'
    for name in ('test35','parity35','phase0-35','label-input35'):assert R.read(HERE/(name+'.json'))['status']=='PASS'
    sources={n:R.sha(HERE/n) for n in FILES};assert sources==R.read(HERE/'phase0-35.json')['source']
    assert sources==R.read(HERE/'test35.json')['source']==R.read(HERE/'parity35.json')['source']
    R.atomic(HERE/'freeze35.json',R.clean(dict(source=sources,grid=R.sha(HERE/'grid35.json'),
        receipts={n:R.sha(HERE/n) for n in ('test35.json','parity35.json','phase0-35.json','label-input35.json')},
        labels=R.sha(L.PATH),parent_acceptance=R.sha(R.P34/'acceptance34.json'),
        settings={c.id:F.settings(c) for c in REG.values()},native_settings={c.id:F.settings(c,True) for c in REG.values()},
        python=sys.version,prior_head=R.git('rev-parse','HEAD'),
        exposure='Main34 completed before opening these7families. All old/native dates exposed;no35outcome summaries read.')))
    print('FREEZE35 READY')


def verify_freeze():
    R.P.verify_freeze();z=R.read(HERE/'freeze35.json')
    for n,h in dict(z['source'],**z['receipts']).items():assert R.sha(HERE/n)==h,n
    assert R.sha(HERE/'grid35.json')==z['grid'] and R.sha(L.PATH)==z['labels']
    assert R.sha(R.P34/'acceptance34.json')==z['parent_acceptance']
    assert z['settings']==R.clean({c.id:F.settings(c) for c in REG.values()})
    assert z['native_settings']==R.clean({c.id:F.settings(c,True) for c in REG.values()})


def worker(cid):
    c=REG[cid];ix={};parent=R.read(R.P34/'ledger-index34.json')
    for lane,u,b in jobs(c):
        for ctl in F.controllers(c):
            key='|'.join((cid,lane,u,ctl));name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';p=CACHE/name
            if c.kind=='REFERENCE':
                src=parent[key];p.write_bytes((R.P.CACHE/src['file']).read_bytes());assert R.sha(p)==src['sha256'];origin='MAIN34_REUSED_BY_HASH'
            else:R.atomic(p,R.clean(score_one(b,c,ctl)));origin='NEW35'
            ix[key]=dict(file=name,sha256=R.sha(p),origin=origin)
    return cid,ix


def score(workers=1):
    verify_freeze();assert not (HERE/'started35.json').exists();z=R.read(HERE/'freeze35.json')
    assert not R.git('status','--porcelain','--',*[str(HERE/n) for n in list(z['source'])+list(z['receipts'])+['freeze35.json','grid35.json']])
    R.atomic(HERE/'started35.json',dict(head=R.git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(exist_ok=False);ix={}
    with ProcessPoolExecutor(workers) as pool:
        for cid,items in pool.map(worker,list(REG)):
            ix.update(items);R.atomic(HERE/'_local/checkpoint35.json',ix);print('scored35',cid,flush=True)
    verify_freeze();R.atomic(HERE/'ledger-index35.json',ix)
    R.atomic(HERE/'completed35.json',dict(status='PASS',files=len(ix),new_files=sum(v['origin']=='NEW35' for v in ix.values()),
        reused_files=sum(v['origin']!='NEW35' for v in ix.values())))


if __name__=='__main__':
    action=sys.argv[1];args=[int(sys.argv[2])] if len(sys.argv)>2 else []
    {'counts':counts,'parity':parity,'prepare':prepare,'score':score}[action](*args)
