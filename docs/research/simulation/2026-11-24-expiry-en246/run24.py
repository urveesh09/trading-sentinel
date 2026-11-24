"""Research orchestration. prepare/score are explicit immutable stages, never implicit imports."""
from contextlib import contextmanager
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
import hashlib,json,subprocess,sys,time
import numpy as np
import round24 as V
import families24 as F
import data24 as D
import signals24 as S
import clock24 as C

HERE=V.HERE;CACHE=HERE/'_local/score24'
read,atomic,sha,source_sha,clean,git=V.read,V.atomic,V.sha,V.source_sha,V.clean,V.git
FILES=['PLAN24.md','IMPL24.md','PREFREEZE_FIXES.md','round24.py','families24.py','data24.py','clock24.py','signals24.py',
       'inventory24.py','decisions24.py','manage24.py','hooks24.py','engine24.py','run24.py','test24.py','verify24.py','stress24.py','report24.py']
RECEIPTS=['test24.json','parity24.json','phase0-24.json','effective24.json','calibration24.json']

def load():
    if not S.CONTROL_CAL and (HERE/'calibration24.json').exists():S.CONTROL_CAL.update(read(HERE/'calibration24.json')['probabilities'])
    return D.old()

def calibrate():
    books=load();native=D.load_native('NIFTY','2026-11-17');out={};detail={}
    for label,book in [('NATIVE',[native]),('MINUTE_NIFTY',books['NIFTY'][:60]),('MINUTE_SENSEX',books['SENSEX'][:60])]:
        ps={};rows={}
        for c in [c for c in F.registry() if c.kind=='CELL' and c.family in (251,257)]:
            if c.family==257 and label=='MINUTE_SENSEX':continue
            num=den=0
            for t in book:
                den+=len(S.trend(t,need_future=False)[0]) if c.family==251 else len(S.trend(t)[0])
                num+=len(S.events(t,c))
            key=f"251|{c.x['info']}|{c.x['age']}" if c.family==251 else f"257|{c.x['affected']}|{c.x['rep']}"
            ps[key]=min(1.,num/den) if den else None;rows[key]=dict(kept=num,opportunities=den)
        out[label]=ps;detail[label]=rows
    S.CONTROL_CAL.clear();S.CONTROL_CAL.update(out)
    atomic(HERE/'calibration24.json',dict(status='PASS',financial_results_inspected=False,probabilities=out,counts=detail,
       method='Availability thinning only. Native Nov17 and first60 old sessions; no return/price threshold fitted. Small-add control is fixed1250,not exact expenditure matching.'))
    print('calibration counts only complete',flush=True)

@contextmanager
def native_scope(t):
    if not C.native(t):yield;return
    import data18,decisions24
    entries=[(data18,'bid',decisions24.bid),(data18,'at',C.at)]
    for name in ('manage15','manage16'):
        mod=sys.modules.get(name)
        if mod is not None and hasattr(mod,'at'):entries.append((mod,'at',C.at))
    old=[]
    for mod,key,v in entries:old.append((mod,key,getattr(mod,key)));setattr(mod,key,v)
    try:yield
    finally:
        for mod,key,v in reversed(old):setattr(mod,key,v)

def day(t,c,scenario='adverse',cash=30000,budget=10000,**kw):
    import engine24 as E
    s=F.settings(c);pm=dict(S.planmap(t,c))
    if C.native(t):
        kw['entry_delay']=int(kw.get('entry_delay',0))+2
        kw['sell_delay']=int(kw.get('sell_delay',0))+2
        if kw.get('add_delay') is not None:kw['add_delay']=int(kw['add_delay'])+2
    with native_scope(t):return V.P18.trim(E.run(t,s,F.signature(c),c.id,scenario,cash,budget,planmap=pm,**kw))

def score_one(book,c,protected=False,delay_arms=True,memo=None):
    # Reuse the full frozen score/wallet contract, substituting only the declared engine/plan dispatcher.
    import engine22 as E
    s=F.settings(c)
    if protected:s=dict(s,risk21=dict(kind='PROTECTED',F0=22000,ratchet=.25))
    real=E.run
    def run(t,setting,sig,cid,*args,**kw):
        import engine24 as E24
        pm=dict(S.planmap(t,c))
        if C.native(t):
            kw['entry_delay']=int(kw.get('entry_delay',0))+2;kw['sell_delay']=int(kw.get('sell_delay',0))+2
            if kw.get('add_delay') is not None:kw['add_delay']=int(kw['add_delay'])+2
        with native_scope(t):return E24.run(t,setting,sig,cid,*args,planmap=pm,**kw)
    E.run=run
    try:return V.P22.score_one(book,c,memo=memo,setting=s,signature=json.dumps(s,sort_keys=True))
    finally:E.run=real

def availability(c,native=False,und='NIFTY'):
    if c.family==259:return 'DEPTH_UNAVAILABLE'
    if c.family==257 and und=='SENSEX':return 'OI_UNAVAILABLE'
    if native:return 'NATIVE_SECOND_DEVELOPMENT'
    if c.family in (0,246):return 'MINUTE_EXACT'
    if c.family in (247,255,257):return 'MINUTE_ANALOGUE'
    if c.family==260 and not c.x['stress_add'] and not c.x['failure']:return 'MINUTE_ANALOGUE'
    return 'NATIVE_INPUT_UNAVAILABLE_ON_OLD_COHORT'

def parity():
    books=load();old=V.OLD.Records(read(V.OLD.HERE/'ledger-index23.json'));reg={c.id:c for c in F.registry()};rows=[]
    names={'P21':'REF23:P21','NO_ADD':'REF23:NO_ADD','NATIVE':'REF23:NATIVE',
           'TREND_EARLY55':'EN241:0003','TREND_EARLY60':'EN241:0005','TREND_LEASE60':'EN241:0006','STREAM60':'EN243:0006'}
    for name,prior in names.items():
        c=reg['REF24:'+name]
        for u in ('NIFTY','SENSEX','BOTH'):
            a=clean(score_one(books[u],c));b=old[prior+'|'+u];equal=a==b
            rows.append(dict(config=c.id,archived=prior,cohort=u,equal=equal));print('parity',name,u,equal,flush=True)
            assert equal,(name,u)
    atomic(HERE/'parity24.json',dict(status='PASS',records=len(rows),rows=rows))

def phase0():
    if not (HERE/'calibration24.json').exists():calibrate()
    version={n:source_sha(HERE/n) for n in FILES}
    books=load();reg=F.registry();native=D.load_native('NIFTY','2026-11-17');counts={};effective={}
    for c in reg:
        if c.family==0:continue
        effective[c.id]=dict(settings=F.settings(c),minute=availability(c),native=availability(c,True),
                            support='Three provided expiry sessions cannot qualify any family; old minute analogues separate.')
        targets=[('SECOND_DEV',[native])]
        if availability(c).startswith('MINUTE'):targets.append(('MINUTE_NIFTY',books['NIFTY']))
        for label,book in targets:
            if c.family==259:counts[c.id+'|'+label]=dict(status='DEPTH_UNAVAILABLE');continue
            total=dict(episodes=0,campaigns=0,buys=0,sells=0,changed_add_sizes=0,failure_exits=0,retries=0);days=set();paths=[]
            for t in book:
                pm=S.planmap(t,c);total['episodes']+=len(pm)
                z=day(t,c)
                total['campaigns']+=len(z['groups']);total['buys']+=sum(e['side']=='BUY' for e in z['bank']['events']);total['sells']+=sum(e['side']=='SELL' for e in z['bank']['events'])
                for g in z['groups']:
                    for m in g['mechanisms']:
                        total['changed_add_sizes']+=m['kind']=='STRESS_SIZE24';total['failure_exits']+=m['kind']=='FAILURE24'
                total['retries']+=sum(e['event']=='RETRY_NEW_THESIS24' for e in z['trace'])
                if z['groups']:days.add(t.day)
                paths.append([(e['side'],e['decision_i'],e['j'] if 'j'in e else e['pid'],e['lots']) for e in z['bank']['events']])
            counts[c.id+'|'+label]=dict(**total,days=len(days),path_hash=hashlib.sha256(json.dumps(paths).encode()).hexdigest(),status='COUNTS_ONLY')
        if c.kind=='CELL':print('counts',c.id,counts.get(c.id+'|SECOND_DEV'),flush=True)
    text=json.dumps(counts)
    assert all(k not in text for k in ('"net"','"price"','"cash"','"fees"'))
    assert version=={n:source_sha(HERE/n) for n in FILES},'Source changed during counts run;repeat on a single version'
    atomic(HERE/'phase0-24.json',dict(status='PASS',financial_results_inspected=False,source=version,counts=counts))
    atomic(HERE/'effective24.json',effective)

def sources():
    return {**{'round23/'+k:p for k,p in V.OLD.sources().items()},'round23/freeze':V.OLD.HERE/'freeze23.json',
            **{n:HERE/n for n in FILES}}

def prepare():
    assert not (HERE/'score24-started.json').exists()
    V.OLD.verify_freeze()
    for n in RECEIPTS:assert read(HERE/n).get('status','PASS')=='PASS'
    b=read(D.META);assert sha(D.DB)==b['member_hashes']['candles-1second.sqlite']
    f=dict(files={k:source_sha(p) for k,p in sources().items()},receipts={n:source_sha(HERE/n) for n in RECEIPTS},
       registry=[F.bind(c) for c in F.registry()],effective={c.id:F.settings(c) for c in F.registry()},
       old_data=V.OLD.load()[1],old_arrays=array_bindings(),native_data=D.binding(),prior_head=git('rev-parse','HEAD'),
       exposure='Old cohorts exposed; Nov17 native development; one central EN247 mechanism on reserved dates then exposed grid.',
       python=sys.version,numpy=np.__version__,cells=100)
    assert not (HERE/'freeze24.json').exists();atomic(HERE/'freeze24.json',clean(f));print('FROZEN 100 cells',flush=True)

def verify_freeze():
    f=read(HERE/'freeze24.json');V.OLD.verify_freeze()
    for k,p in sources().items():assert source_sha(p)==f['files'][k],k
    for n,h in f['receipts'].items():assert source_sha(HERE/n)==h,n
    assert clean([F.bind(c) for c in F.registry()])==f['registry']
    assert array_bindings()==f['old_arrays'],'Old derived tape changed'
    assert sha(D.DB)==f['native_data']['sha256'],'Native source changed'

def array_bindings():
    out={}
    for u in ('NIFTY','SENSEX'):
        for t in load()[u]:
            h=hashlib.sha256()
            for a in (t.x,t.f,t.q,t.oi8,t.strikes,t.kinds,t.minute):
                a=np.ascontiguousarray(a);h.update(str(a.shape).encode());h.update(a.dtype.str.encode());h.update(a.tobytes())
            out[u+'|'+t.day]=h.hexdigest()
    return out

def save_record(key,a,index):
    name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz';atomic(CACHE/name,clean(a));index[key]=dict(file=name,sha256=sha(CACHE/name))

def worker_old(cid):
    c=next(c for c in F.registry() if c.id==cid);index={};books=load()
    for floor in (False,True):
        memo={}
        for u in ('NIFTY','SENSEX','BOTH'):
            if c.family==257 and u in ('SENSEX','BOTH'):continue
            key=c.id+'|MINUTE|'+u+('|PROTECTED' if floor else '|LEGACY')
            save_record(key,score_one(books[u],c,protected=floor,memo=memo),index)
    return index

def worker_native(cid):
    c=next(c for c in F.registry() if c.id==cid);index={};load()
    dev=D.load_native('NIFTY','2026-11-17');s=D.load_native('SENSEX','2026-11-19',allow_reserved=True);n=D.load_native('NIFTY','2026-11-23',allow_reserved=True)
    for floor in (False,True):
        memo={};suffix='|PROTECTED' if floor else '|LEGACY'
        save_record(c.id+'|SECOND_DEV|NIFTY'+suffix,score_one([dev],c,protected=floor,memo=memo),index)
        # The preselected central/ref single-day paths already exist under RESERVED_ONCE; do not score twice.
        selected=c.id==F.find(247,F.CENTRAL[247]) or c.family==0
        if not floor and not selected:
            for t in (s,n):
                if c.family==257 and t.und=='SENSEX':continue
                save_record(c.id+'|SECOND_EXPOSED|'+t.und+'|'+t.day,score_one([t],c,memo=memo),index)
        if c.kind in ('CELL','REFERENCE') and c.family!=257:
            save_record(c.id+'|SECOND_COMBINED|BOTH'+suffix,score_one([dev,s,n],c,protected=floor,memo=memo),index)
    return index

def score(workers=2):
    verify_freeze();assert not git('status','--porcelain','--',*[str(HERE/n) for n in FILES+RECEIPTS],str(HERE/'freeze24.json'))
    assert not (HERE/'score24-started.json').exists(),'One score only; retain failed run and correct under a new version'
    atomic(HERE/'score24-started.json',dict(head=git('rev-parse','HEAD'),utc=time.time()))
    CACHE.mkdir(parents=True,exist_ok=True);books=load();reg=F.registry();index={};statuses={}
    eligible=[c for c in reg if availability(c).startswith('MINUTE')]
    for c in reg:
        if c not in eligible:statuses[c.id+'|MINUTE']=availability(c)
        if c.family==257:
            statuses[c.id+'|MINUTE|SENSEX']='OI_UNAVAILABLE'
            statuses[c.id+'|MINUTE|BOTH']='OI_UNAVAILABLE'
            statuses[c.id+'|SECOND_EXPOSED|SENSEX|2026-11-19']='OI_UNAVAILABLE'
    with ProcessPoolExecutor(workers) as ex:
        jobs={ex.submit(worker_old,c.id):c.id for c in eligible}
        for f in as_completed(jobs):index.update(f.result());print('scored minute',jobs[f],flush=True)
    # Known native Nov17: the whole frozen grid is development, never qualification.
    # One preselected central question only on each reserved date, before any full-grid outcome.
    selected=next(c for c in reg if c.id==F.find(247,F.CENTRAL[247]))
    reserved=[]
    for und,date in [('SENSEX','2026-11-19'),('NIFTY','2026-11-23')]:
        t=D.load_native(und,date,allow_reserved=True);reserved.append(t)
        for c in [selected]+[c for c in reg if c.family==0]:
            key=c.id+'|RESERVED_ONCE|'+und+'|'+date
            save_record(key,score_one([t],c),index)
        print('reserved central scored once',und,date,flush=True)
    atomic(HERE/'reserved24.json',dict(status='SCORED_ONCE',central=selected.id,dates=[t.und+t.day for t in reserved],
           prior_external_exposure='UNKNOWN',qualified=False,reason='Only two newly supplied dates; outcomes now exposed.'))
    # All grids below are development; use separate processes (global patch scopes are not thread-safe).
    native=[c for c in reg if c.family!=259]
    with ProcessPoolExecutor(workers) as ex:
        jobs={ex.submit(worker_native,c.id):c.id for c in native}
        for f in as_completed(jobs):index.update(f.result());print('scored native',jobs[f],flush=True)
    for c in native:
        if c.id==selected.id or c.family==0:
            for und,date in [('SENSEX','2026-11-19'),('NIFTY','2026-11-23')]:
                key=c.id+'|SECOND_EXPOSED|'+und+'|'+date;old=c.id+'|RESERVED_ONCE|'+und+'|'+date
                index[key]=index[old]
    for c in reg:
        if c.family==259:statuses[c.id+'|SECOND_DEV']='DEPTH_UNAVAILABLE'
    atomic(HERE/'ledger-index24.json',index);atomic(HERE/'unavailable24.json',statuses)
    verify_freeze()
    print('COMPLETE records',len(index),flush=True)

if __name__=='__main__':{'parity':parity,'calibrate':calibrate,'phase0':phase0,'prepare':prepare,'score':score}[sys.argv[1]]()
