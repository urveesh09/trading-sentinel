"""Independent corrected gates/annotations; does not change frozen policies."""
import activity14 as A
import verify14 as V
R=A.R

def main():
    A.verify_source();index=R.read(R.HERE/'ledger-index14.json');flags=R.read(R.HERE/'activity-map14.json');raw=R.Records(index);view=A.Records(index,flags);by={c.id:c for c in R.F.registry()};B,_=R.D.load();R.setup_nulls(B,R.F.registry());parents=0
    for k in flags:
        c=by[k.split('|')[0]];a=view[k];b=raw[k]
        assert a['wallet']==b['wallet'] and a['metrics']==b['metrics'] and R.O.economic_hash(a)==R.O.economic_hash(b)
        for d in a['days']['adverse']:parents+=len(d['parents'])
    checks,nom=V.derive(view,R.F.registry());out=R.read(R.HERE/'final-evaluation14.json')
    for cid,v in checks.items():
        z=out['checks'][cid];assert v['checks']==z['checks'] and v['risk_screen']==z['risk_screen'] and v['passed']==z['passed'] and v['mechanism14']==z['mechanism14'],cid
    assert nom==out['nominated']
    # Re-read actual activated-state flags from fresh frozen raw positions.
    sampled=['EN163:0001','EN163:0005','EN163:0008']
    for cid in sampled:
        c=by[cid]
        for t in B['NIFTY']:
            d=R.day(t,c,'adverse');actual=[bool(p.get('mechanisms14') or p.get('armed14')) for p in d['positions']]
            assert actual==flags[cid+'|NIFTY'][t.day]
    R.atomic(R.HERE/'verification-activity14.json',dict(status='PASS',annotated_ledgers=len(flags),parents=parents,financial_hashes_unchanged=True,nomination_independently_derived=True,nominated=nom,fresh_163_policies=sampled,source_sha=R.source_sha(__file__)))
    print('ACTIVITY VERIFICATION PASS',nom,flush=True)

if __name__=='__main__':main()
