"""Default-off research hooks. Per-role controls share actual cash and capacity."""
from hooks32 import *
import hooks32 as OLD
from copy import deepcopy
from contextlib import contextmanager
import round34 as R34
import economics34 as EC
import families34 as F34


def cfg34(s):return s.get('r34') or {}
def role34(p):return p.get('role34','P')
def enabled(st):return bool(cfg34(st['settings']))
def auxiliary(r):return r['family'] in (356,357) or r['family']==358 and r['x']['auxiliary_MG']=='ON'
def admission_passes(st):return 2 if enabled(st) and auxiliary(cfg34(st['settings'])) else 1
def legacy_add(st):return not enabled(st)


def fresh_source(t,i,p,s):
    if not p.get('frozen34') or not getattr(t,'native32',False):return True
    r=cfg34(s);need_f=not(r['family']==344 and r['x'].get('futures_agreement')=='OFF')
    return np.isfinite([t.close[i],t.q[i,p['j'],3]]).all() and (not need_f or np.isfinite(t.f[i,3]))


def tick(t,i,st):
    OLD.tick(t,i,st)
    if not enabled(st):return
    r=cfg34(st['settings']);fast=r['family'] in (352,353) or r['family']==358 and r['x']['parent_exit']=='S15'
    due=not getattr(t,'native32',False) or DATA.macro(t,i) or fast and int(t.seconds24[i])%15==0
    if not due or not np.isfinite(t.close[i]):return
    for g in st['groups']:
        z=g.get('state34')
        if z is not None and g['closed_i'] is None and g['d']*(t.close[i]-z['peak_x'])>0:z['peak_x']=float(t.close[i])


def order_settings(st,p,s,g):
    if not enabled(st) or g is not None:return s
    if role34(p) not in ('A','RELOAD'):return s
    q=deepcopy(s);q.pop('r25',None);q.get('r29',{}).pop('add29',None)
    q['r30']['exit']='NATIVE';q.get('r32',{})['add']=False
    return q


def entry(t,i,raw,s,entry_plan,st=None):
    if cfg34(s) and role34(raw)=='A' and st is not None:
        if any(o['decided']==i and not o['add'] and role34(o['plan'])=='P' and o['plan']['d']==raw['d'] and o['plan']['j']==raw['j'] for o in st['pending']):
            st['trace'].append(dict(i=i,event='SOURCE_COLLISION34',j=raw['j']));return None
    if cfg34(s) and role34(raw) in ('A','RELOAD'):s=order_settings(dict(settings=s),raw,s,None)
    z=OLD.entry(t,i,raw,s,entry_plan)
    if z is None or not cfg34(s):return z
    if not fresh_source(t,i,raw,s):return None
    if raw.get('frozen34'):z['j']=raw['j'];z['limit']=raw['limit']
    if raw.get('gate_mg34'):
        pred=EC.forecast(t,i,z['j']);e=EC.prices(t,i,z['j'])
        if pred is None or e is None or pred*e['lot']<1.5*e['cost']:return None
    return z


def plan_cap(t,i,st,p,cap):
    cap=OLD.plan_cap(t,i,st,p,cap)
    if not enabled(st):return cap
    if p.get('one_lot34'):cap=min(cap,R.reserve(L4.spec_of(t),p['limit'],1))
    return min(cap,R.paise(p['cap34'])) if 'cap34' in p else cap


def quota_cap(t,i,st,p,cap,g):
    if not enabled(st):return OLD.quota_cap(t,i,st,p,cap,g)
    r=cfg34(st['settings'])
    if not auxiliary(r):return cap
    role=g.get('role34','P') if g else role34(p);ids={z['id'] for z in st['groups'] if z.get('role34','P')==role}
    spent=sum(R.reserve(L4.spec_of(t),e['price'],e['lots']) for e in st['bank']['events'] if e['side']=='BUY' and e['gid'] in ids)
    spent+=sum(o['reservation'] for o in st['pending'] if role34(o['plan'])==role)
    aux=min(250000,max(0,st['bank']['budget']-500000));limit=aux if role=='A' else st['bank']['budget']-aux
    return min(cap,max(0,limit-spent))


def closed_gate(t,i,st,active,blk,pm,submit):
    if not enabled(st):return OLD.closed_gate(t,i,st,active,blk,pm,submit)
    count=sum(g['closed_i'] is None for g in st['groups'])+sum(not o['add'] for o in st['pending'])
    return blk or st['bank']['budget']<=0 or count>=(2 if auxiliary(cfg34(st['settings'])) else 1)


def rank(t,i,p,policy):
    m,k=EC.minute(t,i);j=p.get('j')
    if j is None:return None
    a=EC.edge(m,k,j);f=[EC.forecast(m,k,j,W,'ZERO') for W in (10,30)]
    if a is None or any(v is None for v in f):return None
    net=a['pred']*a['lot']-a['cost'];sp=L4.spec_of(t);risk=R.rupees(R.reserve(sp,a['ask'],1))
    val=net if policy=='MAX_NET' else net/risk if policy=='MAX_NET_PER_RISK' else -abs(f[0]-f[1])/(a['cost']/a['lot']) if policy=='MIN_DISAGREEMENT' else 0
    return (-val,p.get('aux_source34',''))


def candidate(t,i,st,pm):
    if not enabled(st):return OLD.candidate(t,i,st,pm)
    r=cfg34(st['settings']);p=pm.get(i)
    if p is None:return None
    if st.get('dispatch_i34')!=i:
        choices=[dict(p)]+[dict(z) for z in p.get('candidates34',[])];parents=[p for p in choices if role34(p)!='A'];aux=[p for p in choices if role34(p)=='A']
        if r['family']==357:
            ranked=[(rank(t,i,p,r['x']['arbitration']),p) for p in aux];aux=[p for z,p in sorted([z for z in ranked if z[0] is not None],key=lambda z:z[0])][:1]
        elif aux:aux=aux[:1]
        st['dispatch34']=parents[:1]+aux;st['dispatch_i34']=i
    while st['dispatch34']:
        p=st['dispatch34'].pop(0);role=role34(p)
        if not fresh_source(t,i,p,st['settings']):
            st['trace'].append(dict(i=i,event='SOURCE_INPUT_UNAVAILABLE34',role=role));continue
        if role=='A' and any(z.get('role34','P')=='P' and z['closed_i'] is None for z in st['groups']) and r['family']==356 and r['x']['availability']=='ONLY_WHEN_PARENT_FLAT':continue
        if role=='A' and r['family']==356 and r['x']['availability']=='ONLY_WHEN_PARENT_FLAT' and any(role34(o['plan'])=='P' for o in st['pending']):continue
        if role=='A':
            earlier=[z for z in [pm.get(i)]+pm.get(i,{}).get('candidates34',[]) if z and role34(z)=='P']
            if any(z['d']==p['d'] and z.get('j')==p.get('j') and p.get('j') is not None for z in earlier):continue
        if any(g['closed_i'] is None and g.get('role34','P')==role for g in st['groups']):continue
        if any(not o['add'] and role34(o['plan'])==role for o in st['pending']):continue
        if sum(g.get('role34','P')==role for g in st['groups'])>=2:continue
        if auxiliary(r) and st.get('attempts34',{}).get(role,0)>=2:continue
        if r['family']==355:
            if len(st['groups'])>=2:continue
            if role=='P' and st.get('attempts34',{}).get('P',0)>=r['parent_attempt_limit']:continue
            if role=='RELOAD':
                receipt=st.get('banked34')
                if receipt is None or st.get('reload_used34') or t.minute[i]<receipt['minute']+r['x']['reload_wait_minutes']:continue
                if p['d']!=receipt['d'] or not np.isfinite(t.close[i]) or p['d']*(t.close[i]-receipt['peak'])<0:continue
                # New event's clock must follow actual completed sale,not its request.
                if i<=receipt['i']:continue
        return p
    return None


def submitted(t,i,st,o):
    OLD.submitted(t,i,st,o)
    if not enabled(st) or o['add']:return
    role=role34(o['plan']);z=st.setdefault('attempts34',{});z[role]=z.get(role,0)+1
    if role=='RELOAD':st['reload_used34']=True


def cooling(t,i,st,p):
    if not enabled(st):return OLD.cooling(t,i,st,p)
    if cfg34(st['settings'])['family']==355 and role34(p)=='RELOAD':return False
    return float(t.minute[i])<st.get('cool34',{}).get(role34(p),-1)


def opened(t,i,st,g,o):
    OLD.opened(t,i,st,g,o)
    if not enabled(st):return
    role=role34(o['plan']);g['role34']=role
    if role in ('A','RELOAD'):g['stream32']='AUX32'
    m,k=EC.minute(t,i);sg=EC.sigma(m,k)
    x0=float(t.x[i,0]) if np.isfinite(t.x[i,0]) else float(t.close[o['decided']])
    g['state34']=dict(armed=None,peak_net=0.,peak_bid=g['anchor']['entry'],peak_x=x0,x0=x0,sigma=sg,
        damage_since=None,last_damage=None,win_since=None,last_win=None)


def closed(t,i,st,g):
    OLD.closed(t,i,st,g)
    if not enabled(st):return
    st.setdefault('cool34',{})[g.get('role34','P')]=float(t.minute[i])+5
    if cfg34(st['settings'])['family']==355:
        st['cool34']['P']=float(t.minute[i])+5
        sells=[e for p in g['positions'] for e in p['events'] if e['side']=='SELL']
        if sells and sells[-1].get('reason')=='BANK_ALL29' and sum(p['net'] for p in g['positions'])>0:
            st['banked34']=dict(i=i,minute=float(t.minute[i]),d=g['d'],peak=g['state34']['peak_x'])


def buy_ready(t,i,st,o):
    if enabled(st) and 'validity34' in o['plan']:
        age=float(t.raw_seconds24[i])-float(t.seconds24[o['decided']])
        if age>o['plan']['validity34']:return 'DROP'
    return OLD.buy_ready(t,i,st,o)


def policy_due(t,i,st,pm):
    if not enabled(st):return OLD.policy_due(t,i,st,pm)
    r=cfg34(st['settings']);fast=r['family'] in (352,353) or r['family']==358 and r['x']['parent_exit']=='S15'
    if getattr(t,'native32',False) and fast:return DATA.macro(t,i) or i in pm or int(t.seconds24[i])%15==0 or t.minute[i]>=914
    return OLD.policy_due(t,i,st,pm)


@contextmanager
def local_state(st,s,groups=None):
    old=st['settings'],st['groups'];st['settings']=s
    if groups is not None:st['groups']=groups
    try:yield
    finally:st['settings'],st['groups']=old


def add(t,i,st,submit):
    if not enabled(st):return OLD.add(t,i,st,submit)
    parents=[g for g in st['groups'] if g.get('role34','P')=='P']
    with local_state(st,st['settings'],parents):
        if not getattr(t,'native32',False) and st['settings'].get('r25'):R34.Q32.E.H25.add(t,i,st,submit)
        OLD.add(t,i,st,submit)


def after(t,i,st,g,bids,why,qty):
    if not enabled(st):return OLD.after(t,i,st,g,bids,why,qty)
    r=cfg34(st['settings']);f,x,ctl=r['family'],r['x'],r['control'];z=g['state34'];a=g['anchor']
    if np.isfinite(t.close[i]) and g['d']*(t.close[i]-z['peak_x'])>0:z['peak_x']=float(t.close[i])
    fast=f in (352,353) or f==358 and x['parent_exit']=='S15' and g.get('role34','P')=='P'
    if ctl=='NATIVE':return OLD.after(t,i,st,g,bids,why,qty)
    if ctl=='HOLD_ONLY':
        s=dict(st['settings'],r32=dict(family=335,x=dict(cadence_seconds=15,persistence_seconds=x['persistence_seconds']),control='HOLD_ONLY'))
        original=g['settings'];g['settings']=dict(original,r30=dict(original.get('r30',{}),exit='FIRST_TRUE'))
        try:
            with local_state(st,s):return OLD.after(t,i,st,g,bids,why,qty)
        finally:g['settings']=original
    if not fast:
        why,qty=OLD.after(t,i,st,g,bids,why,qty)
    if why is not None or g['sell'] is not None:return why,qty
    have=all(p['j'] in bids for p in g['positions'] if p['open']);opened=opened_lots(g)
    if not have:return why,qty
    n=I.net(L4.spec_of(t),g,bids);now=float(t.minute[i])*60;age=float(t.minute[i])-g['entry_minute']
    if fast:
        if int(round(now))%15:return why,qty
        b=bids.get(a['j'])
        if b is None:return why,qty
        z['peak_bid']=max(z['peak_bid'],b);z['peak_net']=max(z['peak_net'],n)
        arm=x.get('arm','PRICE_2X')
        armed=z['peak_bid']>=2*a['entry'] if arm=='PRICE_2X' else n>=(.5 if arm=='NET_0.5R0' else 1.)*g['R']
        if z['armed'] is None and armed:z['armed']=now
        if z['armed'] is None or now<=z['armed']:return why,qty
        k=R34.S32.at(t,i,240);stall=k is not None and np.isfinite([t.close[k],t.close[i]]).all() and g['d']*(t.close[i]-t.close[k])<=0
        give=True if f!=353 or ctl=='NO_GIVEBACK' else n<=z['peak_net']*(1-x['giveback_fraction'])
        if ctl=='GIVEBACK_ONLY':stall=True
        duration=x.get('persistence_seconds',15)
        if OLD.persistence(z,'win',now,stall and give and n>0,duration,16):return 'BANK_ALL29',opened
    if f==354 and age>=2:
        loss=n<=-.35*g['R'];sg=z['sigma'];damage=sg is not None and np.isfinite(t.close[i]) and g['d']*(t.close[i]-z['x0'])<=-x['damage_sigma']*sg*math.sqrt(max(age,1))
        vals=[];sp=L4.spec_of(t);q=opened*sp.lot;b=bids.get(a['j'])
        for W in (10,30):
            pred=EC.forecast(t,i,a['j'],W,'ZERO')
            vals.append(None if pred is None or b is None else (max(0,b+pred)-b)*q-(L4.fee(sp,max(0,b+pred),q,False)-L4.fee(sp,b,q,False)))
        economic=all(v is not None and v<0 for v in vals)
        hit=loss and (damage or ctl=='LOSS_ONLY') and (economic or ctl in ('LOSS_ONLY','NO_MODELS'))
        cadence=60
        if OLD.persistence(z,'damage',now,hit,x['persistence_minutes']*60,cadence+1):return 'THESIS_DAMAGE34',opened
    return why,qty
