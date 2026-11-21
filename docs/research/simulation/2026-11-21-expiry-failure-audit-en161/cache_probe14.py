"""Bounded reproduction of stale identity-keyed cache on ephemeral prefixes."""
import gc
import audit14 as A
R=A.R
import signals9,provisional13 as V
import numpy as np

def main():
    B,_=R.D.load();rule=R.E.L7.E032;cache=R.E.L4.M.L.CACHE
    by={t.day:t for t in B['NIFTY']};records=R.Records(R.read(A.PREV/'ledger-index13.json'))
    points=[(d['day'],min(by[d['day']].n-1,p['decision_i']+2)) for d in records['REF:E032_native|NIFTY']['days']['ordinary'] for p in d['parents']]
    observations=[];owners={}
    for day,i in points:
        t=by[day];p=V.prefix_tape(t,i,t.now[i],t.x[i].copy(),t.f[i].copy(),t.q[i].copy());oid=id(p)
        error=None
        try:cached=signals9.e03_dirs(p,rule).copy()
        except (IndexError,ValueError) as e:cached=None;error=type(e).__name__+': '+str(e)
        keys=[k for k in cache if isinstance(k,tuple) and k[0]==oid]
        for k in keys:cache.pop(k)
        fresh=signals9.e03_dirs(p,rule).copy()
        bad=cached is None or not np.array_equal(cached,fresh)
        if oid in owners or bad:observations.append(dict(day=day,cut=i,prior_owner=owners.get(oid),different=bad,error=error,cached_shape=list(cached.shape) if cached is not None else None,fresh_shape=list(fresh.shape)))
        owners[oid]=dict(day=day,cut=i)
        del p;gc.collect()
    import prefix14
    fixed=[]
    for day,i in points:
        t=by[day];p=V.prefix_tape(t,i,t.now[i],t.x[i].copy(),t.f[i].copy(),t.q[i].copy())
        got=prefix14.signal_for_prefix(p,rule);want=signals9.e03_dirs(t,rule)[:i+1]
        assert np.array_equal(got,want),(day,i)
        fixed.append(dict(day=day,cut=i,equal_to_full_history_prefix=True));del p
    A.save('cache-probe.json',dict(experiments=len(points),object_id_reuse=sum(a['prior_owner'] is not None for a in observations),stale_results=sum(a['different'] for a in observations),observations=observations,corrected_prefix_checks=fixed,conclusion='Identity-only persistent cache is unsafe for discarded prefix tapes; main retained historical tapes are a different scope. No archived P&L is recomputed here.',source_sha=R.source_sha(__file__)))
    print('CACHE PROBE',len(points),'reuse',sum(a['prior_owner'] is not None for a in observations),'stale',sum(a['different'] for a in observations),flush=True)

if __name__=='__main__':main()
