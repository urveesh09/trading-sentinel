"""Default-off research extensions. Native state uses elapsed seconds/minutes explicitly."""
from hooks31 import *
import hooks31 as OLD
import data32 as DATA
import signals32 as SIG
import round32 as V32
from dataclasses import replace


def cfg(s):return s.get('r32') or {}
def native(t,s):return bool(getattr(t,'native32',False) and cfg(s))
def role32(p):return p.get('stream32','P')


def original_pick(t,i,raw,cap,cash):
    if not getattr(t,'native32',False):return PK.Q.E.DATA24.original_pick(t,i,raw,cap,cash)
    v,k=DATA.view(t,i)
    return None if v is None else V32.G.pick_original(v,k,dict(raw,i=k),cap,cash)


def policy_due(t,i,st,planmap):
    if not native(t,st['settings']):return True
    r=cfg(st['settings']);f=r.get('family',0);sec=int(t.seconds24[i])
    return DATA.macro(t,i) or i in planmap or f==334 or f==335 and sec%r['x']['cadence_seconds']==0 or t.minute[i]>=914


def native_decide(t,i,st,g,bids,default):
    if not native(t,st['settings']):return default(t,i,st,g,bids)
    if DATA.macro(t,i) or t.minute[i]>=914:return default(t,i,st,g,bids)
    return None,opened_lots(g)


def buy_ready(t,i,st,o):
    if not native(t,st['settings']):return OLD.buy_ready(t,i,st,o)
    r=cfg(st['settings']);poll=r['x']['poll_seconds'] if r.get('family')==329 else 1
    return 'READY' if int(t.raw_seconds24[i])%poll==0 else 'WAIT'


def sell_ready(t,i,st):
    if not native(t,st['settings']):return True
    r=cfg(st['settings']);poll=r['x']['poll_seconds'] if r.get('family')==329 else 1
    return int(t.raw_seconds24[i])%poll==0


def opened(t,i,st,g,order):
    OLD.opened(t,i,st,g,order)
    r=cfg(st['settings'])
    if not r:return
    g['stream32']=role32(order['plan']);m=t.minute_tape24 if native(t,st['settings']) else t
    k=DATA.minute_index(t,order['decided']) if native(t,st['settings']) else order['decided']
    sig=V32.G.sig(m)[0]
    g['state32']=dict(x0=float(t.close[order['decided']]),sigma=float(sig[k]) if k>=0 and np.isfinite(sig[k]) else None,
        add_done=False,bank_armed=None,hold_armed=None,bank_since=None,hold_since=None,
        loss_since=None,last_bank=None,last_hold=None,peak=g['anchor']['entry'])


def quota_cap(t,i,st,p,cap,g):
    if not native(t,st['settings']):return OLD.quota_cap(t,i,st,p,cap,g)
    r=cfg(st['settings'])
    if r.get('family')!=338:return cap
    stream=g.get('stream32','P') if g else role32(p)
    gids={z['id'] for z in st['groups'] if z.get('stream32','P')==stream}
    spent=sum(R.reserve(L4.spec_of(t),e['price'],e['lots']) for e in st['bank']['events'] if e['side']=='BUY' and e['gid'] in gids)
    spent+=sum(o['reservation'] for o in st['pending'] if role32(o['plan'])==stream)
    aux=0 if r['x']['auxiliary']=='NONE' else min(250000,max(0,st['bank']['budget']-500000))
    quota=st['bank']['budget']-aux if stream=='P' else aux
    return min(cap,max(0,quota-spent))


def closed_gate(t,i,st,active,blk,planmap,submit):
    if not native(t,st['settings']):return OLD.closed_gate(t,i,st,active,blk,planmap,submit)
    limit=2 if cfg(st['settings']).get('family')==338 else 1
    count=sum(g['closed_i'] is None for g in st['groups'])+sum(not o['add'] for o in st['pending'])
    return blk or st['bank']['budget']<=0 or count>=limit


def candidate(t,i,st,planmap):
    if not native(t,st['settings']):return OLD.candidate(t,i,st,planmap)
    p=planmap.get(i)
    if p is None:return None
    stream=role32(p)
    if cfg(st['settings']).get('family')==338 and st.get('initial32_counts',{}).get(stream,0)>=2:return None
    if any(g.get('stream32','P')==stream and g['closed_i'] is None for g in st['groups']):return None
    if any(role32(o['plan'])==stream and not o['add'] for o in st['pending']):return None
    if sum(g.get('stream32','P')==stream for g in st['groups'])>=2:return None
    return p


def submitted(t,i,st,o):
    OLD.submitted(t,i,st,o)
    if native(t,st['settings']) and not o['add']:
        counts=st.setdefault('initial32_counts',{});which=role32(o['plan']);counts[which]=counts.get(which,0)+1


def cooling(t,i,st,raw):
    if not native(t,st['settings']):return OLD.cooling(t,i,st,raw)
    return C24.open_minute(t,i)<st.get('cool32',{}).get(role32(raw),-1)


def closed(t,i,st,g):
    if not native(t,st['settings']):return OLD.closed(t,i,st,g)
    st.setdefault('cool32',{})[g.get('stream32','P')]=C24.open_minute(t,i)+5


def entry(t,i,raw,s,entry_plan):
    z=OLD.entry(t,i,raw,s,entry_plan)
    r=cfg(s)
    if z is None or not r:return z
    if getattr(t,'native32',False):
        # Delayed EN330 keeps its original frozen reference instead of rebasing.
        if 'origin32' in raw:z['limit']=raw['limit']
        else:z['limit']=min(z['limit'],L4.E.down(L4.ask_of(float(t.q[i,z['j'],3]))*1.01))
    if r['family']==333 and r.get('control')!='C10_ORIGINAL' and not SIG.pays(t,i,z['j'],r['x']['model'],r['x']['cost_hurdle']):return None
    return z


def incremental(t,i,g,H=2,with_sd=False):
    """Original zero-intercept10-change response and nonpositive residual drift."""
    is_native=getattr(t,'native32',False);m=t.minute_tape24 if is_native else t;k=DATA.minute_index(t,i) if is_native else i
    if k<11:return None
    j=g['anchor']['j'];dp=np.diff(m.q[k-10:k+1,j,3]);dx=np.diff(m.close[k-10:k+1]);good=np.isfinite(dp)&np.isfinite(dx)
    if good.sum()<8 or float(dx[good]@dx[good])<=0:return None
    lag=k-3
    if not np.isfinite([t.close[i],m.close[lag]]).all():return None
    beta=float(dx[good]@dp[good]/(dx[good]@dx[good]));res=dp[good]-beta*dx[good]
    pred=H*(beta*(t.close[i]-m.close[lag])/3+min(0,float(np.median(res))))
    return (pred,float(np.std(res,ddof=1))) if with_sd else pred


def persistence(z,name,now,condition,required,maxgap):
    since=name+'_since';last='last_'+name
    if not condition:
        z[since]=None;z[last]=now;return False
    if z.get(since) is None or z.get(last) is None or now-z[last]>maxgap:z[since]=now
    z[last]=now
    return now>z[since] and now-z[since]>=required


def after(t,i,st,g,bids,why,qty):
    r=cfg(st['settings'])
    if not native(t,st['settings']):return OLD.after(t,i,st,g,bids,why,qty)
    if why is not None or g['sell'] is not None:return why,qty
    f,x=r.get('family',0),r.get('x',{});z=g['state32'];a=g['anchor'];now=int(t.seconds24[i]);age=float(t.minute[i])-g['entry_minute']
    opened=opened_lots(g);b=bids.get(a['j']);allb=all(p['j'] in bids for p in g['positions'] if p['open'])
    loss=f==334 or f==338 and x['parent_loss_overlay']=='ON' and g.get('stream32','P')=='P'
    if loss and not(z['bank_armed'] is not None or z['hold_armed'] is not None):
        q=x.get('original_R0_loss',.20);duration=x.get('persistence_seconds',5);sigma=z['sigma'];n=I.net(L4.spec_of(t),g,bids)
        damage=sigma is not None and np.isfinite(t.close[i]) and g['d']*(t.close[i]-z['x0'])<=-.5*sigma*math.sqrt(max(0,age))
        hit=allb and n<=-q*g['R'] and (r.get('control')=='LOSS_ONLY' or damage)
        if persistence(z,'loss',now,hit,duration,2):return 'JOINT_DAMAGE32',opened
    extra=g['settings'].get('r30',{}).get('exit')=='FIRST_TRUE'
    if g.get('stream32')=='AUX32':extra=False
    if not extra:return None,qty
    cadence=x['cadence_seconds'] if f==335 else 60
    if f==335:
        if now%cadence:return None,qty
        if b is not None:z['peak']=max(z['peak'],b)
    elif not DATA.macro(t,i):return None,qty
    else:z['peak']=max(z['peak'],a['peak'])
    if z['bank_armed'] is None and z['peak']>=2*a['entry']:z['bank_armed']=now
    if z['hold_armed'] is None and age>=8 and b is not None and b>=1.5*a['entry']:z['hold_armed']=now
    bank=hold=False
    duration=x['persistence_seconds'] if f==335 else 60
    if z['bank_armed'] is not None and now>z['bank_armed']:
        W=g['settings'].get('r31',{}).get('exit31',{}).get('W',4)
        k=SIG.at(t,i,W*60);v=None if k is None or not np.isfinite([t.close[k],t.close[i]]).all() else g['d']*(t.close[i]-t.close[k])
        bank=persistence(z,'bank',now,v is not None and v<=0 and allb and I.net(L4.spec_of(t),g,bids)>0,duration,cadence+1)
    if z['hold_armed'] is not None and now>z['hold_armed']:
        fit=incremental(t,i,g,with_sd=True);sp=L4.spec_of(t);q=opened*sp.lot
        u=g['settings'].get('r31',{}).get('exit31',{}).get('u',0)
        pred=None if fit is None else fit[0]
        value=None if fit is None or b is None else (pred-u*fit[1]*math.sqrt(2))*q-(L4.fee(sp,max(0,b+pred),q,False)-L4.fee(sp,b,q,False))
        hold=persistence(z,'hold',now,value is not None and value<0,duration,cadence+1)
    if r.get('control')=='STALL_ONLY':hold=False
    if r.get('control')=='HOLD_ONLY':bank=False
    return ('BANK_ALL29' if bank else 'HOLD_VALUE29',opened) if bank or hold else (None,qty)


def add(t,i,st,submit):
    r=cfg(st['settings']);f=r.get('family')
    if not native(t,st['settings']) and f!=336:return OLD.add(t,i,st,submit)
    if not native(t,st['settings']) and f==336 and r['x']['marginal_gate']=='OFF':return OLD.add(t,i,st,submit)
    if native(t,st['settings']) and not DATA.macro(t,i):return
    allowed=r.get('add') if native(t,st['settings']) else bool(st['settings'].get('r25'))
    if not allowed or r.get('control')=='NO_ADD' or st['pending']:return
    for g in st['groups']:
        z=g['state32'];a=g['anchor'];rule=g['r'];sp=L4.spec_of(t)
        if g.get('stream32')=='AUX32' or z['add_done'] or g['closed_i'] is not None or g['sell'] is not None:continue
        if C24.open_minute(t,i)>=min(rule.end,895,rule.flat-4):continue
        bids={p['j']:D.bid(t,i,p['j']) for p in g['positions'] if p['open']}
        if any(v is None for v in bids.values()):continue
        N=I.net(sp,g,bids);arm=r.get('x',{}).get('gain_trigger_R0',.5)
        if N<arm*g['R']:continue
        if f==336 and r['x']['marginal_gate']=='ON':
            end=min(float(a.get('lease_due15',g['entry_minute']+rule.hold)),rule.flat);H=min(2,end-float(t.minute[i]))
            if H<=0:continue
            pred=incremental(t,i,g,H);j=a['j'];ask=L4.ask_of(float(t.q[i,j,3]));bid=bids[j]
            cost=(ask-bid)*sp.lot+L4.fee(sp,ask,sp.lot,True)+L4.fee(sp,bid,sp.lot,False)
            value=None if pred is None else (max(0,bid+pred)-ask)*sp.lot-L4.fee(sp,ask,sp.lot,True)-L4.fee(sp,max(0,bid+pred),sp.lot,False)
            if value is None or value<cost:continue
        z['add_done']=True
        p=dict(i=i,d=g['d'],r=rule,meta={},tag='ADD25',j=a['j'],limit=L4.E.down(L4.ask_of(float(t.q[i,a['j'],3]))*(1+rule.chase)),atr=a['dec_atr'],parent='LEASE',stream32=g.get('stream32','P'))
        submit(t,i,st,p,R.paise(2500),dict(st['settings'],add_lots20='ONE'),g=g)
        return
