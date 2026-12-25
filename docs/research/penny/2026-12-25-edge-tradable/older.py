import sys; from causal import *
p=build('yahoo','2024-01-15','2025-06-30'); fd,N=funds(); s=p[~p.ticker.isin(fd-{'JETFREIGHT'})]
e=edge(s); t=run(e,2,5*CR); tell(t,'EDGE rule 5cr+ at 15:15, 2024-25'); tell(run(e,2,5*CR,bank=100000.),'EDGE rule, wallet 1 lakh'); tell(run(e,2,5*CR,extra=.001),'EDGE rule, buy 0.10% dearer')
c=e.assign(close=e.fclose,night=e.nopen/e.fclose-1); tell(run(c,2,5*CR),'same picks bought at official close'); print('15:15 over close %',round(100*(e.close/e.fclose-1).mean(),3),'night from 15:15 %',round(100*e.night.mean(),2),'from close %',round(100*c.night.mean(),2))
q=rank(learn('2022-12-31'),s); tell(run(q,2,5*CR),'LEARNED (to 2022) at 15:15'); z=[run(q,2,5*CR,'random',seed=i).net.sum() for i in range(5)]; print('random',round(np.mean(z)))
a=t.merge(e[['si','ticker','night','ret','clv','rvol','signal_subtype' if 'signal_subtype' in e else 'adj']],on=['si','ticker'],how='left'); print(a.groupby('k').agg(n=('net','size'),net=('net','sum'),night=('night',lambda x:100*x.mean())).round(2)); pickle.dump((e,t),open('older.pkl','wb')); print(round(time.time()-t0))
