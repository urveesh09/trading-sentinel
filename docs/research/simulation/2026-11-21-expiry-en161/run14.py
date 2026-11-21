"""Frozen preparation, checkpointed one-score grid and portable ledgers."""
from pathlib import Path
from collections import Counter,defaultdict
from dataclasses import replace,asdict
import hashlib,json,gzip,sys,time,platform
import numpy as np
import round14 as V
import run13 as O,families14 as F,data14 as D,engine14 as E,policies14 as P,models14 as M
HERE=V.HERE;CACHE=HERE/'_local/score14';SC=('ordinary','adverse','catastrophe');PANELS={}
read=O.read;atomic=O.atomic;sha=O.sha;source_sha=O.source_sha;clean=O.clean;git=O.git
FILES=('round14.py','families14.py','data14.py','policies14.py','engine14.py','models14.py','run14.py','test14.py','verify14.py','report14.py','IMPL14.md','preparation14.json')

def sources():return {**{'prior/'+k:v for k,v in O.sources().items()},**{n:HERE/n for n in FILES},'proposal':V.AUDIT/'FAMILIES_EN161_EN170.md','grid':V.AUDIT/'family-grid.json','prefix_fix':V.AUDIT/'prefix14.py'}
def emit(event,**kw):print(json.dumps(dict(event=event,**kw)),flush=True)

def native_config(c):return next(a for a in O.F.registry() if a.id==c.id)
def day(t,c,scenario='ordinary',cash=30000.,budget=2500.,entry_delay=0,sell_delay=0,model=None):
    if c.base in ('E032_native','EN55_native'):return O.run_day(t,native_config(c),scenario,cash,budget,entry_delay,sell_delay)
    return E.run_day(t,c,scenario,cash,budget,entry_delay=entry_delay,sell_delay=sell_delay,model=model)

def trim(t,d):
    a=O.trimmed(t,d)
    for z,p in zip(a['parents'],d['positions']):
        z['mechanism14']=bool(p.get('mechanisms14'));z['mechanisms14']=p.get('mechanisms14',[]);z['funded14']=p.get('funded14',False);z['meta14']=p.get('meta14',{});z['model_decided14']=p.get('model_decided14',False);z['action14']=p.get('action14')
    return a

def model_for(book,c,scenario,t):
    if c.family!='EN168':return None
    key=(t.und,scenario)
    if key not in PANELS:
        p=HERE/'_local'/('panel14-'+t.und+'-'+scenario+'.json.gz')
        if p.exists():PANELS[key]=read(p)
        else:PANELS[key]=M.build(book,scenario);atomic(p,PANELS[key])
    return M.predictor(PANELS[key],t.day,c.settings['continuation_age'],c.settings['ridge'],P.control(c)=='PERMUTED')

def wallet(book,c,scenario):
    if c.base in ('E032_native','EN55_native'):return O.wallet(book,native_config(c),scenario)
    net=swept=peak=dd=0.;rows=[]
    for t in book:
        cash=30000+net-swept;scale=E.lab9.scale_of(peak-net);budget=min(cash,2500*scale);model=model_for(book,c,scenario,t)
        d=day(t,c,scenario,cash,budget,model=model);dd=max(dd,peak-net-min(0,d['marked_worst']));net=round(net+d['net'],2);peak=max(peak,net);swept=round(max(swept,.5*max(net,0)),2)
        rows.append(dict(day=t.day,net=d['net'],P=net,W=swept,scale=scale,budget=budget,trades=d['trades'],parents=trim(t,d)['parents']))
    return dict(P=net,swept=swept,wallet=round(30000+net-swept,2),liq_dd=round(dd,2),halted=sum(r['scale']==0 for r in rows),first_halt=next((r['day'] for r in rows if r['scale']==0),None),days=rows)

def budget(c):return E.L7.budget_of(O.native_rule(native_config(c))) if c.base in ('E032_native','EN55_native') else 2500.
def score_one(book,c):
    days={};model_stats={}
    for sc in SC:
        ds=[];stats=Counter()
        for t in book:
            model=model_for(book,c,sc,t);d=day(t,c,sc,budget=budget(c),model=model);ds.append(trim(t,d))
            if model:
                stats.update(decisions=model.calls,qualified=model.qualified,continues=model.continues)
                stats['max_prior_states']=max(stats['max_prior_states'],len(model.rows))
        days[sc]=ds;model_stats[sc]=dict(stats)
    native=c.base in ('E032_native','EN55_native')
    return dict(days=days,metrics={sc:O.R12.metrics(ds) for sc,ds in days.items()},wallet={sc:wallet(book,c,sc) for sc in SC[:2]},entry_plus1=[trim(t,day(t,c,'adverse',budget=budget(c),entry_delay=1,model=model_for(book,c,'adverse',t))) for t in book],sell_plus1=None if native else [trim(t,day(t,c,'adverse',budget=budget(c),sell_delay=1,model=model_for(book,c,'adverse',t))) for t in book],model_stats=model_stats)

def pair(a,b):return O.paired(a,b)
def checks(records,reg):
    out={};eligible=[]
    for c in reg:
        k=c.id+'|NIFTY'
        if c.kind!='CELL' or k not in records:continue
        a=records[k];b=records[c.comparator+'|NIFTY'];p=pair(a['days']['adverse'],b['days']['adverse']);recent=pair(a['days']['adverse'][-40:],b['days']['adverse'][-40:]);delay=pair(a['entry_plus1'],b['entry_plus1'])
        management=c.family in ('EN161','EN163','EN168','EN169');states=p['mechanism']
        # Parent signature mechanism14 is counted separately, not inherited13.
        changed=[]
        prior={d['day']:d for d in b['days']['adverse']}
        for d in a['days']['adverse']:
            old={O.economic(z) for z in prior[d['day']]['parents']}
            changed.extend(z for z in d['parents'] if O.economic(z) not in old)
        mechanism=sum(z.get('mechanism14',False) for z in changed)
        support=(mechanism>=10 if management else p['changed_parents']>=20)
        risk=c.family=='EN164';flags=dict(support=support,positive=all(a['wallet'][sc]['P']>0 for sc in SC[:2]),no_halt=all(not a['wallet'][sc]['halted'] for sc in SC[:2]))
        if risk:
            flags['retains_profit']=all(b['wallet'][sc]['P']>0 and a['wallet'][sc]['P']>=.9*b['wallet'][sc]['P'] for sc in SC[:2]);flags['risk_reduced']=all(a['wallet'][sc]['liq_dd']<b['wallet'][sc]['liq_dd'] for sc in SC[:2])
        else:
            flags.update(paired=p['sum']>0,wallet=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd'],recent=recent['sum']>=0,delay=delay['sum']>0)
        if c.family=='EN168':flags['trained']=a['model_stats']['adverse'].get('qualified',0)>0
        if c.family=='EN170' and all(c.settings.values()):
            controls=[records[cid+'|NIFTY'] for cid in ('EN170:0001','EN170:0002','EN170:0003','EN170:0005')]
            flags['beats_components']=all(pair(a['days']['adverse'],v['days']['adverse'])['sum']>0 for v in controls)
        risk_check=None
        if c.family=='EN167':risk_check=dict(support=support,positive=flags['positive'],no_halt=flags['no_halt'],retains_profit=all(b['wallet'][sc]['P']>0 and a['wallet'][sc]['P']>=.9*b['wallet'][sc]['P'] for sc in SC[:2]),risk_reduced=all(a['wallet'][sc]['liq_dd']<b['wallet'][sc]['liq_dd'] for sc in SC[:2]))
        primary_pass=all(flags.values());risk_pass=bool(risk_check and all(risk_check.values()));passed=primary_pass or risk_pass
        out[c.id]=dict(checks=flags,risk_screen=risk_check,passed=passed,passed_as=('RISK' if risk or (risk_pass and not primary_pass) else 'ENTRY_EXIT') if passed else None,paired=p,recent=recent,delay=delay,mechanism14=mechanism,track='RISK' if risk else 'COMBINATION' if c.family=='EN170' else 'ENTRY_EXIT',status='DEVELOPMENT_SCREEN_PASS' if passed else 'INCONCLUSIVE' if not support or (c.family=='EN168' and not flags.get('trained')) else 'FAIL')
        if passed:eligible.append((p['sum'] if not risk and not(risk_pass and not primary_pass) else b['wallet']['adverse']['liq_dd']-a['wallet']['adverse']['liq_dd'],c.id,O.economic_hash(a)))
    eligible.sort(reverse=True);nom=[];seen=set()
    for _,cid,h in eligible:
        if h not in seen:nom.append(cid);seen.add(h)
        if len(nom)==2:break
    return out,nom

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

def setup_nulls(B,reg):
    for u,book in B.items():
        for t in book:t.null14={}
        for c in reg:
            if c.family!='EN165' or P.control(c) not in ('RANDOM','RANDOM_TIME'):continue
            base=F.Config(c.id,c.family,{k:v for k,v in c.settings.items() if k!='control'})
            arrays=[P.breadth(t,base).copy() for t in book];locations=[(z,int(i)) for z,a in enumerate(arrays) for i in np.flatnonzero(a)]
            labels=[int(arrays[z][i]) for z,i in locations];rng=np.random.default_rng(20261121)
            if P.control(c)=='RANDOM':
                labels=rng.permutation(labels)
                for (z,i),d in zip(locations,labels):arrays[z][i]=d
            else:
                for z,(t,a) in enumerate(zip(book,arrays)):
                    sides=[int(a[i]) for i in np.flatnonzero(a)];a[:]=0;used=set()
                    for d in sides:
                        valid=[int(i) for i in np.flatnonzero((t.minute>=780)&(t.minute<870)) if i not in used and E.L4._avail(t,int(i),d)]
                        if valid:i=int(rng.choice(valid));a[i]=d;used.add(i)
            for t,a in zip(book,arrays):t.null14[P.key(c)]=a

def prepare():
    import unittest,test14
    assert not (HERE/'score14-started.json').exists()
    suite=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test14));assert suite.wasSuccessful()
    O.verify_freeze();B,bindings=D.load();reg=F.registry();setup_nulls(B,reg);preflight={};parity=0
    for c in reg:
        if c.kind!='CELL':continue
        counts={}
        for u,book in B.items():
            gate=F.gate(c,u)
            if gate:counts[u]=dict(status=gate);continue
            signals=affordable=0
            for t in book:
                r=F.rule(c)
                for i in np.flatnonzero(P.signal(t,c)):
                    signals+=1;meta={}
                    if c.family=='EN166':meta.update(P.crossing(t,c)[1].get(int(i),{}))
                    affordable+=P.pick(E.L4.spec_of(t),t,int(i),int(P.signal(t,c)[i]),r,1250,30000,meta,[],c) is not None
            counts[u]=dict(status='SUPPORTED_BAR_PROXY',signals=signals,affordable=affordable)
        preflight[c.id]=counts
    # Literal S/T hooks-off parity uses same archived executor, all3 scenarios.
    for b in ('S','T','B1'):
        c=next(c for c in reg if c.id=='REF:'+b)
        for u,book in B.items():
            if u=='SENSEX_TRANSPORT' or F.gate(c,u):continue
            for t in book:
                for sc in SC:
                    a=day(t,c,sc);z=O.run_day(t,next(v for v in O.F.registry() if v.id==c.id),sc)
                    assert O.R12.score9.canon_day(a)==O.R12.score9.canon_day(z),(c.id,u,t.day,sc);parity+=1
    atomic(HERE/'preflight14.json',dict(cells=preflight,financial_candidate_results_inspected=False,scope={u:len(b) for u,b in B.items()}))
    atomic(HERE/'acceptance14.json',dict(status='PASS',tests=suite.testsRun,reference_arm_days=parity))
    freeze=dict(files={k:source_sha(v) for k,v in sources().items()},data=bindings,source_db=O.sha(O.Q.D.DB),source_zip=O.sha(O.Q.D.ZIP),registry=[F.binding(c) for c in reg],effective_rules={c.id:asdict(O.native_rule(native_config(c)) if c.base in ('E032_native','EN55_native') else F.rule(c)) for c in reg},dates={u:[t.day for t in b] for u,b in B.items()},preflight_sha=source_sha(HERE/'preflight14.json'),acceptance_sha=source_sha(HERE/'acceptance14.json'),python=platform.python_version(),numpy=np.__version__,prior_head=git('rev-parse','HEAD'))
    assert not (HERE/'freeze14.json').exists();atomic(HERE/'freeze14.json',freeze);emit('FROZEN',cells=80,configs=len(reg),parity=parity)

def verify_freeze():
    f=read(HERE/'freeze14.json')
    for k,p in sources().items():assert source_sha(p)==f['files'][k],k
    assert sha(O.Q.D.DB)==f['source_db'] and sha(O.Q.D.ZIP)==f['source_zip']
    assert f['registry']==clean([F.binding(c) for c in F.registry()])

def score():
    verify_freeze();assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES],str(HERE/'freeze14.json')),'commit source freeze first'
    CACHE.mkdir(exist_ok=True)
    if not (HERE/'score14-started.json').exists():atomic(HERE/'score14-started.json',dict(head=git('rev-parse','HEAD'),utc=time.time()))
    path=CACHE/'state.json';s=read(path) if path.exists() else dict(index={},trials=[],done=[],signatures={});B,bindings=D.load();assert bindings==read(HERE/'freeze14.json')['data'];reg=F.registry();setup_nulls(B,reg)
    for n,c in enumerate(reg):
        for u,book in B.items():
            k=c.id+'|'+u
            if k in s['done']:continue
            gate=F.gate(c,u);fp=u+'|'+F.fingerprint(c)
            if gate:trial=dict(key=k,status=gate)
            elif fp in s['signatures']:
                alias=s['signatures'][fp];s['index'][k]=s['index'][alias];trial=dict(key=k,status='ALIAS',alias=alias)
            else:
                r=score_one(book,c);name=hashlib.sha256(k.encode()).hexdigest()[:24]+'.json.gz';atomic(CACHE/name,r);s['index'][k]=dict(file=name,sha256=sha(CACHE/name));s['signatures'][fp]=k;trial=dict(key=k,status='SCORED')
            s['trials'].append(trial);s['done'].append(k);atomic(path,s)
        emit('progress',config=n+1,total=len(reg),ledgers=len(s['index']))
    rec=Records(s['index']);ck,nom=checks(rec,reg);atomic(HERE/'results14.json',dict(checks=ck,nominated=nom,trials=s['trials'],head=git('rev-parse','HEAD')));atomic(HERE/'ledger-index14.json',s['index'])
    tmp=HERE/'ledgers14.partial'
    with tmp.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as z:
            z.write(b'{')
            for i,k in enumerate(rec):
                if i:z.write(b',')
                z.write(json.dumps(k).encode()+b':'+json.dumps(clean(rec[k]),sort_keys=True,separators=(',',':')).encode())
            z.write(b'}')
    tmp.replace(HERE/'ledgers14.json.gz');atomic(HERE/'archive14.json',dict(sha256=sha(HERE/'ledgers14.json.gz'),ledgers=len(rec)));emit('COMPLETE',ledgers=len(rec),nominated=nom)

if __name__=='__main__':{'prepare':prepare,'score':score}[sys.argv[1]]()
