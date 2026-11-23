"""Frozen development classifications; never market qualification."""
from collections import Counter,defaultdict
import round15 as V
import families15 as F
R=V.R14

def pair(a,b):
    old={d['day']:d for d in b};assert len(old)==len(a)
    diffs=[];changes=states=0;changed_days=[];state_days=[];years=defaultdict(float)
    for d in a:
        z=old[d['day']];delta=round(d['net']-z['net'],2);diffs.append(delta);years[d['day'][:4]]+=delta
        x=Counter(R.O.economic(p) for p in d['parents']);y=Counter(R.O.economic(p) for p in z['parents']);n=max(sum((x-y).values()),sum((y-x).values()));changes+=n
        if n:changed_days.append(d['day'])
        changed=[p for p in d['parents'] if R.O.economic(p) not in y and p.get('mechanism15')]
        states+=len(changed)
        if changed:state_days.append(d['day'])
    ranked=sorted(diffs,reverse=True)
    return dict(sum=round(sum(diffs),2),without_best=round(sum(diffs)-max([0.,*diffs]),2),without_top2=round(sum(diffs)-sum(max(0.,v) for v in ranked[:2]),2),
                changed_parents=changes,management_states=states,changed_days=len(changed_days),state_days=len(state_days),changed_years=sorted({d[:4] for d in changed_days}),state_years=sorted({d[:4] for d in state_days}),years={y:round(v,2) for y,v in years.items()},diffs=diffs)

def primary(c,u):
    if u=='SENSEX_TRANSPORT':return False
    if c.family in ('EN171','EN172','EN176','EN177'):return u=='NIFTY'
    if c.family in ('EN173','EN174'):return u=='SENSEX'
    return True

def evaluate(records,reg):
    cells=[c for c in reg if c.kind=='CELL'];out={};eligible=[]
    for c in cells:
        for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
            key=c.id+'|'+u;role='PRIMARY' if primary(c,u) else 'TRANSFER'
            if key not in records:
                out[key]=dict(status='INCONCLUSIVE_QUOTE_COVERAGE' if c.family=='EN179' else 'UNAVAILABLE',role=role,passed=False,reason=F.gate(c,u));continue
            a=records[key];basekey=c.comparator+'|'+u;b=records[basekey]
            p=pair(a['days']['adverse'],b['days']['adverse']);delay=pair(a['entry_plus1'],b['entry_plus1']);recent=pair(a['days']['adverse'][-40:],b['days']['adverse'][-40:])
            management=c.family in ('EN171','EN172','EN177','EN178')
            support=(p['management_states']>=10 and p['state_days']>=10 and len(p['state_years'])>=2) if management else (p['changed_parents']>=20 and len(p['changed_years'])>=2)
            flags=dict(support=support,positive=all(a['wallet'][s]['P']>0 for s in ('ordinary','adverse')),no_halt=all(a['wallet'][s]['halted']==0 for s in ('ordinary','adverse')),
                       paired=p['sum']>0,wallet=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd']+.005,
                       recent=recent['sum']>=0,delay=delay['sum']>0,without_best=a['metrics']['adverse']['without_best']>0,paired_without_best=p['without_best']>0)
            neighbours=[]
            for n in cells:
                if n.family==c.family and sum(c.settings[k]!=n.settings[k] for k in c.settings)==1:
                    nk=n.id+'|'+u
                    if nk in records:neighbours.append(pair(records[nk]['days']['adverse'],records[n.comparator+'|'+u]['days']['adverse'])['sum'])
            flags['neighbours']=bool(neighbours) and sum(v>0 for v in neighbours)*3>=2*len(neighbours)
            if c.family=='EN180' and all(c.settings.values()):
                ids=[n.id for n in cells if n.family=='EN180' and n.id!=c.id]
                flags['beats_components']=all(pair(a['days']['adverse'],records[k+'|'+u]['days']['adverse'])['sum']>0 for k in ids)
            passed=all(flags.values());status='DEVELOPMENT_CANDIDATE' if passed else 'INCONCLUSIVE' if not support else 'CAPITAL_PATH_ONLY' if flags['wallet'] and not flags['paired'] else 'TAIL_RESEARCH_ONLY' if flags['positive'] and flags['paired'] and not (flags['without_best'] and flags['paired_without_best']) else 'RISK_TRADEOFF' if a['wallet']['adverse']['liq_dd']<b['wallet']['adverse']['liq_dd'] and not flags['wallet'] else 'FAIL'
            out[key]=dict(status=status,passed=passed,role=role,comparator=basekey,checks=flags,paired=p,recent=recent,delay=delay,neighbour_paired=neighbours)
            if passed and role=='PRIMARY':eligible.append((-p['without_best'],a['wallet']['adverse']['liq_dd'],key,R.O.economic_hash(a)))
    eligible.sort();seen=set();nominations=[]
    for _,_,key,h in eligible:
        if h in seen:continue
        seen.add(h);nominations.append(key)
        if len(nominations)==2:break
    return out,nominations
