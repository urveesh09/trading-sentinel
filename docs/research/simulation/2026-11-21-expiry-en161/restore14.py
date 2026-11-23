"""Stream committed ledgers back to verification cache, without strategy scoring."""
import gzip,json
import run14 as R

def stream(path,chunk=65536):
    decoder=json.JSONDecoder()
    with gzip.open(path,'rt',encoding='utf-8') as f:
        buf='';pos=0;eof=False
        def refill():
            nonlocal buf,pos,eof
            buf=buf[pos:];pos=0;more=f.read(chunk);buf+=more;eof=not more
        def whitespace():
            nonlocal pos
            while True:
                while pos<len(buf) and buf[pos].isspace():pos+=1
                if pos<len(buf) or eof:return
                refill()
        def token(expected):
            nonlocal pos
            whitespace();assert pos<len(buf) and buf[pos]==expected,(expected,buf[pos:pos+20]);pos+=1
        def value():
            nonlocal pos
            whitespace()
            while True:
                try:a,end=decoder.raw_decode(buf,pos);pos=end;return a
                except json.JSONDecodeError:
                    if eof:raise
                    refill()
        refill();token('{');whitespace()
        if pos<len(buf) and buf[pos]=='}':return
        while True:
            key=value();assert isinstance(key,str);token(':');row=value();yield key,row;whitespace()
            if pos<len(buf) and buf[pos]=='}':return
            token(',')

def main():
    R.CACHE.mkdir(parents=True,exist_ok=True);index=R.read(R.HERE/'ledger-index14.json')
    assert R.sha(R.HERE/'ledgers14.json.gz')==R.read(R.HERE/'archive14.json')['sha256'];seen=set();restored=0
    for k,row in stream(R.HERE/'ledgers14.json.gz'):
        assert k in index;seen.add(k);p=R.CACHE/index[k]['file']
        if not p.exists():R.atomic(p,row);restored+=1
        assert R.sha(p)==index[k]['sha256'],k
    assert seen==set(index)
    R.atomic(R.HERE/'_local/restore-receipt14.json',dict(status='PASS',ledgers=len(seen),files_restored=restored,policies_executed=False))
    print('RESTORE PASS',len(seen),restored)

if __name__=='__main__':main()
