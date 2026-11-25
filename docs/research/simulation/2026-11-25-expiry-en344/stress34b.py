"""Resume only absent stress cells after host guard;rebuild every completed file.

Original stress34 source/attempt retained. Its worker writes atomically only
after a complete cell. Thus complete orphan files after pool shutdown can be
adopted by deterministic name/full financial reconstruction,without rescoring.
"""
from collections import Counter
import hashlib,zipfile
import stress34 as A
Q=A.Q


def rebuild(c,p):
    z=Q.R.read(p);n=Counter();keys=set()
    for lane,u,b in Q.jobs(c):
        modes=[('arrival',v) for v in (1,3,10,60)] if lane=='SECOND' else [('entry',1)]
        modes += [('joint',10 if lane=='SECOND' else 1),('spread',2),('participation',.05),('noexit',0)]
        tapes={(t.und,t.day):t for t in b}
        for mode,value in modes:
            key='|'.join((lane,u,mode,str(value)));keys.add(key);ds=z[key]
            assert [(d['und'],d['day']) for d in ds]==list(tapes)
            for d in ds:
                t=tapes[d['und'],d['day']]
                if lane=='SECOND':ev,marks=A.native_finance(t,d)
                else:ev=A.V29.finance(t,d);_,marks=A.V29.VF.finance(t,d)
                n['days']+=1;n['fee_events']+=ev;n['marks']+=marks
    assert set(z)==keys
    return n


def main():
    Q.verify_freeze();assert not (Q.HERE/'stress34.json').exists()
    ix={};n=Counter();adopted=[];new=[];original=Q.R.read(Q.HERE/'_local/stress-checkpoint34.json')
    for c in Q.REG.values():
        if c.kind!='CELL':continue
        name=hashlib.sha256(c.id.encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/stress34'/name
        if p.exists():
            h=Q.R.sha(p)
            if c.id in original:assert original[c.id]==dict(file=name,sha256=h)
            n.update(rebuild(c,p));adopted.append(dict(config=c.id,sha256=h,checkpointed=c.id in original))
            print('stress adopted',c.id,flush=True)
        else:
            cid,item,stats=A.worker(c.id);assert cid==c.id;n.update(stats);new.append(c.id)
            assert item['file']==name and item['sha256']==Q.R.sha(p)
            print('stress missing completed',c.id,flush=True)
        ix[c.id]=dict(file=name,sha256=Q.R.sha(p));Q.R.atomic(Q.HERE/'_local/stress-checkpoint34b.json',ix)
    Q.R.atomic(Q.HERE/'stress-index34.json',ix)
    files={'score34/'+v['file']:v['sha256'] for v in Q.R.read(Q.HERE/'ledger-index34.json').values()}
    files.update({'stress34/'+v['file']:v['sha256'] for v in ix.values()})
    archive=Q.HERE/'_local/ledgers34.zip';restore=Q.HERE/'_local/restore34'
    assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=Q.HERE/'_local'/rel;assert Q.R.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert Q.R.sha(p)==h
    Q.R.atomic(Q.HERE/'stress34.json',dict(status='PASS',primary_context_cells=len(ix),primary_parameter_cells=68,
        reconstruction=dict(n),archive=dict(files=len(files),bytes=archive.stat().st_size,sha256=Q.R.sha(archive),all_restored=True),
        recovery=dict(reason='893MiB available versus900MiB guard',original_attempt_exit=1,
            adopted=adopted,newly_scored_missing_cells=new,primary_strategy_rescores=0,
            original_logs='_local/stress34-attempt1.log')))
    print('STRESS34B PASS',dict(n),len(files),'restored;adopted',len(adopted),'missing',len(new))


if __name__=='__main__':main()
