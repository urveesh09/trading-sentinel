"""Lossless packaging of the scored ledger. This does not alter rules or results.

  python archive11.py pack       # after score, retains the original working JSON
  python archive11.py restore    # after checkout, validates bytes before use
"""
from pathlib import Path
import gzip,hashlib,json,os,sys
HERE=Path(__file__).resolve().parent
RAW=HERE/'anatomy11.json'
ZIP=HERE/'anatomy11.json.gz'
RECEIPT=HERE/'archive11.json'


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()


def main():
    action=sys.argv[1]
    if action=='pack':
        assert RAW.is_file() and not ZIP.exists() and not RECEIPT.exists()
        h=hashlib.sha256()
        with RAW.open('rb') as src,ZIP.open('xb') as out:
            with gzip.GzipFile(filename='',mode='wb',fileobj=out,mtime=0,compresslevel=6) as z:
                for b in iter(lambda:src.read(1024*1024),b''):
                    h.update(b); z.write(b)
        receipt=dict(status='LOSSLESS_ARCHIVE',raw_bytes=RAW.stat().st_size,raw_sha256=h.hexdigest(),
            gzip_bytes=ZIP.stat().st_size,gzip_sha256=digest(ZIP),rule_change=False,score_change=False,
            restore='python archive11.py restore before verify11.py/render11.py on a fresh checkout')
        RECEIPT.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8')
    elif action=='restore':
        r=json.loads(RECEIPT.read_text()); assert digest(ZIP)==r['gzip_sha256']
        if RAW.exists():
            assert digest(RAW)==r['raw_sha256'],'Existing ledger differs; preserve it and investigate'
        else:
            temp=RAW.with_suffix('.restore.tmp')
            with gzip.open(ZIP,'rb') as src,temp.open('xb') as out:
                for b in iter(lambda:src.read(1024*1024),b''): out.write(b)
            assert digest(temp)==r['raw_sha256'] and temp.stat().st_size==r['raw_bytes']
            os.replace(temp,RAW)
        receipt=dict(status='RESTORED_BYTES_VERIFIED',raw_sha256=r['raw_sha256'])
    else: raise ValueError(action)
    print(json.dumps(receipt))


if __name__=='__main__': main()
