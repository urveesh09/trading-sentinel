"""Round-21 day-allowance controllers. Anything but PROTECTED delegates to the frozen round-20 function.

PROTECTED (EN218/EN220, explicit research alternative, never a live brake):
  C      spendable cash at the day boundary (after the previous day's 50% sweep; the vault is excluded)
  Cpeak  highest C at those same boundaries, including today's
  F      nondecreasing protected floor = max(previous F, F0 + ratchet x max(0, Cpeak - 30,000))
  D      min(10,000, C // 3, max(0, C - F)), in paise, fixed before the day starts
No reset, forgiveness, refill or unrealized credit. Legacy drawdown steps do not apply under PROTECTED.
"""
import round21  # noqa: F401
import risk17 as R
import risk20 as K20


def new_state():
    return dict(peak_cash=None, floor=None)


def allowance(settings, cash, drawdown, state=None):
    k = settings.get('risk21')
    if not k:
        return K20.allowance(settings, cash, drawdown)
    assert k['kind'] == 'PROTECTED' and state is not None
    start = R.paise(30000)
    state['peak_cash'] = cash if state['peak_cash'] is None else max(state['peak_cash'], cash)
    target = R.paise(k['F0']) + int(k['ratchet'] * max(0, state['peak_cash'] - start))
    state['floor'] = target if state['floor'] is None else max(state['floor'], target)
    ceiling = R.paise(settings.get('day_ceiling', 10000))
    d = min(ceiling, cash, max(0, cash - state['floor']))
    if settings.get('cash_ceiling', 'ONE_THIRD_FREE') == 'ONE_THIRD_FREE':
        d = min(d, cash // 3)
    d = max(0, int(d))
    return d, round(d / ceiling, 6)
