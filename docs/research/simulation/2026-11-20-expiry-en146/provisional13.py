"""Causal components for source-gated provisional and constituent entry families."""
from copy import copy
import math
import numpy as np
import round13
import signals9,families9,families13 as F

def prefix_tape(t,i,at,index_partial,future_partial,option_partial):
    """Actual observed partial bars supplied by the caller; never final-bar shifts."""
    out=copy(t);out.x=t.x[:i+1].copy();out.f=t.f[:i+1].copy();out.q=t.q[:i+1].copy()
    out.x[-1]=index_partial;out.f[-1]=future_partial;out.q[-1]=option_partial
    out.now=list(t.now[:i+1]);out.now[-1]=at
    out.minute=t.minute[:i+1].copy();out.minute[-1]=at.hour*60+at.minute
    type(t).__post_init__(out)
    return out

def provisional_direction(t,i,at,index_partial,future_partial,option_partial,base):
    rule=F.base_rule(base)
    if not rule.start<=at.hour*60+at.minute<rule.end or i<1:return 0
    p=prefix_tape(t,i,at,index_partial,future_partial,option_partial)
    d=int(signals9.e03_dirs(p,rule)[-1])
    if not d:return 0
    # Native OI may use the current minute only AFTER it has completed.
    score=t.S9[families9.skey(signals9.REF_REP)][i-1];q=t.q9['REF']
    if not np.isfinite([score,q]).all():return 0
    if base=='S' or d>0:return d if d*score>q else 0
    return d if d*score>=-q else 0

class Confirmation:
    def __init__(self,required,state=None):self.required=required;self.state=state or dict(direction=0,count=0,source=None,emitted=False)
    def observe(self,direction,source,valid=True):
        s=self.state
        if not valid or not direction:s.update(direction=0,count=0,source=None,emitted=False);return 0
        if source==s['source']:return 0
        if direction!=s['direction']:s.update(direction=direction,count=0,emitted=False)
        s['source']=source;s['count']+=1
        if s['count']>=self.required and not s['emitted']:s['emitted']=True;return direction
        return 0

def constituent_shock(weights,quotes,past_noise,weighted_noise,minimum_names,threshold,now):
    """Point-in-time weights, current/prior fresh mids, pre-window noise only."""
    if len(weights)!=10 or weighted_noise<=0 or not math.isfinite(weighted_noise):return 0
    returns=[]
    for name,w in weights.items():
        if name not in quotes or name not in past_noise:return 0
        q=quotes[name]
        if not 0<=now-q['received']<=1 or q['received']<q['source'] or now-q['source']>1:return 0
        if min(q['mid'],q['past_mid'],past_noise[name])<=0:return 0
        ret=q['mid']/q['past_mid']-1;returns.append((w,ret,ret/past_noise[name]))
    shock=sum(w*r for w,r,z in returns)/weighted_noise
    d=1 if shock>threshold else -1 if shock<-threshold else 0
    return d if d and sum(d*z>0 for w,r,z in returns)>=minimum_names else 0
