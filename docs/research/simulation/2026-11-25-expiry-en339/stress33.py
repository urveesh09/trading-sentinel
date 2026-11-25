"""All primary cells,finance verified;archives restore every result by hash."""
from collections import Counter
from contextlib import contextmanager
import zipfile,hashlib
import run33 as R


@contextmanager
def noexit(on):
    old=R.V.I.execute
    if on:R.V.I.execute=lambda t,i,j,side,*a,**kw:(0,None) if side=='SELL' else old(t,i,j,side,*a,**kw)
    try:yield
    finally:R.V.I.execute=old


def main():
    R.verify_freeze();assert (R.HERE/'ledger-index33.json').exists();assert not (R.HERE/'stress33.json').exists()
    ix={};n=Counter()
    for c in R.OWN.values():
        out={}
        for lane,u,b in R.jobs(c):
            modes=[('arrival',v) for v in (1,3,10,60)] if lane=='SECOND' else [('entry',1)]
            modes+=[('joint',10 if lane=='SECOND' else 1),('spread',2),('participation',.05),('noexit',0)]
            for mode,value in modes:
                ds=[]
                for t in b:
                    s=R.native_settings(c) if lane=='SECOND' else R.settings(c)
                    if mode=='spread':s=dict(s,spread27=value)
                    kw=dict(arrival_seconds=value) if mode=='arrival' else dict(entry_delay=value) if mode=='entry' else dict(entry_delay=value,sell_delay=value) if mode=='joint' else dict(participation_override=value) if mode=='participation' else {}
                    with noexit(mode=='noexit'):d=R.V.V.OLD.P18.trim(R.engine_run(t,c,s,budget=R.V.V.OLD.budget0(s),**kw))
                    if lane=='SECOND':ev,m=R.V24.finance(t,d)
                    else:ev=R.V29.finance(t,d);_,m=R.V29.VF.finance(t,d)
                    n['fee_events']+=ev;n['marks']+=m;n['days']+=1;ds.append(d)
                out['|'.join((lane,u,mode,str(value)))]=ds
        name=hashlib.sha256(c.id.encode()).hexdigest()[:24]+'.json.gz';p=R.HERE/'_local/stress33'/name
        R.V.atomic(p,R.V.clean(out));ix[c.id]=dict(file=name,sha256=R.V.sha(p));print('stress',c.id,flush=True)
    R.V.atomic(R.HERE/'stress-index33.json',ix);main_ix=R.V.read(R.HERE/'ledger-index33.json')
    files={'score33/'+v['file']:v['sha256'] for v in main_ix.values()};files.update({'stress33/'+v['file']:v['sha256'] for v in ix.values()})
    archive=R.HERE/'_local/ledgers33.zip';restore=R.HERE/'_local/restore33';assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=R.HERE/'_local'/rel;assert R.V.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert R.V.sha(p)==h
    R.V.atomic(R.HERE/'stress33.json',dict(status='PASS',primary_cells=len(ix),reconstruction=dict(n),archive=dict(files=len(files),bytes=archive.stat().st_size,sha256=R.V.sha(archive),all_restored=True)))
    print('STRESS33 PASS',dict(n))


if __name__=='__main__':main()
