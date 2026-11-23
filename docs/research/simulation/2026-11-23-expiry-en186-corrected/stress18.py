"""Registered secondary panel: no parameter tuning after the primary score."""
import hashlib,time
import run18 as Q
import verify18 as V

CASES={'entry2':dict(entry_delay=2),'exit2':dict(sell_delay=2),'tick_minus2':dict(ticks=-2),'tick_minus1':dict(ticks=-1),
       'tick_plus1':dict(ticks=1),'tick_plus2':dict(ticks=2),'capacity01':dict(participation_override=.01),
       'capacity05':dict(participation_override=.05),'capacity10':dict(participation_override=.1)}

def main():
    Q.verify_freeze();books,_=Q.load();reg=Q.F.registry();by={c.id:c for c in reg};records=Q.Records(Q.read(Q.HERE/'ledger-index18.json'));out=Q.read(Q.HERE/'results18.json');samples=[]
    for f in range(186,201):
        cells=[c for c in reg if c.kind=='CELL' and c.family==f]
        for u in ('NIFTY','SENSEX'):
            chosen=cells if f==189 else [cells[0],cells[len(cells)//2],cells[-1]]
            keys=[c.id+'|'+u for c in cells];chosen=list(chosen)+[by[max(keys,key=lambda k:records[k]['wallet']['adverse']['P']).split('|')[0]]]
            for c in chosen:samples.extend([c.id+'|'+u,c.comparator+'|'+u])
    for key in out['nominated']:samples.extend([key,out['checks'][key]['comparator']])
    samples=list(dict.fromkeys(samples));folder=Q.HERE/'_local/stress18';folder.mkdir(parents=True,exist_ok=True)
    start=Q.HERE/'stress18-started.json'
    if not start.exists():Q.atomic(start,dict(keys=samples,cases=CASES,utc=time.time(),source_head=Q.git('rev-parse','HEAD')))
    else:assert Q.read(start)['keys']==samples and Q.read(start)['cases']==CASES
    index={};cash_events=marks=0
    for n,key in enumerate(samples):
        cid,u=key.split('|');c=by[cid];s=Q.F.settings(c);budget,_=Q.R.allowance(s,3000000,0)
        for name,kw in CASES.items():
            full=key+'|'+name;p=folder/(hashlib.sha256(full.encode()).hexdigest()[:24]+'.json.gz')
            if p.exists():a=Q.read(p)
            else:
                days=[Q.trim(Q.E.run_day(t,c,'adverse',30000,Q.R.rupees(budget),**kw)) for t in books[u]]
                a=dict(days=days,metrics=Q.metric(days));Q.atomic(p,a)
            for t,d in zip(books[u],a['days']):e,m=V.day(t,d);cash_events+=e;marks+=m
            index[full]=dict(file=p.name,sha256=Q.sha(p),metrics=a['metrics'])
        print('stress verified',n+1,len(samples),key,flush=True)
    Q.atomic(Q.HERE/'stress18.json',dict(status='PASS',index=index,fee_events_checked=cash_events,marks_checked=marks,
        cases=CASES,keys=samples,interpretation='Registered sample panel, not a full second chronological grid or prospective qualification'))
    print('STRESS17 PASS',len(samples),len(index),flush=True)

if __name__=='__main__':main()
