"""Post-score explanation of replacement feasibility; never changes a policy."""
from collections import Counter
import math
import run14 as R,fast14

def main():
    fast14.activate();B,_=R.D.load();raw=R.Records(R.read(R.HERE/'ledger-index14.json'));old=R.P.after_close;rows={}
    try:
        for c in R.F.registry():
            if c.kind!='CELL' or c.family!='EN169':continue
            counts=Counter();samples=[]
            def observe(t,i,p,s,cfg):
                old(t,i,p,s,cfg)
                reason=next((e.get('reason') for e in reversed(p['events']) if e['side']=='SELL'),'')
                if p.get('meta14',{}).get('replacement14'):counts['replacement_closed']+=1;return
                if reason!='TARGET' or p['net']<=0:counts['core_not_profitable_target']+=1;return
                if s['intents']>=2:why='buy_submissions_used'
                elif t.minute[i]>=900:why='after_new_entry_cutoff'
                elif i<2 or not R.np.isfinite([t.close[i],t.close[i-2],t.f[i,3],t.f[i-2,3]]).all():why='missing_continuation_data'
                elif min(p['direction']*(t.close[i]-t.close[i-2]),p['direction']*(t.f[i,3]-t.f[i-2,3]))<=0:why='continuation_not_confirmed'
                else:
                    sp=R.E.L4.spec_of(t);strike=t.strikes[p['j']]+p['direction']*cfg.settings['OTM_offset']*sp.step;js=R.np.flatnonzero((t.strikes==strike)&(t.kinds==p['direction']))
                    if len(js)!=1:why='missing_replacement_contract'
                    else:
                        j=int(js[0]);v=t.q[i,j,3];cap=min(cfg.settings['replacement_reserve'],.5*p['net'],R.E.remaining(s,s['risk_budget']),s['cash'],1250)
                        if not R.np.isfinite(v) or v<=0:why='missing_replacement_price'
                        else:
                            lim=R.E.L4.E.down(R.E.L4.ask_of(float(v))*(1+R.F.rule(cfg).chase))
                            if R.E.L4.reserve(sp,lim,1)>cap:why='one_lot_plus_fees_over_cap'
                            elif not R.E.L4._avail(t,i,p['direction']):why='native_decision_coverage'
                            else:why='decision_eligible_before_future_fill'
                counts[why]+=1;samples.append(dict(day=t.day,bar=i,reason=why))
            R.P.after_close=observe
            funded=0
            for t,d in zip(B['NIFTY'],raw[c.id+'|NIFTY']['days']['adverse']):
                got=R.day(t,c,'adverse');assert R.clean(R.trim(t,got))==d,(c.id,t.day);funded+=sum(p.get('meta14',{}).get('replacement14',False) for p in got['positions'])
            rows[c.id]=dict(counts=dict(counts),funded_replacements=funded,profitable_target_closures=samples)
    finally:R.P.after_close=old
    R.atomic(R.HERE/'replacement-diagnostics14.json',dict(status='PASS',financial_receipts_unchanged=True,families=rows,source_sha=R.source_sha(__file__)))
    print('REPLACEMENT DIAGNOSTIC PASS', {k:v['funded_replacements'] for k,v in rows.items()})

if __name__=='__main__':main()
