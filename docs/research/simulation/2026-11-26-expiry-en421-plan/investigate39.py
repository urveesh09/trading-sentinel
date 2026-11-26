"""Descriptive hindsight path audit, never an entry model or candidate backtest."""
from collections import Counter,defaultdict
from pathlib import Path
import math
import statistics
import sys
import unittest

import numpy as np

HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.with_name('2026-11-26-expiry-en411')))
import round38c as C
from round38c import Q,Run
import label37
import plans23
import signals29

MULTIPLES=(1.2,1.5,2.,5.,10.)


def half(p):return .025 if p<10 else .05 if p<50 else .1 if p<100 else .525
def down(p):return round(math.floor(round(p/.05,6))*.05,2)
def up(p):return round(math.ceil(round(p/.05,6))*.05,2)
def charge(sp,p,buy):return round(sp.order+p*sp.lot*(sp.buy_rate if buy else sp.sell_rate),2)


def sale(t,i,j,arm):
    sp=Q.R.L4.spec_of(t);row=t.q[i,j]
    if not np.isfinite(row).all() or int(row[4]*.2)//sp.lot<1:return None
    p=float(row[0]);slip=half(p)*(1 if arm=='ordinary' else 2)
    if arm=='adverse':slip+=max(.05,p*.01)
    out=down(p-slip)
    return out if out>0 else None


def first_pass(minute,close,low,entry,start,end,multiples=MULTIPLES):
    stop=None;touch={m:None for m in multiples};missing=0
    for i in range(start,end+1):
        if not np.isfinite(close[i]) or not np.isfinite(low[i]):missing+=1;continue
        b=down(float(close[i])-half(float(close[i])))
        lo=down(float(low[i])-half(float(low[i])))
        if stop is None and lo<=.65*entry:stop=i
        for m in multiples:
            if touch[m] is None and b>=m*entry:touch[m]=i
    return dict(stop=stop,touch=touch,missing=missing,
                before_stop={m:i is not None and (stop is None or i<stop) for m,i in touch.items()})


def executable_after(t,start,j,arm):
    for k in range(start,t.n):
        if t.minute[k]>=930:break
        if t.minute[k]>914:break
        px=sale(t,k,j,arm)
        if px is not None:return k,px
    return None,None


class Mechanics(unittest.TestCase):
    def test_same_bar_stop_wins(self):
        z=first_pass(np.arange(3),np.array([10.,16.,20.]),np.array([10.,5.,19.]),10,0,2,(1.5,2.))
        self.assertEqual(z['touch'][1.5],1)
        self.assertFalse(z['before_stop'][1.5])
    def test_no_future_high_fills(self):
        z=first_pass(np.arange(3),np.array([10.,11.,12.]),np.array([9.,10.,11.]),10,0,2,(1.5,))
        self.assertIsNone(z['touch'][1.5])
    def test_unknown_is_not_zero(self):
        z=first_pass(np.arange(3),np.array([10.,np.nan,20.]),np.array([9.,np.nan,19.]),10,0,2,(1.5,))
        self.assertEqual(z['missing'],1)
        self.assertEqual(z['touch'][1.5],2)
    def test_retry_sale_later_not_target_price(self):
        class T:pass
        t=T();t.und='NIFTY';t.n=4;t.minute=np.array([900,901,902,903]);t.q=np.array([[[10,10,10,10,1000]],[[np.nan]*5],[[8,8,8,8,1000]],[[12,12,12,12,1000]]])
        k,p=executable_after(t,1,0,'ordinary')
        self.assertEqual(k,2);self.assertLess(p,10)


def test():
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Mechanics))
    assert result.wasSuccessful()
    return dict(status='PASS',tests=result.testsRun)


def episode_count(rows):
    # Rows are already hindsight positive; this function only prevents counting
    # many overlapping actions as independent opportunities.
    last={};n=0
    for minute,side in sorted(rows):
        if side not in last or minute-last[side]>20:n+=1
        last[side]=minute
    return n


def main():
    assert not (HERE/'diagnostic.json').exists()
    tests=test();C.guard()
    before={p.name:Q.sha(p) for p in (Q.PREV/'action-label-index.json',Q.HERE/'ledger-index-v3.json')}
    (HERE/'_local').mkdir(exist_ok=True)
    Q.atomic(HERE/'diagnostic-contract.json',dict(source=Q.sha(HERE/'investigate39.py'),plan=Q.sha(HERE/'PLAN_SLICE.md'),
             tests=tests,indexes=before,prior_head=Q.git('rev-parse','HEAD'),
             diagnostic_only=True,score_new_strategies=False,exposed_history=True))
    ix=Q.read(Q.PREV/'action-label-index.json');overall={};dated={};inputs={}
    for u,book in Q.Run.books().items():
        stats=Counter();fees=defaultdict(list);nets=defaultdict(list);ratios=defaultdict(list);B=Run.read_case('B',u)
        byday={d['day']:d for d in B['independent']['ordinary']}
        funded_dates={d for d,z in byday.items() if z['orders']}
        possible_dates=set();possible_both=set();B_anchor=Counter()
        for t in book:
            key=u+'|'+t.day;item=ix[key];path=label37.CACHE/item['file']
            assert Q.sha(path)==item['sha256'];inputs[str(path.relative_to(Q.ROOT))]=item['sha256']
            actions=[a for a in Q.read(path)['actions'] if a['grid']]
            raw=plans23.G.cusum(t,3,.25)
            state=plans23.G.router_states(t,.6,.1)
            raw={i:d for i,d in raw.items() if 780<=t.minute[i]<900}
            trend={i:d for i,d in raw.items() if state.get(i)=='TREND'}
            central=Q.Case('DIAG:CENTRAL',411,dict(gate=.6,chase=.01))
            gated=C.B.source(t,central)
            daycounts=Counter(raw_impulses=len(raw),trend_events=len(trend),cost_gated_events=len(gated))
            stats.update(daycounts);stats['dates']+=1
            positives={a:[] for a in ('ordinary','adverse')}
            for a in actions:
                stats['grid_actions']+=1
                for arm in ('ordinary','adverse'):
                    z=a['outcomes']['H20'][arm];prefix=arm+'|'
                    if z['label']=='NOT_FILLED':stats[prefix+'not_filled']+=1;continue
                    stats[prefix+'filled']+=1
                    stats[prefix+'positive_gross']+=int(z['gross']>0);stats[prefix+'positive_net']+=int(z['net']>0)
                    stats[prefix+'gross_positive_net_nonpositive']+=int(z['gross']>0 and z['net']<=0)
                    fees[arm].append(z['fees']);nets[arm].append(z['net'])
                    if z['net']>=250:positives[arm].append((a['minute'],a['side']))
                    if z['label']=='FUNDED_UNRESOLVED':stats[prefix+'label_unresolved']+=1
                    i,j,entry=z['buy_bar'],a['j'],z['buy_price']
                    end=int(np.searchsorted(t.minute,min(t.minute[i]+20,914),side='right')-1)
                    fp=first_pass(t.minute,t.q[:,j,3],t.q[:,j,2],entry,i,end)
                    if fp['missing']:stats[prefix+'paths_with_missing']+=1
                    k=int(np.searchsorted(t.minute,t.minute[i]+20))
                    if k<t.n and t.minute[k]==t.minute[i]+20 and np.isfinite([t.x[i,0],t.close[k]]).all():
                        right=a['side']*(t.close[k]-t.x[i,0])>0
                        stats[prefix+'fixed20_direction_observed']+=1
                        stats[prefix+'fixed20_direction_right']+=int(right)
                        stats[prefix+'fixed20_right_but_H20_net_nonpositive']+=int(right and z['net']<=0)
                    for m,touch in fp['touch'].items():
                        name=prefix+str(m)+'|'
                        stats[name+'touch']+=int(touch is not None)
                        stats[name+'before_stop']+=int(fp['before_stop'][m])
                        stats[name+'missing_path_touch']+=int(touch is not None and fp['missing']>0)
                        if touch is None:continue
                        sale_i,px=executable_after(t,touch+1,j,arm)
                        if px is None:stats[name+'later_sale_missing']+=1;continue
                        stats[name+'later_sale_retains_multiple']+=int(px>=m*entry)
                        net=(px-entry)*Q.R.L4.spec_of(t).lot-charge(Q.R.L4.spec_of(t),entry,True)-charge(Q.R.L4.spec_of(t),px,False)
                        stats[name+'later_sale_net_positive']+=int(net>0)
                        if fp['before_stop'][m]:stats[name+'before_stop_later_sale_net_positive']+=int(net>0)
                oa,aa=a['outcomes']['H20']['ordinary'],a['outcomes']['H20']['adverse']
                if oa['net']>=250 and aa['net']>=250 and oa['label']!='NOT_FILLED' and aa['label']!='NOT_FILLED':possible_both.add(t.day)
            if positives['ordinary']:possible_dates.add(t.day)
            daycounts.update(ordinary_positive_episodes=episode_count(positives['ordinary']),adverse_positive_episodes=episode_count(positives['adverse']))
            daycounts['ordinary_positive_actions']=len(positives['ordinary']);daycounts['adverse_positive_actions']=len(positives['adverse'])
            daycounts['B_funded']=int(t.day in funded_dates)
            dated[key]=dict(daycounts)
            d=byday[t.day]
            initial=[e for e in d['orders'] if e['side']=='BUY' and e['pid'].endswith(':0')]
            B_anchor['campaigns']+=len(initial)
            for e in initial:
                i,j,entry=e['i'],e['j'],e['price'];end=int(np.searchsorted(t.minute,min(t.minute[i]+40,914),side='right')-1)
                fp=first_pass(t.minute,t.q[:,j,3],t.q[:,j,2],entry,i,end)
                sells=[s['i'] for s in d['orders'] if s['side']=='SELL' and s['pid']==e['pid']]
                last=max(sells,default=-1)
                for m,touch in fp['touch'].items():
                    if touch is not None:
                        B_anchor[str(m)+'|before_exit' if touch<=last else str(m)+'|after_exit']+=1
                    else:B_anchor[str(m)+'|not_touched']+=1
            if len(dated)%25==0:print('Audited dates',len(dated),flush=True)
        overall[u]=dict(counts=stats,median_round_trip_fees={a:statistics.median(v) for a,v in fees.items()},
             mean_H20_net={a:statistics.mean(v) for a,v in nets.items()},median_H20_net={a:statistics.median(v) for a,v in nets.items()},
             B_funded_dates=len(funded_dates),dates_with_250net_original_action=len(possible_dates),
             dates_with_same_action_250net_both_fills=len(possible_both),
             both_fill_opportunity_dates_without_B=sorted(possible_both-funded_dates),B_anchor_multipliers=B_anchor)
    assert Q.sha(HERE/'investigate39.py')==Q.read(HERE/'diagnostic-contract.json')['source']
    Q.atomic(HERE/'diagnostic.json',Q.clean(dict(status='DESCRIPTIVE_AUDIT_COMPLETE',indexes=before,
        input_label_hashes=inputs,overall=overall,dates=dated,
        limitations=['Future path used only to characterize hindsight opportunities','Only original cap candidates on three-minute grid, not all strikes/all times',
                     'Target touch not an exit fill','Low-bid stop is conservative path classification, not guaranteed stop execution',
                     'Synthetic spread/volume and normalized lot/tariff model','Overlapping actions are not independent observations',
                     'B anchor touch counts are one-contract diagnostics, not multi-tranche wallet P&L'])) )
    print('Hindsight diagnosis complete',len(dated),'dates; no new candidate scored',flush=True)


if __name__=='__main__':main()
