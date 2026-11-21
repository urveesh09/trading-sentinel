"""Fresh diagnostic replay, prefix checks and positive controls. No policy tuning."""
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal,ROUND_HALF_EVEN
from unittest.mock import patch
import audit14 as A
R=A.R
import signals9,provisional13 as V,test13 as T
import numpy as np

def positive_control(direction,tail=False):
    t=T.tape();c=T.config();j=int(np.flatnonzero(t.kinds==direction)[0]);entry=226
    t.q[:,j,:4]=10.;t.q[:,j,4]=100000.
    path=[10.,12.,16.,21.,22.,25.,40.,80.,130.,140.,145.,150.]
    for n,v in enumerate(path):t.q[entry+n,j,:4]=v
    t.q[entry+len(path):,j,:4]=150.
    direct=np.zeros(t.n,np.int8);direct[entry-1]=direction
    rr=replace(R.F.rule(c),underlying_stop=0.,target=9. if tail else 1.,hold=60 if tail else 12,arm=99.)
    with patch.object(R.F,'rule',return_value=rr),patch.object(R.P,'pick',return_value=(j,1,20.)):
        d=R.E.run_day(t,c,'ordinary',direct=direct)
    assert d['trades']==1 and d['net']>0
    p=R.trimmed(t,d)['parents'][0];s=A.parent_summary(t,p)
    assert s['cashout_multiple']>10 if tail else s['cashout_multiple']<3
    return dict(direction=direction,forced_path=True,selector_mocked=True,tail=tail,result=s)

def main():
    B,_=R.D.load();records=R.Records(R.read(A.PREV/'ledger-index13.json'));by={t.day:t for t in B['NIFTY']}
    controls=[positive_control(d,tail) for d in (1,-1) for tail in (False,True)]
    samples=[];fee_count=0;keep_prefixes=[]
    for year in ('2023','2024','2025','2026'):
        t=next(t for t in B['NIFTY'] if t.day.startswith(year))
        for i in (225,270,330):
            p=V.prefix_tape(t,i,t.now[i],t.x[i].copy(),t.f[i].copy(),t.q[i].copy())
            # Old pure-signal memoization keys on id(t). Keep diagnostic objects
            # alive; first unretained run exposed stale-cache/object-ID reuse.
            keep_prefixes.append(p)
            for look in (5,10,15):
                if look in t.features and look in p.features:assert np.allclose(t.features[look][:i+1],p.features[look],equal_nan=True),(t.day,i,look)
            for r in (R.E.L7.E03_ENV,R.E.L7.E032):
                assert np.array_equal(signals9.e03_dirs(t,r)[:i+1],signals9.e03_dirs(p,r)),(t.day,i)
            samples.append(dict(day=t.day,cut=i,raw_feature_and_signal_prefix_equal=True))
    # Independent fee arithmetic: Decimal on event values; <=1p rounding tolerance.
    for key in records:
        if not key.startswith('REF:'):continue
        u=key.split('|')[1];sp=R.E.L4.spec_of(B[u][0])
        for days in records[key]['days'].values():
            for day in days:
                for p in day['parents']:
                    for e in p['events']:
                        v=Decimal(str(sp.order))+Decimal(str(e['price']))*e['lots']*sp.lot*Decimal(str(sp.buy_rate if e['side']=='BUY' else sp.sell_rate))
                        expected=float(v.quantize(Decimal('.01'),rounding=ROUND_HALF_EVEN))
                        assert abs(expected-e['fees'])<.01001,(key,e,expected);fee_count+=1
    horizons={}
    for ref in ('E032_native','EN55_native','S','T'):
        rows=[]
        for day in records['REF:'+ref+'|NIFTY']['days']['ordinary']:
            t=by[day['day']]
            for p in day['parents']:
                if sum(e['side']=='BUY' for e in p['events'])>1:continue
                ratio={}
                for h in (8,12,24,40,60,375):
                    upper=min(t.n,p['entry_i']+h+1,int(np.searchsorted(t.minute,915)))
                    prices=[R.E.bid_at(t,i,p['j']) for i in range(p['entry_i']+1,upper)]
                    prices=[v for v in prices if v is not None]
                    ratio[str(h)]=round(max(prices)/p['entry'],4) if prices else None
                rows.append(dict(day=t.day,entry_i=p['entry_i'],exit_i=p.get('exit_i'),net=p['net'],peak_multiple_after_entry=ratio))
        horizons[ref]=dict(parents=len(rows),excluded_multi_buy='multi-buy parents excluded to avoid changing entry cost basis across time',three_x={str(h):sum(a['peak_multiple_after_entry'][str(h)] is not None and a['peak_multiple_after_entry'][str(h)]>=3 for a in rows) for h in (8,12,24,40,60,375)},rows=rows)
    march={}
    t=by['2024-03-28']
    for ref in ('E032_native','EN55_native','S','T'):
        key='REF:'+ref+'|NIFTY';r=records[key]
        independent=next(d for d in r['days']['ordinary'] if d['day']==t.day)
        wallet=next(d for d in r['wallet']['ordinary']['days'] if d['day']==t.day)
        c=next(c for c in R.F.registry() if c.id=='REF:'+ref)
        fresh=R.trimmed(t,R.run_day(t,c,'ordinary',budget=R.E.L7.budget_of(R.native_rule(c)) if ref.endswith('_native') else 2500))
        assert R.clean(fresh)==independent,ref
        march[ref]=dict(independent=independent,wallet=wallet,signal_count=int(np.count_nonzero(t.base13[ref])) if ref in t.base13 else None)
    caps={}
    for key in records:
        if not key.startswith('REF:'):continue
        a=records[key];caps[key]=dict(worst_reset_day=min(d['net'] for d in a['days']['ordinary']),max_lots=max((p['lots'] for d in a['days']['ordinary'] for p in d['parents']),default=0),wallet_ordinary=a['wallet']['ordinary']['P'],first_halt=a['wallet']['ordinary'].get('first_halt'))
    A.save('mechanics-results.json',dict(status='PASS',positive_controls=controls,prefix_samples=samples,decimal_fee_events=fee_count,march28=march,horizons=horizons,risk_caps=caps,limits='Forced positive controls do not test predictive power. Prefix checks sample12 real cuts and two entry rules, not every historical/new family. Horizon maxima are hindsight same-contract marks, not executable strategies.',source_sha=R.source_sha(__file__)))
    print('MECHANICS PASS',len(samples),'prefixes',fee_count,'fee events',flush=True)

if __name__=='__main__':main()
