"""Additional registered actual-tape restart audit; no tuning or P&L review."""
import run18 as Q

SAMPLES=[('NIFTY','2024-03-28',186),('NIFTY','2024-03-28',187),('NIFTY','2024-03-28',192),
         ('SENSEX','2025-10-09',187),('SENSEX','2025-10-09',192),('SENSEX','2025-10-09',200)]

def main():
    Q.verify_freeze();registration=Q.HERE/'restart-audit18-registration.json'
    settings=dict(status='REGISTERED_BEFORE_RUN',samples=SAMPLES,source_sha=Q.source_sha(__file__),freeze_sha=Q.sha(Q.HERE/'freeze18.json'),
        purpose='JSON replay idempotency with actual native metadata; no financial metric or parameter selection')
    if registration.exists():assert Q.read(registration)==Q.clean(settings)
    else:Q.atomic(registration,settings)
    books,_=Q.load();reg=Q.F.registry();rows=[]
    for u,day,family in SAMPLES:
        t=next(t for t in books[u] if t.day==day);c=next(c for c in reg if c.family==family and c.kind=='CELL');full=Q.E.run_day(t,c)
        buy_indices=[e['i'] for e in full['bank']['events'] if e['side']=='BUY']
        points=sorted({min(t.n-1,i+z) for i in buy_indices for z in (0,1,4)})
        assert points,(u,day,family)
        for point in points:
            partial=Q.E.run_day(t,c,stop_at=point);text=Q.E.encode(partial['state']);state=Q.E.decode(text);resumed=Q.E.run_day(t,c,state=state)
            assert Q.trim(resumed)==Q.trim(full),(u,day,family,point)
        rows.append(dict(underlying=u,day=day,cell=c.id,restart_points=points,snapshot_checks=len(points)))
        print('actual metadata restart PASS',u,day,c.id,len(points),flush=True)
    Q.atomic(Q.HERE/'restart-verification18.json',dict(status='PASS',rows=rows,checks=sum(r['snapshot_checks'] for r in rows),
        financial_results_reviewed=False,source_sha=Q.source_sha(__file__),registration_sha=Q.sha(registration)))

if __name__=='__main__':main()
