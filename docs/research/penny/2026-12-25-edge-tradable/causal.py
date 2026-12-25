"""A1: decide and pay at 15:15 on Yahoo hourly bars; stocks only. See PLAN.md."""
import warnings,time,os,pickle,re; warnings.filterwarnings('ignore'); t0=time.time()
from exam import *; import lightgbm as lgb, penny_edge_engine as pee, csv
def build(src='prod',a='2025-09-19',b='2099'):
    m=Market(src); df=m.df; df['ticker']=df.ticker.astype(str); g=df.groupby('ticker',sort=False)
    df['nopen']=g.open.shift(-1); df['nsi']=g.si.shift(-1); df['hi19']=g.high.transform(lambda s:s.shift(1).rolling(19,min_periods=1).max()); df['lo14']=g.low.transform(lambda s:s.shift(1).rolling(14,min_periods=14).min())
    df['date']=df.date.astype(str); df['base']=df.base.astype(str); p=df[(df.date>=a)&(df.date<=b)&(df.nsi==df.si+1)&df.universe.astype(bool)&~df.ticker.str.contains(r'-\w+$')&(df.value>=3*CR)].copy()
    rows=[]
    for t,q in p.groupby('ticker',sort=False):
        f='hr/'+t+'.pkl'
        if not os.path.exists(f): continue
        ts,o,h,l,c,v=pickle.load(open(f,'rb')); d={}
        for i,x in enumerate(ts):
            if o[i] is None or c[i] is None: continue
            s=pd.Timestamp(x+19800,unit='s'); D=str(s)[:10]; hm=str(s)[11:16]; e=d.setdefault(D,[0,9e9,None,0,None,0])
            if hm<'15:15': e[0]=max(e[0],h[i]); e[1]=min(e[1],l[i]); e[5]+=1
            elif hm=='15:15': e[2],e[3],e[4]=o[i],v[i] or 0,c[i]
        rows+=[(t,D,*e) for D,e in d.items()]
    h=pd.DataFrame(rows,columns='ticker date ph pl p15 v15 last nb'.split()); n0=len(p); p=p.merge(h,on=['ticker','date'],how='left'); miss=p.p15.isna().mean(); ok=(p['last']/p.close).between(.97,1.03)&(p.nb>=5); print('stock-days',n0,'no 15:15 price',round(miss,3),'scale mismatch',round((~ok&p.p15.notna()).mean(),3)); p=p[ok&p.p15.notna()].copy()
    C=p.p15; H=np.maximum(p.open,p.ph); L=np.minimum(p.open,p.pl); H=np.maximum(H,C); L=np.minimum(L,C); v=np.where((p.v15>0)&(p.v15<.6*p.volume),p.volume-p.v15,.93*p.volume)
    p['fclose']=p.close; r0=p.ret; tr0=np.maximum(p.high-p.low,np.maximum((p.high-p.prev_close).abs(),(p.low-p.prev_close).abs()))/p.close; tr1=np.maximum(H-L,np.maximum((H-p.prev_close).abs(),(L-p.prev_close).abs()))/C
    p['atr14_pct']=p.atr14_pct+(tr1-tr0)/14; p['ret5']=C*(1+p.ret5)/p.close-1; p['ret20']=C*(1+p.ret20)/p.close-1; p['ret']=C/p.prev_close-1; p['up_days5']=p.up_days5-(r0>0)+(p.ret>0); p['clv']=np.where(H>L,(C-L)/(H-L).where(H>L,1),.5); p['range_pct']=(H-L)/C; p['rvol']=v/p.med_vol20; p['near_hi20']=C/np.maximum(p.hi19,H)-1
    p['intra_drop']=(C-L)/C; p['new_14d_low']=(L-p.lo14)/p.lo14; p['volume']=v; p['high']=H; p['low']=L; p['close']=C; p['value']=C*v; p['night']=p.nopen/C-1
    p=p[~((C>=H*.999)&(p.ret>=.019))&((p.nopen/p.fclose-1).abs()<=.2)&(p.value>=5*CR)]; print('at 15:15, >=5 crore, sellers present:',len(p)); return p
def funds():
    N={r['tradingsymbol']:r['name'] for r in csv.DictReader(open('inst.csv'))}; rx=re.compile(r'ETF|BEES|AMC\b|INDEX|NIFTY|SENSEX|FUND|IETF'); return {t for t,n in N.items() if rx.search(n) or rx.search(t)},N
def edge(p):
    o=[]
    for r in p.itertuples():
        f=dict(ticker=r.ticker,date=r.date,close=r.close,low=r.low,high=r.high,open=r.open,intra_drop=r.intra_drop,day_return=r.ret,vol_ratio=r.rvol,new_14d_low=r.new_14d_low)
        if not 5<=r.close<=55 or r.new_14d_low!=r.new_14d_low or r.rvol!=r.rvol: continue
        c=[x for x in (pee.compute_mr_signal(f),pee.compute_mo_signal(f)) if x and x.strength>=.45]
        if c:
            x=max(c,key=lambda z:z.strength)
            if x.signal_subtype!='MR_mid': o.append((r.Index,x.strength,x.signal_subtype[:2]))
    e=p.loc[[i for i,*_ in o]].copy(); e['adj']=[x[1] for x in o]; e['k']=[x[2] for x in o]; return e.sort_values(['si','adj','ticker'],ascending=[True,False,True],kind='mergesort')
def learn(cut):
    tr=feats(panel(Market('yahoo'))); tr=tr[tr.date<=cut]; return lgb.LGBMRegressor(n_estimators=300,learning_rate=.03,num_leaves=15,min_child_samples=400,subsample=.7,subsample_freq=1,colsample_bytree=.7,reg_lambda=10,random_state=7,n_jobs=4,verbose=-1).fit(tr[F],tr.night.clip(-.08,.08))
def rank(md,p): q=feats(p); q['score']=md.predict(q[F]); q['adj']=q.score; q['k']='ML'; return q.sort_values(['si','score'],ascending=[True,False],kind='mergesort')
def tell(t,name):
    show(t,0,name); n=t.groupby('si').net.sum(); s=np.sort(n.index); mid=s[len(s)//2]; print(f"      by night t={n.mean()/n.std()*len(n)**.5:+.1f} nights up {(n>0).mean():.0%} halves {n[n.index<mid].sum():.0f} / {n[n.index>=mid].sum():.0f}  Nov-Dec 2026 {t[t.date>='2026-11-01'].net.sum():.0f}")
if __name__=='__main__':
    p=build(); fd,N=funds(); is_f=p.ticker.isin(fd); print('funds left out',sorted(set(p[is_f].ticker))); s=p[~is_f]; md=learn('2025-06-30')
    q=rank(md,s); print('rank corr',round(q.score.corr(q.night,method='spearman'),3)); t=run(q,2,5*CR); tell(t,'LEARNED at 15:15, stocks only'); tell(run(rank(md,p),2,5*CR),'LEARNED with funds'); tell(run(q,2,5*CR,extra=.001),'LEARNED, buy 0.10% dearer'); tell(run(q,2,5*CR,bank=100000.),'LEARNED, wallet 1 lakh')
    e=edge(s); tell(run(e,2,5*CR),'EDGE rule 5cr+ at 15:15'); tell(run(e,2,5*CR,bank=100000.),'EDGE rule, wallet 1 lakh'); z=[run(q,2,5*CR,'random',seed=i).net.sum() for i in range(10)]; print('random:',round(np.mean(z)),round(min(z)),round(max(z)))
    pickle.dump((q,t,e),open('causal.pkl','wb')); print('15:15 price vs official close, learned picks %',round(100*(t.merge(q,on=['si','ticker']).eval('close/fclose')-1).mean(),3)); print(round(time.time()-t0))
