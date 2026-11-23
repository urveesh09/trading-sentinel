"""Recheck every unique archived round-20 stress ledger without rescoring it."""
import review21 as A
Q,V=A.Q,A.V

def main():
    Q.verify_freeze();books,_=Q.load();reg={c.id:c for c in Q.F.registry()};out=Q.read(Q.HERE/'stress20.json');seen=set();events=marks=0
    for key,row in out['index'].items():
        if 'file' not in row or row['file'] in seen:continue
        seen.add(row['file']);cid,u,case=key.split('|');s=Q.F.settings(reg[cid]);p=Q.HERE/'_local/stress20'/row['file']
        assert Q.sha(p)==row['sha256'];a=Q.read(p);assert Q.P18.metric(a['days'])==a['metrics']==row['metrics']
        for t,d in zip(books[u],a['days']):e,m=V.day(t,d,s);events+=e;marks+=m
    Q.atomic(A.HERE/'stress-audit21.json',dict(status='PASS',indexed=len(out['index']),unique_files=len(seen),fee_events=events,marks=marks,source_sha=Q.source_sha(__file__)))
    print('STRESS AUDIT PASS',len(out['index']),len(seen),events,marks,flush=True)

if __name__=='__main__':main()
