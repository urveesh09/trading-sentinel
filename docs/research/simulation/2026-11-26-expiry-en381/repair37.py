"""Separate intended-policy adapter for the archived EN376–378 minute cases."""
from contextlib import contextmanager
import math

from replay37 import R
import hooks36 as H
import labels36 as Labels
import run36 as Old
import sources36 as Source


def supported_runner(t, i, st, group, bids, net, x):
    state = H.state(t, i, group)
    bid = bids.get(group['anchor']['j'])
    if state['runner'] is not None or x.get('control') in ('SELL_ALL', 'ALWAYS'):
        return ORIGINAL(t, i, st, group, bids, net, x)
    if bid is None or state['checkpoint'] is not None or bid < (1 + x['checkpoint_gain']) * group['anchor']['entry']:
        return None, None
    name = f"HEAD:CHECK{float(x['checkpoint_gain'])}"
    model = H.head(name, t)
    if model is None or model.get('status') != 'READY':
        st['trace'].append(dict(i=i, event='RUNNER_NOT_ADAPTED37', gid=group['id'], head=name))
        return None, None
    mean, conservative, _ = H.predict(name, t, H.held_x(t, i, group, bids, net))
    value = mean if x['retain'] == 'MEAN' else conservative
    if value is None or not math.isfinite(value):
        st['trace'].append(dict(i=i, event='RUNNER_NOT_ADAPTED37', gid=group['id'], head=name))
        return None, None
    state['checkpoint'] = float(t.minute[i])
    lots = H.openlots(group)
    keep = 1 if lots == 1 else math.floor(x.get('runner_fraction', .25) * lots)
    st['trace'].append(dict(i=i, event='RUNNER_VALUE37', gid=group['id'], value=value, lots=lots,
                            head=name, retain=x['retain'], keep=keep))
    if keep <= 0 or value <= 0:
        return 'CHECK_SELL36', lots
    state['runner'] = dict(bid=float(bid), minute=float(t.minute[i]), kept=keep)
    return ('RUNNER_BANK36', lots - keep) if lots > keep else (None, None)


ORIGINAL = H.plug_runner


def intended_policy(t, case, settings, cap):
    plans = ORIGINAL_MAP(t, case, settings, cap)
    if case.family in (376, 377, 378) and case.context == Old.V0:
        policy = Labels.POLICIES[Labels.V0_POLICY]
        return {i: dict(p, policy36=dict(policy)) for i, p in plans.items()}
    return plans


ORIGINAL_MAP = Source.planmap


@contextmanager
def installed():
    old = H.plug_runner, Source.planmap
    H.plug_runner, Source.planmap = supported_runner, intended_policy
    try:
        yield
    finally:
        H.plug_runner, Source.planmap = old


def run(t, case, scenario):
    if case.family not in (376, 377, 378):
        raise ValueError(case.id)
    with installed():
        return Old.day(t, case, scenario)
