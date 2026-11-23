"""Synthetic long-call/long-put cash symmetry, not entry-signal equivalence."""
from copy import deepcopy
import numpy as np
import run18 as Q
from test18 import fixture,run,config

def main():
    Q.verify_freeze();registration=Q.HERE/'put-symmetry18-registration.json'
    spec=dict(source_sha=Q.source_sha(__file__),freeze_sha=Q.sha(Q.HERE/'freeze18.json'),families=list(range(186,201)),
        paths=['gradual_premium_gain','premium_collapse'],contract='Mirror underlying/strike/direction;hold option premium/lot/fee trajectory fixed;long premium payoff must retain sign')
    if registration.exists():assert Q.read(registration)==spec
    else:Q.atomic(registration,spec)
    checks=[]
    for family in range(186,201):
        for path in ('gradual_premium_gain','premium_collapse'):
            prices=np.full(90,10.);prices[34:]=np.linspace(12,34,56) if path=='gradual_premium_gain' else .05
            call,p=fixture(prices);put=deepcopy(call);pp=deepcopy(p)
            put.close=2000-call.close;put.strikes=2000-call.strikes;put.kinds=-call.kinds
            put.f[:,0]=2000-call.f[:,0];put.f[:,1]=2000-call.f[:,2];put.f[:,2]=2000-call.f[:,1];put.f[:,3]=2000-call.f[:,3];pp['d']=-1
            c=config(family);a=run(call,p,c);b=run(put,pp,c)
            assert a['net']==b['net'] and a['marked_worst']==b['marked_worst'] and a['bank']==b['bank'],(family,path)
            checks.append(dict(family=family,path=path,status='PASS'))
    Q.atomic(Q.HERE/'put-symmetry18.json',dict(status='PASS',checks=checks,count=len(checks),market_profit_evidence=False,source_sha=Q.source_sha(__file__)))
    print('LONG PUT/CALL METAMORPHIC CASH CHECKS PASS',len(checks),flush=True)

if __name__=='__main__':main()
