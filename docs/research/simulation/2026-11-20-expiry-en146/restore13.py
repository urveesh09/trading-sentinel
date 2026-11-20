"""Restore verification caches from committed archives, without scoring policies."""
import gzip,json
import run13 as R

def restore(archive,index):
    count=0
    with gzip.open(archive,'rt',encoding='utf-8') as f:records=json.load(f)
    assert set(records)==set(index)
    for key,row in index.items():
        path=R.CACHE/row['file']
        if path.exists():
            assert R.sha(path)==row['sha256'],str(path)
            continue
        R.atomic(path,records[key]);assert R.sha(path)==row['sha256'],key
        count+=1
    return count

def main():
    R.CACHE.mkdir(parents=True,exist_ok=True)
    assert R.sha(R.HERE/'anatomy13.json.gz')==R.read(R.HERE/'archive13.json')['sha256']
    a=restore(R.HERE/'anatomy13.json.gz',R.read(R.HERE/'ledger-index13.json'))
    ev=R.read(R.HERE/'evaluation13.json');b=restore(R.HERE/'risk-corrected13.json.gz',ev['corrected_index'])
    R.atomic(R.CACHE/'risk-index.json',ev['corrected_index'])
    R.atomic(R.HERE/'_local/restore-receipt13.json',dict(original_restored=a,corrected_restored=b,mode='archive restore only; no policies rerun'))
    print('RESTORE PASS',a,b)

if __name__=='__main__':main()
