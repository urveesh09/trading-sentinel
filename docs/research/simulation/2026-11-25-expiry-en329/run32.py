"""Counts/tests -> committed executable freeze -> single offline score. No provider calls."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from copy import deepcopy
from dataclasses import replace
from contextlib import contextmanager
import hashlib,json,sys,time
from pathlib import Path
import round32 as V
import families32 as F
import signals32 as S
import data32 as DATA
import engine32 as E

HERE=V.HERE;CACHE=HERE/'_local/score32';REG={c.id:c for c in F.registry()}
FILES=['PLAN32.md','IMPL32.md','round32.py','families32.py','data32.py','signals32.py','hooks32.py',
       'engine32.py','make_engine32.py','engine-changes32.json','run32.py','test32.py','input32.py','verify32.py','source_audit32.py','stress32.py','report32.py']


def engine_run(t,c,s,scenario='adverse',cash=30000,budget=None,**kw):
    if budget is None:budget=V.V.OLD.budget0(s)
    if getattr(t,'native32',False):
        arrival=kw.pop('arrival_seconds',c.x['arrival_seconds'] if c.family==329 else 1)
        kw['entry_delay']=int(arrival)+1+int(kw.get('entry_delay',0))
        kw['sell_delay']=int(arrival)+1+int(kw.get('sell_delay',0))
        if kw.get('add_delay') is not None:kw['add_delay']+=int(arrival)+1
    with V.Q30.V.V.H28.install():
        with V.Q30.V.V.Q27.scope(t,s):
            return E.run(t,s,F.signature(s),c.id,scenario,cash,budget,planmap=S.planmap(t,c,s),**kw)


def day(t,c,scenario='adverse',cash=30000,budget=None,**kw):
    s=F.native_settings(c) if getattr(t,'native32',False) else F.settings(c)
    return V.V.OLD.P18.trim(engine_run(t,c,s,scenario,cash,budget,**kw))


def minute_books():
    V.memory_guard()
    return V.Q30.load()


def native_keys(u=None):
    out=[]
    for z in DATA.META['sessions']:
        # Keep the partial October27 chain out of the two complete-request
        # NIFTY experiments;never let its unknown history control their wallet.
        if u=='NIFTY' and not(z['name']=='NIFTY' and z['request_windows_complete']):continue
        if u=='NIFTY_PARTIAL' and not(z['name']=='NIFTY' and not z['request_windows_complete']):continue
        if u=='SENSEX' and z['name']!='SENSEX':continue
        out.append((z['name'],z['date']))
    return out


def count_worker(cid):
    c=REG[cid];rows={}
    if F.minute_supported(c):
        for u,book in minute_books().items():
            if u not in ('NIFTY','SENSEX'):continue
            count=Counter();sh=hashlib.sha256()
            for t in book:
                s=F.settings(c);pm=S.planmap(t,c,s);z=day(t,c)
                count['plans']+=len(pm);count['campaigns']+=len(z['groups']);count['orders']+=len(z['bank']['events'])
                sh.update(json.dumps([(e['side'],e['i'],e['pid'],e['lots']) for e in z['bank']['events']]).encode())
            rows['MINUTE|'+u]=dict(count,shape_hash=sh.hexdigest())
    if c.kind!='REFERENCE' or c.control!='REF30:REF29:P':
        for u,d in native_keys():
            t=DATA.load(u,d);pm=S.planmap(t,c,F.native_settings(c));z=day(t,c)
            reasons=Counter((a.get('kind','')+':'+a.get('reason','')) for a in z.get('diag20',[])+z.get('diag22',[]))
            rows['SECOND|'+u+'|'+d]=dict(plans=len(pm),campaigns=len(z['groups']),orders=len(z['bank']['events']),
                submitted=sum(e['event']=='BUY_INTENT' for e in z['trace']),rejected=sum(e['event']=='BUY_REJECT' for e in z['trace']),
                reason_counts=dict(reasons),
                shape_hash=hashlib.sha256(json.dumps([(e['side'],e['i'],e['pid'],e['lots']) for e in z['bank']['events']]).encode()).hexdigest())
    return cid,rows


def counts(workers=1):
    assert not (HERE/'freeze32.json').exists();rows={}
    sources={n:V.sha(HERE/n) for n in FILES}
    with ProcessPoolExecutor(workers) as p:
        for cid,r in p.map(count_worker,[c.id for c in REG.values()]):
            rows[cid]=r;print('counts',cid,flush=True)
    assert sources=={n:V.sha(HERE/n) for n in FILES},'Source changed during count-only run'
    V.atomic(HERE/'phase0-32.json',dict(status='PASS',financial_results_inspected=False,source=sources,rows=rows))


def parity():
    V.Q31.verify_freeze();books=minute_books();rows=[]
    from verify30 import records
    for c in [c for c in REG.values() if c.kind=='REFERENCE']:
        prior=V.P31 if c.control in V.Q31.REG else V.Q30.HERE
        ix=V.read(prior/('ledger-index31.json' if prior==V.P31 else 'ledger-index30.json'))
        cache=V.Q31.CACHE if prior==V.P31 else V.Q30.CACHE
        for u in ('NIFTY','SENSEX'):
            old=V.read(cache/ix[c.control+'|'+u]['file']);new=score_one(books[u],c)
            assert new['days']==old['days'],(c.id,u,'complete daily records')
            aa={(sc,d['day']):d for sc,d in records(new)};bb={(sc,d['day']):d for sc,d in records(old)}
            assert bb.keys()<=aa.keys()
            for key,z in bb.items():assert aa[key]==z,(c.id,u,key)
            rows.append(dict(reference=c.control,underlying=u,original_day_records=len(bb),exact=True));print('parity',c.id,u,flush=True)
    V.atomic(HERE/'parity32.json',dict(status='PASS',rows=rows,scope='Every original day/delay/wallet record exact;additional catastrophe wallet paths are explicit extensions.'))


def score_one(book,c,controller='PRIMARY'):
    native=bool(book and getattr(book[0],'native32',False));s=F.native_settings(c) if native else F.settings(c)
    if controller=='LEGACY':s['risk21']=None;s.get('r29',{}).pop('risk29',None)
    if not native:
        q=V.Q30;old=q.engine_run,q.F.settings,q.F.signature
        q.engine_run=lambda t,unused,setting,signature,cid,*a,**kw:engine_run(t,c,setting,*a,**kw)
        q.F.settings=lambda unused:deepcopy(s)
        q.F.signature=lambda unused:F.signature(s)
        try:return q.score_one(book,replace(c,kind='CONTROL'))
        finally:q.engine_run,q.F.settings,q.F.signature=old
    memo={}
    def run(t,sc,budget,cash=30000,**kw):
        key=t.und,t.day,sc,V.R.paise(budget),tuple(sorted(kw.items()))
        if key not in memo:memo[key]=V.V.OLD.P18.trim(engine_run(t,c,s,sc,30000,budget,**kw))
        return V.V.OLD.P18.translate(memo[key],cash)
    def path(sc):
        P=peak=W=DD=0.;rows=[];carry=False;state=V.V.OLD.V.K.new_state()
        for t in book:
            cash=round(30000+P-W,2);D,scale=V.V.OLD.allowance(s,V.R.paise(cash),peak-P,state)
            if carry:D=0
            d=run(t,sc,V.R.rupees(D),cash)
            DD=max(DD,peak-P-min(0,d['marked_worst']));P=round(P+d['net'],2);peak=max(peak,P)
            W=V.R.rupees(V.R.sweep(V.R.paise(P),V.R.paise(W),s['sweep']))
            row=dict(day=t.day,und=t.und,P=P,W=W,scale=scale,budget=V.R.rupees(D),carry_block=carry,result=d)
            if s.get('risk21') or s.get('r29',{}).get('risk29'):row['floor21']=V.R.rupees(state['floor'])
            rows.append(row);carry=carry or d['unresolved']>0
        return dict(P=P,swept=W,wallet=round(30000+P-W,2),liq_dd=round(DD,2),halted=sum(d['budget']==0 for d in rows),
                    first_halt=next((d['day'] for d in rows if d['budget']==0),None),days=rows)
    B=V.V.OLD.budget0(s)
    out=dict(days={sc:[run(t,sc,B) for t in book] for sc in ('ordinary','adverse','catastrophe')},
             wallet={sc:path(sc) for sc in ('ordinary','adverse','catastrophe')})
    if native:
        for delay in (1,3,10,60):out['arrival_'+str(delay)]=[run(t,'adverse',B,arrival_seconds=delay) for t in book]
    else:
        for key,kw in [('entry_plus1',dict(entry_delay=1)),('sell_plus1',dict(sell_delay=1)),
                       ('initial_plus1',dict(entry_delay=1,add_delay=0)),('add_plus1',dict(entry_delay=0,add_delay=1))]:
            out[key]=[run(t,'adverse',B,**kw) for t in book]
    return out


def freeze():
    assert not (HERE/'freeze32.json').exists();V.Q31.verify_freeze()
    for n in ('test32.json','parity32.json','phase0-32.json','input32.json'):assert V.read(HERE/n)['status']=='PASS'
    z=dict(source={n:V.sha(HERE/n) for n in FILES},receipts={n:V.sha(HERE/n) for n in ('test32.json','parity32.json','phase0-32.json','input32.json')},
           proposal=V.sha(V.PROPOSAL/'verification32.json'),grid=V.sha(V.PROPOSAL/'grids32.json'),parent=V.sha(V.P31/'freeze31c.json'),
           settings={c.id:F.settings(c) for c in REG.values()},native_settings={c.id:F.native_settings(c) for c in REG.values()},
           prior_head=V.git('rev-parse','HEAD'),python=sys.version,
           exposure='Old history exposed;new seconds artifact contains previously examined dates;development only. No new score read.')
    V.atomic(HERE/'freeze32.json',V.clean(z));print('FREEZE32 READY')


def verify_freeze():
    z=V.read(HERE/'freeze32.json');V.Q31.verify_freeze()
    for n,h in dict(z['source'],**z['receipts']).items():assert V.sha(HERE/n)==h,n
    assert z['settings']==V.clean({c.id:F.settings(c) for c in REG.values()})
    assert z['native_settings']==V.clean({c.id:F.native_settings(c) for c in REG.values()})
    assert V.sha(DATA.DB)==DATA.META['member_hashes']['candles-1second.sqlite']


def worker(cid):
    c=REG[cid];idx={}
    if F.minute_supported(c):
        for u,book in minute_books().items():
            if u not in ('NIFTY','SENSEX'):continue
            for ctl in ('PRIMARY','LEGACY') if c.family==336 or c.kind=='REFERENCE' and c.control=='EN319:0007' else ('PRIMARY',):
                key=cid+'|MINUTE|'+u+'|'+ctl;name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
                V.atomic(CACHE/name,V.clean(score_one(book,c,ctl)));idx[key]=dict(file=name,sha256=V.sha(CACHE/name))
    if c.kind!='REFERENCE' or c.control!='REF30:REF29:P':
        for u in ('NIFTY','NIFTY_PARTIAL','SENSEX','BOTH') if c.family==338 else ('NIFTY','NIFTY_PARTIAL','SENSEX'):
            book=[DATA.load(a,d) for a,d in sorted(native_keys(None if u=='BOTH' else u),key=lambda z:z[1])]
            for ctl in ('PRIMARY','LEGACY') if c.family in (336,338) or c.kind=='REFERENCE' and c.control=='EN319:0007' else ('PRIMARY',):
                key=cid+'|SECOND|'+u+'|'+ctl;name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
                V.atomic(CACHE/name,V.clean(score_one(book,c,ctl)));idx[key]=dict(file=name,sha256=V.sha(CACHE/name))
    return cid,idx


def score(workers=1):
    verify_freeze();assert not (HERE/'started32.json').exists()
    z=V.read(HERE/'freeze32.json');paths=[str(HERE/n) for n in list(z['source'])+list(z['receipts'])+['freeze32.json']]
    assert not V.git('status','--porcelain','--',*paths),'Commit executable freeze first'
    V.atomic(HERE/'started32.json',dict(head=V.git('rev-parse','HEAD'),utc=time.time()));CACHE.mkdir(exist_ok=False);idx={}
    with ProcessPoolExecutor(workers) as p:
        for cid,items in p.map(worker,list(REG)):
            idx.update(items);V.atomic(HERE/'_local/checkpoint32.json',idx);print('scored',cid,flush=True)
    verify_freeze();V.atomic(HERE/'ledger-index32.json',dict(sorted(idx.items())));V.atomic(HERE/'completed32.json',dict(status='PASS',ledgers=len(idx)))


if __name__=='__main__':
    action=sys.argv[1];args=[int(sys.argv[2])] if len(sys.argv)>2 else []
    {'counts':counts,'parity':parity,'prepare':freeze,'score':score}[action](*args)
