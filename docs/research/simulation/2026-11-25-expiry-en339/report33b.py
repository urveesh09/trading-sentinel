"""Versioned reporting-only repair;frozen report33.py and all scores untouched.

Original locked diagnostic passed a raw source plan where the entry hook expects
an already selected contract. Fix that boundary exactly;no strategy rerun.
"""
from collections import Counter
import report33 as OLD
import run33 as R


def locked_intents():
    rows=[];c=R.REG['REF32:EN319:0007'];s=R.native_settings(c)
    for u,date in R.Q.native_keys():
        t=R.Q.DATA.load(u,date);pm=R.S.planmap(t,c,s);sp=R.V.L4.spec_of(t)
        with R.V.Q30.V.V.H28.install():
            with R.V.Q30.V.V.Q27.scope(t,s):
                for i,p in pm.items():
                    picked=R.H.original_pick(t,i,p,2500,30000)
                    if picked is None:continue
                    pp=dict(p,**picked);choice=R.H.entry(t,i,pp,s,R.Q.E.entry_plan)
                    if choice is None:continue
                    j=choice['j'];limit=choice['limit'];reserve=R.V.R.reserve(sp,limit,1)
                    for model in ('ordinary','adverse'):
                        for arrival in (1,3,10):
                            bi=i+arrival+2;si=i+480+arrival+2
                            r=dict(index=u,date=date,source_i=i,j=j,direction=p['d'],model=model,arrival_seconds=arrival,limit=limit,
                                reserve=reserve/100,source_decision_second=int(t.seconds24[i]),buy_raw_second=int(t.raw_seconds24[bi]) if bi<t.n else None,
                                status='UNAVAILABLE',scope='One independent lot,full original limit,one arrival attempt,fixed source+8minute exit;no strategy slots/stops/adds. OHLC capacity proxy only.')
                            if si>=t.n or t.minute[i]+8>=914 or reserve>250000:r['status']='OUT_OF_WINDOW_OR_CAP';rows.append(r);continue
                            n,buy=R.V.I.execute(t,bi,j,'BUY',model,1,{},s.get('participation',.2),0)
                            if not n or buy>limit:r['status']='ENTRY_REFUSED';rows.append(r);continue
                            n,sell=R.V.I.execute(t,si,j,'SELL',model,1,{},s.get('participation',.2),0)
                            r.update(status='MODELED_ENDPOINTS' if n else 'EXIT_UNAVAILABLE',buy=buy,sell=sell if n else None)
                            if n:
                                q=sp.lot;fees=R.V.L4.fee(sp,buy,q,True)+R.V.L4.fee(sp,sell,q,False)
                                r.update(fees=round(fees,2),net=round((sell-buy)*q-fees,2))
                            rows.append(r)
    # Assertions exercise the repaired selection boundary on an active real tape.
    assert rows and any(r['date']=='2026-11-09' for r in rows)
    for r in rows:
        if r['buy_raw_second'] is not None:assert r['buy_raw_second']==r['source_decision_second']+r['arrival_seconds']
        if r['status']=='MODELED_ENDPOINTS':
            assert r['buy']<=r['limit'];lot=65 if r['index']=='NIFTY' else 20
            assert abs(r['net']-round((r['sell']-r['buy'])*lot-r['fees'],2))<=.011
    R.V.atomic(R.HERE/'locked-intents33.json',dict(rows=rows,not_a_portfolio_or_strategy=True,report_version='33b'))
    R.V.atomic(R.HERE/'report-recovery33.json',dict(status='PASS',original_report='report33.py',original_unchanged=R.V.sha(R.HERE/'report33.py')==R.V.read(R.HERE/'freeze33.json')['source']['report33.py'],
        correction='Resolve source contract before entry hook in isolated endpoint diagnostic',diagnostic_rows=len(rows),statuses=dict(Counter(r['status'] for r in rows)),strategy_rescores=0))


if __name__=='__main__':
    OLD.locked_intents=locked_intents
    OLD.main()
