"""Restore checkpoint blobs from committed lossless ledgers on a fresh checkout."""
import gzip,json
import recover12 as Q

def main():
    index=Q.read(Q.HERE/'ledger-index12.json');archive=Q.read(Q.HERE/'archive12.json')
    assert Q.D.sha(Q.HERE/archive['file'])==archive['sha256']
    groups=[(Q.HERE/'anatomy12.json.gz',index),(Q.HERE/'controller-postfit12.json.gz',Q.read(Q.HERE/'evaluation12.json')['corrected_index'])]
    for path,ix in groups:
        with gzip.open(path,'rt',encoding='utf-8') as f:records=json.load(f)
        for key,item in ix.items():
            p=Q.CACHE/item['file']
            if p.exists():assert Q.D.sha(p)==item['sha256'];continue
            Q.atomic(p,records[key],True);assert Q.D.sha(p)==item['sha256'],key
        del records
    result=Q.read(Q.HERE/'results12.json')
    state=Q.CACHE/'state.json'
    if not state.exists():Q.atomic(state,dict(index=index,done=[t['key'] for t in result['trials']],trials=result['trials'],summaries=result['configs'],signatures={},source_failures=result['source_failures']))
    print('Checkpoint records restored and checksummed; restore needs sufficient RAM for one archive',flush=True)

if __name__=='__main__':main()
