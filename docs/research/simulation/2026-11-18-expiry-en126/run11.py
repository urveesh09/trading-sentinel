"""Offline preflight/freeze/one-shot score. No new policy P&L is inspected before freeze."""
from collections import Counter,defaultdict
from dataclasses import asdict,replace
from pathlib import Path
import hashlib,json,os,platform,subprocess,sys,time
import numpy as np
import round11
import families11 as F,policies11 as P,engine11 as E,data11,learn11 as L
import score10,score9,score8,data8,lab10,families10

HERE=Path(__file__).resolve().parent
SC=('ordinary','adverse','catastrophe')
FILES=('IMPL11.md','families11-proposed.json','round11.py','families11.py','policies11.py','engine11.py',
    'data11.py','learn11.py','packet11.py','run11.py','test11.py','verify11.py','render11.py')


def write(name,obj):
    score9.write(HERE/name,obj)


def source_sha(path):
    """Text identity portable across Windows checkout line endings; DB hashes stay raw."""
    return hashlib.sha256(Path(path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()


def git(*a):
    return subprocess.check_output(['git',*a],cwd=HERE,text=True).strip()


def sources():
    return {**{'round10/'+k:p for k,p in score10.sources().items()},
        **{k:HERE/k for k in FILES},'spec':HERE.parents[2]/'EXPIRY_RESEARCH_EN126_EN135.md'}


def emit(event,**kw):
    print(json.dumps(dict(event=event,**kw)),flush=True)


def preflight(B,reg):
    out=dict(scope='Outcome-blind opportunity/contract/state counts, not trade returns',families={},sources={})
    for u,book in B.items():
        out['sources'][u]=dict(dates=len(book),oi=book[0].oi_source8['available'],packet_expiries=1,
            packet_evidence='round5b/round10 frozen recorder coverage; no new export or acquisition')
        for fam in range(126,136):
            name='EN'+str(fam); cs=[c for c in reg if c.family==name and c.kind=='CELL']; rows=[]
            for c in cs:
                if not F.eligible(c,u):
                    rows.append(dict(id=c.id,status='SOURCE_GATED' if fam==131 else 'DATA_UNAVAILABLE')); continue
                counts=Counter(); choices=set(); dates=set(); r=F.config_rule(c)
                for k,t in enumerate(book):
                    if fam==135:
                        ev=L.events(t); counts['eligible_events']+=len(ev); counts['eligible_dates']+=bool(ev)
                        continue
                    # Static geometry only; no executed lifecycles/position outcomes.
                    for i in np.flatnonzero((t.minute>=780)&(t.minute<900)):
                        state=E.initial(); choice=P.decision(t,int(i),c,state,2500.)
                        if choice is None: continue
                        d,rr,meta,tag=choice; counts['signals']+=1; dates.add(k)
                        room=2500.*c.settings['early_fraction'] if meta.get('early11') else 2500.
                        cap=1 if rr.max_lots==1 else min(3,round(rr.max_lots*(rr.put_mult if d<0 else rr.call_mult)))
                        pick=P.pick(E.L4.spec_of(t),t,int(i),d,replace(rr,max_lots=cap),room,30000.,meta,[])
                        counts['affordable']+=pick is not None
                        if pick:
                            choices.add((t.day,int(i),pick[0],pick[1])); counts['multi_lot_possible']+=pick[1]>1
                rows.append(dict(id=c.id,status='IDENTIFIED_GEOMETRY' if counts['affordable'] or counts['eligible_events'] else 'NO_FUNDED_GEOMETRY',
                    counts=dict(counts),signal_dates=len(dates),distinct_contract_events=len(choices)))
            out['families'][name+'|'+u]=rows
    # EN130 ranking diversity compared to legacy and nearest, prior to money.
    rank={}
    for c in (x for x in reg if x.family=='EN130' and x.kind=='CELL'):
        n=diff_legacy=diff_near=0
        for t in B['NIFTY']:
            for i in np.flatnonzero(t.sig11['B2']):
                i=int(i); d=int(t.sig11['B2'][i]); sp=E.L4.spec_of(t); r=F.config_rule(c)
                p=P.pick(sp,t,i,d,r,2500.,30000.,{},[])
                l=E.L4.choose4(sp,t,i,d,replace(r,chooser9=''),2500.,30000.)
                near=E.lab9.contract_pick(sp,t,i,d,replace(r,chooser9='NEAREST'),2500.,30000.)
                if p:
                    n+=1; diff_legacy+=l is None or p[0]!=l[0]; diff_near+=near is None or p[0]!=near[0]
        rank[c.id]=dict(n=n,different_legacy=diff_legacy,different_nearest=diff_near)
    out['EN130_ranking']=rank
    write('preflight11.json',out)
    emit('preflight_complete',families=len(out['families']),cells=sum(c.kind=='CELL' for c in reg))
    return out


def acceptance(B,bindings,reg):
    import test11,unittest
    result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromModule(test11))
    assert result.wasSuccessful()
    out=dict(status='PASS',unit_tests=result.testsRun,parity=[],prefix_checks=0,restart_checks=0)
    refs={'B0':'REF:EN87','B1':'REF:E03_env'}; old={c.id:c for c in families10.registry()}
    for u,book in B.items():
        for b,oc in refs.items():
            if b=='B0' and u=='SENSEX': continue
            c=next(c for c in reg if c.id=='REF:'+b); bad=[]
            for t in book:
                for sc in SC:
                    a=E.run_day(t,c,sc); z=lab10.run_day10(t,old[oc].rule(),sc,30000.,2500.,True)
                    if score9.canon_day(a)!=score9.canon_day(z): bad.append((t.day,sc))
            out['parity'].append(dict(index=u,base=b,days=len(book)*3,mismatches=bad))
            assert not bad,(b,u,bad[:8])
    # Every family representative has causal execution and JSON resume checks on synthetic tapes.
    reps=[next(c for c in reg if c.family=='EN'+str(f) and c.kind=='CELL') for f in range(126,136) if f!=131]
    for c in reps:
        t=test11.tape()
        if c.family=='EN132':
            t.events132[c.settings['lookback'],c.settings['friction_hurdle'],False]=(t.sig11['B1'],{226:8})
        if c.family=='EN134': t.events132[3,3,False]=(t.sig11['B1'],{226:8})
        a=E.run_day(t,c,stop_at=234,sell_delay=1)
        t.q[234:,:,:4]*=2
        z=E.run_day(t,c,stop_at=234,sell_delay=1)
        assert test11.dumps(a)==test11.dumps(z),c.id
        out['prefix_checks']+=1
        full=E.run_day(t,c,sell_delay=1)
        resumed=E.run_day(t,c,sell_delay=1,state=json.loads(test11.dumps(z['state'])))
        assert test11.dumps(full)==test11.dumps(resumed),c.id
        out['restart_checks']+=1
    # Fit-prefix checks include labels for future dates and their replacement.
    rows=[dict(date=k,i=230,action='B0',x=[k%5/5,.05],y=.1,funded=True) for k in range(45)]
    m=L.Model(rows,40,'ALL_PRIOR'); altered=[dict(r,y=-1000.) if r['date']>=40 else r for r in rows]
    m2=L.Model(altered,40,'ALL_PRIOR')
    assert m.identity==m2.identity and m.describe()==m2.describe()
    out['learned_prefix']=True
    oldf=json.loads((round11.R10/'freeze10.json').read_text())
    assert bindings==oldf['data']['files']
    assert score8.array_manifest(B)==oldf['arrays']
    out['sealed_arrays']=True
    write('acceptance11.json',out)
    emit('acceptance_pass',tests=result.testsRun,parity_days=sum(x['days'] for x in out['parity']))


def freeze(B,bindings,reg):
    path=HERE/'freeze11.json'
    assert not path.exists(),'freeze already exists'
    receipt=json.loads((HERE/'acceptance11.json').read_text()); assert receipt['status']=='PASS'
    out=dict(head_before_freeze=git('rev-parse','HEAD'),utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
        files={k:source_sha(p) for k,p in sources().items()},data=data8.sealed_manifest(B,bindings),arrays=score8.array_manifest(B),
        registry=[F.binding(c) for c in reg],preflight_sha=source_sha(HERE/'preflight11.json'),
        acceptance_sha=source_sha(HERE/'acceptance11.json'),source_hash='SHA256 text with CRLF normalized to LF; database bindings raw',environment=dict(python=platform.python_version(),numpy=np.__version__),
        purpose='DEVELOPMENT SCREEN on studied dates. No profit qualification.',nomination='IMPL11 frozen criteria; at most two unique policies')
    write('freeze11.json',out); emit('freeze_written',files=len(out['files']),configurations=len(reg))


def verify_freeze(B,bindings,reg):
    f=json.loads((HERE/'freeze11.json').read_text())
    assert all(source_sha(p)==f['files'][k] for k,p in sources().items()),'frozen source changed'
    assert bindings==f['data']['files'] and score8.array_manifest(B)==f['arrays']
    assert json.loads(json.dumps([F.binding(c) for c in reg]))==f['registry']
    assert source_sha(HERE/'preflight11.json')==f['preflight_sha']
    assert source_sha(HERE/'acceptance11.json')==f['acceptance_sha']
    return f


def ticket(t,p):
    out=score9.ticket(t,p)
    out.update(events=p['events'],j=p['j'],room=p['room'],tag=p.get('tag11',p['origin']),
        checkpoint=bool(p.get('checkpoint11')),extended=bool(p.get('extended11')),runner=bool(p.get('runner')),
        runner_start=p.get('runner_start11'),net_peak=p.get('net_peak11'),assumed_writeoff=p.get('assumed_writeoff',0.))
    out['economically_distinct']=bool(p.get('economically_distinct11'))
    return out


def trimmed(t,d):
    return dict(day=t.day,net=d['net'],trades=d['trades'],fees=d['fees'],unresolved=d['unresolved'],intents=d['intents'],
        rejected=d['rejected'],marked_worst=d['marked_worst'],parents=[ticket(t,p) for p in d['positions']],
        notes=d.get('notes',[]),filled_closed_net=d.get('filled_closed_net',d['net'] if not d['unresolved'] else None),
        filled_realized_net=d.get('filled_realized_net',d['net'] if not d['unresolved'] else None),
        assumed_writeoff=d.get('assumed_writeoff',None))


def metrics(days):
    vals=[d['net'] for d in days]; parents=[p for d in days for p in d['parents']]; years=defaultdict(float); peak=cur=dd=0.
    for d in days:
        years[d['day'][:4]]+=d['net']; cur+=d['net']; peak=max(peak,cur); dd=max(dd,peak-cur)
    return dict(net=round(sum(vals),2),without_best=round(sum(vals)-sum(sorted(vals,reverse=True)[:1]),2),
        without_top2=round(sum(vals)-sum(sorted(vals,reverse=True)[:2]),2),worst=min(vals,default=0.),sessions=len(days),
        trades=len(parents),wins=sum(p['net']>0 for p in parents),fees=round(sum(d['fees'] for d in days),2),
        by_year={k:round(v,2) for k,v in sorted(years.items())},closed_drawdown=round(dd,2),
        losing_days=sum(v<0 for v in vals),unresolved=sum(d['unresolved'] for d in days),
        calls=round(sum(p['net'] for p in parents if p['d']>0),2),puts=round(sum(p['net'] for p in parents if p['d']<0),2),
        exit_reasons=dict(Counter(p['first_exit'] for p in parents)))


def fingerprint(c):
    if c.external: return 'EXTERNAL:'+c.external
    x=c.settings
    if c.family in ('REF','EN126','EN127','EN128','EN129','EN130'):
        signal=(('GATE',x['end'],x['calls'],x['puts']) if c.family=='EN129' else c.base)
        return json.dumps(dict(rule=asdict(F.config_rule(c)),signal=signal,
            match=x.get('match_reserve11',False),selector=x.get('selector_control','')),sort_keys=True)
    return json.dumps(F.binding(c),sort_keys=True)


def score_config(book,c,models=None):
    if c.external:
        rr=next(x.rule() for x in families10.registry() if x.id=='REF:'+c.external)
        days={sc:[trimmed(t,lab10.run_day10(t,rr,sc,30000.,E.L7.budget_of(rr),True)) for t in book] for sc in SC}
        wallets={sc:lab10.wallet10(book,rr,sc) for sc in SC[:2]}
        delay=replace(rr,entry_delay=rr.entry_delay+1)
        ed=[trimmed(t,lab10.run_day10(t,delay,'adverse',30000.,E.L7.budget_of(delay),True)) for t in book]
        sd=None  # flawed legacy sell-delay deliberately not used for native controls.
    else:
        days={sc:[trimmed(t,E.run_day(t,c,sc,model=(models or {}).get(t.day))) for t in book] for sc in SC}
        wallets={sc:E.wallet(book,c,sc,models=models) for sc in SC[:2]}
        ed=[trimmed(t,E.run_day(t,c,'adverse',entry_delay=1,model=(models or {}).get(t.day))) for t in book]
        sd=[trimmed(t,E.run_day(t,c,'adverse',sell_delay=1,model=(models or {}).get(t.day))) for t in book]
    h=hashlib.sha256()
    for sc in SC[:2]:
        for d in days[sc]:
            h.update(json.dumps([d['day'],d['net'],d['intents'],d['rejected'],[(p['j'],p['entry_i'],p['exit_i'],p['lots'],p['net'],p['events']) for p in d['parents']]],sort_keys=True).encode())
    return dict(days=days,metrics={sc:metrics(ds) for sc,ds in days.items()},wallet=wallets,
        entry_plus1=ed,sell_plus1=sd,hash=h.hexdigest())


def paired(a,b):
    lookup={d['day']:d for d in b}; diff=[round(d['net']-lookup[d['day']]['net'],2) for d in a]
    years=defaultdict(float)
    for d,v in zip(a,diff): years[d['day'][:4]]+=v
    ap=[p for d in a for p in d['parents']]; bp=[p for d in b if d['day'] in {x['day'] for x in a} for p in d['parents']]
    def parents(ps): return {(p['day'],p['m'],p['d']):p for p in ps}
    aa,bb=parents(ap),parents(bp)
    changed=sum(aa[k]['events']!=bb[k]['events'] or aa[k]['j']!=bb[k]['j'] for k in aa.keys()&bb.keys())+len(aa.keys()^bb.keys())
    return dict(sum=round(sum(diff),2),without_top2=round(sum(diff)-sum(sorted(diff,reverse=True)[:2]),2),
        years={k:round(v,2) for k,v in sorted(years.items())},changed_parents=changed,changed_days=sum(abs(v)>.02 for v in diff))


def nomination(records,reg):
    checks={}; passing=[]
    byid={c.id:c for c in reg}; pre=json.loads((HERE/'preflight11.json').read_text())
    for c in reg:
        key=c.id+'|NIFTY'
        if c.kind!='CELL' or key not in records: continue
        r=records[key]; own=records[c.deployable+'|NIFTY']; b0=records['REF:B0|NIFTY']
        ownp=paired(r['days']['adverse'],own['days']['adverse']); bp=paired(r['days']['adverse'],b0['days']['adverse'])
        ed=paired(r['entry_plus1'],b0['entry_plus1'])
        parents=[p for d in r['days']['ordinary'] for p in d['parents']]
        activation=len(parents)
        if c.family=='EN127': activation=sum(p['runner_start'] is not None for p in parents)
        if c.family=='EN128': activation=sum(p['extended'] for p in parents)
        if c.family=='EN133': activation=sum(p['tag']=='REENTRY11' for p in parents)
        if c.family=='EN130': activation=sum(p['economically_distinct'] for p in parents)
        sx=records.get(c.id+'|SENSEX'); sxp=None
        if sx:
            ref=records[c.deployable+'|SENSEX']
            sxp=paired(sx['days']['adverse'],ref['days']['adverse'])
        fixed_ok=True
        if c.family=='EN135':
            fixed_ids=[c.id+':'+a.lower() for a in ('B0','NEAR_B0','NEAR_B2')]
            fixed_ok=all(r['wallet']['adverse']['P']>records[x+'|NIFTY']['wallet']['adverse']['P'] and paired(r['days']['adverse'],records[x+'|NIFTY']['days']['adverse'])['sum']>0 for x in fixed_ids)
        chk=dict(support=ownp['changed_parents']>=20 and activation>=5,
            positive_wallet=r['wallet']['adverse']['P']>0,
            no_halt=all(r['wallet'][sc]['halted']==0 for sc in SC[:2]),
            paired=all(p['sum']>0 and p['without_top2']>=0 for p in (ownp,bp)),
            years=sum(v>0 for v in bp['years'].values())>=3 and bp['years'].get('2026',0.)>=0,
            entry_delay=ed['sum']>0,
            transport=sxp is None or sxp['sum']>=0,fixed_components=fixed_ok)
        value=min(ownp['without_top2'],bp['without_top2'])
        ck=dict(checks=chk,passed=all(chk.values()),own=ownp,vs_B0=bp,entry_delay=ed,activation=activation,score=value)
        checks[c.id]=ck
        if ck['passed']: passing.append((value,-r['wallet']['adverse']['liq_dd'],c.id,r['hash']))
    passing.sort(key=lambda x:(-x[0],-x[1],x[2])); nominated=[]; seen=set()
    for _,_,cid,h in passing:
        if h not in seen:
            nominated.append(cid); seen.add(h)
        if len(nominated)==2: break
    return checks,nominated


def score(B,bindings,reg):
    verify_freeze(B,bindings,reg)
    assert not git('status','--porcelain','--',*[str(HERE/f) for f in FILES],str(HERE/'freeze11.json')),'Commit frozen implementation first'
    marker=HERE/'score11-started.json'
    with marker.open('x') as h: json.dump(dict(head=git('rev-parse','HEAD'),utc=time.time()),h)
    assert not (HERE/'results11.json').exists()
    records={}; cache={}; modelcache={}; labeldata=None; unavailable={}; trials=[]
    try:
        for n,c in enumerate(reg):
            for u,fullbook in B.items():
                key=c.id+'|'+u
                if not F.eligible(c,u):
                    unavailable[key]='SOURCE_GATED: EN131 needs20 packet expiries' if c.family=='EN131' else 'DATA_UNAVAILABLE: OI'
                    trials.append(dict(id=c.id,index=u,status=unavailable[key])); continue
                book=fullbook[100:] if c.family=='EN135' else fullbook
                models=None
                if c.family=='EN135':
                    if labeldata is None:
                        emit('building_action_labels'); labeldata=L.labels(B['NIFTY'])
                        write('labels11.json',labeldata)
                    history=c.settings['history']
                    if history not in modelcache: modelcache[history]=L.models_for(B['NIFTY'],labeldata,history)
                    models=modelcache[history]
                sig=(u,fingerprint(c))
                if sig in cache:
                    records[key]=records[cache[sig]]
                    trials.append(dict(id=c.id,index=u,status='SCORED_EQUIVALENT',alias=cache[sig]))
                else:
                    records[key]=score_config(book,c,models); cache[sig]=key
                    trials.append(dict(id=c.id,index=u,status='SCORED'))
            if n%20==0: emit('scored_registry_progress',processed=n+1,total=len(reg),unique=len(cache))
        candidates,nominated=nomination(records,reg)
        summaries={k:dict(metrics=r['metrics'],wallet={s:{x:v for x,v in w.items() if x not in ('days','controller')} for s,w in r['wallet'].items()},
            hash=r['hash'],entry_plus1=metrics(r['entry_plus1']),sell_plus1=metrics(r['sell_plus1']) if r['sell_plus1'] is not None else None) for k,r in records.items()}
        out=dict(head=git('rev-parse','HEAD'),freeze_sha256=source_sha(HERE/'freeze11.json'),
            evaluation='DEVELOPMENT on already-studied dates; not qualified; not deployed',configs=summaries,unavailable=unavailable,
            candidates=candidates,nominated=nominated,registry=[F.binding(c) for c in reg],unique_calculations=len(cache))
        write('anatomy11.json',records); write('results11.json',out); write('trials11.json',trials)
        write('models11.json',{str(h):{d:m.describe() for d,m in ms.items()} for h,ms in modelcache.items()})
        emit('score_complete',ledgers=len(records),unavailable=len(unavailable),nominated=nominated)
    except BaseException as err:
        write('failure11.json',dict(type=type(err).__name__,message=str(err))); raise


def main():
    mode=sys.argv[1]
    emit('loading_sealed_books',mode=mode)
    B,bindings=data11.load(); reg=F.registry()
    emit('books_ready',dates={u:len(b) for u,b in B.items()},registry=len(reg))
    if mode=='prepare':
        assert not (HERE/'freeze11.json').exists()
        preflight(B,reg); acceptance(B,bindings,reg); freeze(B,bindings,reg)
    elif mode=='score': score(B,bindings,reg)
    else: raise ValueError(mode)


if __name__=='__main__': main()
