"""Versioned non-scoring finish after stress30's premature index dependency.

The frozen driver computed/wrote every stress file and its index, then tried to read the
primary index before the concurrent primary score finished. Do not recompute those stress
results: hash them, rebuild their finances, finish the original restart/archive contract.
"""
from collections import Counter
import zipfile
import run30 as Q
import families30 as F
import verify29 as V29

def main():
    Q.verify_freeze();assert not (Q.HERE/'stress30.json').exists()
    idx=Q.read(Q.HERE/'stress-index30.json');ix=Q.read(Q.HERE/'ledger-index30.json');books=Q.load()
    ts={(t.und,t.day):t for u in ('NIFTY','SENSEX') for t in books[u]};tot=Counter();modes=0
    for cid,item in idx.items():
        p=Q.HERE/'_local/stress30'/item['file'];assert Q.sha(p)==item['sha256'];r=Q.read(p)
        for u,arms in r.items():
            for mode,ds in arms.items():
                modes+=1
                for d in ds:
                    t=ts[d['und'],d['day']];tot['fee_events']+=V29.finance(t,d);_,m=V29.VF.finance(t,d);tot['marks']+=m;tot['days']+=1
                    if mode!='participation|0.1':tot['depth_cells']+=V29.depth(t,d)
                    else:
                        used=Counter();sp=Q.V.L4.spec_of(t);pj={p['pid']:p['j'] for g in d['groups'] for p in g['positions']}
                        for e in d['bank']['events']:used[e['i'],pj[e['pid']]]+=e['lots']
                        assert all(n<=int(t.q[i,j,4]*.1)//sp.lot for (i,j),n in used.items())
    restarts=[]
    for n in range(314,324):
        candidates=[c for c in Q.REG.values() if c.family==n and c.kind=='CELL' and F.available(c)[0]]
        if not candidates:continue
        c=candidates[0];r=Q.read(Q.CACHE/ix[Q.keyname(c.id,'NIFTY')]['file']);s=F.settings(c)
        for d in [d for d in r['days']['adverse'] if d['groups']][:2]:
            t=ts['NIFTY',d['day']];B=Q.V.OLD.budget0(s);full=Q.engine_run(t,c,s,F.signature(c),c.id,'adverse',30000,B)
            for k in sorted({e['i']+1 for e in d['trace']}):
                a=Q.engine_run(t,c,s,F.signature(c),c.id,'adverse',30000,B,stop_at=k)
                b=Q.engine_run(t,c,s,F.signature(c),c.id,'adverse',30000,B,state=Q.E.decode(Q.E.encode(a['state'])))
                assert Q.E.encode(full)==Q.E.encode(b);restarts.append(dict(config=c.id,day=t.day,index=k))
    files={('score30/'+v['file']):v['sha256'] for v in ix.values()};files.update({('stress30/'+v['file']):v['sha256'] for v in idx.values()})
    archive=Q.HERE/'_local/ledgers30.zip';restore=Q.HERE/'_local/restore30';assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=Q.HERE/'_local'/rel;assert Q.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert Q.sha(p)==h
    Q.atomic(Q.HERE/'stress30.json',dict(status='PASS',stress_files=len(idx),stress_arms=modes,reconstruction=dict(tot),restart_checks=len(restarts),restart_rows=restarts,
        archive=dict(files=len(files),sha256=Q.sha(archive),bytes=archive.stat().st_size,all_restored=True),
        recovery='Frozen stress30 scoring completed; finalization failed on primary index not yet present. Versioned finish_stress30 hashes/rebuilds existing stress files and finishes without rescoring.'))
    print('STRESS30 REBUILD/RESTART/RESTORE PASS',modes,len(restarts),len(files),dict(tot))

if __name__=='__main__':main()
