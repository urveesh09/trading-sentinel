"""Registered offline preparation, immutable scoring and bounded archives."""
from pathlib import Path
from dataclasses import asdict
from collections import Counter
import gzip,hashlib,json,sys,time,platform
import numpy as np
import round18 as V
import families17 as F,data18 as D,risk17 as R,engine18 as E
HERE=V.HERE;CACHE=HERE/'_local/score18';X=V.X;A=V.A
read,atomic,sha,source_sha,clean,git=V.read,V.atomic,V.sha,V.source_sha,V.clean,V.git
FILES=('PLAN18.md','IMPL18.md','round18.py','data18.py','manage18.py','engine18.py','run18.py','evaluate18.py','verify18.py','report18.py','test18.py','audit18.py','stress18.py')
BOOKS=None

def sources():return {**{'original17/'+k:p for k,p in V.OLD.sources().items()},**{n:HERE/n for n in FILES},'original17/freeze':V.PREV/'freeze17.json','original17/invalidation':V.PREV/'invalidated17.json'}

def emit(event,**kw):print(json.dumps(dict(event=event,**kw)),flush=True)

def load():
    global BOOKS
    BOOKS,bindings=D.load();D.prepare_nulls(BOOKS);return BOOKS,bindings

def trim(d):
    z={k:v for k,v in d.items() if k!='groups'};groups=[]
    for g in d['groups']:
        a={k:v for k,v in g.items() if k not in ('anchor','r')};a['r']=asdict(g['r']);a['anchor_pid']=g['anchor']['pid'];groups.append(a)
    z['groups']=groups;return clean(z)

def metric(days):
    by={};parents=[]
    for d in days:
        by[d['day'][:4]]=round(by.get(d['day'][:4],0)+d['net'],2)
        for cid in {g['cid'] for g in d['groups']}:
            parents.append(round(sum(p['net']-p['entry']*p['open']*V.L4.SPECS[d['und']].lot for g in d['groups'] if g['cid']==cid for p in g['positions']),2))
    nets=sorted([d['net'] for d in days],reverse=True);total=round(sum(nets),2);fees=round(sum(e['fees'] for d in days for e in d['bank']['events'])/100,2)
    loss=-sum(min(0,v) for v in parents)
    return dict(net=total,without_best=round(total-max([0.,*nets]),2),without_top2=round(total-sum(max(0,x) for x in nets[:2]),2),
                trades=len(parents),wins=sum(v>0 for v in parents),by_year=by,fees=fees,worst=min([0.,*nets]),
                unresolved=sum(d['unresolved'] for d in days),profit_factor=round(sum(max(0,v) for v in parents)/loss,4) if loss else None,
                sessions=len(days))

def translate(d,cash):
    z=json.loads(json.dumps(d));offset=R.paise(cash)-z['bank']['opening']
    z['bank']['opening']+=offset;z['bank']['cash']+=offset;z['bank']['min_cash']+=offset
    for e in z['bank']['events']:e['cash']+=offset
    for m in z['marks']:m['cash']+=offset
    return z

def score_one(book,c):
    setting=F.settings(c);memo={}
    def day(t,sc,budget,cash=30000,**kw):
        key=(t.und,t.day,sc,R.paise(budget),tuple(sorted(kw.items())))
        if key not in memo:memo[key]=trim(E.run_day(t,c,sc,30000,budget,**kw))
        return translate(memo[key],cash)
    initial,_=R.allowance(setting,3000000,0);budget=R.rupees(initial)
    days={sc:[day(t,sc,budget) for t in book] for sc in ('ordinary','adverse','catastrophe')};wallet={}
    for sc in ('ordinary','adverse'):
        P=peak=W=DD=0.;rows=[];carry_block=False
        for t in book:
            cash=round(30000+P-W,2);D0,scale=R.allowance(setting,R.paise(cash),peak-P)
            if carry_block:D0=0
            z=day(t,sc,R.rupees(D0),cash)
            DD=max(DD,peak-P-min(0,z['marked_worst']));P=round(P+z['net'],2);peak=max(peak,P);W=R.rupees(R.sweep(R.paise(P),R.paise(W),setting['sweep']))
            rows.append(dict(day=t.day,und=t.und,P=P,W=W,scale=scale,budget=R.rupees(D0),carry_block=carry_block,result=z))
            carry_block=carry_block or z['unresolved']>0
        wallet[sc]=dict(P=P,swept=W,wallet=round(30000+P-W,2),liq_dd=round(DD,2),halted=sum(x['budget']==0 for x in rows),
                        first_halt=next((x['day'] for x in rows if x['budget']==0),None),days=rows)
    return dict(days=days,metrics={sc:metric(ds) for sc,ds in days.items()},wallet=wallet,
                entry_plus1=[day(t,'adverse',budget,entry_delay=1) for t in book],sell_plus1=[day(t,'adverse',budget,sell_delay=1) for t in book])

class Records:
    def __init__(self,index):self.index=index
    def __iter__(self):return iter(self.index)
    def __contains__(self,k):return k in self.index
    def __len__(self):return len(self.index)
    def __getitem__(self,k):
        p=CACHE/self.index[k]['file'];assert sha(p)==self.index[k]['sha256'];return read(p)

def prepare():
    import unittest,test18
    assert not (HERE/'score18-started.json').exists();suite=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test18));assert suite.wasSuccessful()
    X.verify_freeze();books,bindings=load();reg=F.registry();preflight={};parity=0
    manifest=X.R.O.R12.score8.array_manifest({u:books[u] for u in ('NIFTY','SENSEX')})
    assert manifest==read(X.R.HERE/'array-parity14.json')['array_manifest']
    assert bindings==read(X.HERE/'freeze16.json')['data']
    atomic(HERE/'array-parity18.json',dict(status='PASS',array_manifest=manifest,raw_arrays_equal_prior14=True,binding_equal_prior16=True))
    corrected=read(X.HERE/'corrected-references15.json.gz');old=A.Records(read(A.HERE/'ledger-index15.json'))
    assert sha(X.HERE/'corrected-references15.json.gz')==read(X.HERE/'final-view15.json')['corrected_reference_archive_sha']
    # Reproduce the immutable old references, never interpret a new cash contract as old parity.
    for u,book in books.items():
        if u=='BOTH':continue
        for parent in ('N','S','CROSS'):
            if u!='NIFTY' and parent=='S':continue
            c=X.F.Config('REF:'+parent,'REF',{},parent,'REFERENCE')
            reference=corrected['REF:N|'+u] if parent=='N' else old['REF:'+parent+'|'+u]
            expected={sc:{d['day']:d for d in reference['days'][sc]} for sc in ('ordinary','adverse')}
            for t in book:
                for sc in ('ordinary','adverse'):
                    a=X.day(t,c,sc)
                    assert clean(A.trim(t,a))==expected[sc][t.day],(parent,u,t.day,sc)
                    parity+=1
            emit('prior_reference',cohort=u,parent=parent,arm_days=parity)
    for c in reg:
        if c.kind!='CELL':continue
        s=F.settings(c);rows={}
        for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
            count=afford=multi=0
            for t in books[u]:
                for i,p in D.plans(t,s['parent']).items():
                    q=E.entry_plan(t,i,p,s)
                    if q is None:continue
                    cap=min(s['initial_cap'],s['day_ceiling'])*s.get('initial_fraction',1.);n=R.fit(V.L4.spec_of(t),q['limit'],R.paise(cap),3000000,1 if s['lot_cap']=='ONE' else 3 if s['lot_cap']=='THREE' else 100000)
                    count+=1;afford+=n>0;multi+=n>=2
            rows[u]=dict(opportunities=count,affordable=afford,multi_lot=multi,note='Causal opportunity counts,not funded independent parents or financial support')
        preflight[c.id]=rows
    atomic(HERE/'preflight18.json',dict(status='PASS',cells=preflight,financial_candidate_results_inspected=False,scope={u:len(v) for u,v in books.items()}))
    atomic(HERE/'acceptance18.json',dict(status='PASS',tests=suite.testsRun,prior_reference_arm_days=parity,new_capital_contract_parity_claim=False))
    atomic(HERE/'evidence-limits18.json',dict(status='NORMALIZED_BAR_RESEARCH',dated_contracts='UNAVAILABLE',normalized_lots=dict(NIFTY=65,SENSEX=20),quote_expiries=1,
           exact_multi_lot_execution='UNAVAILABLE',all_existing_history='EXPOSED',market_scope='197NIFTY+63SENSEX;24transport separate;260-date union restricted'))
    f=dict(files={k:source_sha(p) for k,p in sources().items()},registry=[F.bind(c) for c in reg],effective={c.id:F.settings(c) for c in reg},data=bindings,
           dates={u:[t.day for t in b] for u,b in books.items()},python=platform.python_version(),numpy=np.__version__,prior_head=git('rev-parse','HEAD'),
           receipts={n:source_sha(HERE/n) for n in ('preflight18.json','acceptance18.json','evidence-limits18.json','array-parity18.json')},prior_freeze_sha=sha(X.HERE/'freeze16.json'),arrays=manifest,
           prior_archives={str(p):sha(p) for p in (X.HERE/'corrected-references15.json.gz',A.HERE/'ledgers15.json.gz')})
    assert not (HERE/'freeze18.json').exists();atomic(HERE/'freeze18.json',f);emit('FROZEN',cells=188,configs=len(reg),canonical=len({F.signature(c) for c in reg}),parity=parity)

def verify_freeze():
    f=read(HERE/'freeze18.json');X.verify_freeze()
    for k,p in sources().items():assert source_sha(p)==f['files'][k],k
    for k,v in f['receipts'].items():assert source_sha(HERE/k)==v,k
    for k,v in f['prior_archives'].items():assert sha(Path(k))==v,k
    assert f['registry']==clean([F.bind(c) for c in F.registry()]);assert f['effective']==clean({c.id:F.settings(c) for c in F.registry()})

def score():
    verify_freeze();assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES],str(HERE/'freeze18.json')),'Commit frozen source before score'
    CACHE.mkdir(parents=True,exist_ok=True);start=HERE/'score18-started.json'
    if not start.exists():atomic(start,dict(head=git('rev-parse','HEAD'),utc=time.time()))
    statepath=CACHE/'state.json';state=read(statepath) if statepath.exists() else dict(index={},done=[],aliases={},trials=[])
    books,bindings=load();assert bindings==read(HERE/'freeze18.json')['data'];reg=F.registry()
    for n,c in enumerate(reg):
        scopes=('NIFTY','SENSEX','SENSEX_TRANSPORT','BOTH') if c.family==195 else ('NIFTY','SENSEX','SENSEX_TRANSPORT')
        for u in scopes:
            key=c.id+'|'+u
            if key in state['done']:continue
            sig=u+'|'+F.signature(c)
            if sig in state['aliases']:
                alias=state['aliases'][sig];state['index'][key]=state['index'][alias];trial=dict(key=key,status='ALIAS',alias=alias)
            else:
                a=score_one(books[u],c);name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';atomic(CACHE/name,a)
                state['index'][key]=dict(file=name,sha256=sha(CACHE/name));state['aliases'][sig]=key;trial=dict(key=key,status='SCORED')
            state['done'].append(key);state['trials'].append(trial);atomic(statepath,state)
        emit('progress',config=n+1,total=len(reg),ledgers=len(state['index']))
    records=Records(state['index']);checks,noms=__import__('evaluate18').evaluate(records,reg)
    atomic(HERE/'ledger-index18.json',state['index']);atomic(HERE/'results18.json',dict(checks=checks,nominated=noms,trials=state['trials'],head=git('rev-parse','HEAD')))
    archives=[];keys=list(records)
    for batch in range(0,len(keys),200):
        part=HERE/f'ledgers18-{batch//200:02d}.json.gz';atomic(part,{k:records[k] for k in keys[batch:batch+200]});archives.append(dict(file=part.name,sha256=sha(part),records=keys[batch:batch+200]))
    atomic(HERE/'archives18.json',dict(parts=archives,ledgers=len(records)));emit('COMPLETE',ledgers=len(records),nominated=noms)

if __name__=='__main__':{'prepare':prepare,'score':score}[sys.argv[1]]()
