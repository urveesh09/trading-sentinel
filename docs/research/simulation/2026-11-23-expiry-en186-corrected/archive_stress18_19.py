"""Bounded lossless ZIPs and separate-cache restoration of every stress ledger."""
from pathlib import Path
import zipfile
import run18 as Q

LIMIT=19000000

def archive(root,version):
    out=Q.read(root/f'stress{version}.json');src=root/f'_local/stress{version}';idx=out['index']
    entries={v['file']:v['sha256'] for v in idx.values()};batches=[];batch=[];size=0
    for name,h in sorted(entries.items()):
        p=src/name;assert Q.sha(p)==h and p.stat().st_size<LIMIT
        if batch and size+p.stat().st_size>LIMIT:batches.append(batch);batch=[];size=0
        batch.append(name);size+=p.stat().st_size+200
    if batch:batches.append(batch)
    parts=[];probe=root/f'_local/stress-restore-probe{version}';probe.mkdir(parents=True,exist_ok=True);seen=set()
    for n,names in enumerate(batches):
        p=root/f'stress{version}-{n:02d}.zip'
        if not p.exists():
            with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_STORED) as z:
                for name in names:z.write(src/name,arcname=name)
        assert p.stat().st_size<LIMIT+10000
        with zipfile.ZipFile(p) as z:
            assert z.namelist()==names
            for name in names:
                assert name not in seen and Path(name).name==name;seen.add(name)
                dest=probe/name;dest.write_bytes(z.read(name));assert Q.sha(dest)==entries[name]
        parts.append(dict(file=p.name,sha256=Q.sha(p),bytes=p.stat().st_size,records=len(names)))
    assert seen==set(entries)
    receipt=dict(status='PASS',ledgers=len(idx),unique_files=len(entries),parts=parts,
        restored_every_file=True,policy_executions=0,index_sha=Q.sha(root/f'stress{version}.json'),source_sha=Q.source_sha(__file__))
    Q.atomic(root/f'stress-archives{version}.json',receipt);print('STRESS PORTABILITY',version,len(entries),len(parts),flush=True)

if __name__=='__main__':
    Q.verify_freeze();archive(Q.HERE,18);archive(Q.HERE.parent/'2026-11-23-expiry-en196-capacity',19)
