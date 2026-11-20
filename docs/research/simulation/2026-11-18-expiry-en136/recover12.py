"""Disclosed interrupted-run recovery. Frozen policies are never changed."""
from pathlib import Path
from collections.abc import Mapping
from collections import Counter
import gzip, hashlib, json, os, sys, time
import round12
import run12 as R, data12 as D, families12 as F, learn12 as L

HERE=R.HERE
CACHE=HERE/'_local/recovery12'
NEWFILES=('RECOVERY12.md','recover12.py','test_recovery12.py','verify_recovery12.py','report_recovery12.py')

def atomic(path,obj,compressed=False):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.tmp')
    raw=json.dumps(R.clean(obj),sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    tmp.write_bytes(gzip.compress(raw,mtime=0) if compressed else raw)
    tmp.replace(path)

def read(path):
    path=Path(path)
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix=='.gz' else path.read_bytes())

class Records(Mapping):
    def __init__(self,index):self.index=index;self.cached={}
    def __iter__(self):return iter(self.index)
    def __len__(self):return len(self.index)
    def __getitem__(self,key):
        if key in self.cached:return self.cached[key]
        item=self.index[key];p=CACHE/item['file']
        assert D.sha(p)==item['sha256'],key
        result=read(p)
        if key.startswith('REF:'):self.cached[key]=result
        return result

def freeze():
    R.verify_freeze()
    assert not (HERE/'results12.json').exists()
    assert (HERE/'score12-started.json').exists()
    payload=dict(original_head=read(HERE/'score12-started.json')['head'],
        original_freeze_sha256=D.sha(HERE/'freeze12.json'),
        original_marker_sha256=D.sha(HERE/'score12-started.json'),
        files={n:R.source_sha(HERE/n) for n in NEWFILES},
        procedure='RECOVERY12.md; original and corrected views retained; no policy/grid tuning')
    assert not (HERE/'recovery-freeze12.json').exists()
    atomic(HERE/'recovery-freeze12.json',payload)

def verify_source():
    R.verify_freeze();f=read(HERE/'recovery-freeze12.json')
    assert D.sha(HERE/'freeze12.json')==f['original_freeze_sha256']
    assert D.sha(HERE/'score12-started.json')==f['original_marker_sha256']
    for n,h in f['files'].items():assert R.source_sha(HERE/n)==h,n
    return f

def trained_book(B,c,models,view='original'):
    book=R.build_book(B,c,'NIFTY')
    if c.family=='EN144':
        if view=='original':return book[60:]
        first=next((t.day for t in book if models[t.day] and models[t.day].get('ready',False)),None)
        return [t for t in book if first and t.day>=first]
    if c.family=='EN141':
        first=next((t.day for t in book if models[t.day] is not None),None)
        if first:return [t for t in book if t.day>=first]
    return book

def model_for(B,c,cache):
    if c.family not in ('EN141','EN144'):return None
    if 'labels' not in cache:cache['labels']=L.label_data(B['NIFTY'])
    mk=(c.family,c.base,c.settings.get('continuation_minutes'),c.settings.get('window'),c.settings.get('utility'))
    if mk not in cache:cache[mk]=L.build_models(B['NIFTY'],c,cache['labels'])
    return cache[mk]

def enrich(r,book,c,models):
    if c.family in ('EN137','EN142','EN141','EN144'):
        r['comparators']={}
        for b in ('S','T'):
            r['comparators']['REF:'+b]=R.wallet(book,F.Config('REF:'+b,'REF',{},b,'REFERENCE'),'adverse')
    if c.family in ('EN141','EN144'):
        ready=[t.day for t in book if models[t.day] and models[t.day].get('ready',True)]
        r['supported_postfit']=bool(ready and sum(t.day>=ready[0] for t in book)>=60)
        r['model_support']={t.day:R.clean(models[t.day]) for t in book if models[t.day]}
    return r

def save_record(key,r,index,prefix='raw'):
    name=prefix+'-'+hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
    atomic(CACHE/name,r,True);index[key]=dict(file=name,sha256=D.sha(CACHE/name))
    return index[key]

def summary(r):
    return dict(metrics=r['metrics'],wallet={s:{k:v for k,v in w.items() if k!='days'} for s,w in r['wallet'].items()},
        hash=r['hash'],entry_plus1=R.metrics(r['entry_plus1']),source_dates=len(r['dates']))

def package(records,path):
    """Streaming canonical JSON keeps memory bounded; aliases stay explicit."""
    tmp=path.with_suffix('.tmp')
    with tmp.open('wb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as z:
            z.write(b'{')
            for i,key in enumerate(records):
                if i:z.write(b',')
                z.write(json.dumps(key).encode()+b':')
                z.write(json.dumps(R.clean(records[key]),sort_keys=True,separators=(',',':')).encode())
            z.write(b'}')
    tmp.replace(path)

def recovered_score():
    f=verify_source();CACHE.mkdir(exist_ok=True)
    assert not R.git('status','--porcelain','--',*[str(HERE/n) for n in NEWFILES],str(HERE/'recovery-freeze12.json')),'commit recovery freeze first'
    statepath=CACHE/'state.json'
    state=read(statepath) if statepath.exists() else dict(index={},trials=[],done=[],signatures={},summaries={},source_failures={})
    marker=HERE/'score12-recovery-started.json'
    if not marker.exists():atomic(marker,dict(head=R.git('rev-parse','HEAD'),original_marker=read(HERE/'score12-started.json'),utc=time.time(),execution_attempt=2))
    B,bindings=D.load();assert bindings==read(HERE/'freeze12.json')['data']
    modelcache={};reg=F.registry()
    for n,c in enumerate(reg):
        for u in B:
            key=c.id+'|'+u
            if key in state['done']:continue
            gate=F.source_gate(c,u)
            sig=u+'|'+F.fingerprint(c)
            if gate:trial=dict(key=key,status=gate)
            elif sig in state['signatures']:
                alias=state['signatures'][sig];state['index'][key]=state['index'][alias]
                state['summaries'][key]=state['summaries'][alias];trial=dict(key=key,status='ALIAS',alias=alias)
            else:
                models=model_for(B,c,modelcache);book=trained_book(B,c,models) if models is not None else R.build_book(B,c,u)
                try:r=enrich(R.score_config(book,c,models),book,c,models)
                except __import__('seconds12').MissingSeconds as err:
                    state['source_failures'][key]=str(err);trial=dict(key=key,status='UNSUPPORTED_HELD_CONTRACT',reason=str(err))
                else:
                    save_record(key,r,state['index']);state['summaries'][key]=summary(r)
                    state['signatures'][sig]=key;trial=dict(key=key,status='SCORED')
            state['trials'].append(trial);state['done'].append(key);atomic(statepath,state)
        R.emit('recovery_progress',processed=n+1,of=len(reg),ledgers=len(state['index']))
    records=Records(state['index']);checks,nominated=R.nomination(records,reg)
    original=dict(head=R.git('rev-parse','HEAD'),original_freeze_head=f['original_head'],execution='RECOVERY_ATTEMPT2; interrupted calculations recomputed, unchanged grid',
        evaluation='ORIGINAL_DRIVER: studied development archive; controller includes fallback dates',
        configs=state['summaries'],checks=checks,nominated=nominated,trials=state['trials'],source_failures=state['source_failures'],unique_calculations=len(state['signatures']))
    atomic(HERE/'results12.json',original);atomic(HERE/'ledger-index12.json',state['index'])
    package(records,HERE/'anatomy12.json.gz')
    atomic(HERE/'archive12.json',dict(file='anatomy12.json.gz',sha256=D.sha(HERE/'anatomy12.json.gz'),ledgers=len(records)))
    if 'labels' in modelcache:atomic(HERE/'labels12.json',modelcache['labels'])
    atomic(HERE/'models12.json',{str(k):v for k,v in modelcache.items() if k!='labels'})
    R.emit('recovered_score_complete',ledgers=len(records),original_nominees=nominated)

def geometry_eligible(c,preflight):
    return not (c.family=='EN140' and c.settings['allocation']=='MIXED' and preflight['cells'][c.id].get('baskets',0)<5)

def corrected_evaluation():
    verify_source();state=read(CACHE/'state.json');reg=F.registry();B,_=D.load();models={}
    corrected={};cp=CACHE/'corrected-index.json'
    if cp.exists():corrected=read(cp)
    for c in reg:
        if c.family!='EN144':continue
        key=c.id+'|NIFTY'
        if key not in state['index'] or key in corrected:continue
        ms=model_for(B,c,models);book=trained_book(B,c,ms,'supported')
        r=enrich(R.score_config(book,c,ms),book,c,ms)
        save_record(key,r,corrected,'postfit');atomic(cp,corrected)
    original=Records(state['index']);combined=Records(dict(state['index'],**corrected))
    checks,nominated=R.nomination(combined,reg)
    pre=read(HERE/'preflight12.json')
    for c in reg:
        if c.kind!='CELL' or c.id not in checks:continue
        row=checks[c.id];row['checks']['geometry']=geometry_eligible(c,pre)
        if c.family=='EN144':
            r=combined[c.id+'|NIFTY'];dates=set(r['dates'])
            contrasts={b:R.paired(r['days']['adverse'],[d for d in original['REF:'+b+'|NIFTY']['days']['adverse'] if d['day'] in dates]) for b in ('S','T')}
            row['vs_fixed']=contrasts
            row['checks']['controller']=r.get('supported_postfit',False) and all(p['sum']>0 for p in contrasts.values()) and all(r['wallet']['adverse']['P']>r['comparators']['REF:'+b]['P'] for b in ('S','T'))
        row['passed']=all(row['checks'].values())
    passing=sorted((min(v['own']['without_top2'],v['vs_S']['without_top2']),combined[k+'|NIFTY']['wallet']['adverse']['liq_dd'],k,combined[k+'|NIFTY']['hash']) for k,v in checks.items() if v['passed'])
    passing.sort(key=lambda z:(-z[0],z[1],z[2]));chosen=[];seen=set()
    for _,_,cid,h in passing:
        if h not in seen:chosen.append(cid);seen.add(h)
        if len(chosen)==2:break
    atomic(HERE/'evaluation12.json',dict(view='POST_SUPPORTED_FIT_AND_PREFLIGHT_GATES; original outputs retained',
        checks=checks,nominated=chosen,corrected_configs={k:summary(combined[k]) for k in corrected},corrected_index=corrected,
        geometry_inconclusive=[c.id for c in reg if c.kind=='CELL' and not geometry_eligible(c,pre)]))
    package(Records(corrected),HERE/'controller-postfit12.json.gz')
    R.emit('corrected_evaluation_complete',postfit_ledgers=len(corrected),nominees=chosen)

def expected_transport(meta):
    return sorted({j['start'][:10] for j in meta['manifest.json']['jobs'] if j['name']=='SENSEX' and j['kind']=='option' and j['interval']=='1minute'})

def transport():
    verify_source();assert (HERE/'evaluation12.json').exists()
    assert not (HERE/'transport12.json').exists(),'transport already completed'
    expected=expected_transport(D.metadata());book,oldexcluded=D.fresh_transport()
    by={t.day:t for t in book};excluded=[];eligible=[]
    with D.connect() as db:
        for day in expected:
            counts=db.execute("select kind,strike,opt,count(distinct datetime) from candles where underlying='SENSEX' and interval='1minute' and datetime between ? and ? and (kind!='option' or expiry=?) group by kind,strike,opt",(day+' 12:00:00',day+' 15:29:59',day)).fetchall()
            options=[n for kind,K,opt,n in counts if kind=='option'];why=[]
            if not options:why.append('NO_OPTION_ROWS')
            elif len(options)<42 or min(options)<200:why.append('PARTIAL_OPTION_CONTRACT_COVERAGE')
            if day not in by:why.append('UNDERLYING_OR_LEGACY_SOURCE_GATE')
            if why:excluded.append(dict(day=day,reasons=why,contracts=len(options),minimum_contract_minutes=min(options,default=0)))
            else:eligible.append(by[day])
    out={}
    for name,hold in [('native',None),('bank8',8),('bank12',12)]:
        c=F.Config('TRANSPORT:'+name,'REF',{},'B1','CONTROL') if hold is None else F.Config('TRANSPORT:'+name,'EN136',dict(calls='NONE',puts='NONE',management='BANK_ALL_100',hold=hold),'B1','CONTROL')
        ds=[R.trimmed(t,R.E.run_day(t,c,'adverse')) for t in eligible]
        out[name]=dict(days=ds,metrics=R.metrics(ds),wallet={s:R.wallet(eligible,c,s) for s in ('ordinary','adverse')})
    atomic(HERE/'transport12.json',dict(exposure='additional partially exposed SENSEX history; fixed price-only controls, no untouched/prospective/OI validation claim',expected_dates=expected,excluded=excluded,legacy_loader_excluded=oldexcluded,dates=len(eligible),controls=out))
    R.emit('transport_complete',expected=len(expected),eligible=len(eligible),excluded=len(excluded))

if __name__=='__main__':
    {'freeze':freeze,'score':recovered_score,'evaluate':corrected_evaluation,'transport':transport}[sys.argv[1]]()
