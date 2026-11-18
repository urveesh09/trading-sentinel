"""Minimal reproductions of research-contract defects; no historical optimization."""
from pathlib import Path
from dataclasses import replace
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'2026-11-18-expiry-en111'))
import round10
import lab10
import test10_unit as T
import learn10 as LN


def run(changed=None):
    t=T.tape()
    if changed is not None:
        i,j=changed
        t.q[i,j,:4] *= 2
    sig=np.zeros(t.n,np.int8); sig[226]=1
    t.sig9['REPRO11']=sig; t.meta9['REPRO11']={}
    r=lab10.R10(T.L7.E03_ENV,sig9='REPRO11',hold=1,split=False,
        target=100.,arm=100.,lock_arm=0.,underlying_stop=0.,stop=.99,
        stress10=(('sell_delay',1),))
    d=lab10.run_day10(t,r,'ordinary',30000.,2500.,True)
    return t,d['positions'][0]


t,p=run()
sale=next(e for e in p['events'] if e['side']=='SELL')
t2,p2=run((sale['i']+1,p['j']))
sale2=next(e for e in p2['events'] if e['side']=='SELL')
assert np.array_equal(t.q[:sale['i']+1],t2.q[:sale['i']+1],equal_nan=True)
assert sale['i']==sale2['i'] and sale['price']!=sale2['price']


class FakeController:
    profs=('EN87','EN111')
    @staticmethod
    def value(profile,event):
        return 2. if profile==('EN111' if event['i']==230 else 'EN87') else 1.


events=[dict(i=i,d=1,setup='E03',en87=True) for i in (230,231)]
state={'current':'EN87'}
choices,log=LN.policy120(FakeController(),events,0.,state)
assert state['current']=='EN87' and len(choices)==2
out=dict(status='REPRODUCED',
    delayed_sale=dict(recorded_bar=sale['i'],actual_price_source_bar=sale['i']+1,
        past_tapes_identical=True,before=sale,after_future_bar_change=sale2,
        verdict='Future-bar price and capacity enter an earlier recorded fill; pending state/cash are not delayed.'),
    controller=dict(log=log,final_state=state,
        verdict='Profile state changes at every potential event. No actual flat/open/fill feedback is supplied; '
                'the second switch occurs even if the first admission remains open. Historical impact not rescored.'),
    nomination_verifier=dict(verdict='verify10 reports nominations, but its PASS expression excludes a nomination-consistency assertion.'),
    scope='Synthetic research reproductions only. Archived files and scored policies unchanged.')
(HERE/'defects11.json').write_text(json.dumps(out,indent=2,default=str)+'\n',encoding='utf-8')
print(json.dumps(out,indent=2,default=str))
