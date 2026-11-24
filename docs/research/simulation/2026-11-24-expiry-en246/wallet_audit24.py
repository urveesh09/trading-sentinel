"""Post-score independent integer-money controller audit;does not call policy allowance()."""
import math
import run24 as Q
import families24 as F

def cents(v):return round(float(v)*100)

def allowance(s,cash,dd,peak_cash,floor,protected):
    ceiling=cents(s.get('day_ceiling',10000))
    assert not s.get('risk20'),'This supplemental checker intentionally covers only registered controllers'
    if protected:
        peak_cash=cash if peak_cash is None else max(peak_cash,cash)
        proposed=2200000+max(0,peak_cash-3000000)//4
        floor=proposed if floor is None else max(floor,proposed)
        budget=min(ceiling,cash,max(0,cash-floor))
    else:
        mode=s.get('controller','LEGACY_ABSOLUTE')
        if mode=='LIQUID_FLOOR20000':budget=min(ceiling,cash,max(0,cash-2000000))
        else:
            assert mode in ('LEGACY_ABSOLUTE','PROPORTIONAL_4X')
            k=4 if mode=='PROPORTIONAL_4X' else 1
            budget=0 if dd>=400000*k else ceiling//4 if dd>=300000*k else ceiling//2 if dd>=150000*k else ceiling
            budget=min(budget,cash)
    if s.get('cash_ceiling','ONE_THIRD_FREE')=='ONE_THIRD_FREE':budget=min(budget,cash//3)
    return max(0,int(budget)),peak_cash,floor

def main():
    # Explicit registered money boundaries,in paise,including a non-resetting ratchet.
    s={'day_ceiling':10000,'controller':'LEGACY_ABSOLUTE'}
    assert [allowance(s,3000000,d,None,None,False)[0] for d in (149999,150000,299999,300000,399999,400000)]==[1000000,500000,500000,250000,250000,0]
    _,pk,fl=allowance(s,3500000,0,None,None,True)
    budget,_,fl2=allowance(s,2200000,0,pk,fl,True);assert budget==0 and fl2==fl
    idx=Q.read(Q.HERE/'ledger-index24.json');reg={c.id:c for c in F.registry()};seen=set();days=books=events=0
    for key,v in idx.items():
        if v['file'] in seen:continue
        seen.add(v['file']);a=Q.read(Q.CACHE/v['file']);cfg=reg[key.split('|')[0]];s=F.settings(cfg)
        protected=key.endswith('|PROTECTED')
        for w in a['wallet'].values():
            P=peak=swept=0;pk=floor=None;carry=False
            for row in w['days']:
                d=row['result'];cash=3000000+P-swept;budget,pk,floor=allowance(s,cash,peak-P,pk,floor,protected)
                if carry:budget=0
                b=d['bank'];assert b['opening']==cash and b['budget']==budget,(key,d['day'],budget,b['budget'])
                assert b['max_committed']<=budget<=min(1000000,cash)
                # Full buy premium/fees and fixed sale fees are risk capital. Variable sale fees
                # are paid from sale proceeds,never add admission credit,and cannot exceed gross.
                bought=buyfees=fixedsold=variable=outstanding=0
                for e in b['events']:
                    if e['side']=='BUY':bought+=e['premium'];buyfees+=e['fees'];outstanding+=e['lots']
                    else:
                        fixedsold+=e['fixed_fee'];v=e['fees']-e['fixed_fee'];variable+=v;outstanding-=e['lots']
                        assert 0<=v<=e['premium']
                    assert outstanding>=0
                    reserve=bought+buyfees+fixedsold+outstanding*(e['fixed_fee']+1)
                    assert reserve<=b['max_committed']<=budget,(key,d['day'],reserve,b['max_committed'])
                assert bought==b['premium'] and buyfees==b['buy_fees'] and fixedsold==b['sell_fixed'] and variable==b['sell_variable']
                assert bought+buyfees+fixedsold+b['escrow']<=b['max_committed']
                P+=cents(d['net']);peak=max(peak,P);swept=max(swept,math.floor(max(P,0)*s['sweep']))
                assert cents(row['P'])==P and cents(row['W'])==swept
                carry=carry or d['unresolved']>0;days+=1;events+=len(b['events'])
            assert cents(w['wallet'])==3000000+P-swept and cents(w['P'])==P
            books+=1
    Q.atomic(Q.HERE/'wallet-audit24.json',dict(status='PASS',unique_files=len(seen),wallets=books,days=days,
       event_checks=events,method='Independent integer controller thresholds,protected ratchet,cash/sweep and gross premium,buy fees,fixed sale escrow and proceeds-funded variable sale fees;no policy allowance calls.'))
    print('Independent integer wallet audit PASS',books,'wallets',days,'days',flush=True)

if __name__=='__main__':main()
