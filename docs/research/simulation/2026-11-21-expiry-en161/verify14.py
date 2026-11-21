"""Independent absolute cash/inventory/fee/wallet checks and fresh reruns."""
from collections import Counter,defaultdict
from decimal import Decimal,ROUND_HALF_EVEN
import numpy as np
import run14 as R

def paired(a,b):
    aa={d['day']:d for d in a};bb={d['day']:d for d in b};assert set(aa)==set(bb)
    diffs=[];changes=days=mech=0;years=defaultdict(float)
    for day,d in aa.items():
        z=bb[day];delta=round(d['net']-z['net'],2);diffs.append(delta);years[day[:4]]+=delta
        p=Counter(R.O.economic(x) for x in d['parents']);q=Counter(R.O.economic(x) for x in z['parents']);changed=max(sum((p-q).values()),sum((q-p).values()));changes+=changed;days+=bool(changed)
        mech+=sum(x.get('mechanism14',False) for x in d['parents'] if R.O.economic(x) not in q)
    return dict(sum=round(sum(diffs),2),changes=changes,days=days,mechanism14=mech,diffs=diffs)

def derive(records,reg):
    result={};eligible=[]
    for c in reg:
        key=c.id+'|NIFTY'
        if c.kind!='CELL' or key not in records:continue
        a=records[key];b=records[c.comparator+'|NIFTY'];p=paired(a['days']['adverse'],b['days']['adverse']);recent=paired(a['days']['adverse'][-40:],b['days']['adverse'][-40:]);delay=paired(a['entry_plus1'],b['entry_plus1']);support=p['mechanism14']>=10 if c.family in ('EN161','EN163','EN168','EN169') else p['changes']>=20
        flags=dict(support=support,positive=all(a['wallet'][sc]['P']>0 for sc in R.SC[:2]),no_halt=all(a['wallet'][sc]['halted']==0 for sc in R.SC[:2]));risk=c.family=='EN164'
        if risk:flags.update(retains_profit=all(b['wallet'][sc]['P']>0 and a['wallet'][sc]['P']>=.9*b['wallet'][sc]['P'] for sc in R.SC[:2]),risk_reduced=all(a['wallet'][sc]['liq_dd']<b['wallet'][sc]['liq_dd'] for sc in R.SC[:2]))
        else:flags.update(paired=p['sum']>0,wallet=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd'],recent=recent['sum']>=0,delay=delay['sum']>0)
        if c.family=='EN168':flags['trained']=a['model_stats']['adverse'].get('qualified',0)>0
        if c.family=='EN170' and all(c.settings.values()):flags['beats_components']=all(paired(a['days']['adverse'],records[cid+'|NIFTY']['days']['adverse'])['sum']>0 for cid in ('EN170:0001','EN170:0002','EN170:0003','EN170:0005'))
        rc=None
        if c.family=='EN167':rc=dict(support=support,positive=flags['positive'],no_halt=flags['no_halt'],retains_profit=all(b['wallet'][sc]['P']>0 and a['wallet'][sc]['P']>=.9*b['wallet'][sc]['P'] for sc in R.SC[:2]),risk_reduced=all(a['wallet'][sc]['liq_dd']<b['wallet'][sc]['liq_dd'] for sc in R.SC[:2]))
        primary=all(flags.values());rp=bool(rc and all(rc.values()));passed=primary or rp
        result[c.id]=dict(checks=flags,risk_screen=rc,passed=passed,mechanism14=p['mechanism14'],paired_sum=p['sum'],recent_sum=recent['sum'],delay_sum=delay['sum'])
        if passed:eligible.append((p['sum'] if not risk and not(rp and not primary) else b['wallet']['adverse']['liq_dd']-a['wallet']['adverse']['liq_dd'],c.id,R.O.economic_hash(a)))
    eligible.sort(reverse=True);nom=[];seen=set()
    for _,cid,h in eligible:
        if h not in seen:nom.append(cid);seen.add(h)
        if len(nom)==2:break
    return result,nom

def parent(p,sp):
    cash=0.;q=0;fees=0.;buy=0.;sell_count=0
    for e in p['events']:
        n=e['lots'];assert isinstance(n,int) and n>0
        amount=e['price']*n*sp.lot
        if e['side']=='BUY':cash-=amount;q+=n;buy+=amount
        else:cash+=amount;q-=n;sell_count+=1;assert e['i']>e['decision_i']
        assert q>=0
        rate=sp.buy_rate if e['side']=='BUY' else sp.sell_rate
        expected=float((Decimal(str(sp.order))+Decimal(str(e['price']))*n*sp.lot*Decimal(str(rate))).quantize(Decimal('.01'),rounding=ROUND_HALF_EVEN));assert abs(expected-e['fees'])<.01001
        cash-=e['fees'];fees+=e['fees']
    assert abs(cash-p['net'])<.04,(cash,p['net']);assert abs(fees-p['fees'])<.011
    assert sell_count<=p['lots'] and p['reserve']<=p['room']+.025
    assert q==p.get('open',0)
    if q:assert p.get('unresolved')
    if p.get('funded14'):
        assert any(e.get('reason')=='RECOVER14' for e in p['events'])
    return len(p['events'])

def main():
    R.verify_freeze();B,_=R.D.load();reg=R.F.registry();R.setup_nulls(B,reg);by={c.id:c for c in reg};records=R.Records(R.read(R.HERE/'ledger-index14.json'));out=R.read(R.HERE/'results14.json');parents=events=0
    assert len(out['trials'])==len(reg)*len(B)
    for key in records:
        cid,u=key.split('|');c=by[cid];sp=R.E.L4.spec_of(B[u][0]);r=records[key]
        for sc,ds in r['days'].items():
            assert R.O.R12.metrics(ds)==r['metrics'][sc]
            for d in ds:
                assert abs(sum(p['net'] for p in d['parents'])-d['net'])<.03
                if c.base not in ('E032_native','EN55_native'):assert d['net']>=-2500.05
                for p in d['parents']:events+=parent(p,sp);parents+=1
        for sc,w in r['wallet'].items():
            total=withdrawn=peak=0.;native=c.base in ('E032_native','EN55_native')
            for d in w['days']:
                dd=peak-total;scale=0 if dd>=4000 else .25 if dd>=3000 else .5 if dd>=1500 else 1.
                assert scale==d['scale'],(key,d)
                if scale==0:assert d['trades']==0
                total=round(total+d['net'],2);peak=max(peak,total)
                withdrawn=round(withdrawn+max(0,round(.5*max(total,0)-withdrawn,2)),2) if native else round(max(withdrawn,.5*max(total,0)),2)
                assert (total,withdrawn)==(d['P'],d['W'])
                for p in d.get('parents',[]):events+=parent(p,sp);parents+=1
            assert total==w['P'] and withdrawn==w['swept'] and round(30000+total-withdrawn,2)==w['wallet']
    checks,nom=derive(records,reg)
    for cid,v in checks.items():
        z=out['checks'][cid]
        assert v['checks']==z['checks'] and v['risk_screen']==z['risk_screen'] and v['passed']==z['passed'] and v['mechanism14']==z['mechanism14'],cid
        assert v['paired_sum']==z['paired']['sum'] and v['recent_sum']==z['recent']['sum'] and v['delay_sum']==z['delay']['sum']
    assert nom==out['nominated']
    sampled=[]
    for fam in range(161,171):
        cs=[c for c in reg if c.kind=='CELL' and c.family=='EN'+str(fam)];chosen=list(dict.fromkeys(c.id for c in (cs[0],cs[len(cs)//2],cs[-1])))
        ctl=next((c.id for c in reg if c.family=='EN'+str(fam) and c.kind=='CONTROL'),None)
        if ctl:chosen.append(ctl)
        sampled.extend(cid+'|NIFTY' for cid in chosen)
    sampled.extend(k for k in records if k.startswith('REF:'))
    for key in sampled:
        cid,u=key.split('|');assert R.clean(R.score_one(B[u],by[cid]))==records[key],key;print('verified',key,flush=True)
    assert R.sha(R.HERE/'ledgers14.json.gz')==R.read(R.HERE/'archive14.json')['sha256']
    R.atomic(R.HERE/'verification14.json',dict(status='PASS',ledgers=len(records),parent_cashflows=parents,fee_events=events,fresh_reruns=sampled,nomination_independently_derived=True,nominated=nom,source_sha=R.source_sha(__file__)))
    print('VERIFICATION PASS',flush=True)

if __name__=='__main__':main()
