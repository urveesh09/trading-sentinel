"""Preregistered supplemental native polling stress;fixed source clocks,real rows."""
from contextlib import contextmanager
from collections import Counter
import hashlib
import run34 as Q
from verify24 import finance


@contextmanager
def polling(period,phase):
    old=Q.E.process_buys,Q.E.process_sells,Q.E.H29.policy_due
    def due(t,i):return (int(t.seconds24[i])-phase)%period==0
    Q.E.process_buys=lambda t,i,*a,**kw:old[0](t,i,*a,**kw) if due(t,i) else None
    Q.E.process_sells=lambda t,i,*a,**kw:old[1](t,i,*a,**kw) if due(t,i) else None
    # Cues stay fixed. Entry availability is not shifted to a friendlier contract.
    Q.E.H29.policy_due=lambda t,i,st,pm:old[2](t,i,st,pm) and (due(t,i) or i in pm or t.minute[i]>=914)
    try:yield
    finally:Q.E.process_buys,Q.E.process_sells,Q.E.H29.policy_due=old


def main():
    Q.verify_freeze();assert (Q.HERE/'completed34.json').exists()
    ix={};counts=Counter();folder=Q.HERE/'_local/polling34';folder.mkdir(exist_ok=False)
    for c in Q.REG.values():
        if c.kind!='CELL':continue
        rows={}
        for u,b in Q.native_books():
            for period,phase in ((5,0),(5,2),(15,0),(15,7)):
                ds=[]
                for t in b:
                    with polling(period,phase):d=Q.day(t,c)
                    ev,marks=finance(t,d);counts['days']+=1;counts['fee_events']+=ev;counts['marks']+=marks;ds.append(d)
                rows['|'.join((u,str(period),str(phase)))]=ds
        name=hashlib.sha256(c.id.encode()).hexdigest()[:24]+'.json.gz';Q.R.atomic(folder/name,Q.R.clean(rows))
        ix[c.id]=dict(file=name,sha256=Q.R.sha(folder/name));print('polling',c.id,flush=True)
    Q.R.atomic(Q.HERE/'polling-index34.json',ix)
    Q.R.atomic(Q.HERE/'polling34.json',dict(status='PASS',cells=len(ix),reconstruction=dict(counts),
        scope='Additional bar-proxy execution/management polling;causal source clocks unchanged;not actual packet fills'))
    print('POLLING34 PASS',dict(counts))


if __name__=='__main__':main()
