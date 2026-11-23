"""Offline long-only campaign replay with actual paise cash and bounded buys."""
from copy import deepcopy
from dataclasses import replace,asdict,is_dataclass
import json,math
import numpy as np
from round18 import L4,X,A
import risk17 as R
import families17 as F
import data18 as D
import inventory17 as I
import manage18 as M

def encode(state):
    def f(v):
        if is_dataclass(v):return {'__rule17__':asdict(v)}
        if isinstance(v,np.generic):return f(v.item())
        if isinstance(v,float) and not math.isfinite(v):return {'__float17__':'nan' if math.isnan(v) else 'inf' if v>0 else '-inf'}
        if isinstance(v,tuple):return {'__tuple17__':[f(x) for x in v]}
        if isinstance(v,dict):return {k:f(x) for k,x in v.items()}
        if isinstance(v,list):return [f(x) for x in v]
        return v
    return json.dumps(f(state),sort_keys=True,separators=(',',':'),allow_nan=False)

def decode(text):
    def f(v):
        if isinstance(v,dict):
            if '__rule17__' in v:return X.E.restored_rule(v['__rule17__'])
            if '__float17__' in v:return float(v['__float17__'])
            if '__tuple17__' in v:return tuple(f(x) for x in v['__tuple17__'])
            return {k:f(x) for k,x in v.items()}
        if isinstance(v,list):return [f(x) for x in v]
        return v
    s=f(json.loads(text))
    for g in s['groups']:g['anchor']=next(p for p in g['positions'] if p['pid']==g['anchor']['pid'])
    return s

def open_group(t,i,st,order,n,px):
    parent=order['plan']['parent'];p=I.make(t,i,order['plan'],px,n,parent,order['gid'],0,order['room'])
    p['risk0_14']=R.rupees(R.reserve(L4.spec_of(t),px,n))
    g=dict(id=order['gid'],cid=order['cid'],d=order['plan']['d'],r=order['plan']['r'],settings=deepcopy(order['settings']),
           positions=[p],anchor=p,R=p['risk0_14'],entry=px,entry_minute=float(t.minute[i]-1),original_lots=n,
           original_buy_fee=L4.fee(L4.spec_of(t),px,n*L4.spec_of(t).lot,True),history=[],mechanisms=[],peak_net=-p['reserve'],
           sell=None,closed_i=None,adds=0,failed_add=False,force_lease=order.get('wing',False))
    st['groups'].append(g);return g,p

def prior_capacity(t,i,j,settings):
    share=settings.get('prior_participation')
    if share is None:return math.inf
    W=settings.get('prior_minutes',1);k=D.at(t,i,W-1)
    if k is None:return 0
    v=t.q[k:i+1,j,4]
    return int(min(v)*share)//L4.spec_of(t).lot if np.isfinite(v).all() else 0

def submit(t,i,st,plan,cap,settings,g=None,wing=False):
    if st['buys']>=6 or cap<=0:return False
    sp=L4.spec_of(t);b=st['bank'];j=plan['j'];ask=L4.ask_of(float(t.q[i,j,3])) if D.bid(t,i,j) is not None else math.inf
    limit=plan.get('limit',0.)
    if not np.isfinite(ask) or limit<ask:return False
    room=min(int(cap),R.room(b),R.free(b));lotcap=1 if settings['lot_cap']=='ONE' else 3 if settings['lot_cap']=='THREE' else 100000
    n=R.fit(sp,limit,room,R.free(b),lotcap)
    n=min(n,int(t.q[i,j,4]*settings.get('participation',.2))//sp.lot,int(min(prior_capacity(t,i,j,settings),100000)))
    if n and settings.get('spend_match'):
        oldj=plan['original_j17'];oldlimit=plan['original_limit17'];oldn=R.fit(sp,oldlimit,room,R.free(b),lotcap)
        oldn=min(oldn,int(t.q[i,oldj,4]*settings.get('participation',.2))//sp.lot)
        if oldn:
            target=R.reserve(sp,oldlimit,oldn)
            n=min(range(1,n+1),key=lambda z:(abs(R.reserve(sp,limit,z)-target),z))
    if not n:return False
    reservation=R.reserve(sp,limit,n);R.pending(b,reservation);st['buys']+=1
    add=g is not None
    cid=g['cid'] if add else st['campaigns']
    gid=g['id'] if add else f'C{cid}'+('W' if wing else '')
    delay=st['entry_delay']+(1 if add and settings.get('late_add') else 0)
    o=dict(plan=deepcopy(plan),decided=i,due=i+1+delay,qty=n,reservation=reservation,room=room,settings=deepcopy(settings),gid=gid,cid=cid,add=add,wing=wing)
    st['pending'].append(o);st['trace'].append(dict(i=i,event='BUY_INTENT',gid=gid,j=j,lots=n,add=add,room=room,reservation=reservation))
    if add:g['adds']+=1;M.mark(g,i,'ADD_INTENT',stage=g['adds'])
    return True

def process_buys(t,i,st,scenario,used):
    b=st['bank'];sp=L4.spec_of(t);left=[]
    by={g['id']:g for g in st['groups']}
    for o in st['pending']:
        g=by.get(o['gid']);core=by.get(f"C{o['cid']}")
        conflict=g is not None and (g['sell'] is not None or g['closed_i'] is not None) or o['wing'] and (core is None or core['sell'] is not None or core['closed_i'] is not None)
        if conflict:R.release(b,o['reservation']);st['trace'].append(dict(i=i,event='BUY_CANCEL_EXIT',gid=o['gid']));continue
        if i<o['due']:left.append(o);continue
        R.release(b,o['reservation']);plan=o['plan'];cutoff=min(plan['r'].end,895,plan['r'].flat-4) if o['add'] else plan['r'].end
        n,px=I.execute(t,i,plan['j'],'BUY',scenario,o['qty'],used,st['settings'].get('participation',.2),st['ticks'])
        valid=n and px<=plan['limit'] and t.minute[i]-1<cutoff and t.minute[i]-1<930
        if valid:
            n=min(n,R.fit(sp,px,min(o['room'],R.room(b)),R.free(b)))
        if not valid or not n:
            if g:g['failed_add']=True
            st['trace'].append(dict(i=i,event='BUY_REJECT',gid=o['gid']));continue
        if g is None:g,p=open_group(t,i,st,o,n,px);by[g['id']]=g
        else:
            p=L4._open(sp,t,i,plan['r'],plan['j'],n,px,plan['i'],plan['d'],plan['atr'],R.rupees(o['room']),plan['tag'],plan['meta'])
            p.update(pid=f"{g['id']}:{len(g['positions'])}",gid=g['id'],part=len(g['positions']),entry_minute15=float(t.minute[i]-1),rule11=asdict(plan['r']))
            g['positions'].append(p);M.mark(g,i,'ADD_FILLED',lots=n)
        R.buy(b,sp,px,n,dict(i=i,decision_i=o['decided'],pid=p['pid'],gid=g['id'],j=p['j'],cid=g['cid']))
        used[plan['j']]=used.get(plan['j'],0)+n
        st['trace'].append(dict(i=i,event='BUY_FILLED',gid=g['id'],lots=n,price=px,add=o['add']))
    st['pending']=left

def process_sells(t,i,st,scenario,used):
    for g in st['groups']:
        o=g['sell']
        if o is None or i<o['due'] or t.minute[i]-1>=930:continue
        by={p['pid']:p for p in g['positions']}
        for part in o['remaining']:
            if not part['qty']:continue
            p=by[part['pid']];n,px=I.execute(t,i,p['j'],'SELL',scenario,min(part['qty'],p['open']),used,st['settings'].get('participation',.2),st['ticks'])
            if n:
                I.actual_sell(t,i,st,g,p,n,px,o);used[p['j']]=used.get(p['j'],0)+n;part['qty']-=n
        if not any(a['qty'] for a in o['remaining']):
            if o['reason']=='BANK_PART17':g.update(banked=True,renew_due=float(t.minute[i])+8);M.mark(g,i,'BANK_FILLED')
            if o['reason']=='DAMAGE_TRIM17':g['trimmed']=True
            g['sell']=None
            if not any(p['open'] for p in g['positions']):
                g['closed_i']=i;st['cooldown']=float(t.minute[i]-1)+5;st['trace'].append(dict(i=i,event='CAMPAIGN_COMPONENT_CLOSED',gid=g['id']))
        else:o['due']=i+1

def blocked(t,i,st):
    s=st['settings'];f=s['guard_fraction']
    if not f:return False
    if s['guard_basis']=='MARKED':loss=st['mark_peak']-st.get('decision_mark',0)
    else:
        loss=0
        for cid in {g['cid'] for g in st['groups']}:
            gs=[g for g in st['groups'] if g['cid']==cid]
            if all(g['closed_i'] is not None for g in gs):loss+=R.paise(max(0,-sum(I.realized(g) for g in gs)))
    return loss>=f*st['bank']['budget']

def entry_plan(t,i,plan,settings):
    z=deepcopy(plan);sp=L4.spec_of(t);original=z['j'];j=D.shifted(t,i,original,z['d'],settings.get('contract','ORIGINAL'))
    if j is None:return None
    z.update(original_j17=original,original_limit17=z['limit'])
    if j!=original:z['limit']=L4.E.down(L4.ask_of(float(t.q[i,j,3]))*(1+z['r'].chase))
    z['j']=j
    if settings.get('add') or settings['mode']!='PARENT' or settings.get('wing_cap'):
        z['r']=replace(z['r'],split=False)
    if settings.get('force_native_split'):z['r']=replace(z['r'],split=True)
    return z

def additions(t,i,st):
    s=st['settings'];sp=L4.spec_of(t)
    if not s.get('add') or blocked(t,i,st) or st['pending']:return
    for g in st['groups']:
        p=g['anchor']
        if g['closed_i'] is not None or g['sell'] is not None or g['adds']>=2 or g['failed_add']:continue
        if t.minute[i]>=min(g['r'].end,895,g['r'].flat-4):continue
        if any(D.bid(t,i,z['j']) is None for z in g['positions'] if z['open']):continue
        L=M.core_net(t,i,g)
        if L is None or L<(g['adds']+1)*s['first_arm_R']*g['R']:continue
        if not s['time_add'] and not M.add_proof(t,i,g,p,s['proof_reads'],s['proof']=='PRICE_NET_BREAK'):continue
        j=D.shifted(t,i,p['j'],g['d'],s['add_contract'])
        if j is None:continue
        cap=s['add_cap']
        if s['gain_fraction'] is not None:cap=min(cap,s['gain_fraction']*L)
        plan=dict(i=i,d=g['d'],r=replace(g['r'],split=False),meta={},tag='ADD17',j=j,
                  limit=L4.E.down(L4.ask_of(float(t.q[i,j,3]))*(1+g['r'].chase)),atr=p['dec_atr'],parent=s['parent'])
        submit(t,i,st,plan,R.paise(cap),s,g=g)

def replacement(t,i,st):
    s=st['settings']
    if not s.get('replacement') or st['campaigns']>=2 or st['pending'] or any(g['closed_i'] is None for g in st['groups']):return False
    if not st['groups']:return False
    g=st['groups'][0];when=float(t.minute[g['closed_i']]-1);age=float(t.minute[i])-when
    if age>s['deadline_minutes'] or I.realized(g)<=0 or g.get('replacement_tried'):return False
    d=g['d'];j=D.shifted(t,i,g['anchor']['j'],d,s['contract']);k=D.at(t,i,2)
    if j is None:return False
    if s['replacement_proof']:
        if not M.add_proof(t,i,g,dict(g['anchor'],j=j),2):return False
        a=int(g['closed_i']);x=t.close[a:i];f=t.f[a:i,3]
        if not len(x) or not np.isfinite([*x,*f]).all() or d*t.close[i]<=max(d*x) or d*t.f[i,3]<=max(d*f):return False
    g['replacement_tried']=True;cap=min(I.realized(g)*s['profit_fraction'],R.rupees(R.room(st['bank'])))
    r=replace(g['r'],split=False);plan=dict(i=i,d=d,r=r,meta={},tag='REPLACEMENT17',j=j,
        limit=L4.E.down(L4.ask_of(float(t.q[i,j,3]))*(1+r.chase)),atr=g['anchor']['dec_atr'],parent='BANK')
    if not r.start<=t.minute[i]<min(r.end,895,r.flat-4):return False
    st['campaigns']+=1;replacement_settings=dict(s,mode='NET_BANK',bank_net_R=1.,replacement=False)
    return submit(t,i,st,plan,R.paise(cap),replacement_settings)

def run_day(t,c,scenario='adverse',cash=30000.,budget=10000.,entry_delay=0,sell_delay=0,ticks=0,state=None,stop_at=None,participation_override=None):
    settings=F.settings(c)
    if participation_override is not None:settings['participation']=min(settings.get('participation',.2),participation_override)
    sp=L4.spec_of(t);planmap=D.plans(t,settings['parent'])
    st=deepcopy(state) if state is not None else dict(i=0,day=t.day,signature=F.signature(c),bank=R.create(R.paise(cash),R.paise(budget)),
        settings=settings,groups=[],pending=[],campaigns=0,buys=0,marks=[],worst=0,mark_peak=0,cooldown=-1,trace=[],entry_delay=entry_delay,sell_delay=sell_delay,ticks=ticks)
    assert st['signature']==F.signature(c) and st['day']==t.day
    end=t.n if stop_at is None else min(t.n,stop_at)
    for i in range(st['i'],end):
        st['i']=i+1
        active=any(g['closed_i'] is None for g in st['groups'])
        if not active and not st['pending'] and i not in planmap and not settings.get('replacement'):continue
        used={};process_sells(t,i,st,scenario,used);process_buys(t,i,st,scenario,used)
        active=[g for g in st['groups'] if g['closed_i'] is None]
        js={p['j'] for g in active for p in g['positions'] if p['open']};bids={j:D.bid(t,i,j) for j in js};bids={j:v for j,v in bids.items() if v is not None}
        if st['groups']:
            previous_peak=st['mark_peak'];I.record_mark(t,i,st)
            st['decision_mark']=R.liquidation(st['bank'],sp,I.positions(st),bids)-st['bank']['opening']
            fresh=all(j in bids for j in js)
            st['mark_peak']=max(previous_peak,st['decision_mark']) if fresh else previous_peak
            st['marks'][-1].update(decision=st['decision_mark'],decision_fresh=fresh)
        for g in active:
            if g['sell'] is not None:continue
            why,qty=M.decide(t,i,g,bids)
            if why and qty and i<t.n-1:
                I.pending_sell(st,g,i,why,qty,sell_delay);M.mark(g,i,'EXIT_'+why)
                # Pending additions cancel immediately, not after receiving a fill.
                keep=[]
                for o in st['pending']:
                    if o['gid']==g['id'] or o['wing'] and o['cid']==g['cid']:R.release(st['bank'],o['reservation'])
                    else:keep.append(o)
                st['pending']=keep
            M.finish_read(t,i,g,bids)
        if any(g['sell'] is not None for g in st['groups']):continue
        additions(t,i,st)
        if active or st['pending'] or blocked(t,i,st) or st['bank']['budget']<=0:continue
        if replacement(t,i,st):continue
        if settings.get('replacement') and st['groups']:continue
        if i not in planmap or st['campaigns']>=2 or t.minute[i]<st['cooldown'] or i>=t.n-1:continue
        plan=entry_plan(t,i,planmap[i],settings)
        if plan is None:continue
        cap=R.paise(settings['initial_cap'])
        if 'initial_fraction' in settings:cap=min(cap,int(st['bank']['budget']*settings['initial_fraction']))
        if 'first_fraction' in settings:
            if not st['campaigns']:cap=min(cap,int(st['bank']['budget']*settings['first_fraction']))
            elif settings['release_unused']=='FIXED' or not all(I.realized(g)>0 for g in st['groups']):cap=min(cap,int(st['bank']['budget']*(1-settings['first_fraction'])))
        if settings.get('state_size'):
            z=i-1 if settings['state_late'] else i
            strong=t.null17.get((settings['strength'],settings['seed'],i),False) if settings['state_shuffle'] else D.strong(t,z,plan,settings['strength'])
            cap=R.paise(settings['strong_cap'] if strong else settings['base_cap'])
        st['campaigns']+=1
        if not submit(t,i,st,plan,cap,settings):st['campaigns']-=1;continue
        if settings.get('wing_cap'):
            wing=entry_plan(t,i,plan,dict(settings,contract='ONE_OTM' if settings['wing_contract']=='ONE_OTM' else 'ORIGINAL'))
            if wing:
                wing['parent']='LEASE';wing['r']=replace(wing['r'],split=False)
                submit(t,i,st,wing,R.paise(settings['wing_cap']),dict(settings,parent='LEASE',mode='PARENT',wing_cap=0),wing=True)
    if end<t.n:return dict(complete=False,state=st)
    for o in st['pending']:R.release(st['bank'],o['reservation'])
    st['pending']=[];R.check(st['bank']);ps=I.positions(st)
    writeoff=sum(R.paise(p['entry']*p['open']*sp.lot) for p in ps);net=st['bank']['cash']-st['bank']['opening']
    assert net>=-st['bank']['budget']
    final=dict(day=t.day,und=t.und,net=R.rupees(net),trades=len({g['cid'] for g in st['groups']}),
        groups=st['groups'],bank=st['bank'],marks=st['marks'],marked_worst=R.rupees(st['worst']),
        assumed_writeoff=R.rupees(writeoff),unresolved=sum(bool(p['open']) for p in ps),trace=st['trace'],complete=True)
    return final
