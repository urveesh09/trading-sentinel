"""All primary-cell stress ledger panel, restart checks and physical archive restore."""
from contextlib import contextmanager
from concurrent.futures import ProcessPoolExecutor
import zipfile
import run30 as Q
import families30 as F

MODES=[('entry',2),('joint',1),('spread',1),('spread',2),('participation',.1),('noexit',1)]

@contextmanager
def noexit(enabled):
    I=Q.V.I;old=I.execute
    if enabled:I.execute=lambda t,i,j,side,*a,**kw:(0,None) if side=='SELL' else old(t,i,j,side,*a,**kw)
    try:yield
    finally:I.execute=old

def worker(cid):
    c=Q.REG[cid];s=F.settings(c);books=Q.load();out={};B=Q.V.OLD.budget0(s)
    for u in F.cohorts(c):
        out[u]={}
        for mode,v in MODES:
            ss=dict(s,spread27=v) if mode=='spread' else s
            kw=dict(entry_delay=v) if mode=='entry' else dict(entry_delay=v,sell_delay=v) if mode=='joint' else dict(participation_override=v) if mode=='participation' else {}
            ds=[]
            for t in books[u]:
                with noexit(mode=='noexit'):
                    z=Q.engine_run(t,c,ss,F.signature(c),c.id,'adverse',30000,B,**kw)
                ds.append(Q.V.OLD.P18.trim(z))
            out[u][mode+'|'+str(v)]=ds
    name=__import__('hashlib').sha256(cid.encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/stress30'/name
    Q.atomic(p,Q.clean(out));return cid,dict(file=name,sha256=Q.sha(p))

def main(workers=4):
    Q.verify_freeze();assert not (Q.HERE/'stress30.json').exists();idx={}
    cs=[c for c in Q.REG.values() if c.kind=='CELL' and F.available(c)[0]]
    # All primary cells, plus the shared L comparator under both capital policies and the three exact feature parents.
    cs += [Q.REG[k] for k in ('REF30:REF29:L','REF30:REF29:PROT2500','REF30:EN313:0008','REF30:REF29:LV2_5000')]
    with ProcessPoolExecutor(workers) as pool:
        for cid,item in pool.map(worker,[c.id for c in cs]):idx[cid]=item;print('stress',cid,flush=True)
    Q.atomic(Q.HERE/'stress-index30.json',idx)
    # Every transition on the first two funded days of the first supported cell in each family.
    books=Q.load();ix=Q.read(Q.HERE/'ledger-index30.json');checks=[]
    for n in range(314,324):
        candidates=[c for c in cs if c.family==n]
        if not candidates:continue
        c=candidates[0];r=Q.read(Q.CACHE/ix[Q.keyname(c.id,'NIFTY')]['file']);s=F.settings(c)
        for d in [d for d in r['days']['adverse'] if d['groups']][:2]:
            t=next(t for t in books['NIFTY'] if t.day==d['day']);full=Q.engine_run(t,c,s,F.signature(c),c.id,'adverse',30000,Q.V.OLD.budget0(s))
            for k in sorted({e['i']+1 for e in d['trace']}):
                a=Q.engine_run(t,c,s,F.signature(c),c.id,'adverse',30000,Q.V.OLD.budget0(s),stop_at=k)
                b=Q.engine_run(t,c,s,F.signature(c),c.id,'adverse',30000,Q.V.OLD.budget0(s),state=Q.E.decode(Q.E.encode(a['state'])))
                assert Q.E.encode(b)==Q.E.encode(full);checks.append(dict(config=c.id,day=t.day,index=k))
    files={('score30/'+v['file']):v['sha256'] for v in ix.values()}
    files.update({('stress30/'+v['file']):v['sha256'] for v in idx.values()})
    archive=Q.HERE/'_local/ledgers30.zip';restore=Q.HERE/'_local/restore30';assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=Q.HERE/'_local'/rel;assert Q.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert Q.sha(p)==h
    Q.atomic(Q.HERE/'stress30.json',dict(status='PASS',primary_cells=len(cs)-4,stress_files=len(idx),modes=MODES,restart_checks=len(checks),restart_rows=checks,
            archive=dict(files=len(files),bytes=archive.stat().st_size,sha256=Q.sha(archive),all_restored=True)))

if __name__=='__main__':main(int(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 4)
