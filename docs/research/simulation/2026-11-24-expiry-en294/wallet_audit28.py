"""Independent integer day-boundary controller/sweep/drawdown reconstruction for both rounds.
Does not call risk17/20/21 allowance or sweep. Complements the separate event/mark audit.
"""
import math
import run28 as Q
import families28 as F

def p(x):return round(x*100)
def allowance(s,cash,dd,state):
    ceiling=p(s.get('day_ceiling',10000));r=s.get('risk21');r20=s.get('risk20')
    if r:
        assert r['kind']=='PROTECTED'
        state['cash_peak']=max(state.get('cash_peak',cash),cash)
        target=p(r['F0'])+int(r['ratchet']*max(0,state['cash_peak']-3000000))
        state['floor']=max(state.get('floor',target),target)
        out=min(ceiling,cash,max(0,cash-state['floor']))
        if s.get('cash_ceiling','ONE_THIRD_FREE')=='ONE_THIRD_FREE':out=min(out,cash//3)
        return max(0,int(out)),round(max(0,int(out))/ceiling,6)
    if r20:
        A=p(r20['A']);kind=r20['kind']
        if kind=='WIDE':scale=0 if dd>=A else .25 if dd>=.75*A else .5 if dd>=.375*A else 1.;out=math.floor(ceiling*scale)
        elif dd>=A:out=0;scale=0
        elif kind=='HEADROOM':scale=round((A-dd)/A,6);out=math.floor(r20['use']*(A-dd))
        elif kind=='CONSTANT':scale=1.;out=math.floor(r20['use']*A)
        else:raise AssertionError(kind)
    else:
        mode=s.get('controller','LEGACY_ABSOLUTE');mult=4 if mode=='PROPORTIONAL_4X' else 1
        scale=1 if mode=='LIQUID_FLOOR20000' else 0 if dd>=400000*mult else .25 if dd>=300000*mult else .5 if dd>=150000*mult else 1.
        out=p(s.get('day_ceiling',10000)*scale)
        if mode=='LIQUID_FLOOR20000':out=min(out,max(0,cash-2000000))
    out=min(out,ceiling,cash)
    if s.get('cash_ceiling','ONE_THIRD_FREE')=='ONE_THIRD_FREE':out=min(out,cash//3)
    return max(0,int(out)),scale

def check(w,s):
    total=peak=vault=dd=0;carry=False;state={};n=0;halted=0;first=None
    for row in w['days']:
        cash=3000000+total-vault;budget,scale=allowance(s,cash,peak-total,state)
        if carry:budget=0
        assert p(row['budget'])==budget and row['scale']==scale,(row['day'],'budget',row['budget'],budget,scale)
        d=row['result'];assert d['bank']['opening']==cash and row['carry_block']==carry
        if s.get('risk21'):assert p(row['floor21'])==state['floor']
        dd=max(dd,peak-total-min(0,p(d['marked_worst'])));total+=p(d['net']);peak=max(peak,total)
        vault=max(vault,math.floor(max(0,total)*s['sweep']))
        assert p(row['P'])==total and p(row['W'])==vault,(row['day'],'profit/sweep')
        carry=carry or d['unresolved']>0
        if budget==0:halted+=1;first=first or row['day']
        n+=1
    assert (total,vault,3000000+total-vault,dd,halted,first)==(p(w['P']),p(w['swept']),p(w['wallet']),p(w['liq_dd']),w['halted'],w['first_halt'])
    return n

def main():
    rows={}
    for num,folder,cache,reg,settings in [(27,Q.V.PREV,Q.Q.CACHE,Q.Q.REG,Q.Q.F.settings),(28,Q.HERE,Q.CACHE,Q.REG,F.settings)]:
        ix=Q.read(folder/f'ledger-index{num}.json');days=paths=0
        for k,e in ix.items():
            r=Q.read(cache/e['file']);s=settings(reg[k.split('|')[0]])
            if k.endswith('|PROTECTED'):s=dict(s,risk21=dict(kind='PROTECTED',F0=22000,ratchet=.25))
            for w in r['wallet'].values():days+=check(w,s);paths+=1
        rows[str(num)]=dict(paths=paths,days=days,status='PASS')
        print('WALLET',num,paths,days,flush=True)
    Q.atomic(Q.HERE/'wallet-audit28.json',dict(status='PASS',rounds=rows,method='Separate integer controller, sweep, cash continuity, carry latch and marked drawdown; no allowance/sweep library reuse.'))
if __name__=='__main__':main()
