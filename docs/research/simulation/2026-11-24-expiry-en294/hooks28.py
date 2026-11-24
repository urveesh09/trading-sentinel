"""Context-managed extra-family hooks, restored after every day and restart."""
from contextlib import contextmanager
import round28 as V
H=V.H27;L4=V.V27.L4
@contextmanager
def install():
    ep,ad,sub=H.entry_plan,H.admissible,H.submitted
    def entry(t,i,z,s):
        z=ep(t,i,z,s);r=s.get('r28',{})
        if r.get('family')==294:
            x=r['x'];raw=float(t.q[i,z['j'],3]);anchor=L4.ask_of(raw)
            if x['anchor']=='ADVERSE_INDICATIVE':anchor=L4.E.up(raw+2*L4.E.half(raw)+max(.05,.01*raw))
            z['limit']=min(z['limit'],L4.E.down(anchor*(1+x['chase'])));z['meta']=dict(z['meta'],anchor28=dict(kind=x['anchor'],value=anchor))
        return z
    def admission(t,i,st,raw):
        if not ad(t,i,st,raw):return False
        r=st['settings'].get('r28',{})
        return not (r.get('family')==295 and r['x']['reserve']=='UNTIL1430' and t.minute[i]<870 and raw['meta'].get('role28')=='EARLY' and st.get('early28',0)>=1)
    def submitted(t,i,st,o):
        sub(t,i,st,o)
        if st['settings'].get('r28',{}).get('family')==295 and not o['add'] and o['plan']['meta'].get('role28')=='EARLY':st['early28']=st.get('early28',0)+1
    H.entry_plan,H.admissible,H.submitted=entry,admission,submitted
    try:yield
    finally:H.entry_plan,H.admissible,H.submitted=ep,ad,sub
