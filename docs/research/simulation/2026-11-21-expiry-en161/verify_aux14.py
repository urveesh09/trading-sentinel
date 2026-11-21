"""Rebuild derived model panels and check raw arrays against pre-score receipt."""
import run14 as R

def main():
    f=R.read(R.HERE/'freeze14-additional.json');assert R.source_sha(__file__)==f['verify_aux14.py'];R.verify_freeze();B,_=R.D.load()
    assert R.O.R12.score8.array_manifest({u:B[u] for u in ('NIFTY','SENSEX')})==R.read(R.HERE/'array-parity14.json')['array_manifest']
    rebuilt=[]
    for u,book in B.items():
        for sc in R.SC:
            p=R.HERE/'_local'/('panel14-'+u+'-'+sc+'.json.gz')
            if p.exists():
                got=R.M.build(book,sc);assert R.clean(got)==R.read(p),(u,sc);rebuilt.append(dict(cohort=u,scenario=sc,states=len(got),unique_days=len({r['day'] for r in got})))
    R.atomic(R.HERE/'verification-aux14.json',dict(status='PASS',raw_arrays_match=True,model_panels_rebuilt=rebuilt,source_sha=R.source_sha(__file__)))
    print('AUX VERIFICATION PASS',len(rebuilt))

if __name__=='__main__':main()
