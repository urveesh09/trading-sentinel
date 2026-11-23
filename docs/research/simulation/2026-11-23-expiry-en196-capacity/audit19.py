"""Independent screen, allowance and joint nomination audit; no policy changes."""
import math
import run19 as X
import audit18 as A

def main():
    X.verify_freeze();P=X.P;reg=X.registry();cells=[c for c in reg if c.kind=='CELL']
    records=X.Records(X.read(X.HERE/'ledger-index19.json'));out=X.read(X.HERE/'results19.json')
    passing=[];wallets=checked=0
    for c in reg:
        s=X.F.settings(c)
        for u in ('NIFTY','SENSEX','SENSEX_TRANSPORT'):
            key=c.id+'|'+u;a=records[key]
            for w in a['wallet'].values():
                cash=3000000;total=peak=vault=0;carry=False
                for row in w['days']:
                    assert row['result']['bank']['opening']==cash
                    budget,scale=A.allowance(s,cash,(peak-total)/100)
                    if carry:budget=0
                    assert budget==round(row['budget']*100) and scale==row['scale'] and carry==row['carry_block']
                    old=vault;total+=round(row['result']['net']*100);peak=max(peak,total)
                    vault=max(vault,math.floor(s['sweep']*max(total,0)));cash=3000000+total-vault
                    carry=carry or bool(row['result']['unresolved'])
                    assert cash==row['result']['bank']['cash']-(vault-old)
                    assert (total,vault)==(round(row['P']*100),round(row['W']*100))
                assert (total,vault,cash)==(round(w['P']*100),round(w['swept']*100),round(w['wallet']*100));wallets+=1
            if c.kind!='CELL':continue
            b=records[c.comparator+'|'+u];p=A.independent_pair(a['days']['adverse'],b['days']['adverse'])
            flags=dict(support=p['states']>=10 and p['days']>=10 and p['state_years']>=2,
                positive=all(a['wallet'][sc]['P']>0 for sc in ('ordinary','adverse')),
                no_halt=all(a['wallet'][sc]['halted']==0 for sc in ('ordinary','adverse')),
                resolved=all(a['metrics'][sc]['unresolved']==0 and all(v['result']['unresolved']==0 for v in a['wallet'][sc]['days']) for sc in ('ordinary','adverse')),
                paired=p['sum']>0,wallet=a['wallet']['adverse']['P']>b['wallet']['adverse']['P'],
                drawdown=a['wallet']['adverse']['liq_dd']<=b['wallet']['adverse']['liq_dd']+.005,
                recent=sum(p['diffs'][-40:])>=0,delay=A.independent_pair(a['entry_plus1'],b['entry_plus1'])['sum']>0,
                without_best=sum(round(d['net']*100) for d in a['days']['adverse'])-max([0,*[round(d['net']*100) for d in a['days']['adverse']]])>0,
                paired_without_best=p['without_best']>0)
            for name,control in (('static_sizing','FIXED_ADD'),('small_cap','SMALL_CAP')):
                v=records[c.id+':'+control+'|'+u];pair=A.independent_pair(a['days']['adverse'],v['days']['adverse'])
                flags[name]=pair['sum']>0 and a['wallet']['adverse']['P']>v['wallet']['adverse']['P'] and a['wallet']['adverse']['liq_dd']<=v['wallet']['adverse']['liq_dd']+.005
            neighbors=[]
            for n in cells:
                diff=[k for k in c.x if c.x[k]!=n.x[k]]
                if len(diff)!=1:continue
                levels=sorted({v.x[diff[0]] for v in cells})
                if abs(levels.index(c.x[diff[0]])-levels.index(n.x[diff[0]]))!=1:continue
                neighbors.append(A.independent_pair(records[n.id+'|'+u]['days']['adverse'],records[n.comparator+'|'+u]['days']['adverse'])['sum'])
            flags['neighbours']=bool(neighbors) and sum(v>0 for v in neighbors)*3>=2*len(neighbors)
            z=out['checks'][key];assert flags==z['checks'] and all(flags.values())==z['passed'],key
            assert p['changed']==z['paired']['changed_parents'] and p['states']==z['paired']['management_states'];checked+=1
            if all(flags.values()) and u!='SENSEX_TRANSPORT':
                path=tuple((d['day'],tuple(A.signatures(d).values())) for d in a['days']['adverse'])
                passing.append((-p['without_best'],a['wallet']['adverse']['liq_dd'],key,path))
    passing.sort(key=lambda r:r[:3]);nom=[];seen=set()
    for row in passing:
        if row[3] in seen:continue
        seen.add(row[3]);nom.append(row[2])
        if len(nom)==2:break
    assert nom==out['nominated']
    primary=P.read(P.HERE/'independent-screens18.json');assert primary['status']=='PASS'
    # No standalone registration may bypass the joint two-candidate ceiling.
    joint=primary['nominated']+nom
    assert not joint,'Nonempty joint set requires the registered combined ranking/path dedup audit'
    X.atomic(X.HERE/'independent-screens19.json',dict(status='PASS',candidate_cohorts=checked,wallet_allowances_checked=wallets,
        nominated=nom,joint_nominees=joint,joint_limit=2,source_sha=X.source_sha(__file__),method='Independent paise allowances,fill signatures,flags and zero-passing joint proof'))
    print('INDEPENDENT19 PASS',checked,wallets,nom,flush=True)

if __name__=='__main__':main()
