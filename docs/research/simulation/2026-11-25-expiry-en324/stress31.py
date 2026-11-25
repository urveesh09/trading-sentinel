"""All new minute primary stress ledgers, plus actual quote no-exit loss stress and archive restore."""
from concurrent.futures import ProcessPoolExecutor
import zipfile
import run31 as Q
from stress30 import noexit,MODES
import verify29 as OLD
from collections import Counter

def worker(cid):
    c=Q.REG[cid];s=Q.F.settings(c);out={};tot=Counter()
    for u in Q.F.cohorts(c):
        out[u]={}
        for mode,v in MODES:
            ss=dict(s,spread27=v) if mode=='spread' else s
            kw=dict(entry_delay=v) if mode=='entry' else dict(entry_delay=v,sell_delay=v) if mode=='joint' else dict(participation_override=v) if mode=='participation' else {}
            ds=[]
            for t in Q.Q.load()[u]:
                with noexit(mode=='noexit'):z=Q.engine_run(t,c,ss,Q.F.signature(c),c.id,'adverse',30000,Q.Q.V.OLD.budget0(s),**kw)
                d=Q.Q.V.OLD.P18.trim(z);tot['fee_events']+=OLD.finance(t,d);_,m=OLD.VF.finance(t,d);tot['marks']+=m;tot['days']+=1;ds.append(d)
            out[u][mode+'|'+str(v)]=ds
    name=__import__('hashlib').sha256(cid.encode()).hexdigest()[:24]+'.json.gz';p=Q.HERE/'_local/stress31'/name;Q.Q.atomic(p,Q.Q.clean(out))
    return cid,dict(file=name,sha256=Q.Q.sha(p)),dict(tot)

def main(workers=3):
    Q.verify_freeze();assert not (Q.HERE/'stress31.json').exists();ix=Q.Q.read(Q.HERE/'ledger-index31.json');idx={};tot=Counter()
    cs=[c for c in Q.REG.values() if c.kind=='CELL' and c.family!=324]
    cs += [Q.REG['REF31:EN319:0007'],Q.REG['REF31:EN315:0005']]
    with ProcessPoolExecutor(workers) as p:
        for cid,item,counts in p.map(worker,[c.id for c in cs]):idx[cid]=item;tot.update(counts);print('stress',cid,flush=True)
    # Loss reserve must survive no sell quotes on the actual received-depth day.
    z,_=Q.QUOTE.run(.25,.02,noexit=True);assert z['unresolved']>0 and z['net']>=-z['bank']['budget']/100
    qp=Q.HERE/'_local/quote-no-exit31.json.gz';Q.Q.atomic(qp,Q.Q.V.OLD.P18.trim(z))
    from verify31 import quoted
    qcounts=quoted(z)
    Q.Q.atomic(Q.HERE/'stress-index31.json',idx)
    score_dir=Q.CACHE.name
    files={(score_dir+'/'+v['file']):v['sha256'] for v in ix.values()};files.update({('stress31/'+v['file']):v['sha256'] for v in idx.values()});files['quote-no-exit31.json.gz']=Q.Q.sha(qp)
    archive=Q.HERE/'_local/ledgers31.zip';restore=Q.HERE/'_local/restore31';assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=Q.HERE/'_local'/rel;assert Q.Q.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert Q.Q.sha(p)==h
    Q.Q.atomic(Q.HERE/'stress31.json',dict(status='PASS',primary_minute_cells=len(cs)-2,reference_cells=2,stress_files=len(idx),reconstruction=dict(tot),quote_no_exit_rebuild=qcounts,
        archive=dict(files=len(files),bytes=archive.stat().st_size,sha256=Q.Q.sha(archive),all_restored=True)))
    print('STRESS31 PASS',len(files),dict(tot))

if __name__=='__main__':main(int(__import__('sys').argv[1]) if len(__import__('sys').argv)>1 else 3)
