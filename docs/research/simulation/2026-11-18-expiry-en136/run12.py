"""Prepare, commit-bound freeze, one-shot score. All runtime paths offline."""
from pathlib import Path
from dataclasses import asdict,replace
from collections import Counter,defaultdict
from copy import deepcopy
import gzip,hashlib,json,platform,subprocess,sys,time
import numpy as np
import round12
import families12 as F,policies12 as P,engine12 as E,data12 as D,learn12 as L
import engine11,run11,score9,score8,data8,families11,lab10,families10
HERE=round12.HERE
SC=('ordinary','adverse','catastrophe')
FILES=('IMPL12.md','families12-proposed.json','round12.py','families12.py','policies12.py',
       'engine12.py','data12.py','basket12.py','seconds12.py','learn12.py','packet12.py',
       'run12.py','test12.py','verify12.py','render12.py')

def write(name,obj):
    p=HERE/name;s=json.dumps(obj,indent=1,default=lambda x:x.item() if isinstance(x,np.generic) else str(x),allow_nan=False)
    p.write_text(s+'\n',encoding='utf-8')
def clean(x):
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [clean(v) for v in x]
    if isinstance(x,(float,np.floating)) and not np.isfinite(x):return None
    if isinstance(x,np.generic):return x.item()
    return x
def emit(event,**x):print(json.dumps(dict(event=event,**x)),flush=True)
def git(*a):return subprocess.check_output(['git',*a],cwd=HERE,text=True).strip()
def sources():
    return {**{'old/'+k:p for k,p in run11.sources().items()},**{n:HERE/n for n in FILES},
            'spec':HERE.parents[2]/'EXPIRY_RESEARCH_EN136_EN145.md',
            'old/postscore_streamer':round12.R11/'quarterly11.py'}
def source_sha(p):return hashlib.sha256(Path(p).read_bytes().replace(b'\r\n',b'\n')).hexdigest()

def build_book(B,c,u):
    if c.family in ('EN137','EN142'):
        meta=D.metadata()['contract-selection.json'];dates={d for d,a in meta['anchors'][u].get('REF:B0' if u=='NIFTY' else 'REF:B1',{}).items() if a['status']=='recorded'}
        book=[t for t in B[u] if t.day in dates]
        for t in book:D.attach_seconds(t)
        return book
    return B[u]

def run_day(t,c,sc='ordinary',cash=30000.,budget=2500.,model=None,entry_delay=0,sell_delay=0,seconds_delay=0,**kw):
    t.active_second12=c.family in ('EN137','EN142');t.seconds_delay12=seconds_delay
    if c.family=='REF' and c.base in ('E032_native','EN55_native'):
        r=next(v.rule() for v in families10.registry() if v.id=='REF:'+c.base)
        if entry_delay:r=replace(r,entry_delay=r.entry_delay+entry_delay)
        return lab10.run_day10(t,r,sc,cash,E.L7.budget_of(r),True)
    if c.family=='EN140':
        import basket12
        return basket12.run_day(t,c,sc,cash,budget,model=model,entry_delay=entry_delay,sell_delay=sell_delay,**kw)
    return E.run_day(t,c,sc,cash,budget,model=model,entry_delay=entry_delay,sell_delay=sell_delay,**kw)

def ticket(t,p):
    if 'children' in p:
        children=[ticket(t,ch) for ch in p['children']]
        return dict(entry_i=p['entry_i'],decision_i=p['decision_i'],exit_i=p.get('exit_i'),net=p['net'],
            lots=sum(ch['lots'] for ch in children),fees=round(sum(ch['fees'] for ch in children),2),
            d=children[0]['d'],children=children,first_exit=children[0]['first_exit'],events=[],
            unresolved=p.get('unresolved',False),mechanism=len(children)>1)
    events=clean(p['events']);sells=[e for e in events if e['side']=='SELL']
    return dict(j=p['j'],strike=float(t.strikes[p['j']]),d=int(p['direction']),entry_i=p['entry_i'],decision_i=p['decision_i'],
        exit_i=p.get('exit_i'),net=p['net'],lots=p['lots'],open=p['open'],entry=p['entry'],fees=p['fees'],
        reserve=p['reserve'],room=p['room'],events=events,first_exit=sells[0]['reason'] if sells else 'UNRESOLVED',
        assumed_writeoff=p.get('assumed_writeoff',0.),unresolved=p.get('unresolved',False),
        mechanism=bool(p.get('runner') or p.get('checkpoint12') or any('12' in e.get('reason','') for e in sells)))
def trimmed(t,d):
    return dict(day=t.day,net=d['net'],trades=d['trades'],fees=d['fees'],unresolved=d.get('unresolved',0),
        intents=d.get('intents',0),rejected=d.get('rejected',0),marked_worst=d.get('marked_worst',min(0.,d['net'])),
        parents=[ticket(t,p) for p in d['positions']],notes=clean(d.get('notes',[])),
        assumed_writeoff=d.get('assumed_writeoff',0.))
def metrics(ds):return run11.metrics(ds)
def ledger_hash(ds):return hashlib.sha256(json.dumps(clean(ds),sort_keys=True).encode()).hexdigest()
def parent_signature(p):
    return json.dumps({k:v for k,v in p.items() if k not in ('mechanism','first_exit')},sort_keys=True)
def paired(a,b):
    lookup={d['day']:d for d in b};diff=[];years=defaultdict(float);changed=days=mechanism=0
    for d in a:
        z=lookup[d['day']];v=round(d['net']-z['net'],2);diff.append(v);years[d['day'][:4]]+=v
        aa=Counter(parent_signature(p) for p in d['parents']);bb=Counter(parent_signature(p) for p in z['parents'])
        n=max(sum((aa-bb).values()),sum((bb-aa).values()));changed+=n;days+=n>0
        mechanism+=sum(p.get('mechanism',False) for p in d['parents'] if parent_signature(p) not in bb)
    return dict(sum=round(sum(diff),2),without_top2=round(sum(diff)-sum(sorted(diff,reverse=True)[:2]),2),
        changed_parents=changed,changed_days=days,mechanism=mechanism,years={k:round(v,2) for k,v in years.items()},diff=diff)

def wallet(book,c,sc,models=None,**stress):
    Pn=W=peak=dd=0.;rows=[]
    for t in book:
        cash=30000+Pn-W;scale=E.lab9.scale_of(peak-Pn)
        budget=min(cash,2500*scale)
        if c.family=='REF' and c.base in ('E032_native','EN55_native'):
            r=next(v.rule() for v in families10.registry() if v.id=='REF:'+c.base)
            budget=min(cash,E.L7.budget_of(r)*scale)
        d=run_day(t,c,sc,cash,budget,(models or {}).get(t.day),**stress)
        dd=max(dd,peak-Pn-min(0.,d.get('marked_worst',d['net'])));Pn=round(Pn+d['net'],2);peak=max(peak,Pn);W=round(max(W,.5*max(0.,Pn)),2)
        rows.append(dict(day=t.day,net=d['net'],P=Pn,W=W,scale=scale,trades=d['trades']))
    return dict(P=Pn,swept=W,wallet=round(30000+Pn-W,2),liq_dd=round(dd,2),halted=sum(r['scale']==0 for r in rows),
        first_halt=next((r['day'] for r in rows if r['scale']==0),None),days=rows)

def score_config(book,c,models=None):
    days={sc:[trimmed(t,run_day(t,c,sc,model=(models or {}).get(t.day))) for t in book] for sc in SC}
    wallets={sc:wallet(book,c,sc,models) for sc in SC[:2]}
    ed=[trimmed(t,run_day(t,c,'adverse',model=(models or {}).get(t.day),entry_delay=1)) for t in book]
    sd=[trimmed(t,run_day(t,c,'adverse',model=(models or {}).get(t.day),sell_delay=1)) for t in book] if not (c.family=='REF' and 'native' in c.base) else None
    fine={str(delay):[trimmed(t,run_day(t,c,'adverse',model=(models or {}).get(t.day),seconds_delay=delay)) for t in book] for delay in (1,2,5)} if c.family in ('EN137','EN142') else {}
    return dict(days=days,metrics={sc:metrics(ds) for sc,ds in days.items()},wallet=wallets,entry_plus1=ed,sell_plus1=sd,
        seconds_delay=fine,hash=ledger_hash(days),dates=[t.day for t in book])

def preflight(B,reg):
    counts={};sources={};rolling={};labels=None
    for u,book in B.items():sources[u]=dict(dates=len(book),oi_capable=u=='NIFTY')
    for c in reg:
        if c.kind!='CELL':continue
        gate=F.source_gate(c,'NIFTY')
        if gate:counts[c.id]=dict(status=gate);continue
        book=build_book(B,c,'NIFTY');ns=aff=multi=0;dates=set()
        if c.family in ('EN141','EN144'):
            if labels is None:
                labels=L.label_data(B['NIFTY']);(HERE/'_local/labels12.pkl').write_bytes(__import__('pickle').dumps(labels))
            ms=L.build_models(book,c,labels)
            fits=[]
            for k,t in enumerate(book):
                if k%20==0:
                    m=ms[t.day];fits.append(dict(date=t.day,ready=bool(m and (m.get('ready',True))),support=m.get('support') if m else None))
            rolling[c.id]=fits
        if c.family=='EN144':counts[c.id]=dict(status='ROLLING_SUPPORT',fits=rolling[c.id]);continue
        for t in book:
            arr=P.signal(t,c)
            for i in np.flatnonzero(arr):
                i=int(i);d=int(arr[i]);r=F.config_rule(c);ns+=1;dates.add(t.day)
                room=min(2500.,E.E.BUDGET/r.slots*(r.put_mult if d<0 else r.call_mult)*r.size_k)
                if c.family=='EN140':
                    import basket12
                    pick=basket12.plan(E.L4.spec_of(t),t,i,d,c,room,30000.)
                    aff+=pick is not None;multi+=bool(pick and len(pick)>1)
                else:
                    pick=P.pick(E.L4.spec_of(t),t,i,d,r,room,30000.,{},[]);aff+=pick is not None
        counts[c.id]=dict(status='GEOMETRY',signals=ns,signal_dates=len(dates),affordable_events=aff,baskets=multi,
                         source_dates=len(book))
    feasible={}
    for cid,fits in rolling.items():
        first=next((d['date'] for d in fits if d['ready']),None)
        # The first recorded20-date diagnostic may be later than actual activation;
        # count actual model support below instead of silently assuming a fit exists.
        c=next(c for c in reg if c.id==cid);ms=L.build_models(B['NIFTY'],c,labels)
        active=[t.day for t in B['NIFTY'] if ms[t.day] and ms[t.day].get('ready',True)]
        remaining=sum(t.day>=active[0] for t in B['NIFTY']) if active else 0
        feasible[cid]=dict(first_supported=active[0] if active else None,postfit_dates=remaining,three20_blocks_possible=remaining>=60)
    quality={t.und+'|'+t.day:clean(getattr(t,'second_quality12',{})) for book in B.values() for t in book if getattr(t,'seconds_attached12',False)}
    out=dict(source=sources,cells=counts,rolling=rolling,model_feasibility=feasible,option_seconds=D.sec_contracts(),fine_source_quality=quality,prices_or_candidate_pnl_printed=False)
    write('preflight12.json',out);return out

def prepare():
    import test12,unittest
    result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test12));assert result.wasSuccessful()
    B,bindings=D.load();reg=F.registry();pre=preflight(B,reg);parity=0
    for base in ('S','T','B0','B1'):
        c=F.Config('PARITY','REF',{},base,'REFERENCE')
        for u,book in B.items():
            if F.source_gate(c,u):continue
            for t in book:
                for sc in SC:
                    t.active_second12=False
                    a=E.run_day(t,c,sc);b=engine11.run_day(t,F.anchor(base),sc)
                    assert score9.canon_day(a)==score9.canon_day(b),(base,t.day,sc)
                    parity+=1
    import quarterly11
    oldkeys={'EN126:0002':'S','EN129:0011':'T','REF:B0':'B0','REF:B1':'B1'};archived_days=0
    wanted={k+'|'+u for k,b in oldkeys.items() for u in B if not F.source_gate(F.Config('REF','REF',{},b),u)}
    for key,archived in quarterly11.objects(round12.R11/'anatomy11.json'):
        if key not in wanted:continue
        cid,u=key.split('|');c=F.Config('PARITY','REF',{},oldkeys[cid],'REFERENCE')
        for sc,ds in archived['days'].items():
            for t,z in zip(B[u],ds):
                a=trimmed(t,E.run_day(t,c,sc))
                assert all(a[k]==z[k] for k in ('day','net','fees','trades','unresolved','intents','rejected')),(key,t.day,sc)
                archived_days+=1
        wanted.remove(key)
        if not wanted:break
    assert not wanted,wanted
    assert score8.array_manifest(B)==json.loads((round12.R11/'freeze11.json').read_text())['arrays']
    write('acceptance12.json',dict(status='PASS',unit_tests=result.testsRun,parity_arm_days=parity,archived_daily_checks=archived_days,whole_pipeline_before_freeze=True))
    source={k:source_sha(p) for k,p in sources().items()}
    f=dict(status='FROZEN_NOT_SCORED',files=source,data=bindings,archive_sha=D.sha(D.ZIP),db_sha=D.sha(D.DB),
        arrays=score8.array_manifest(B),prepared_cache_sha=D.sha(HERE/'_local/prepared-old12.pkl'),registry=[F.binding(c) for c in reg],python=platform.python_version(),numpy=np.__version__,
        preflight_sha=source_sha(HERE/'preflight12.json'),acceptance_sha=source_sha(HERE/'acceptance12.json'),
        nomination='proposal section5, resolved IMPL12; source/support failures cannot nominate')
    assert not (HERE/'freeze12.json').exists();write('freeze12.json',f);emit('FROZEN',cells=124,registry=len(reg),parity=parity)

def verify_freeze():
    f=json.loads((HERE/'freeze12.json').read_text())
    for k,p in sources().items():assert source_sha(p)==f['files'][k],k
    assert D.sha(D.ZIP)==f['archive_sha'] and D.sha(D.DB)==f['db_sha']
    assert D.sha(HERE/'_local/prepared-old12.pkl')==f['prepared_cache_sha']
    for p,h in f['data'].items():assert D.sha(p)==h,p
    for n in ('preflight','acceptance'):assert source_sha(HERE/(n+'12.json'))==f[n+'_sha']
    return f

def nomination(records,reg):
    checks={};passing=[]
    for c in reg:
        key=c.id+'|NIFTY'
        if c.kind!='CELL' or key not in records:continue
        r=records[key];dates=set(r['dates']);base=records[c.deployable+'|NIFTY'];S=records['REF:S|NIFTY']
        def subset(ds):return [d for d in ds if d['day'] in dates]
        pa=paired(r['days']['adverse'],subset(base['days']['adverse']));ps=paired(r['days']['adverse'],subset(S['days']['adverse']))
        # Re-run comparator wallets on the exact subset; avoid comparing independent-date sums to wallets.
        ownw=r.get('comparators',{}).get(c.deployable,base['wallet']['adverse'])
        recent=pa['diff'][-40:];recentdays=r['days']['adverse'][-40:];brecent=subset(base['days']['adverse'])[-40:]
        recentpair=paired(recentdays,brecent)
        trained=c.family in ('EN141','EN144')
        block=[sum(pa['diff'][i:i+20]) for i in range(0,len(pa['diff']),20) if len(pa['diff'][i:i+20])==20]
        ctl_ok=True
        if c.family=='EN144':ctl_ok=all(r['wallet']['adverse']['P']>r['comparators'][v]['P'] for v in ('REF:S','REF:T')) and bool(r.get('supported_postfit'))
        ed=paired(r['entry_plus1'],subset(base['entry_plus1']))
        activation=pa['changed_days'] if c.family in ('EN136','EN139','EN145') else pa['mechanism']
        chk=dict(support=pa['changed_parents']>=20 and activation>=5,positive_wallet=r['wallet']['adverse']['P']>0,
            no_halt=all(not w['halted'] for w in r['wallet'].values()),paired=all(p['sum']>0 and p['without_top2']>=0 for p in (pa,ps)),
            recent=recentpair['sum']>=0 and recentpair['changed_days']>=5,
            years=(len(block)>=3 and sum(v>=0 for v in block)>=2 and sum(block)>0 and r.get('supported_postfit',False)) if trained else sum(v>0 for v in pa['years'].values())>=3,
            drawdown=r['wallet']['adverse']['liq_dd']<=ownw['liq_dd'],delay=ed['sum']>0,controller=ctl_ok)
        checks[c.id]=dict(checks=chk,passed=all(chk.values()),own=pa,vs_S=ps,entry_delay=ed)
        if all(chk.values()):passing.append((min(pa['without_top2'],ps['without_top2']),r['wallet']['adverse']['liq_dd'],c.id,r['hash']))
    passing.sort(key=lambda r:(-r[0],r[1],r[2]));n=[];seen=set()
    for value,dd,cid,h in passing:
        if h not in seen:n.append(cid);seen.add(h)
        if len(n)==2:break
    return checks,n

def score():
    f=verify_freeze();assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES],str(HERE/'freeze12.json')),'commit frozen source first'
    with (HERE/'score12-started.json').open('x') as h:json.dump(dict(head=git('rev-parse','HEAD'),utc=time.time()),h)
    B,bindings=D.load();assert bindings==f['data'];reg=F.registry();records={};trials=[];cache={};labels=None;modelcache={};skips={}
    for n,c in enumerate(reg):
        for u in B:
            key=c.id+'|'+u;gate=F.source_gate(c,u)
            if gate:trials.append(dict(key=key,status=gate));continue
            book=build_book(B,c,u);models=None
            if c.family in ('EN141','EN144'):
                if labels is None:labels=L.label_data(B['NIFTY']);write('labels12.json',clean(labels))
                mk=(c.family,c.base,c.settings.get('continuation_minutes'),c.settings.get('window'),c.settings.get('utility'))
                if mk not in modelcache:modelcache[mk]=L.build_models(book,c,labels)
                models=modelcache[mk]
                if c.family=='EN144':book=book[60:]
                else:
                    first=next((t.day for t in book if models[t.day] is not None),None)
                    if first:book=[t for t in book if t.day>=first]
            sig=(u,F.fingerprint(c))
            if sig in cache:records[key]=records[cache[sig]];trials.append(dict(key=key,status='ALIAS',alias=cache[sig]));continue
            try:r=score_config(book,c,models)
            except __import__('seconds12').MissingSeconds as err:
                # Preserve full-intent source failure. Never retain only its profitable parents.
                skips[key]=str(err);trials.append(dict(key=key,status='UNSUPPORTED_HELD_CONTRACT',reason=str(err)));continue
            if c.family in ('EN137','EN142','EN141','EN144'):
                r['comparators']={}
                for b in ('S','T'):
                    cc=F.Config('REF:'+b,'REF',{},b,'REFERENCE');r['comparators']['REF:'+b]=wallet(book,cc,'adverse')
            if c.family in ('EN141','EN144'):
                ready=[t.day for t in book if models[t.day] and models[t.day].get('ready',True)]
                r['supported_postfit']=bool(ready and sum(t.day>=ready[0] for t in book)>=60)
                r['model_support']={day:clean(m) for day,m in models.items() if m and day in {t.day for t in book}}
            records[key]=r;cache[sig]=key;trials.append(dict(key=key,status='SCORED'))
        if n%15==0:emit('score_progress',processed=n+1,of=len(reg),unique=len(cache))
    checks,nominated=nomination(records,reg)
    summary={k:dict(metrics=r['metrics'],wallet={sc:{x:v for x,v in w.items() if x!='days'} for sc,w in r['wallet'].items()},
        hash=r['hash'],entry_plus1=metrics(r['entry_plus1']),source_dates=len(r['dates'])) for k,r in records.items()}
    write('results12.json',clean(dict(head=git('rev-parse','HEAD'),evaluation='DEVELOPMENT, existing studied archive',
        configs=summary,checks=checks,nominated=nominated,trials=trials,source_failures=skips,unique_calculations=len(cache))))
    with gzip.open(HERE/'anatomy12.json.gz','wt',encoding='utf-8') as h:json.dump(clean(records),h,separators=(',',':'))
    write('models12.json',clean({str(k):v for k,v in modelcache.items()}))
    emit('score_complete',ledgers=len(records),nominated=nominated)

def transport():
    verify_freeze();assert (HERE/'results12.json').exists()
    with (HERE/'transport12-started.json').open('x') as h:json.dump(dict(head=git('rev-parse','HEAD'),utc=time.time()),h)
    B,excluded=D.fresh_transport();out={}
    for name,hold in [('native',None),('bank8',8),('bank12',12)]:
        c=F.Config('TRANSPORT:'+name,'REF',{},'B1','CONTROL')
        if hold is not None:
            # A versioned policy binding, never a renamed OI policy.
            c=F.Config('TRANSPORT:'+name,'EN136',dict(calls='NONE',puts='NONE',management='BANK_ALL_100',hold=hold),'B1','CONTROL')
        ds=[]
        for t in B:
            t.active_second12=False
            d=E.run_day(t,c,'adverse');ds.append(trimmed(t,d))
        out[name]=dict(days=ds,metrics=metrics(ds))
    write('transport12.json',clean(dict(exposure='additional partially exposed SENSEX history; not an unseen OI validation',
        excluded=excluded,dates=len(B),controls=out)))
    emit('transport_complete',dates=len(B),excluded=len(excluded))

if __name__=='__main__':
    try:{'prepare':prepare,'score':score,'transport':transport}[sys.argv[1]]()
    except BaseException as err:
        if (HERE/'score12-started.json').exists():write('failure12-'+str(int(time.time()))+'.json',dict(error=type(err).__name__,message=str(err)))
        raise
