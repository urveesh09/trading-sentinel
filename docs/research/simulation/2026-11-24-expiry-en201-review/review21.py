"""Read-only independent review and fixed delay decomposition, not strategy search."""
from pathlib import Path
from collections import defaultdict,Counter
import sys,math,hashlib,zipfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-11-23-expiry-en201'))
import run20 as Q
import verify20 as V
import evaluate20 as EV

def independent_allowance(s,cash,dd):
    k=s.get('risk20');limit=round(s['day_ceiling']*100);dd=max(0,round(dd*100))
    if k:
        A=round(k['A']*100)
        if k['kind']=='WIDE':mult=0 if dd>=A else .25 if dd>=.75*A else .5 if dd>=.375*A else 1;budget=math.floor(limit*mult)
        elif dd>=A:budget=0
        elif k['kind']=='HEADROOM':budget=math.floor(k['use']*(A-dd))
        else:assert k['kind']=='CONSTANT';budget=math.floor(k['use']*A)
    else:
        A=1600000 if s['controller']=='PROPORTIONAL_4X' else 400000
        mult=1 if s['controller']=='LIQUID_FLOOR20000' else 0 if dd>=A else .25 if dd>=.75*A else .5 if dd>=.375*A else 1
        budget=round(limit*mult)
        if s['controller']=='LIQUID_FLOOR20000':budget=min(budget,max(0,cash-2000000))
    budget=min(budget,limit,cash)
    if s['cash_ceiling']=='ONE_THIRD_FREE':budget=min(budget,cash//3)
    return max(0,budget)

def own_pair(a,b):
    assert [d['day'] for d in a]==[d['day'] for d in b]
    dif=[round(x['net']*100)-round(y['net']*100) for x,y in zip(a,b)];v=sorted(dif,reverse=True)
    return dict(sum=sum(dif)/100,without_best=(sum(dif)-max([0,*dif]))/100,
        without_top2=(sum(dif)-sum(max(0,x) for x in v[:2]))/100,
        by_year={yr:sum(v for d,v in zip(a,dif) if d['day'].startswith(yr))/100 for yr in sorted({d['day'][:4] for d in a})})

def audit():
    Q.verify_freeze();books,_=Q.load();reg={c.id:c for c in Q.F.registry()};records=Q.Records(Q.read(Q.HERE/'ledger-index20.json'))
    seen=set();events=marks=wallets=0;headroom={}
    for key in records:
        idx=records.index[key]
        if idx['file'] in seen:continue
        seen.add(idx['file']);cid,u=key.split('|');s=Q.F.settings(reg[cid]);a=records[key];tapes={t.day:t for t in books[u]}
        for sc,ds in a['days'].items():
            assert Q.P18.metric(ds)==a['metrics'][sc]
            for d in ds:e,m=V.day(tapes[d['day']],d,s);events+=e;marks+=m
        for ds in (a['entry_plus1'],a['sell_plus1']):
            for d in ds:e,m=V.day(tapes[d['day']],d,s);events+=e;marks+=m
        for sc,w in a['wallet'].items():
            e,m=V.wallet(tapes,w,s);events+=e;marks+=m;wallets+=1;P=peak=vault=0;carry=False
            for row in w['days']:
                cash=3000000+P-vault;budget=independent_allowance(s,cash,(peak-P)/100)
                assert round(row['budget']*100)==(0 if carry else budget)
                P+=round(row['result']['net']*100);peak=max(peak,P);vault=max(vault,math.floor(max(P,0)*s['sweep']));carry|=bool(row['result']['unresolved'])
            assert (P,vault,3000000+P-vault)==(round(w['P']*100),round(w['swept']*100),round(w['wallet']*100))
        if s.get('risk20',{} ) and s['risk20']['kind']=='HEADROOM' and u in ('NIFTY','SENSEX'):
            rows=a['wallet']['adverse']['days'];signals=[r for r in rows if r['result'].get('diag20')]
            skipped=Counter(e['reason'] for r in rows for e in r['result'].get('diag20',[]) if e['kind']=='ENTRY_SKIP')
            headroom[key]=dict(halted=a['wallet']['adverse']['halted'],trades=sum(r['result']['trades'] for r in rows),skip_reasons=dict(skipped),positive_budget_zero_trade_signal_days=sum(r['budget']>0 and r['result']['trades']==0 for r in signals),last20_trades=sum(r['result']['trades'] for r in rows[-20:]))
    # Rebuild all classification outcomes; separate independent allowance check above.
    out=Q.read(Q.HERE/'results20.json');checks,noms=EV.evaluate(records,list(reg.values()));assert checks==out['checks'] and noms==out['nominated']==[]
    fresh=[]
    for cid in ('REF20:BASE','REF20:NO_ADD','EN202:0001','EN206:0002','EN201:0006'):
        for u in ('NIFTY','SENSEX'):
            key=cid+'|'+u;assert Q.clean(Q.score_one(books[u],reg[cid]))==records[key];fresh.append(key)
            print('fresh exact',key,flush=True)
    restore=HERE/'_local/archive-probe';n=0
    for name in ('score20','stress20'):
        meta=Q.read(Q.HERE/'archive20.json')[name];zp=Q.HERE/meta['zip'];assert Q.sha(zp)==meta['sha256']
        source=Q.read(Q.HERE/('ledger-index20.json' if name=='score20' else 'stress20.json'))
        source=source if name=='score20' else source['index'];files={v['file']:v['sha256'] for v in source.values() if 'file' in v}
        with zipfile.ZipFile(zp) as z:
            for fn,h in files.items():
                assert Path(fn).name==fn;dest=restore/name/fn;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(z.read(fn));assert Q.sha(dest)==h;n+=1
    pairs={}
    for cid in ('EN202:0001','EN206:0002','EN204:0001','EN209:0003'):
        key=cid+'|NIFTY';a=records[key];bk=checks[key]['comparator'];p=own_pair(a['days']['adverse'],records[bk]['days']['adverse'])
        p.update(wallet=a['wallet']['adverse']['P'],wallet_gain=round(a['wallet']['adverse']['P']-records[bk]['wallet']['adverse']['P'],2),failed=[k for k,v in checks[key]['checks'].items() if not v]);pairs[key]=p
    Q.atomic(HERE/'audit21.json',dict(status='PASS',indexed_records=len(records),unique_files=len(seen),independent_day_fee_events=events,independent_day_marks=marks,wallet_paths=wallets,fresh_exact=fresh,restored_files=n,nominees=noms,pairs=pairs,headroom=headroom,source_sha=Q.source_sha(__file__)))
    print('AUDIT PASS',len(records),len(seen),wallets,n,flush=True)

def delays():
    Q.verify_freeze();books,_=Q.load();reg={c.id:c for c in Q.F.registry()};results={};original=Q.E.submit
    for policy in ('INITIAL_ONLY','ADDS_ONLY','JOINT'):
        def submit(t,i,st,plan,cap,settings,g=None,wing=False):
            old=st['entry_delay'];st['entry_delay']=int(policy=='JOINT' or policy=='INITIAL_ONLY' and g is None or policy=='ADDS_ONLY' and g is not None)
            try:return original(t,i,st,plan,cap,settings,g=g,wing=wing)
            finally:st['entry_delay']=old
        Q.E.submit=submit
        try:
            for cid in ('REF20:BASE','REF20:NO_ADD','EN202:0001','EN206:0002'):
                c=reg[cid];s=Q.F.settings(c);ds=[Q.P18.trim(Q.E.run_day(t,c,'adverse',30000,Q.budget0(s),entry_delay=1)) for t in books['NIFTY']]
                for t,d in zip(books['NIFTY'],ds):V.day(t,d,s)
                results[cid+'|'+policy]=dict(metrics=Q.P18.metric(ds),days=ds)
                if policy=='JOINT':
                    a=Q.Records(Q.read(Q.HERE/'ledger-index20.json'))[cid+'|NIFTY'];assert ds==a['entry_plus1']
                print('fixed delay diagnosed',policy,cid,flush=True)
        finally:Q.E.submit=original
    compact={k:dict(metrics=v['metrics'],paired_vs_no_add=own_pair(v['days'],results['REF20:NO_ADD|'+k.split('|')[1]]['days'])) for k,v in results.items()}
    Q.atomic(HERE/'delay-diagnostics21.json.gz',results);Q.atomic(HERE/'delay-summary21.json',dict(status='PASS',results=compact,scope='Independent exposed NIFTY sessions;causal one-bar delay decomposition,not measured live latency',source_sha=Q.source_sha(__file__)))
    print('DELAY DIAGNOSTICS PASS',flush=True)

if __name__=='__main__':{'audit':audit,'delays':delays}[sys.argv[1]]()
