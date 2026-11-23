"""Reconstruct immutable caches from committed archives without running policies."""
from pathlib import Path
import sys
import run18 as Q
sys.path.insert(0,str(Q.X.R.HERE))
from restore14 import stream

def restore(module,index,parts,target):
    target=Path(target).resolve();workspace=Q.HERE.parents[3].resolve()
    assert target.is_relative_to(workspace) and '_local' in target.parts
    target.mkdir(parents=True,exist_ok=True);seen=set();created=0
    for part in parts:
        archive=module.HERE/part['file'];assert module.sha(archive)==part['sha256']
        for key,value in stream(archive):
            assert key in index and key not in seen;seen.add(key);dest=target/index[key]['file']
            if not dest.exists():module.atomic(dest,value);created+=1
            assert module.sha(dest)==index[key]['sha256'],key
    assert seen==set(index)
    return dict(status='PASS',records=len(seen),unique_files=len({v['file'] for v in index.values()}),files_created=created,policy_executions=0)

def main(probe=False):
    Q.verify_freeze();index=Q.read(Q.HERE/'ledger-index18.json');parts=Q.read(Q.HERE/'archives18.json')['parts']
    target=Q.HERE/'_local/restore-probe18' if probe else Q.CACHE;a=restore(Q,index,parts,target)
    extra=Q.HERE.parent/'2026-11-23-expiry-en196-capacity';sys.path.insert(0,str(extra));import run19 as X
    X.verify_freeze();idx=X.read(extra/'ledger-index19.json');z=X.read(extra/'archive19.json')
    target=extra/'_local/restore-probe19' if probe else X.CACHE;b=restore(X,idx,[dict(file='ledgers19.json.gz',sha256=z['sha256'])],target)
    Q.atomic(Q.HERE/('archive-portability18.json' if probe else '_local/archive-restore18.json'),dict(status='PASS',primary=a,supplement=b,probe=probe,source_sha=Q.source_sha(__file__)))
    print('ARCHIVE RESTORE PASS',a,b,flush=True)

if __name__=='__main__':main('--probe' in sys.argv)
