"""SENSEX structural CROSS, exact forced contract, price ceiling explicit."""
from dataclasses import replace
from copy import copy
import math
import sys
import numpy as np
import study604 as S


def events(tape, settings, spec, ceiling):
    L4 = S.M.data8.L7.L4
    at = int(np.searchsorted(tape.minute,780))
    lookup={(float(k),int(d)):j for j,(k,d) in enumerate(zip(tape.strikes,tape.kinds))}
    if at>=tape.n or not np.isfinite(tape.close[at]):
        return []
    anchor=round(tape.close[at]/spec.step)*spec.step
    contracts=[(lookup.get((float(anchor+d*z*spec.step),d)),d) for d in (1,-1) for z in range(3)]
    seen=set()
    out=[]
    for i in range(max(at+1,31),tape.n):
        if tape.minute[i]>=900:break
        choices=[]
        for j,d in contracts:
            if j is None or j in seen:continue
            noise=tape.noise13[i]
            strike=float(tape.strikes[j])
            basis=tape.f[i-10:i,3]-tape.close[i-10:i]
            values=[noise,tape.close[i],tape.close[i-1],tape.f[i,3],tape.f[i-1,3],*basis]
            if not np.isfinite(values).all() or noise<=0:continue
            band=settings['approach_noise']*noise
            mid=float(np.median(basis))
            prev,cur=d*(strike-tape.close[i-1]),d*(strike-tape.close[i])
            if not(prev>band and cur<=band and d*(strike-(tape.f[i,3]-mid))<=band):continue
            n=settings['premium_confirmation']
            prices=[L4.bid_of(float(v)) if np.isfinite(v) and v>0 else math.nan for v in tape.q[i-n:i+1,j,3]]
            if not np.isfinite(prices).all() or not all(b>a for a,b in zip(prices,prices[1:])):continue
            ask=L4.ask_of(float(tape.q[i,j,3])) if np.isfinite(tape.q[i,j,3]) else math.inf
            if not L4._avail(tape,i,d):continue
            if ceiling is not None and L4.reserve(spec,ask,1)>ceiling:continue
            choices.append((abs(cur),strike,j,d))
        if choices:
            _,strike,j,d=min(choices)
            seen.add(j)
            out.append(dict(clock=int(tape.minute[i])*60,side=d,spot=float(tape.close[i]),
                            strike=strike,right='CE' if d==1 else 'PE',symbol=tape.symbols[j],
                            mark=float(tape.q[i,j,3]),source_index=int(i)))
    return out


def count():
    import intent44 as I
    import policies15,policies14
    roster=S.read(S.BASE/'benchmark-counts.json')['SENSEX']['sessions']
    saved=S.read(S.PRE/'EN596-cross.json')['per_date']
    cfg=I.parent.config('LEASE',type('T',(),{'und':'SENSEX'})())
    sessions={}
    parity=0
    for tape,spec,_ in S.M.panels('SENSEX'):
        base=policies15.base(cfg,tape)
        oldspec=S.M.data8.L7.L4.spec_of(tape)
        own=events(tape,base.settings,oldspec,1250)
        expected=saved[tape.day]['source_1250']
        if [[e['clock']//60,e['side']] for e in own]!=expected:
            raise ValueError('CROSS old-source parity failed '+tape.day)
        direction,meta=policies14.crossing(tape,base)
        for e in own:
            if meta[e['source_index']]['forced_j14'] != tape.symbols.index(e['symbol']):
                raise ValueError('Forced contract differs')
        # Stateless old/new/old: a new ceiling cannot reuse cache14's old key.
        unlimited=events(tape,base.settings,oldspec,None)
        if events(tape,base.settings,oldspec,1250)!=own:
            raise ValueError('Profile-order contamination')
        if [[e['clock']//60,e['side']] for e in unlimited]!=saved[tape.day]['no_source_ceiling']:
            raise ValueError('Expanded source differs from EN596 count')
        parity+=1
        profiles={}
        for fee in (0,500):
            dated=copy(spec)
            object.__setattr__(dated,'order',spec.order+fee/100)
            profiles[str(fee)]={name:events(tape,base.settings,dated,ceiling)
                               for name,ceiling in (('CROSS1250',1250),('CROSS_OPEN',None))}
        sessions['SENSEX-'+tape.day]=dict(index='SENSEX',day=tape.day,profiles_by_fee=profiles,
                                        dated_lot=spec.lot,source_settings=base.settings)
    support={}
    for fee in ('0','500'):
        support[fee]={p:dict(episodes=sum(len(r['profiles_by_fee'][fee][p]) for r in sessions.values()),
                               dates=sum(bool(r['profiles_by_fee'][fee][p]) for r in sessions.values()))
                      for p in ('CROSS1250','CROSS_OPEN')}
    return dict(family='EN608',stage='COUNT_ONLY',money_scored=False,sessions=sessions,
                old_source_parity_dates=parity,support=support,source_ceiling_not_wallet_limit=True)


if __name__=='__main__':
    result=count()
    S.result(S.HERE/sys.argv[1],result)
    print('EN608 counts',result['support'],flush=True)
