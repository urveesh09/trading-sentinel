"""Supplementary pre-score guards for raw arrays and newly registered audits."""
import sys
import run14 as R

def main():
    f=R.read(R.HERE/'freeze14-additional.json')
    assert not R.git('status','--porcelain','--',*[str(R.HERE/n) for n in ('guard14.py','verify_marks14.py','verify_aux14.py','array-parity14.json','freeze14-additional.json')]),'commit supplementary guards first'
    for name in ('guard14.py','verify_marks14.py','verify_aux14.py','array-parity14.json','freeze14.json'):
        assert R.source_sha(R.HERE/name)==f[name],name
    assert R.source_sha(R.V.AUDIT/'audit14.py')==f['audit_dependency']
    B,_=R.D.load();arrays=R.O.R12.score8.array_manifest({u:B[u] for u in ('NIFTY','SENSEX')})
    assert arrays==R.read(R.HERE/'array-parity14.json')['array_manifest']
    R.score()

if __name__=='__main__':main()
