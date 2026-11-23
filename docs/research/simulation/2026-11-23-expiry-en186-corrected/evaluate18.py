"""Frozen descriptive financial/support screens; exposed history cannot qualify."""
from collections import Counter
import json
import families17 as F

MANAGEMENT={187,188,189,191,193,196,200}

def sig(d):
    js={p['pid']:p['j'] for g in d['groups'] for p in g['positions']};by={}
    for g in d['groups']:
        by.setdefault(g['cid'],[])
    for e in d['bank']['events']:
        cid=next(g['cid'] for g in d['groups'] if g['id']==e['gid'])
        by[cid].append((e['i'],e['side'],js[e['pid']],e['lots'],e['price'],e['fees']))
    return {k:tuple(v) for k,v in by.items()}

def activation(d,cid):
    for g in d['groups']:
        if g['cid']!=cid:continue
        for e in g['mechanisms']:
            k=e['kind']
            if k in ('ADD_FILLED','BANK_FILLED','DAMAGE_TRIM','NET_LEASE_ARM','KEEP_INSTEAD_BANK') or k.startswith('EXIT_NET_'):return True
        if any(p['origin']=='REPLACEMENT17' for p in g['positions']):return True
    return False

def pair(a,b):
    assert [d['day'] for d in a]==[d['day'] for d in b]
    dif=[];changes=states=0;days=set();years=set();sd=set();sy=set()
    for x,y in zip(a,b):
        dif.append(round(x['net']-y['net'],2));xx=sig(x);yy=sig(y);ca=Counter(xx.values());cb=Counter(yy.values())
        n=max(sum((ca-cb).values()),sum((cb-ca).values()));changes+=n
        if n:days.add(x['day']);years.add(x['day'][:4])
        available=cb.copy();active=0
        for cid,s in xx.items():
            if available[s]:available[s]-=1
            elif activation(x,cid):active+=1
        states+=active
        if active:sd.add(x['day']);sy.add(x['day'][:4])
    total=round(sum(dif),2);best=sorted(dif,reverse=True)
    return dict(sum=total,without_best=round(total-max([0.,*dif]),2),without_top2=round(total-sum(max(0,z) for z in best[:2]),2),
                changed_parents=changes,changed_days=len(days),changed_years=sorted(years),management_states=states,state_days=len(sd),state_years=sorted(sy),diffs=dif)

def primary(c,u):return u in ('NIFTY','SENSEX')

def neighbours(c,cells):
    family=[n for n in cells if n.family==c.family];out=[]
    for n in family:
        different=[k for k in c.x if c.x[k]!=n.x[k]]
        if len(different)!=1:continue
        key=different[0];levels=sorted({z.x[key] for z in family},key=str)
        if all(isinstance(v,(float,int)) for v in levels):
            levels=sorted(levels)
            if abs(levels.index(c.x[key])-levels.index(n.x[key]))!=1:continue
        out.append(n)
    return out

def flags(a,b,p,management):
    support=p['management_states']>=10 and p['state_days']>=10 and len(p['state_years'])>=2 if management else p['changed_parents']>=20 and len(p['changed_years'])>=2
    return dict(support=support,positive=all(a['wallet'][s]['P']>0 for s in ('ordinary','adverse')),
        no_halt=all(not a['wallet'][s]['halted'] for s in ('ordinary','adverse')),
        resolved=all(a['metrics'][s]['unresolved']==0 and all(d['result']['unresolved']==0 for d in a['wallet'][s]['days']) for s in ('ordinary','adverse')),
        paired=p['sum']>0,wallet=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],
        drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd']+.005,
        recent=round(sum(p['diffs'][-40:]),2)>=0,delay=pair(a['entry_plus1'],b['entry_plus1'])['sum']>0,
        without_best=a['metrics']['adverse']['without_best']>0,paired_without_best=p['without_best']>0)

def evaluate(records,reg):
    cells=[c for c in reg if c.kind=='CELL'];out={};passing=[];paired={}
    for c in cells:
        scopes=('NIFTY','SENSEX','SENSEX_TRANSPORT','BOTH') if c.family==195 else ('NIFTY','SENSEX','SENSEX_TRANSPORT')
        for u in scopes:
            key=c.id+'|'+u;bk=c.comparator+'|'+u;a=records[key];b=records[bk];p=pair(a['days']['adverse'],b['days']['adverse']);paired[key]=p
            checks=flags(a,b,p,c.family in MANAGEMENT)
            # These controls are declared before results and are harder than the small-position comparator.
            static={187:'UPFRONT',188:'SELL_ALL',192:'ALL_CORE',193:'LARGER_INITIAL',194:'FIXED_HIGH',196:'FIXED_ADD'}.get(c.family)
            if static:
                z=records[c.id+':'+static+'|'+u];pp=pair(a['days']['adverse'],z['days']['adverse'])
                checks['static_sizing']=pp['sum']>0 and a['wallet']['adverse']['P']>z['wallet']['adverse']['P'] and a['wallet']['adverse']['liq_dd']<=z['wallet']['adverse']['liq_dd']+.005
            out[key]=dict(role='PRIMARY' if primary(c,u) else 'SECONDARY',comparator=bk,paired=p,checks=checks)
    for c in cells:
        for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT','BOTH'):
            key=c.id+'|'+u
            if key not in out:continue
            near=[paired[n.id+'|'+u]['sum'] for n in neighbours(c,cells) if n.id+'|'+u in paired]
            checks=out[key]['checks'];checks['neighbours']=bool(near) and sum(z>0 for z in near)*3>=2*len(near)
            passed=all(checks.values());out[key]['passed']=passed
            status='CAPITAL_SCALING' if c.family==186 else 'DEVELOPMENT_PASS' if passed else 'INCONCLUSIVE' if not checks['support'] else 'CAPITAL_RISK_TRADEOFF' if checks['paired'] and checks['wallet'] and not checks['drawdown'] else 'FAIL'
            out[key]['status']=status
            if passed and c.family!=186 and out[key]['role']=='PRIMARY':passing.append(key)
    passing.sort(key=lambda k:(-out[k]['paired']['without_best'],records[k]['wallet']['adverse']['liq_dd'],k))
    nominated=[];seen=set()
    for k in passing:
        path=tuple((d['day'],tuple(sig(d).values())) for d in records[k]['days']['adverse'])
        if path in seen:continue
        seen.add(path);nominated.append(k)
        if len(nominated)==2:break
    return out,nominated
