import json,glob,math,statistics as st
from collections import defaultdict
B=r"C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-29-expiry-sensex-open/_local/books"
def rows(b):
    sells={o['key']:o for o in b['orders'] if o['side']=='SELL'}
    return [(o,sells.get(o['key'])) for o in b['orders'] if o['side']=='BUY']
data={}
for f in sorted(glob.glob(B+'/*.json')):
    d=json.load(open(f));data[(d['index'],d['day'])]=d['books']
done=False
def t(x):
    n=len(x); m=sum(x)/n; s=st.stdev(x); return m,s,m/(s/math.sqrt(n))
for idx,arms in (('SENSEX',('CROSS','E032','P21')),('NIFTY',('E032','P21'))):
    for arm in arms:
        for tk in (1,20):
            diffs=[];by=defaultdict(list);tot={'CHOSEN':0,'OPPOSITE':0};n={'CHOSEN':0,'OPPOSITE':0};fee=prem=0
            for (i,day),bk in data.items():
                if i!=idx:continue
                nets={}
                for side in ('CHOSEN','OPPOSITE'):
                    b=bk[f'{arm}|{side}|PROMPT|{tk}'];nets[side]=b['realized_net']/100;tot[side]+=nets[side]
                    rr=rows(b);n[side]+=len(rr)
                    if side=='CHOSEN':
                        for o,s in rr:
                            if not done: print(o); print(s); done=True
                            fee+=(o['fees']+(s['fees'] if s else 0))/100;prem+=o['premium']/100
                if nets['CHOSEN'] or nets['OPPOSITE']:
                    diffs.append(nets['CHOSEN']-nets['OPPOSITE']);by[day[:4]].append(diffs[-1])
            m,s,tt=t(diffs)
            print(idx,arm,tk,'n',n,{k:round(v) for k,v in tot.items()},'dir/trade',round(m*len(diffs)/2/n['CHOSEN'],1),'dates',len(diffs),'t(diff)',round(tt,2),{y:(len(v),round(sum(v)),round(t(v)[2],2) if len(v)>2 else None) for y,v in by.items()},'fee/trade',round(fee/n['CHOSEN'],1),'prem/trade',round(prem/n['CHOSEN']))
