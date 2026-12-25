"""T1 (older years) and T2 (learned picker). Frozen before the first run; see PLAN.md. Run from the private lab copy."""
import sys,time,warnings; warnings.filterwarnings('ignore'); t0=time.time()
import numpy as np, pandas as pd
from book2 import *
from simlab.market import Market
import simlab.signals as sg
def panel(m):
    df=m.df; g=df.groupby('ticker',sort=False); x=df.assign(nopen=g.open.shift(-1),nsi=g.si.shift(-1)); x['ticker']=x.ticker.astype(str); x['date']=x.date.astype(str); x['base']=x.base.astype(str)
    x=x[(x.nsi==x.si+1)&x.universe.astype(bool)&x.valid_bar.astype(bool)&~x.ticker.str.contains(r'-(?:SM|ST|BE|BZ)$')]
    x=x[~((x.close>=x.high*.999)&(x.ret>=.019))]; x['night']=x.nopen/x.close-1; return x[x.night.abs()<=.2]
def t1():
    m=Market('yahoo'); import penny_edge_engine as pee
    c=sg.build(m,None,use_cache=True).candidates; c=c[(c.strength>=.45)&(c.signal_subtype!='MR_mid')].copy(); c['ticker']=c.ticker.astype(str)
    c=c.sort_values(['si','strength'],ascending=[True,False],kind='mergesort').drop_duplicates(['si','ticker']); c['o']=np.arange(len(c))
    p=panel(m); e=c[['si','ticker','signal_subtype','strength','o']].merge(p,on=['si','ticker']).sort_values('o'); e['adj']=e.strength; e['k']=e.signal_subtype.str[:2]; e['sme']=False
    print('pool',len(e),round(time.time()-t0))
    for a,b in (('2019-04-01','2022-12-31'),('2023-01-01','2025-06-30')):
        q=e[e.date.between(a,b)]; print('==',a,b,'pool',len(q),'5cr+',(q.value>=5*CR).sum())
        show(run(q,3,honest=False),0,'today, as the paper books it'); show(run(q,3),0,'today, honest'); show(run(q,2,5*CR),0,'RULE 5cr+, 2 tickets'); show(run(q,1,5*CR),0,'5cr+, 1 ticket')
        show(run(q,2,5*CR,bank=100000.),0,'RULE, wallet 1 lakh'); show(run(q,2,5*CR,extra=.001),0,'RULE, buy 0.10% dearer')
        z=[run(q,2,5*CR,'random',seed=i).net.sum() for i in range(20)]; print('   random order among the same picks: mean',round(np.mean(z)),'range',round(min(z)),round(max(z)))
        f=p[p.date.between(a,b)&(p.value>=5*CR)].assign(k='any',adj=1.); z=[run(f,2,5*CR,'random',seed=i).net.sum() for i in range(5)]; print('   random heavily traded stocks (no EDGE signal): mean',round(np.mean(z)))
        print('   night % by traded value',q.assign(b=pd.cut(q.value/CR,[0,.5,2,5,20,1e9])).groupby('b').night.agg(['size','mean']).assign(mean=lambda d:(100*d['mean']).round(2)).T.to_dict())
F='ret clv rvol night_mean near_hi20 ret5 ret20 atr14_pct range_pct lval lpx gap0 mret mnight up5'.split()
def feats(p):
    p=p[p.value>=5*CR].copy(); p['lval']=np.log(p.value); p['lpx']=np.log(p.close); p['gap0']=p.open/p.prev_close-1; p['up5']=p.up_days5; g=p.groupby('si'); p['mret']=g.ret.transform('median'); p['mnight']=g.gap0.transform('median'); return p
def t2():
    import lightgbm as lgb
    tr=feats(panel(Market('yahoo'))); tr=tr[tr.date<='2025-06-30']; te=feats(panel(Market('prod'))); te=te[te.date>='2025-09-19']; print('train',len(tr),'test',len(te),round(time.time()-t0))
    y=tr.night.clip(-.08,.08); md=lgb.LGBMRegressor(n_estimators=300,learning_rate=.03,num_leaves=15,min_child_samples=400,subsample=.7,subsample_freq=1,colsample_bytree=.7,reg_lambda=10,random_state=7,n_jobs=4,verbose=-1).fit(tr[F],y)
    te['score']=md.predict(te[F]); te['k']='ML'; te['adj']=te.score; print('rank corr with result',round(te.score.corr(te.night,method='spearman'),3)); te['dec']=pd.qcut(te.score,10,labels=False); print((100*te.groupby('dec').night.mean()).round(2).to_dict())
    q=te.sort_values(['si','score'],ascending=[True,False],kind='mergesort'); show(run(q,2,5*CR),0,'LEARNED top 2 each night'); show(run(q[q.score>=.0055],2,5*CR),0,'LEARNED, only when gain > costs'); show(run(q,2,5*CR,bank=100000.),0,'LEARNED, wallet 1 lakh')
    z=[run(q,2,5*CR,'random',seed=i).net.sum() for i in range(5)]; print('random heavily traded stocks: mean',round(np.mean(z))); print('importance',dict(sorted(zip(F,md.feature_importances_),key=lambda x:-x[1])[:8]))
if __name__=="__main__": {"t1":t1,'t2':t2}[sys.argv[1]](); print('seconds',round(time.time()-t0))
