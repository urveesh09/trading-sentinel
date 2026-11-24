"""Quote-mechanics correction, not used by any financial result: bound IOC evidence to arrival+2s.
An IOC cannot become a resting order merely because the first fresh packet arrives much later.
Frozen execution27/quote_contract27 remain unchanged. No affected financial rows existed.
"""
from dataclasses import asdict
import execution27 as OLD
import quote_contract27 as POLICY
class BoundedOrder(OLD.BoundedOrder):
    def packet(self,packet,debits,age=2):
        if self.life==0 and packet['recv']>self.arrival+2:
            self.terminal=True;return 0
        return super().packet(packet,debits,age)
def intent(c,now,refs,current,index,quantity,arrival_delay=1):
    if 'ORIGINAL' not in refs or 'ORIGINAL' not in current:return None
    if c.family==286 and not index:return None
    z=POLICY.intent(c,now,refs,current,index,quantity,arrival_delay)
    if z:z=dict(z,order=BoundedOrder(**asdict(z['order'])))
    return z
def test():
    import families27 as F
    packet=dict(id=1,recv=13,exch=13,asks=[(10,65)],bid=9.95)
    o=BoundedOrder(10,10,1,65,0);assert o.packet(packet,{})==0 and o.terminal
    o=BoundedOrder(10,10,1,65,0);assert o.packet(dict(packet,recv=10,exch=2),{})==0;assert o.packet(packet,{})==0
    o=BoundedOrder(10,10,1,65,0);assert o.packet(dict(packet,recv=12,exch=12),{})==1
    c=F.central(286);assert intent(c,10,{}, {},{},1) is None
    refs={k:dict(P0=50,bid=49.95,lot=65,symbol=k) for k in ['ORIGINAL','ONE_NEARER','ONE_FURTHER']}
    cur={k:dict(id=k,recv=10,exch=10,asks=[(50,650)],bid=49.95) for k in refs}
    n=0
    for c in F.registry():
        if c.family not in F.QUOTE_ONLY:continue
        z=intent(c,10,refs,cur,dict(exch=10,recv=10),1);assert z
        assert z['order'].packet(dict(cur[z['symbol']],recv=11,exch=11),{})==1;n+=1
    POLICY.V.atomic(POLICY.V.HERE/'quote-correction27b.json',dict(status='PASS',parameterized_checks=n,additional_negative_boundary_checks=4,
                   source_sha256=POLICY.V.sha(POLICY.V.HERE/'quote_execution27b.py'),financial_rows_affected=0,
                   scope='Synthetic quote mechanics only; expired IOC and missing evidence refuse. No quote alpha result.'))
    print('quote mechanics correction PASS',n,4)
if __name__=='__main__':test()
