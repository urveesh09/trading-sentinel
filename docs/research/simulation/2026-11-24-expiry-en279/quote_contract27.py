"""Executable policy decisions for quote-only cells; synthetic mechanics, not historical profit."""
from dataclasses import asdict
import json
import round27 as V
import families27 as F
import execution27 as X

def intent(c,now,refs,current,index,quantity,arrival_delay=1):
    """Create a future-arriving order; no receipt of current quotes can create a current fill.
    refs has original/nearer/further keys, fixed P0, bid, lot and symbol. A refusal yields None.
    Fees are evaluated at whole requested quantity; missing bids/freshness fail closed.
    """
    f,x=c.family,c.x;key='ORIGINAL';r=refs[key]
    if f==286:
        if not X.synchronized(index,current[key],now,x['age_seconds'],x['skew_seconds']):return None
    if f==285:
        q=current.get(key)
        if not q:return None
        n,p=X.walk(q['asks'],quantity,r['lot'],V.L4.E.down(r['P0']*1.01),0)
        if n<quantity:
            key=x['replacement'];r=refs.get(key);q=current.get(key)
            if not r or not q:return None
        if now-q['exch']>2 or q['recv']>now:return None
        n,p=X.walk(q['asks'],quantity,r['lot'],V.L4.E.down(r['P0']*1.01),0)
        if n<quantity or q.get('bid',0)<=0:return None
        sp=V.L4.SPECS['NIFTY'];shares=quantity*r['lot']
        friction=((p-q['bid'])*shares+V.L4.fee(sp,p,shares,True)+V.L4.fee(sp,q['bid'],shares,False))/(p*shares)
        if friction>x['max_friction']:return None
    cap=x['cap'] if f==280 else .01
    life=0 if f!=280 or x['lifetime']=='IOC' else int(x['lifetime'][:-1])
    return dict(symbol=r['symbol'],order=X.BoundedOrder(now+arrival_delay,V.L4.E.down(r['P0']*(1+cap)),quantity,r['lot'],life))

def main():
    rows=[]
    # All quote-only configurations pass through their actual parameterized policy.
    refs={k:dict(P0=50,bid=49.95,lot=65,symbol=k) for k in ['ORIGINAL','ONE_NEARER','ONE_FURTHER']}
    packets={k:dict(id=k,recv=10,exch=10,asks=[(50,650)],bid=49.95) for k in refs}
    for c in F.registry():
        if c.family not in F.QUOTE_ONLY:continue
        z=intent(c,10,refs,packets,dict(exch=10,recv=10),1)
        assert z and z['order'].arrival==11
        order=z['order'];q=dict(packets[z['symbol']],recv=11,exch=11)
        assert order.packet(q,{})==1
        assert all(a['price']<=order.limit and a['recv']>=order.arrival for a in order.fills)
        rows.append(dict(config=c.id,synthetic_mechanics='PASS'))
    V.atomic(V.HERE/'quote-mechanics27.json',dict(status='PASS',rows=rows,source_sha256=V.sha(V.HERE/'quote_contract27.py'),
               historical_L_financial_status='UNAVAILABLE: no qualifying inherited L event on available depth expiry',
               limits='Synthetic order mechanics do not establish exchange queue fills or profitability.'))
    print('quote policy mechanics',len(rows))
if __name__=='__main__':main()
