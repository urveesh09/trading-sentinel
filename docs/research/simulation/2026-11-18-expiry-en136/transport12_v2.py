"""Transport adapter correction: initialize unavailable OI fields, never fake OI."""
from collections import defaultdict
import numpy as np
import recover12 as Q
import families9,signals9

def main():
    Q.verify_source();assert not (Q.HERE/'transport12.json').exists()
    expected=Q.expected_transport(Q.D.metadata());book,legacy=Q.D.fresh_transport();by={t.day:t for t in book};good=[];excluded=[]
    with Q.D.connect() as db:
        for day in expected:
            rows=db.execute("select kind,strike,opt,count(distinct datetime) from candles where underlying='SENSEX' and interval='1minute' and datetime between ? and ? and (kind!='option' or expiry=?) group by kind,strike,opt",(day+' 12:00:00',day+' 15:29:59',day)).fetchall()
            counts=[n for kind,k,o,n in rows if kind=='option'];reasons=[]
            if not counts:reasons.append('NO_OPTION_ROWS')
            elif len(counts)<42 or min(counts)<200:reasons.append('PARTIAL_OPTION_CONTRACT_COVERAGE')
            if day not in by:reasons.append('UNDERLYING_OR_LEGACY_SOURCE_GATE')
            if reasons:excluded.append(dict(day=day,reasons=reasons,contracts=len(counts),minimum_contract_minutes=min(counts,default=0)))
            else:
                t=by[day]
                # mapped_gate reads the typed fields even when both directions are NONE.
                # Their unavailable values must not become a usable OI signal.
                t.S9={families9.skey(signals9.REF_REP):np.full(t.n,np.nan)};t.q9={'REF':np.nan}
                good.append(t)
    out={}
    for name,hold in [('native',None),('bank8',8),('bank12',12)]:
        c=Q.F.Config('TRANSPORT:'+name,'REF',{},'B1','CONTROL') if hold is None else Q.F.Config('TRANSPORT:'+name,'EN136',dict(calls='NONE',puts='NONE',management='BANK_ALL_100',hold=hold),'B1','CONTROL')
        ds=[Q.R.trimmed(t,Q.R.E.run_day(t,c,'adverse')) for t in good]
        out[name]=dict(days=ds,metrics=Q.R.metrics(ds),wallet={sc:Q.R.wallet(good,c,sc) for sc in ('ordinary','adverse')})
    Q.atomic(Q.HERE/'transport12.json',dict(exposure='additional partially exposed SENSEX, fixed price-only controls, not untouched/OI validation',expected_dates=expected,excluded=excluded,legacy_loader_excluded=legacy,dates=len(good),controls=out,adapter=__file__,adapter_sha256=Q.R.source_sha(__file__)))
    Q.R.emit('transport_complete',expected=len(expected),eligible=len(good),excluded=len(excluded))

if __name__=='__main__':main()
