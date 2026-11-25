"""Close the round30 EN318 engineering boundary with an explicitly frozen follow-up.
Only existing authorized exported packets are read. No broker/provider/Production access.
"""
import json,sys
from pathlib import Path
import packet31 as P
sys.path.insert(0,str(P.HERE))
import engine31 as E
Q=P.Q;F=Q.F
INPUTS=None

def inputs():
    global INPUTS
    if INPUTS is None:INPUTS=P.load_inputs()
    return INPUTS

def run(delay=.25,cap=.01,state=None,stop_at=None,noexit=False):
    native,arrays,mapping=inputs();a=P.Adapter(native,arrays,mapping,delay,cap)
    c=next(c for c in Q.REG.values() if c.family==318 and c.x['arrival_delay_seconds']==delay and c.x['original_limit_fraction']==cap)
    s=F.settings(c);s['r31']=dict(quote=True,delay=delay,cap=cap,poll=1)
    pm=a.plans();sig=json.dumps(s,sort_keys=True,separators=(',',':'),default=str)
    with Q.V.V.H28.install():
        with Q.V.V.Q27.scope(a.t,s):
            with a.scope():
                old=Q.V.I.execute
                if noexit:Q.V.I.execute=lambda t,i,j,side,*arg,**kw:(0,None) if side=='SELL' else old(t,i,j,side,*arg,**kw)
                try:z=E.run(a.t,s,sig,'EN324_QUOTE',scenario='QUOTE',cash=30000,budget=Q.V.OLD.budget0(s),planmap=pm,state=state,stop_at=stop_at)
                finally:Q.V.I.execute=old
    return z,a

def counts():
    rows=[]
    for delay in (.25,1,3):
        for cap in (.01,.02):
            z,a=run(delay,cap)
            rows.append(dict(delay=delay,cap=cap,campaigns=len(z['groups']),filled_orders=len(z.get('quote31',{}).get('fills',[])),
                             plans=len(a.plans()),unresolved=z['unresolved']))
    Q.atomic(P.HERE/'quote-counts31.json',dict(status='PASS',financial_results_inspected=False,rows=rows))
    print('QUOTE COUNTS',len(rows),'arms',[(r['campaigns'],r['filled_orders']) for r in rows])

if __name__=='__main__':counts()
