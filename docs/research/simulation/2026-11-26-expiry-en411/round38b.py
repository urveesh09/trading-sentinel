"""V2: explicit EN411 source binding; all earlier frozen modules remain unchanged."""
from dataclasses import replace
from copy import deepcopy
import round38 as Q
import run38 as Run

BASE_REPLAY=Q.replay
BASE_GUARD=Run.guard
Q.LOCAL=Q.HERE/'_local/v2'
Run.LOCAL=Q.LOCAL


def source(t,c):
    import plans23
    import signals29
    s=Q.settings(c)
    config=replace(Q.L.B,id=c.id)
    with Q.P.scope(t,s,config):
        plans=plans23.planmap(t,s)
        gate=s.get('r29',{}).get('gate29')
        assert gate and gate['kind']=='ONE_LOT'
        return deepcopy(signals29.gate(t,plans,gate['h']))


def replay(t,c,arm='ordinary',cash=30000,budget=10000,cap_override=None,state=None,stop_at=None,injected=None):
    if c.family==411 and injected is None:
        injected=source(t,c)
    return BASE_REPLAY(t,c,arm,cash,budget,cap_override,state,stop_at,injected)


Q.replay=replay


def guard():
    BASE_GUARD()
    z=Q.read(Q.HERE/'freeze-v2.json')
    for n,h in z['files'].items():assert Q.sha(Q.HERE/n)==h,n
    assert not Q.git('status','--porcelain','--',*(str(Q.HERE/n) for n in (*z['files'],'freeze-v2.json')))
    return z


Run.guard=guard
