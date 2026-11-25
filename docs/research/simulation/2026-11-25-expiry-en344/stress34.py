"""All primary context cells;verified full-loss,delay,spread/capacity stresses."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import hashlib,zipfile
import run34 as Q
from verify24 import finance as native_finance
import verify29 as V29


@contextmanager
def noexit(on):
    old=Q.R.V.I.execute
    if on:Q.R.V.I.execute=lambda t,i,j,side,*a,**kw:(0,None) if side=='SELL' else old(t,i,j,side,*a,**kw)
    try:yield
    finally:Q.R.V.I.execute=old


def worker(cid):
    c=Q.REG[cid];out={};n=Counter()
    for lane,u,b in Q.jobs(c):
        modes=[('arrival',v) for v in (1,3,10,60)] if lane=='SECOND' else [('entry',1)]
        modes += [('joint',10 if lane=='SECOND' else 1),('spread',2),('participation',.05),('noexit',0)]
        for mode,value in modes:
            ds=[]
            for t in b:
                s=Q.F.settings(c,lane=='SECOND')
                if mode=='spread':s=dict(s,spread27=value)
                kw=dict(arrival_seconds=value) if mode=='arrival' else dict(entry_delay=value) if mode=='entry' else dict(entry_delay=value,sell_delay=value) if mode=='joint' else dict(participation_override=value) if mode=='participation' else {}
                with noexit(mode=='noexit'):d=Q.R.V.V.OLD.P18.trim(Q.engine_run(t,c,s,budget=Q.R.V.V.OLD.budget0(s),**kw))
                if lane=='SECOND':ev,marks=native_finance(t,d)
                else:ev=V29.finance(t,d);_,marks=V29.VF.finance(t,d)
                n['days']+=1;n['fee_events']+=ev;n['marks']+=marks;ds.append(d)
            out['|'.join((lane,u,mode,str(value)))]=ds
    name=hashlib.sha256(cid.encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/stress34'/name;Q.R.atomic(p,Q.R.clean(out))
    return cid,dict(file=name,sha256=Q.R.sha(p)),dict(n)


def main(workers=1):
    Q.verify_freeze();assert (Q.HERE/'ledger-index34.json').exists();assert not (Q.HERE/'stress34.json').exists();ix={};n=Counter()
    with ProcessPoolExecutor(workers) as p:
        for cid,z,stats in p.map(worker,[c.id for c in Q.REG.values() if c.kind=='CELL']):
            ix[cid]=z;n.update(stats);Q.R.atomic(Q.HERE/'_local/stress-checkpoint34.json',ix);print('stress',cid,flush=True)
    Q.R.atomic(Q.HERE/'stress-index34.json',ix)
    files={'score34/'+v['file']:v['sha256'] for v in Q.R.read(Q.HERE/'ledger-index34.json').values()};files.update({'stress34/'+v['file']:v['sha256'] for v in ix.values()})
    archive=Q.HERE/'_local/ledgers34.zip';restore=Q.HERE/'_local/restore34';assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=Q.HERE/'_local'/rel;assert Q.R.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert Q.R.sha(p)==h
    Q.R.atomic(Q.HERE/'stress34.json',dict(status='PASS',primary_context_cells=len(ix),primary_parameter_cells=68,reconstruction=dict(n),archive=dict(files=len(files),bytes=archive.stat().st_size,sha256=Q.R.sha(archive),all_restored=True)))
    print('STRESS34 PASS',dict(n),len(files),'restored files')


if __name__=='__main__':main(int(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 1)
