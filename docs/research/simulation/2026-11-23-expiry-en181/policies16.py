"""Five separately registered extensions; no modifications to frozen15."""
from dataclasses import replace
import numpy as np
import round16 as V
import families16 as F
import manage16 as M
import policies15 as OLD
A=V.R15;R=A.R;L4=A.E.L4

def ctl(c):return c.settings.get('control','')
def adapt(c,t):
    f=c.family;x=c.settings;b=c.parent
    if b in ('S_ONE','T_ONE'):b=b[0]
    if f=='EN181':b='TAIL'
    elif f=='EN182':b=x['banker']
    elif f=='EN183':b='CROSS'
    elif f=='EN184':b='N_ONE' if t.und=='NIFTY' else 'CROSS'
    elif f=='EN185':b=x['banker'] if t.und=='NIFTY' else x['sensex']
    return A.F.Config(c.id,'REF',{},b,c.kind,'REF:'+b)

def rule(c,t):
    r=OLD.rule(adapt(c,t),t)
    if c.parent in ('S_ONE','T_ONE') or (c.family=='EN182' and ctl(c)!='SIZE_NATIVE'):r=replace(r,max_lots=1)
    return r

def base_signals(c,t):return OLD.base_signals(adapt(c,t),t)

def decision(t,i,c,s,budget,model=None,direct=None):
    f=c.family;x=c.settings;control=ctl(c)
    if f=='EN185' and ((control=='NIFTY_ONLY' and t.und!='NIFTY') or (control=='SENSEX_ONLY' and t.und!='SENSEX')):return None
    if f=='EN184' and s['closed']:
        if control in ('BANK','KEEP') or s.get('replacement_tried16') or s['intents']>=2:return None
        p=s['closed'][0];elapsed=float(t.minute[i])-(float(t.minute[p['exit_i']])-1)
        if p['net']<=0 or elapsed>5 or t.minute[i]>=900:s['replacement_tried16']=True;return None
        d=p['direction'];good=i>=2 and np.isfinite([t.close[i],t.close[i-2],t.f[i,3],t.f[i-2,3]]).all() and min(d*(t.close[i]-t.close[i-2]),d*(t.f[i,3]-t.f[i-2,3]))>0
        if control!='NO_CONFIRM' and not good:return None
        s['replacement_tried16']=True;sp=L4.spec_of(t);offset=0 if control=='SAME_STRIKE' else x['offset'];K=t.strikes[p['j']]+d*offset*sp.step
        js=np.flatnonzero((t.strikes==K)&(t.kinds==d))
        if len(js)!=1:return None
        remaining=max(0,budget-sum(max(0.,-a['net']) for a in s['closed']));fund=.5*p['net'] if x['funding']=='HALF_PROFIT' else p['net'] if x['funding']=='PROFIT' else remaining
        cap=min(1250.,remaining,s['cash'],fund);r=replace(rule(c,t),max_lots=1,hold=x['hold'],split=False,target=1.)
        return d,r,dict(forced_j14=int(js[0]),room_cap16=cap,replacement16=True,bypass_cooldown11=True),'REPLACEMENT16'
    if f=='EN183':
        import signals16 as S
        a,m=S.entries(t,c);d=int(a[i])
        return (d,rule(c,t),dict(m.get(i,{})),'REFRESH16') if d else None
    z=OLD.decision(t,i,adapt(c,t),s,budget,direct=direct)
    if z is None:return None
    d,r,m,tag=z;return d,rule(c,t),m,tag

def entry_room(t,i,c,s,room,budget,meta):return min(room,meta.get('room_cap16',room))
def pick(sp,t,i,d,r,room,cash,meta,notes,c):return OLD.pick(sp,t,i,d,r,room,cash,meta,notes,adapt(c,t))
def on_intent(t,i,c,s,order):OLD.on_intent(t,i,adapt(c,t),s,order)
def on_reject(t,i,c,s,order):pass
def after_sell(t,i,p,s,c,order,n,px):OLD.after_sell(t,i,p,s,adapt(c,t),order,n,px)
def after_close(t,i,p,s,c):pass

def open_parent(t,i,p,c):
    OLD.open_parent(t,i,p,adapt(c,t));p['mechanisms16']=[];p['underlying16']=t.und
    if p.get('meta14',{}).get('replacement16'):mark(p,i,'REPLACEMENT_FILLED')

def mark(p,i,kind,**x):p['mechanisms16'].append(dict(i=int(i),kind=kind,**x))

def manage(sp,t,i,p,r,bid,row,c,model=None):
    f=c.family;x=c.settings;control=ctl(c);a=adapt(c,t)
    if f=='EN181':
        if control=='CENTRAL171':
            cc=A.F.Config(c.id,'EN171',dict(progress_window=3,renewal_minutes=8,proof='JOINT'),'TAIL',c.kind)
            return M.manage(sp,t,i,p,r,bid,row,cc)
        rr=replace(r,hold=r.hold+x['extra_minutes']) if p.get('extra16') else r
        why,qty=M.manage(sp,t,i,p,rr,bid,row,a)
        if bid is None:return why,qty
        L=R.E.lab10.liq_net(sp,p,bid)
        if why=='TIME' and not p.get('extra16') and control!='NO_EXTRA' and (L>=x['minimum_net_R']*p['risk0_14'] or control=='UNCONDITIONAL'):
            p['extra16']=True;mark(p,i,'EXTRA_TIME');why=None
        if why is None and p.get('extra16') and not p.get('armed14') and control not in ('UNCONDITIONAL','NO_FLOOR') and L<0:
            mark(p,i,'EXTRA_BREAKEVEN');why='EXTRA_BREAKEVEN16'
        return why,qty
    if f=='EN182' and control not in ('NATIVE','SIZE_NATIVE'):
        extended=bool(p.get('arm16'));why,qty=M.safety(sp,t,i,p,r,bid,row,extended)
        if why or bid is None:return why,qty
        L=R.E.lab10.liq_net(sp,p,bid);age=M.age(t,i,p)
        if control=='FIXED_HOLD':
            return ('FIXED_CAP16',p['open']) if age>=x['cap'] else (None,p['open'])
        if not extended and L>=x['arm_R']*p['risk0_14']:
            p['arm16']=True;p['floor16']=min(.25*p['risk0_14'],.5*L);mark(p,i,'BANKER_TAIL_ARM')
        if p.get('arm16'):
            if L>=p['risk0_14']:p['floor16']=max(p['floor16'],.25*p['risk0_14'])
            if L<p['floor16']:return 'BANKER_FLOOR16',p['open']
            if age>=x['cap']:return 'BANKER_CAP16',p['open']
        elif bid>=2*p['entry']:return 'TARGET',p['open']
        elif age>=r.hold:return 'TIME',p['open']
        return None,p['open']
    if f=='EN184' and control=='KEEP':
        if p.get('keep16'):
            why,qty=M.safety(sp,t,i,p,r,bid,row,False)
            if why:return why,qty
            return ('KEEP_CAP16',p['open']) if t.minute[i]>=p['keep_until16'] else (None,p['open'])
        why,qty=M.manage(sp,t,i,p,r,bid,row,a)
        if why in ('TARGET','TIME') and bid is not None and R.E.lab10.liq_net(sp,p,bid)>0:
            p['keep16']=True;p['keep_until16']=float(t.minute[i]+x['hold']);mark(p,i,'KEEP_INSTEAD_BANK');return None,p['open']
        return why,qty
    return M.manage(sp,t,i,p,r,bid,row,a)
