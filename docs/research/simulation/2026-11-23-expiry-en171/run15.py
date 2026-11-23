"""Immutable offline preparation, checkpointed financial score and receipts."""
from pathlib import Path
from dataclasses import asdict
from collections import Counter
import gzip,hashlib,json,sys,time,platform
import numpy as np
import round15 as V
import data15 as D,families15 as F,policies15 as P,engine15 as E,quote15 as Q,signals15 as S
R=V.R14;HERE=V.HERE;CACHE=HERE/'_local/score15';SC=('ordinary','adverse','catastrophe')
read,atomic,sha,source_sha,clean,git=R.read,R.atomic,R.sha,R.source_sha,R.clean,R.git
FILES=('PLAN15.md','IMPL15.md','round15.py','data15.py','families15.py','policies15.py','signals15.py','manage15.py','engine15.py','quote15.py','test15.py','run15.py','evaluate15.py','verify15.py','report15.py','preparation15.json')
def emit(event,**x):print(json.dumps(dict(event=event,**x)),flush=True)

def sources():return {**{'prior/'+k:p for k,p in R.sources().items()},**{n:HERE/n for n in FILES},'proposal_grid':V.PROPOSAL/'family-grid.json','proposal_families':V.PROPOSAL/'FAMILIES.md','proposal_protocol':V.PROPOSAL/'PROTOCOL.md'}

def day(t,c,sc='ordinary',cash=30000.,budget=2500.,entry_delay=0,sell_delay=0,clock='strict'):
    return E.run_day(t,c,sc,cash,budget,entry_delay=entry_delay,sell_delay=sell_delay,clock=clock)

def trim(t,d):
    a=R.trim(t,d)
    for z,p in zip(a['parents'],d['positions']):
        z.update(mechanisms15=p.get('mechanisms15',[]),mechanism15=any(e['kind'] not in ('PROBATION_CHECK',) for e in p.get('mechanisms15',[])),
                 entry_minute15=p['entry_minute15'],clock15=p['clock15'],meta15=p.get('meta14',{}),
                 age_minutes15=(float(t.minute[p['exit_i']]-1)-p['entry_minute15']) if p.get('exit_i') is not None else None)
    return a

def wallet(book,c,sc):
    net=peak=swept=dd=0.;rows=[]
    for t in book:
        cash=30000+net-swept;scale=E.lab9.scale_of(peak-net);budget=min(cash,2500*scale);d=day(t,c,sc,cash,budget)
        dd=max(dd,peak-net-min(0.,d['marked_worst']));net=round(net+d['net'],2);peak=max(peak,net);swept=round(max(swept,.5*max(net,0)),2)
        rows.append(dict(day=t.day,net=d['net'],P=net,W=swept,scale=scale,budget=budget,trades=d['trades'],parents=trim(t,d)['parents']))
    return dict(P=net,swept=swept,wallet=round(30000+net-swept,2),liq_dd=round(dd,2),halted=sum(a['scale']==0 for a in rows),first_halt=next((a['day'] for a in rows if a['scale']==0),None),days=rows)

def score_one(book,c):
    days={sc:[trim(t,day(t,c,sc)) for t in book] for sc in SC}
    return dict(days=days,metrics={sc:R.O.R12.metrics(ds) for sc,ds in days.items()},wallet={sc:wallet(book,c,sc) for sc in SC[:2]},
                entry_plus1=[trim(t,day(t,c,'adverse',entry_delay=1)) for t in book],sell_plus1=[trim(t,day(t,c,'adverse',sell_delay=1)) for t in book])

class Records:
    def __init__(self,index):self.index=index;self.refs={}
    def __iter__(self):return iter(self.index)
    def __len__(self):return len(self.index)
    def __contains__(self,k):return k in self.index
    def __getitem__(self,k):
        if k in self.refs:return self.refs[k]
        p=CACHE/self.index[k]['file'];assert sha(p)==self.index[k]['sha256'];a=read(p)
        if k.startswith('REF:'):self.refs[k]=a
        return a

def prepare():
    import unittest,test15
    assert not (HERE/'score15-started.json').exists()
    suite=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test15));assert suite.wasSuccessful()
    R.verify_freeze();books,bindings=D.load();reg=F.registry();S.prepare_nulls(books,reg);parity=0;clock=[];preflight={}
    for b in ('S','T','B1','TAIL','CROSS','SHARED'):
        c=next(c for c in reg if c.id=='REF:'+b)
        for u,book in books.items():
            if F.gate(c,u):continue
            for t in book:
                for sc in SC:
                    a=day(t,c,sc,clock='legacy');z=R.day(t,P.template(b),sc)
                    assert R.O.R12.score9.canon_day(a)==R.O.R12.score9.canon_day(z),(b,u,t.day,sc);parity+=1
                    if sc=='adverse':
                        strict=day(t,c,sc);clock.append(dict(base=b,cohort=u,day=t.day,legacy_net=z['net'],strict_net=strict['net'],difference=round(strict['net']-z['net'],2)))
        emit('reference_parity',base=b,arm_days=parity)
    for c in reg:
        if c.kind!='CELL':continue
        rows={}
        for u,book in books.items():
            gate=F.gate(c,u)
            if gate:rows[u]=dict(status=gate);continue
            count=afford=0
            for t in book:
                a=S.entries(t,c)[0] if c.family in ('EN173','EN174') else P.base_signals(c,t)
                for i in np.flatnonzero(a):
                    i=int(i)
                    if not 780<=t.minute[i]<900:continue
                    state=E.initial();choice=P.decision(t,i,c,state,2500)
                    if choice is None:continue
                    d,r,m,tag=choice;count+=1;room=min(2500,2500/r.slots)
                    afford+=P.pick(E.L4.spec_of(t),t,i,d,r,room,30000,m,[],c) is not None
            rows[u]=dict(status='BAR_PROXY',signal_decisions=count,affordable_decisions=afford,activity='possible decisions; not distinct funded parents or a statistical sample')
        preflight[c.id]=rows
    atomic(HERE/'preflight15.json',dict(cells=preflight,scope={u:len(b) for u,b in books.items()},financial_candidate_results_inspected=False))
    atomic(HERE/'clock-baseline15.json',dict(status='PASS',rows=clock,note='Reference-only clock effects, before candidate scoring'))
    atomic(HERE/'quote-availability15.json',Q.availability())
    atomic(HERE/'dated-contract15.json',dict(status='UNAVAILABLE',reason='Normalized source arrays/fees do not include verified dated per-contract lot/tick/fee schedules. No current lot backfilled over history.',normalized_lots={'NIFTY':65,'SENSEX':20},financial_dated_score=False))
    atomic(HERE/'acceptance15.json',dict(status='PASS',tests=suite.testsRun,legacy_reference_arm_days=parity))
    raw=R.O.R12.score8.array_manifest({u:books[u] for u in ('NIFTY','SENSEX')});assert raw==read(R.HERE/'array-parity14.json')['array_manifest']
    freeze=dict(files={k:source_sha(p) for k,p in sources().items()},data=bindings,registry=[F.binding(c) for c in reg],
                rules={c.id:{u:asdict(P.rule(c,b[0])) for u,b in books.items() if not F.gate(c,u)} for c in reg},
                source_db=sha(R.O.Q.D.DB),source_zip=sha(R.O.Q.D.ZIP),dates={u:[t.day for t in b] for u,b in books.items()},arrays=raw,
                python=platform.python_version(),numpy=np.__version__,prior_head=git('rev-parse','HEAD'),
                shared_early_rules={c.id:asdict(P.base_rule(c.settings.get('early_banker','S'))) for c in reg if c.parent in ('SHARED','COMBINED')},
                receipts={n:source_sha(HERE/n) for n in ('preflight15.json','clock-baseline15.json','quote-availability15.json','dated-contract15.json','acceptance15.json')})
    assert not (HERE/'freeze15.json').exists();atomic(HERE/'freeze15.json',freeze);emit('FROZEN',cells=80,configs=len(reg),parity=parity)

def verify_freeze():
    f=read(HERE/'freeze15.json')
    for k,p in sources().items():assert source_sha(p)==f['files'][k],k
    for n,h in f['receipts'].items():assert source_sha(HERE/n)==h,n
    assert sha(R.O.Q.D.DB)==f['source_db'] and sha(R.O.Q.D.ZIP)==f['source_zip']
    assert f['registry']==clean([F.binding(c) for c in F.registry()])

def score():
    verify_freeze();assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES],str(HERE/'freeze15.json')),'Commit frozen sources first'
    CACHE.mkdir(parents=True,exist_ok=True)
    if not (HERE/'score15-started.json').exists():atomic(HERE/'score15-started.json',dict(head=git('rev-parse','HEAD'),utc=time.time()))
    p=CACHE/'state.json';state=read(p) if p.exists() else dict(index={},trials=[],done=[],signatures={});books,bindings=D.load();assert bindings==read(HERE/'freeze15.json')['data'];reg=F.registry();S.prepare_nulls(books,reg)
    for n,c in enumerate(reg):
        for u,book in books.items():
            key=c.id+'|'+u
            if key in state['done']:continue
            gate=F.gate(c,u);sig=u+'|'+F.signature(c)
            if gate:trial=dict(key=key,status=gate)
            elif sig in state['signatures']:
                alias=state['signatures'][sig];state['index'][key]=state['index'][alias];trial=dict(key=key,status='ALIAS',alias=alias)
            else:
                result=score_one(book,c);name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';atomic(CACHE/name,result)
                state['index'][key]=dict(file=name,sha256=sha(CACHE/name));state['signatures'][sig]=key;trial=dict(key=key,status='SCORED')
            state['trials'].append(trial);state['done'].append(key);atomic(p,state)
        emit('progress',config=n+1,total=len(reg),ledgers=len(state['index']))
    records=Records(state['index']);checks,nominated=__import__('evaluate15').evaluate(records,reg)
    atomic(HERE/'ledger-index15.json',state['index']);atomic(HERE/'results15.json',dict(checks=checks,nominated=nominated,trials=state['trials'],head=git('rev-parse','HEAD')))
    tmp=HERE/'ledgers15.partial'
    with tmp.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as z:
            z.write(b'{')
            for n,key in enumerate(records):
                if n:z.write(b',')
                z.write(json.dumps(key).encode()+b':'+json.dumps(clean(records[key]),sort_keys=True,separators=(',',':')).encode())
            z.write(b'}')
    tmp.replace(HERE/'ledgers15.json.gz');atomic(HERE/'archive15.json',dict(sha256=sha(HERE/'ledgers15.json.gz'),ledgers=len(records)))
    emit('COMPLETE',ledgers=len(records),nominated=nominated)

if __name__=='__main__':{'prepare':prepare,'score':score}[sys.argv[1]]()
