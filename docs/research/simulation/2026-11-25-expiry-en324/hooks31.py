"""Round31 hook extension; all-off delegates exactly to frozen round30."""
from hooks30 import *
import hooks30 as OLD30
import packet31 as PK

def quote(s):return bool((s.get('r31') or {}).get('quote'))

def tick(t,i,st):
    if quote(st['settings']):PK.CURRENT.st=st

def buy_ready(t,i,st,o):
    return PK.CURRENT.buy_ready(i,o) if quote(st['settings']) else 'READY'

def ask(t,i,st,plan,default):
    return PK.CURRENT.ask(plan['j'],i) if quote(st['settings']) else default

def capacity(t,i,st,plan,n0,default):
    if not quote(st['settings']):return default
    q=PK.CURRENT.latest(plan['j'],PK.CURRENT.now(i))
    if q is None:return 0
    tok,k=q;return PK.CURRENT.walk(PK.CURRENT.arrays[tok],k,'BUY',n0,plan['limit'],{})[0]

def entry(t,i,raw,s,entry_plan):
    r=s.get('r30') or {}
    # Versioned control-only correction: a randomized side must not be forced back into
    # agreement by the candidate's post-pick residual veto. Candidate source is unchanged.
    if r.get('family')==316 and r.get('control')=='RANDOM_SIDE':
        z=OLD30.OLD.entry(t,i,raw,s,entry_plan)
    else:z=OLD30.entry(t,i,raw,s,entry_plan)
    if z is not None and quote(s):z['limit']=raw['limit']
    r31=s.get('r31') or {}
    if z is not None and r31.get('contract31'):
        policy=r31['contract31']
        if policy=='ATM':j=PK.Q.E.shifted(t,i,z['j'],z['d'],'ATM')
        elif policy=='ONE_NEARER':j=PK.Q.V.D.shifted(t,i,z['j'],z['d'],'ONE_NEARER')
        else:j=z['j']
        if j is None:return None
        z['j']=j;z['limit']=L4.E.down(L4.ask_of(float(t.q[i,j,3]))*1.01)
    if z is not None and r31.get('selected_cost31'):
        j=z['j'];u=PK.Q.V.OLD.S.forecast(t,i,j,z['d']);b=PK.Q.V.D.bid(t,i,j);sp=L4.spec_of(t)
        if u is None or b is None:return None
        ask0=L4.ask_of(float(t.q[i,j,3]));q=sp.lot
        cost=(ask0-b)*q+L4.fee(sp,ask0,q,True)+L4.fee(sp,b,q,False)
        if u*q<1.5*cost:return None
    return z

def after(t,i,st,g,bids,why,qty):
    x=(g['settings'].get('r31') or {}).get('exit31')
    if not x:return OLD30.after(t,i,st,g,bids,why,qty)
    # Preserve the frozen ancestor's safety/add hooks, replacing only round30's fixed exit.
    why,qty=OLD30.OLD.after(t,i,st,g,bids,why,qty)
    if why is not None or g['sell'] is not None or i>=t.n-1:return why,qty
    a=g['anchor'];z=g['exit30'];bank=z['bank'];hit=False;W=x['W']
    if bank['armed'] is None and a['peak']>=2*a['entry']:bank['armed']=int(i);M.mark(g,i,'BANK_ARM29')
    elif bank['armed'] is not None:
        k=i-W;v=g['d']*(t.close[i]-t.close[k]) if S.window(t,i,W) is not None else np.nan
        bank['reads']=bank['reads']+1 if np.isfinite(v) and v<=0 else 0
        hit=bank['reads']>=2 and all(p['j'] in bids for p in g['positions'] if p['open']) and I.net(L4.spec_of(t),g,bids)>0
    hold=OLD30.OLD.hold(t,i,st,g,bids,dict(H=2,u=x['u'],mode='BOUND'),z['hold'],float(t.minute[i])-g['entry_minute'])
    if hold:z['hold']['done']=False
    if hit or hold:return ('BANK_ALL29' if hit else 'HOLD_VALUE29'),opened_lots(g)
    return why,qty
