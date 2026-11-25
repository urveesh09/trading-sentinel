"""Every primary cell receives supported full stress coverage and archive restoration."""
from contextlib import contextmanager
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import zipfile
import run32 as Q
import verify32 as VFY
import verify24 as V24
import verify29 as V29


@contextmanager
def noexit(on):
    old=Q.V.I.execute
    if on:Q.V.I.execute=lambda t,i,j,side,*a,**kw:(0,None) if side=='SELL' else old(t,i,j,side,*a,**kw)
    try:yield
    finally:Q.V.I.execute=old


def worker(cid):
    c=Q.REG[cid];out={};stats=Counter()
    lanes=['SECOND']+(['MINUTE'] if Q.F.minute_supported(c) else [])
    for lane in lanes:
        if lane=='MINUTE':book=[t for u,b in Q.minute_books().items() if u in ('NIFTY','SENSEX') for t in b]
        else:book=[Q.DATA.load(u,d) for u,d in Q.native_keys()]
        modes=[('arrival',1),('arrival',3),('arrival',10),('arrival',60)] if lane=='SECOND' else [('entry',1)]
        modes += [('joint',10 if lane=='SECOND' else 1),('spread',2),('participation',.05),('noexit',0)]
        for mode,value in modes:
            ds=[]
            for t in book:
                s=Q.F.native_settings(c) if lane=='SECOND' else Q.F.settings(c)
                if mode=='spread':s=dict(s,spread27=value)
                kw=dict(arrival_seconds=value) if mode=='arrival' else dict(entry_delay=value) if mode=='entry' else dict(entry_delay=value,sell_delay=value) if mode=='joint' else dict(participation_override=value) if mode=='participation' else {}
                with noexit(mode=='noexit'):d=Q.V.V.OLD.P18.trim(Q.engine_run(t,c,s,budget=Q.V.V.OLD.budget0(s),**kw))
                if lane=='SECOND':ev,m=V24.finance(t,d)
                else:ev=V29.finance(t,d);_,m=V29.VF.finance(t,d)
                stats['fee_events']+=ev;stats['marks']+=m;stats['days']+=1;ds.append(d)
            out[lane+'|'+mode+'|'+str(value)]=ds
    name=__import__('hashlib').sha256(cid.encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/stress32'/name;Q.V.atomic(p,Q.V.clean(out))
    return cid,dict(file=name,sha256=Q.V.sha(p)),dict(stats)


def main(workers=1):
    Q.verify_freeze();assert not (Q.HERE/'stress32.json').exists();ix=Q.V.read(Q.HERE/'ledger-index32.json');idx={};stats=Counter()
    with ProcessPoolExecutor(workers) as p:
        for cid,item,z in p.map(worker,[c.id for c in Q.REG.values() if c.kind=='CELL']):
            idx[cid]=item;stats.update(z);Q.V.atomic(Q.HERE/'_local/stress-checkpoint32.json',idx);print('stress',cid,flush=True)
    Q.V.atomic(Q.HERE/'stress-index32.json',idx)
    files={('score32/'+v['file']):v['sha256'] for v in ix.values()}
    files.update({('stress32/'+v['file']):v['sha256'] for v in idx.values()})
    archive=Q.HERE/'_local/ledgers32.zip';restore=Q.HERE/'_local/restore32';assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=Q.HERE/'_local'/rel;assert Q.V.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert Q.V.sha(p)==h
    Q.V.atomic(Q.HERE/'stress32.json',dict(status='PASS',primary_cells=len(idx),reconstruction=dict(stats),
        archive=dict(files=len(files),bytes=archive.stat().st_size,sha256=Q.V.sha(archive),all_restored=True)))
    print('STRESS32 PASS',len(files),dict(stats))


if __name__=='__main__':main(int(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 1)
