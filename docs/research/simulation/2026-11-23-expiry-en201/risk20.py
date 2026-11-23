"""Round-20 day-allowance controllers. LEGACY delegates to the frozen round-17 function unchanged.

HEADROOM: D = min(10,000, spendable/3, floor(use x (A - closed drawdown))), zero once drawdown >= A.
WIDE:     legacy 1 / 0.5 / 0.25 / 0 steps at 37.5% / 75% / 100% of A (A=4,000 is exactly legacy).
CONSTANT: D = min(10,000, spendable/3, use x A) until drawdown >= A, then zero (no adjustment).
No reset, forgiveness or weekly refill: drawdown is the closed-equity distance from the running peak.
"""
import math
import round20  # noqa: F401
import risk17 as R


def allowance(settings, cash, drawdown):
    k = settings.get('risk20')
    if not k:
        return R.allowance(settings, cash, drawdown)
    A = R.paise(k['A']); dd = max(0, R.paise(drawdown)); ceiling = R.paise(settings.get('day_ceiling', 10000))
    if k['kind'] == 'WIDE':
        s = 0. if dd >= A else .25 if dd >= .75 * A else .5 if dd >= .375 * A else 1.
        d = int(math.floor(ceiling * s))
    elif dd >= A:
        return 0, 0.
    elif k['kind'] == 'HEADROOM':
        s = round((A - dd) / A, 6); d = int(math.floor(k['use'] * (A - dd)))
    elif k['kind'] == 'CONSTANT':
        s = 1.; d = int(math.floor(k['use'] * A))
    else:
        raise ValueError(k)
    d = min(d, ceiling, cash)
    if settings.get('cash_ceiling', 'ONE_THIRD_FREE') == 'ONE_THIRD_FREE':
        d = min(d, cash // 3)
    return max(0, d), s
