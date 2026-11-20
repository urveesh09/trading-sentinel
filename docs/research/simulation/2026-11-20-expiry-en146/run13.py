"""Offline preparation/freeze/checkpointed score, no outcomes before commit."""
from pathlib import Path
from collections import Counter,defaultdict
from dataclasses import replace
import gzip,hashlib,json,platform,subprocess,sys,time
import numpy as np
import round13
import recover12 as Q,run12 as R12,families13 as F,data13 as D,policies13 as P,engine13 as E
HERE=round13.HERE;CACHE=HERE/'_local/score13';SC=('ordinary','adverse','catastrophe')
FILES=('IMPL13.md','families13-proposed.json','round13.py','families13.py','data13.py','policies13.py','engine13.py','fine13.py','provisional13.py','run13.py','test13.py','verify13.py','report13.py')

def clean(o):return R12.clean(o)
def sha(p):return Q.D.sha(p)
def source_sha(p):return R12.source_sha(p)
def git(*args):return subprocess.check_output(['git',*args],cwd=HERE,text=True).strip()
def atomic(path,o):Q.atomic(path,o,str(path).endswith('.gz'))
def read(p):return Q.read(p)
def emit(event,**x):print(json.dumps(dict(event=event,**x)),flush=True)
def sources():return {**{'old/'+k:p for k,p in R12.sources().items()},**{n:HERE/n for n in FILES},'proposal':HERE.parents[2]/'EXPIRY_RESEARCH_EN146_EN155.md'}

def native_rule(c):return next(v.rule() for v in R12.families10.registry() if v.id=='REF:'+c.base)

def run_day(t,c,sc='ordinary',cash=30000.,budget=2500.,entry_delay=0,sell_delay=0):
    if c.family=='REF' and c.base in ('E032_native','EN55_native'):
        r=next(v.rule() for v in R12.families10.registry() if v.id=='REF:'+c.base)
        if entry_delay:r=replace(r,entry_delay=r.entry_delay+entry_delay)
        return R12.lab10.run_day10(t,r,sc,cash,budget,True)
    return E.run_day(t,c,sc,cash,budget,entry_delay=entry_delay,sell_delay=sell_delay)

def ticket(t,p):
    a=R12.ticket(t,p)
    if p.get('unresolved') and not p.get('assumed_writeoff'):
        a['assumed_writeoff']=round(p['entry']*p['open']*E.L4.spec_of(t).lot,2)
    a['mechanism13']=any(e['side']=='SELL' and e['reason'].endswith('13') for e in p['events'])
    return a

def trimmed(t,d):
    a=R12.trimmed(t,d);a['parents']=[ticket(t,p) for p in d['positions']];return a

def wallet(book,c,sc,entry_delay=0,sell_delay=0):
    if c.family=='REF' and c.base in ('E032_native','EN55_native'):
        r=next(v.rule() for v in R12.families10.registry() if v.id=='REF:'+c.base)
        if entry_delay:r=replace(r,entry_delay=r.entry_delay+entry_delay)
        assert sell_delay==0
        return R12.lab10.wallet10(book,r,sc)
    return E.wallet(book,c,sc,entry_delay,sell_delay)

def score_one(book,c):
    native=c.family=='REF' and c.base in ('E032_native','EN55_native')
    days={sc:[trimmed(t,run_day(t,c,sc,budget=E.L7.budget_of(native_rule(c)) if native else 2500.)) for t in book] for sc in SC}
    return dict(days=days,metrics={sc:R12.metrics(ds) for sc,ds in days.items()},
        wallet={sc:wallet(book,c,sc) for sc in SC[:2]},
        entry_plus1=[trimmed(t,run_day(t,c,'adverse',entry_delay=1,budget=E.L7.budget_of(native_rule(c)) if native else 2500.)) for t in book],
        sell_plus1=None if native else [trimmed(t,run_day(t,c,'adverse',sell_delay=1)) for t in book],
        dates=[t.day for t in book],hash=hashlib.sha256(json.dumps(clean(days),sort_keys=True).encode()).hexdigest())

def economic(p):
    return json.dumps(dict(strike=p['strike'],d=p['d'],entry=p['entry_i'],lots=p['lots'],net=p['net'],unresolved=p.get('unresolved',False),
        events=[{k:e[k] for k in ('i','side','price','lots','fees')} for e in p['events']]),sort_keys=True)

def paired(a,b):
    prior={d['day']:d for d in b};diff=[];changes=days=mechanism=0;years=defaultdict(float)
    for d in a:
        z=prior[d['day']];value=round(d['net']-z['net'],2);diff.append(value);years[d['day'][:4]]+=value
        aa=Counter(economic(p) for p in d['parents']);bb=Counter(economic(p) for p in z['parents'])
        n=max(sum((aa-bb).values()),sum((bb-aa).values()));changes+=n;days+=n>0
        mechanism+=sum(p['mechanism13'] for p in d['parents'] if economic(p) not in bb)
    return dict(sum=round(sum(diff),2),without_top2=round(sum(diff)-sum(sorted(diff,reverse=True)[:2]),2),
        changed_parents=changes,changed_days=days,mechanism=mechanism,years={k:round(v,2) for k,v in years.items()},diff=diff)

def checks(records,reg):
    result={};passing=[]
    for c in reg:
        key=c.id+'|NIFTY'
        if c.kind!='CELL' or key not in records:continue
        r=records[key];b=records[c.comparator+'|NIFTY'];p=paired(r['days']['adverse'],b['days']['adverse'])
        recent=paired(r['days']['adverse'][-40:],b['days']['adverse'][-40:]);delay=paired(r['entry_plus1'],b['entry_plus1'])
        activation=p['changed_days'] if c.family in ('EN146','EN148','EN157','EN158','EN159','EN160') else p['mechanism']
        flags=dict(support=p['changed_parents']>=20 and activation>=5,positive_wallet=r['wallet']['adverse']['P']>0,
            no_halt=all(not w['halted'] for w in r['wallet'].values()),paired=p['sum']>0 and p['without_top2']>=0,
            wallet_improvement=r['wallet']['adverse']['P']>b['wallet']['adverse']['P'],recent=recent['sum']>=0 and recent['changed_days']>=5,
            years=sum(v>0 for v in p['years'].values())>=3,drawdown=r['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd'],delay=delay['sum']>0)
        if c.family=='EN155':
            controls=[records[c.id+':mask'+m+'|NIFTY'] for m in ('001','010','100')]
            flags['beats_components']=all(r['wallet']['adverse']['P']>z['wallet']['adverse']['P'] and paired(r['days']['adverse'],z['days']['adverse'])['sum']>0 for z in controls)
        if c.family=='EN148':
            controls=[records[c.id+':static'+str(f)+'|NIFTY'] for f in (.25,.5,.75,1.)]
            flags['beats_static_risk']=all(r['wallet']['adverse']['P']>z['wallet']['adverse']['P'] for z in controls)
        result[c.id]=dict(checks=flags,passed=all(flags.values()),paired=p,recent=recent,delay=delay)
        if all(flags.values()):passing.append((p['without_top2'],r['wallet']['adverse']['liq_dd'],c.id,economic_hash(r)))
    passing.sort(key=lambda a:(-a[0],a[1],a[2]));nom=[];seen=set()
    for value,dd,cid,h in passing:
        if h not in seen:seen.add(h);nom.append(cid)
        if len(nom)==2:break
    return result,nom

def economic_hash(r):return hashlib.sha256(json.dumps([[d['day'],[economic(p) for p in d['parents']]] for d in r['days']['adverse']],sort_keys=True).encode()).hexdigest()

def preflight(B,reg):
    rows={};ranking={}
    for c in reg:
        if c.kind!='CELL':continue
        gate=F.gate(c,'NIFTY')
        if gate:rows[c.id]=dict(status=gate);continue
        n=aff=valid_noise=valid_fit=0;choices=[];r=F.rule(c)
        for t in B['NIFTY']:
            for i in np.flatnonzero(P.signal(t,c)):
                i=int(i);d=int(P.signal(t,c)[i]);n+=1
                room=min(2500.,E.E.BUDGET/r.slots*(r.put_mult if d<0 else r.call_mult)*r.size_k)
                cap=min(3,int(round(r.max_lots*(r.put_mult if d<0 else r.call_mult)*r.size_k)))
                rr=replace(r,max_lots=1 if r.max_lots==1 else cap)
                pick=P.pick(E.L4.spec_of(t),t,i,d,rr,room,30000.,{},[],c)
                aff+=pick is not None;valid_noise+=np.isfinite(t.noise13[i]) and t.noise13[i]>0
                if pick:
                    choices.append((t.day,i,pick[0],pick[1],pick[2]))
                    valid_fit+=P.response(t,i,pick[0]) is not None
        note=''
        if c.family=='EN156' and c.settings['net_goal']==1.:
            note='Known upper target: native premium100 exit preempts net1R; retain as nominal baseline alias, not independent evidence'
        if c.family=='EN155' and c.settings['nonempty_components'].count('1')==1:
            note='Single-component reference; cannot beat its own identical component in the compound nomination track'
        rows[c.id]=dict(status='GEOMETRY',signals=n,affordable=int(aff),valid_noise=int(valid_noise),valid_response_fit=int(valid_fit),activation_note=note)
        if c.family in ('EN146','EN157','EN158'):ranking[c.id]=hashlib.sha256(json.dumps(choices).encode()).hexdigest()
    out=dict(source_dates={u:len(book) for u,book in B.items()},cells=rows,nominal_choice_hashes=ranking,
        existing_funded_option_second_days=2,volume_units_independently_verified=False,constituent_packets_available=False,candidate_profit_inspected=False)
    atomic(HERE/'preflight13.json',out);return out

def prepare():
    import unittest,test13
    assert not (HERE/'score13-started.json').exists()
    test=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test13));assert test.wasSuccessful()
    Q.verify_source();B,bindings=D.load();reg=F.registry();preflight(B,reg);parity=0
    for b in ('S','T','B0','B1'):
        c=F.Config('REF:'+b,'REF',{},b,'REFERENCE','REF:'+b)
        for u in ('NIFTY','SENSEX'):
            if F.gate(c,u):continue
            for t in B[u]:
                for sc in SC:
                    a=E.run_day(t,c,sc);z=R12.E.run_day(t,F.OLD.Config('OLD','REF',{},b,'REFERENCE'),sc)
                    assert R12.score9.canon_day(a)==R12.score9.canon_day(z),(b,u,t.day,sc)
                    parity+=1
    assert R12.score8.array_manifest({k:B[k] for k in ('NIFTY','SENSEX')})==read(round13.R12/'freeze12.json')['arrays']
    atomic(HERE/'acceptance13.json',dict(status='PASS',unit_tests=test.testsRun,predecessor_arm_days=parity,raw_arrays_match=True,whole_pipeline_before_freeze=True))
    freeze=dict(status='FROZEN_NOT_SCORED',files={k:source_sha(p) for k,p in sources().items()},data=bindings,
        archive_sha=Q.D.sha(Q.D.ZIP),source_db_sha=Q.D.sha(Q.D.DB),registry=[F.binding(c) for c in reg],
        preflight_sha=source_sha(HERE/'preflight13.json'),acceptance_sha=source_sha(HERE/'acceptance13.json'),
        python=platform.python_version(),numpy=np.__version__,candidate_cells=162,dates={u:[t.day for t in book] for u,book in B.items()})
    assert not (HERE/'freeze13.json').exists();atomic(HERE/'freeze13.json',freeze);emit('frozen',registry=len(reg),candidate_cells=162,parity=parity)

def verify_freeze():
    Q.verify_source();f=read(HERE/'freeze13.json')
    for k,p in sources().items():assert source_sha(p)==f['files'][k],k
    for p,h in f['data'].items():assert sha(p)==h,p
    assert sha(Q.D.ZIP)==f['archive_sha'] and sha(Q.D.DB)==f['source_db_sha']
    for n in ('preflight','acceptance'):assert source_sha(HERE/(n+'13.json'))==f[n+'_sha']
    return f

class Records:
    def __init__(self,index):self.index=index;self.refs={}
    def __iter__(self):return iter(self.index)
    def __len__(self):return len(self.index)
    def __contains__(self,k):return k in self.index
    def __getitem__(self,k):
        if k in self.refs:return self.refs[k]
        p=CACHE/self.index[k]['file'];assert sha(p)==self.index[k]['sha256'];r=read(p)
        if k.startswith('REF:'):self.refs[k]=r
        return r

def score():
    verify_freeze();assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES],str(HERE/'freeze13.json')),'commit freeze first'
    marker=HERE/'score13-started.json';CACHE.mkdir(exist_ok=True)
    if not marker.exists():atomic(marker,dict(head=git('rev-parse','HEAD'),utc=time.time()))
    statepath=CACHE/'state.json';s=read(statepath) if statepath.exists() else dict(index={},done=[],trials=[],summary={},signatures={})
    B,bindings=D.load();assert bindings==read(HERE/'freeze13.json')['data'];reg=F.registry()
    for n,c in enumerate(reg):
        for u,book in B.items():
            key=c.id+'|'+u
            if key in s['done']:continue
            gate=F.gate(c,u)
            sig=u+'|'+F.fingerprint(c)
            if gate:trial=dict(key=key,status=gate)
            elif sig in s['signatures']:
                alias=s['signatures'][sig];s['index'][key]=s['index'][alias];s['summary'][key]=s['summary'][alias];trial=dict(key=key,status='ALIAS',alias=alias)
            else:
                r=score_one(book,c);name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';atomic(CACHE/name,r)
                s['index'][key]=dict(file=name,sha256=sha(CACHE/name));s['signatures'][sig]=key
                s['summary'][key]=dict(metrics=r['metrics'],wallet={sc:{k:v for k,v in w.items() if k!='days'} for sc,w in r['wallet'].items()},hash=economic_hash(r))
                trial=dict(key=key,status='SCORED')
            s['done'].append(key);s['trials'].append(trial);atomic(statepath,s)
        emit('score_progress',processed=n+1,of=len(reg),ledgers=len(s['index']))
    records=Records(s['index']);ck,nom=checks(records,reg)
    atomic(HERE/'results13.json',dict(head=git('rev-parse','HEAD'),configs=s['summary'],checks=ck,nominated=nom,trials=s['trials'],unique_calculations=len(s['signatures'])))
    atomic(HERE/'ledger-index13.json',s['index'])
    tmp=HERE/'anatomy13.partial'
    with tmp.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as z:
            z.write(b'{')
            for i,key in enumerate(records):
                if i:z.write(b',')
                z.write(json.dumps(key).encode()+b':'+json.dumps(clean(records[key]),sort_keys=True,separators=(',',':')).encode())
            z.write(b'}')
    tmp.replace(HERE/'anatomy13.json.gz');atomic(HERE/'archive13.json',dict(sha256=sha(HERE/'anatomy13.json.gz'),ledgers=len(records)))
    emit('score_complete',ledgers=len(records),nominated=nom)

if __name__=='__main__':{'prepare':prepare,'score':score}[sys.argv[1]]()
