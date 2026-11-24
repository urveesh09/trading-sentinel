"""Predeclared stress grid with non-zero price mutation; native sub-second claims stay separate."""
import run27 as Q
import families27 as F
import engine27 as E
def main():
    Q.verify_freeze();assert not (Q.HERE/'stress27.json').exists();books=Q.load();rows=[];restarts=[]
    for n in range(279,294):
        c=F.central(n)
        if not F.feasible(c,'MINUTE')[0]:continue
        for ctl in [c,Q.REG[F.comparator(c)]]:
            for kind,v in [('entry',1),('entry',2),('sell',1),('joint',1),('spread',1),('spread',2),('participation',.10)]:
                total=0
                for t in books['NIFTY']:
                    s=F.settings(ctl);kw={}
                    if kind in ('entry','joint'):kw['entry_delay']=v
                    if kind in ('sell','joint'):kw['sell_delay']=v
                    if kind=='spread':s['spread27']=v
                    if kind=='participation':kw['participation_override']=v
                    z=Q.engine_run(t,ctl,s,F.signature(ctl),ctl.id,'adverse',30000,10000,**kw);total+=z['net']
                rows.append(dict(config=ctl.id,kind=kind,value=v,total=round(total,2),price_stress_acts=kind=='spread'))
        for t in books['NIFTY'][::50]:
            s=F.settings(c);pm=Q.planmap(t,c);full=E.run(t,s,F.signature(c),c.id,planmap=pm)
            a=E.run(t,s,F.signature(c),c.id,planmap=pm,stop_at=310)
            b=E.run(t,s,F.signature(c),c.id,planmap=pm,state=E.decode(E.encode(a['state'])))
            assert E.encode(full)==E.encode(b);restarts.append(dict(config=c.id,day=t.day,exact=True))
        print('stressed',n,flush=True)
    Q.atomic(Q.HERE/'stress27.json',dict(status='PASS',rows=rows,restarts=restarts,limits='Minute entry steps are whole minutes; no false second-level latency claim. Depth-only families unavailable. Low participation may be inert for small orders.'))
if __name__=='__main__':main()
