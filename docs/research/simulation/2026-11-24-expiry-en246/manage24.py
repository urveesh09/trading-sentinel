"""Use the existing safety ladder/lease; native age is elapsed clock, never seconds-as-minutes."""
from dataclasses import replace
import round24 as V
import clock24 as C
import manage18 as OLD
from manage18 import mark,proof,add_proof,core_net,finish_read

def decide(t,i,g,bids):
    if not C.native(t):return OLD.decide(t,i,g,bids)
    import manage16 as M16
    from inventory24 import net
    p=g['anchor'];r=g['r'];sp=V.L4.spec_of(t);bid=bids.get(p['j']);opened=sum(z['open'] for z in g['positions'])
    if t.minute[i]>=r.flat:return 'FLAT_TIME',opened
    if bid is None:return None,opened
    L=net(sp,g,bids);g['peak_net']=max(g['peak_net'],L)
    lease=t.und!='NIFTY' or p.get('meta14',{}).get('sleeve15')=='LATE'
    if lease:
        why,q=M16.lease(sp,t,i,p,r,bid,t.q[i,p['j']],dict(progress_window=3,renewal_minutes=8,proof='JOINT'))
    else:
        # Original native safety/target ladder, followed by explicit elapsed-time expiry.
        why,q=M16.native(sp,t,i,p,replace(r,no_clock=True,stall_minutes=0),bid,t.q[i,p['j']])
        if why is None and not r.no_clock and not(p.get('runner') and r.split) and t.minute[i]-g['entry_minute']>=r.hold:why='TIME';q=opened
    if why and g['settings'].get('add'):q=opened
    if p.get('lease15') and g['settings'].get('add') and why is None and L<p.get('floor15',0):return 'CAMPAIGN_FLOOR17',opened
    return why,min(opened,int(q))
