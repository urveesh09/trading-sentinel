"""Causal contrasts learned from R27; no P&L used in individual decisions."""
import numpy as np
import round28 as V
G=V.V27.G;P=V.V27.P23
def planmap(t,c,s):
    if c.family==0 and c.control in ('COST','EARLY15','EARLY2'):
        cid={'COST':'EN287:0004','EARLY15':'EN281:0002','EARLY2':'EN281:0004'}[c.control]
        return V.ORIGINAL_PLANMAP(t,V.Q27.REG[cid])
    pm=P.planmap(t,s)
    if c.family==295:
        state=G.router_states(t,.60,.10)
        ev={i:d for i,d in G.cusum(t,c.x['h'],.25).items() if state.get(i)=='TREND'}
        early=P.build(t,ev,'EARLY28','LEASE');out={i:dict(p,meta=dict(p['meta'],role28='EARLY')) for i,p in early.items()}
        out.update({i:dict(p,meta=dict(p['meta'],role28='STRICT')) for i,p in pm.items()});return out
    if c.family==296:return {i:p for i,p in pm.items() if gate(t,i,p,c.x)}
    if c.family==297 and c.x['gate']=='ON':return {i:p for i,p in pm.items() if V.S27.pays(t,i,p,dict(horizon_minutes=2,cost_hurdle=1.5),'')}
    return pm

def gate(t,i,p,x):
    if i<11:return x['missing']=='PASS'
    q=G.pick(t,i,p,'ORIGINAL',2500,30000)
    if not q:return x['missing']=='PASS'
    j=q['j'];dm=np.diff(t.q[i-10:i+1,j,3]);dx=np.diff(t.close[i-10:i+1]);good=np.isfinite(dm)&np.isfinite(dx)
    if good.sum()<8 or np.dot(dx[good],dx[good])<=0:return x['missing']=='PASS'
    beta=float(np.dot(dx[good],dm[good])/np.dot(dx[good],dx[good]))
    if p['d']*beta<=0:return False # measured opposition is not missing data
    residue=min(0,float(np.median(dm[good]-beta*dx[good])))
    gross=x['horizon']*max(0,beta*(t.close[i]-t.close[i-3])/3+residue)
    _,_,_,cost=G.quote(t,i,j,p['r']);return gross>=1.5*cost
