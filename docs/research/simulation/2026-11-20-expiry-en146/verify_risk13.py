"""Independent corrected risk-budget checks; frozen policies unchanged."""
import risk_audit13 as A
import verify13 as V
R=A.R

def main():
    A.verify_source();ev=R.read(R.HERE/'evaluation13.json');raw=R.Records(R.read(R.HERE/'ledger-index13.json'));records=R.Records(dict(raw.index,**ev['corrected_index']));B,_=R.D.load();by={c.id:c for c in R.F.registry()};parents=0
    for key in ev['corrected_index']:
        c=by[key.split('|')[0]];r=records[key]
        budget=c.settings['daily_ceiling']*(c.settings.get('fraction',1.) if c.settings.get('risk_control')=='STATIC' else 1.)
        assert budget==A.independent_budget(c) and r['wallet']==raw[key]['wallet']
        for sc,days in r['days'].items():
            assert R.R12.metrics(days)==r['metrics'][sc]
            for d in days:
                assert d['net']>=-budget-.05
                assert round(sum(p['net'] for p in d['parents']),2)==d['net']
                for p in d['parents']:
                    net=-sum(e['price']*e['lots']*65 for e in p['events'] if e['side']=='BUY')+sum(e['price']*e['lots']*65 for e in p['events'] if e['side']=='SELL')-sum(e['fees'] for e in p['events'])-p.get('assumed_writeoff',0)
                    assert abs(net-p['net'])<.035;parents+=1
    checks,nom=V.derive_checks(records,R.F.registry());assert checks==ev['checks'] and nom==ev['nominated']
    sampled=['EN148:0001','EN148:0002','EN148:0007','EN148:0008','EN148:0001:static0.25']
    for cid in sampled:
        c=by[cid];r=records[cid+'|NIFTY'];b=c.settings['daily_ceiling']*(c.settings.get('fraction',1.) if c.settings.get('risk_control')=='STATIC' else 1.)
        for sc in R.SC:
            fresh=[R.trimmed(t,R.run_day(t,c,sc,budget=b)) for t in B['NIFTY']]
            assert R.clean(fresh)==r['days'][sc],(cid,sc)
        for field,kw in [('entry_plus1',{'entry_delay':1}),('sell_plus1',{'sell_delay':1})]:
            fresh=[R.trimmed(t,R.run_day(t,c,'adverse',budget=b,**kw)) for t in B['NIFTY']];assert R.clean(fresh)==r[field],(cid,field)
    R.atomic(R.HERE/'verification-risk13.json',dict(status='PASS',corrected_ledgers=len(ev['corrected_index']),parent_identities=parents,fresh_samples=sampled,nomination_independently_rederived=True,nominated=nom,source_sha256=R.source_sha(__file__)))
    print('RISK VERIFICATION PASS',flush=True)

if __name__=='__main__':main()
