"""Independent decision-gate, support, alias and joint-nomination derivation."""
from collections import Counter
import run16 as X

def sig(p):
    return (float(p['strike']),int(p['d']),int(p['entry_i']),int(p['lots']),float(p['net']),bool(p.get('unresolved')),
            tuple((int(e['i']),e['side'],float(e['price']),int(e['lots']),float(e['fees'])) for e in p['events']))

def delta(a,b,version):
    assert [d['day'] for d in a]==[d['day'] for d in b];dif=[];changes=states=0;days=set();years=set();sdays=set();syears=set()
    for x,y in zip(a,b):
        dif.append(round(x['net']-y['net'],2));xx=Counter(sig(p) for p in x['parents']);yy=Counter(sig(p) for p in y['parents']);n=max(sum((xx-yy).values()),sum((yy-xx).values()));changes+=n
        if n:days.add(x['day']);years.add(x['day'][:4])
        active=[]
        for p in x['parents']:
            events=[*p.get('mechanisms15',[]),*(p.get('mechanisms16',[]) if version==16 else [])]
            if sig(p) not in yy and any(e['kind']!='PROBATION_CHECK' for e in events):active.append(p)
        states+=len(active)
        if active:sdays.add(x['day']);syears.add(x['day'][:4])
    return dict(sum=round(sum(dif),2),without_best=round(sum(dif)-max([0.,*dif]),2),dif=dif,changes=changes,states=states,days=len(days),years=len(years),sdays=len(sdays),syears=len(syears))

def is_primary(c,u,version):
    f=int(c.family[2:])
    if version==15:
        if u=='SENSEX_TRANSPORT':return False
        return u=='NIFTY' if f in (171,172,176,177) else u=='SENSEX' if f in (173,174) else True
    return u=='BOTH' if f==185 else False if u in ('BOTH','SENSEX_TRANSPORT') else u=='NIFTY' if f in (181,182) else u=='SENSEX' if f==183 else True

def audit(module,version):
    reg=module.F.registry();cells=[c for c in reg if c.kind=='CELL'];out=module.read(module.HERE/f'results{version}.json');records=module.Records(module.read(module.HERE/f'ledger-index{version}.json'));qualify=[];checked=0
    for c in cells:
        for u in (('NIFTY','SENSEX','SENSEX_TRANSPORT') if version==15 else ('NIFTY','SENSEX','SENSEX_TRANSPORT','BOTH')):
            key=c.id+'|'+u;z=out['checks'][key]
            if key not in records:
                assert not z['passed'];continue
            a=records[key];b=records[c.comparator+'|'+u];d=delta(a['days']['adverse'],b['days']['adverse'],version)
            management=int(c.family[2:]) in ((171,172,177,178) if version==15 else (181,182))
            support=d['states']>=10 and d['sdays']>=10 and d['syears']>=2 if management else d['changes']>=20 and d['years']>=2
            adverse=[day['net'] for day in a['days']['adverse']]
            flags=dict(support=support,positive=all(a['wallet'][s]['P']>0 for s in ('ordinary','adverse')),no_halt=all(not a['wallet'][s]['halted'] for s in ('ordinary','adverse')),
                       paired=d['sum']>0,wallet=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd']+.005,
                       recent=round(sum(d['dif'][-40:]),2)>=0,delay=delta(a['entry_plus1'],b['entry_plus1'],version)['sum']>0,
                       without_best=round(sum(adverse)-max([0.,*adverse]),2)>0,paired_without_best=d['without_best']>0)
            neighbours=[]
            for n in cells:
                if n.family!=c.family:continue
                keys=[k for k in c.settings if c.settings[k]!=n.settings[k]]
                if len(keys)!=1:continue
                if version==16:
                    k=keys[0];levels=module.F.AXES[int(c.family[2:])][k]
                    if all(isinstance(v,(int,float)) for v in levels) and abs(levels.index(c.settings[k])-levels.index(n.settings[k]))!=1:continue
                nk=n.id+'|'+u
                if nk in records:neighbours.append(delta(records[nk]['days']['adverse'],records[n.comparator+'|'+u]['days']['adverse'],version)['sum'])
            flags['neighbours']=bool(neighbours) and sum(v>0 for v in neighbours)*3>=2*len(neighbours)
            if c.family=='EN180' and all(c.settings.values()):flags['beats_components']=all(delta(a['days']['adverse'],records[n.id+'|'+u]['days']['adverse'],version)['sum']>0 for n in cells if n.family==c.family and n.id!=c.id)
            assert flags==z['checks'],(key,flags,z['checks']);assert all(flags.values())==z['passed'];assert (z['role']=='PRIMARY')==is_primary(c,u,version)
            assert d['changes']==z['paired']['changed_parents'] and d['states']==z['paired']['management_states'];checked+=1
            if all(flags.values()) and is_primary(c,u,version):
                financial=tuple((day['day'],tuple(sig(p) for p in day['parents'])) for day in a['days']['adverse'])
                qualify.append((-d['without_best'],a['wallet']['adverse']['liq_dd'],key,financial,version))
    qualify.sort(key=lambda x:x[:3]);nom=[];seen=set()
    for a in qualify:
        if a[3] in seen:continue
        seen.add(a[3]);nom.append(a[2])
        if len(nom)==2:break
    assert nom==out['nominated'],(version,nom,out['nominated'])
    return dict(status='PASS',candidate_cohorts_checked=checked,independently_derived_nomination=nom),qualify

def main():
    X.verify_freeze();a,aa=audit(X.A,15);b,bb=audit(X,16);allq=sorted(aa+bb,key=lambda x:x[:3]);selected=[];seen=set()
    for row in allq:
        if row[3] in seen:continue
        seen.add(row[3]);selected.append(dict(key=row[2],round=row[4],paired_without_best=-row[0],marked_drawdown=row[1]))
        if len(selected)==2:break
    X.atomic(X.HERE/'verification-independent-checks16.json',dict(status='PASS',round15=a,round16=b,joint_nominations=selected,source_sha=X.source_sha(__file__),qualifies_for_live=False))
    print('INDEPENDENT CLASSIFICATION AUDIT PASS',a['candidate_cohorts_checked'],b['candidate_cohorts_checked'],flush=True)

if __name__=='__main__':main()
