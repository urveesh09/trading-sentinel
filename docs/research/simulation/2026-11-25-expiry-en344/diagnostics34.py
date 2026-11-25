"""Post-freeze input/entry funnel;no policy mutation or financial rescore."""
from collections import Counter
import math
import numpy as np
import run34 as Q


def main():
    Q.verify_freeze();out=[];native=[]
    books=[('MINUTE',u,t) for u,b in Q.R.Q32.minute_books().items() if u in ('NIFTY','SENSEX') for t in b]
    books += [('NATIVE_MINUTE',u,t.minute_tape24) for u,b in Q.native_books() for t in b]
    for lane,u,t in books:
        n=Counter();first={};last={};t.scope34=1
        for i in range(t.n):
            if not 780<=t.minute[i]<=900:continue
            n['decision_minutes']+=1
            def hit(name):
                n[name]+=1;first.setdefault(name,float(t.minute[i]));last[name]=float(t.minute[i])
            if np.isfinite(t.close[max(0,i-3):i+1]).all():hit('index3_valid')
            d=Q.EC.direction(t,i,3,False)
            if d is None:continue
            hit('nonzero_index_direction')
            if Q.EC.direction(t,i,3,True)!=d:continue
            hit('futures_agree')
            p=Q.EC.choose(t,i,d,2500)
            if p is None:continue
            hit('selected_contract_at2500')
            e=Q.EC.edge(t,i,p['j'])
            if e is None:continue
            hit('cost_and_forecast_available')
            if e['ratio']>=1.5:hit('EC2_hurdle_satisfied')
        out.append(dict(lane=lane,index=u,date=t.day,counts=dict(n),first_ready=first,last_ready=last,
            caveat='Endpoint gate availability,not distinct setups or broker fills'))
    for u,b in Q.native_books():
        for t in b:
            mask=(t.minute>=780)&(t.minute<=900)
            native.append(dict(cohort=u,index=t.und,date=t.day,
                request_windows_complete=t.coverage32['request_windows_complete'],
                second_grid_complete=t.coverage32['full_second_grid'],
                index_fresh_share=float(np.isfinite(t.close[mask]).mean()),
                futures_fresh_share=float(np.isfinite(t.f[mask,3]).mean()),
                option_contracts=t.q.shape[1],
                scope='Second OHLC/as-of<=2sec,not receipt timestamps or order book'))
    Q.R.atomic(Q.HERE/'input-funnel34.json',dict(rows=out,native=native,
        scope='Post-freeze diagnostic only. Gates are nested except source state;no additional strategies scored.'))
    lines=['# Inputs and entry funnel34','','Full request windows do not establish full observed seconds.','',
        '| Lane/index/date | Decision minutes | X direction | Futures agree | Contract | Forecast/cost | EC2 hurdle | First model-ready minute |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in out:
        n=r['counts'];lines.append('| '+r['lane']+'/'+r['index']+'/'+r['date']+' | '+' | '.join(str(n.get(k,0)) for k in
            ('decision_minutes','nonzero_index_direction','futures_agree','selected_contract_at2500','cost_and_forecast_available','EC2_hurdle_satisfied'))+
            ' | '+str(r['first_ready'].get('cost_and_forecast_available','UNAVAILABLE'))+' |')
    (Q.HERE/'COVERAGE34.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
    print('INPUT FUNNEL34',len(out),'dates',len(native),'native cohorts/dates')


if __name__=='__main__':main()
