"""All eight extra variants and every control, both primary indices, all nine stresses."""
import hashlib,time
import run19 as X
import stress18 as S

def main():
    X.verify_freeze();P=X.P;books,_=P.load();reg=X.registry();folder=X.HERE/'_local/stress19';folder.mkdir(parents=True,exist_ok=True)
    keys=[c.id+'|'+u for c in reg for u in ('NIFTY','SENSEX')]
    registration=dict(keys=keys,cases=S.CASES,source_sha=X.source_sha(__file__),scope='All supplement cells/controls; independent fresh-day stress,not chronological grid')
    start=X.HERE/'stress19-started.json'
    if start.exists():assert X.read(start)==registration
    else:X.atomic(start,registration)
    index={};events=marks=0
    for c in reg:
        s=X.F.settings(c);budget,_=P.R.allowance(s,3000000,0)
        for u in ('NIFTY','SENSEX'):
            key=c.id+'|'+u
            for name,kw in S.CASES.items():
                full=key+'|'+name;p=folder/(hashlib.sha256(full.encode()).hexdigest()[:24]+'.json.gz')
                if p.exists():a=X.read(p)
                else:
                    days=[P.trim(P.E.run_day(t,c,'adverse',30000,P.R.rupees(budget),**kw)) for t in books[u]]
                    a=dict(days=days,metrics=P.metric(days));X.atomic(p,a)
                for t,d in zip(books[u],a['days']):e,m=X.V.day(t,d);events+=e;marks+=m
                index[full]=dict(file=p.name,sha256=X.sha(p),metrics=a['metrics'])
            print('extra stress',key,flush=True)
    X.atomic(X.HERE/'stress19.json',dict(status='PASS',index=index,fee_events_checked=events,marks_checked=marks,registration=registration))
    print('STRESS19 PASS',len(index),flush=True)

if __name__=='__main__':main()
