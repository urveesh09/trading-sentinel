"""Completed-minute source episodes. No option fills or outcome labels enter here."""
from dataclasses import dataclass
import hashlib
import math
import numpy as np


@dataclass(frozen=True)
class Event:
    bar: int
    side: int
    origin: int


class Path:
    def __init__(self, close):
        self.close = np.asarray(close)
        self.delta = np.diff(self.close, prepend=np.nan)

    def scale(self, i):
        if i < 21 or not np.isfinite(self.close[[i - 21, i - 1]]).all():
            return None
        changes = self.delta[i - 20:i]
        valid = changes[np.isfinite(changes)]
        if len(valid) < 16:
            return None
        rms = float(np.sqrt(np.mean(valid ** 2)))
        return rms or None

    def changes(self, i, length):
        if i < length:
            return None
        changes = self.delta[i - length + 1:i + 1]
        return changes if np.isfinite(changes).all() else None

    def progress(self, i, length, scale):
        changes = self.changes(i, length)
        if changes is None:
            return None
        absolute = float(np.abs(changes).sum())
        move = float(changes.sum())
        return move / (scale * math.sqrt(length)), abs(move) / absolute if absolute else 0.


def coin(*parts):
    key = '|'.join(map(str, (381410, *parts))).encode()
    return 1 if hashlib.sha256(key).digest()[0] < 128 else -1


def condition(path, i, scale, family, x, control):
    """None means unknown, zero means an observed false condition."""
    if family == 381:
        fast = path.progress(i, 5, scale)
        slow = path.progress(i, x['slow_minutes'], scale)
        if control == 'FAST_ONLY':
            return None if fast is None else int(np.sign(fast[0])) if abs(fast[0]) >= .75 else 0
        if control == 'SLOW_ONLY':
            return None if slow is None else int(np.sign(slow[0])) if abs(slow[0]) >= .5 and slow[1] >= .35 else 0
        if fast is None or slow is None:
            return None
        return int(np.sign(fast[0])) if abs(fast[0]) >= .75 and abs(slow[0]) >= .50 and slow[1] >= .35 and fast[0] * slow[0] > 0 else 0
    if family == 382:
        fast = path.progress(i, 5, scale)
        return None if fast is None else int(np.sign(fast[0])) if abs(fast[0]) >= x['cusum_threshold'] / math.sqrt(5) else 0
    if family == 383:
        fast = path.progress(i, 10, scale)
        long = path.changes(i, 30)
        direction = None if fast is None else int(np.sign(fast[0])) if abs(fast[0]) >= 1 and fast[1] >= .50 else 0
        if control == 'DIRECTION_ONLY':
            return direction
        if long is None or direction is None:
            return None
        slow_rv = np.mean(long ** 2)
        expanded = slow_rv > 0 and np.mean(long[-5:] ** 2) / slow_rv >= x['rv_ratio']
        return (1 if control == 'VARIANCE_ONLY' else direction) if expanded else 0
    if family == 384:
        long = path.changes(i, 20)
        progress = path.progress(i, 20, scale)
        if long is None:
            return None
        if progress[1] < .45 or abs(progress[0]) < 1 or long[-5:].sum() * progress[0] <= 0:
            return 0
        cap = x['max_increment_share']
        concentration = np.max(np.abs(long)) / np.sum(np.abs(long))
        keep = control == 'NO_CONCENTRATION' or (concentration > cap if control == 'BURST' else concentration <= cap)
        return int(np.sign(progress[0])) if keep else 0
    if family == 390:
        n = x['path_minutes']
        changes = path.changes(i, n)
        p = path.progress(i, n, scale)
        if changes is None:
            return None
        if abs(p[0]) < .75 or p[1] < .35:
            return 0
        side = int(np.sign(p[0]))
        var = changes ** 2
        aligned = var[changes * side > 0].sum() / var.sum()
        return side if control == 'PRICE_ONLY' or aligned >= x['semivariance_share'] else 0
    raise ValueError(family)


def price_episodes(t, family, x, control='MAIN'):
    path = Path(t.close)
    armed, quiet, up, down = True, 0, 0., 0.
    prior_ratio = None
    events = []
    for i, minute in enumerate(t.minute):
        if minute < 780 or minute > 885:
            continue
        scale = path.scale(i)
        if scale is None or not np.isfinite(path.delta[i]):
            prior_ratio = None
            quiet = 0
            continue
        if family == 382 and control != 'MOMENTUM':
            delta = path.delta[i] / scale
            if control == 'REVERSED_INCREMENTS':
                delta = -delta
            if control == 'SHUFFLED_SIGNS':
                delta = abs(delta) * coin(t.und, t.day, i, 'increments')
            up, down = max(0., up + delta - .25), max(0., down - delta - .25)
            side = (1 if up > down else -1) if up != down and max(up, down) >= x['cusum_threshold'] else 0
        else:
            side = condition(path, i, scale, family, x, control)
        if side is None:
            quiet, prior_ratio = 0, None
            continue
        crossed = True
        if family == 383 and control != 'DIRECTION_ONLY':
            changes = path.changes(i, 30)
            slow_rv = np.mean(changes ** 2)
            ratio = np.mean(changes[-5:] ** 2) / slow_rv if slow_rv > 0 else 0.
            crossed = (prior_ratio is None or prior_ratio < x['rv_ratio']) and ratio >= x['rv_ratio']
            prior_ratio = ratio
        if not side:
            quiet += 1
            if quiet >= 5:
                armed = True
            continue
        quiet = 0
        if not armed or not crossed:
            continue
        armed = False
        if control == 'OPPOSITE':
            side = -side
        if control in ('RANDOM_SIDE', 'VARIANCE_ONLY'):
            side = coin(t.und, t.day, i, family)
        if control == 'DELAYED':
            if i + 1 >= len(t.minute) or t.minute[i + 1] > 885 or not np.isfinite(t.close[i + 1]):
                continue
            events.append(Event(i + 1, side, i))
        else:
            events.append(Event(i, side, i))
    return events


def level_episodes(t, family, x, control='MAIN'):
    path = Path(t.close)
    episode = None
    quiet = 0
    events = []
    for i, minute in enumerate(t.minute):
        if not 780 <= minute <= 885:
            continue
        scale = path.scale(i)
        if scale is None or not np.isfinite(path.delta[i]):
            episode, quiet = None, 0
            continue
        if quiet:
            quiet -= 1
            continue
        price = float(t.close[i])
        if episode is None:
            n = x['range_minutes'] if family == 388 else 30
            lows, highs = t.x[i - n:i, 2], t.x[i - n:i, 1]
            if i < n or not np.isfinite([lows, highs]).all():
                continue
            high, low = float(max(highs)), float(min(lows))
            buffer = .25 * scale if family == 388 else 0.
            side = 1 if price > high + buffer else -1 if price < low - buffer else 0
            if side:
                episode = dict(origin=i, side=side, level=high if side == 1 else low, rejected=None, count=1)
                if control == 'FIRST_OUTSIDE':
                    events.append(Event(i, side, i))
                    episode, quiet = None, 5
            continue
        origin, side = episode['origin'], episode['side']
        distance = (price - episode['level']) * side
        if family == 388:
            if distance <= 0:
                episode, quiet = None, 5
                continue
            episode['count'] += 1
            if episode['count'] < x['outside_closes']:
                continue
        else:
            rejected = episode['rejected']
            if rejected is None:
                if distance <= 0 and i - origin <= 3:
                    episode.update(rejected=i, count=0)
                elif i - origin >= 3:
                    episode, quiet = None, 5
                continue
            if not episode['count'] and i - rejected > 5:
                episode, quiet = None, 5
                continue
            if distance <= 0:
                episode['count'] = 0
            elif episode['count'] or distance >= x['reclaim_sigma'] * scale:
                episode['count'] += 1
            if episode['count'] < x['acceptance_minutes']:
                continue
        events.append(Event(i, coin(t.und, t.day, i, family) if control == 'RANDOM_SIDE' else side, origin))
        episode, quiet = None, 5
    return events


def opposing_push(t, x, control):
    path = Path(t.close)
    episode = None
    quiet = 0
    out = []
    for i, minute in enumerate(t.minute):
        if not 780 <= minute <= 885:
            continue
        scale = path.scale(i)
        if scale is None or not np.isfinite(path.delta[i]):
            episode, quiet = None, 0
            continue
        trend = path.progress(i, 30, scale)
        px = float(t.close[i])
        if episode is None:
            if trend is None:
                quiet = 0
                continue
            if trend[1] < .50 or abs(trend[0]) < 1:
                quiet = max(0, quiet - 1)
                continue
            if quiet:
                quiet = 5
                continue
            low, high = t.x[i - 14:i + 1, 2], t.x[i - 14:i + 1, 1]
            if not np.isfinite([low, high]).all():
                continue
            width = float(max(high) - min(low))
            if width <= 0:
                continue
            side = int(np.sign(trend[0]))
            extreme = float(max(high) if side > 0 else min(low))
            episode = dict(i=i, side=side, extreme=extreme, width=width, pull=None)
            if control == 'IMMEDIATE':
                out.append(Event(i, side, i))
            continue
        e = episode
        d = e['side']
        retracement = d * (e['extreme'] - px) / e['width']
        if retracement > .75 or (retracement < 0 and e['pull'] is None):
            episode, quiet = None, 5
            continue
        if e['pull'] is None and retracement >= x['pullback_fraction']:
            e['pull'] = px
        if e['pull'] is None:
            continue
        if d * (px - e['pull']) < 0:
            e['pull'] = px
        future = t.f[i - 3:i + 1, 3]
        if d * (px - e['pull']) < x['reclaim_sigma'] * scale or not np.isfinite(future).all() or d * (future[-1] - future[0]) <= 0:
            continue
        if control != 'IMMEDIATE':
            out.append(Event(i, d, e['i']))
        episode, quiet = None, 5
    return out


def events(t, family, x, control='MAIN'):
    if family in (385, 388):
        return level_episodes(t, family, x, control)
    if family == 387:
        return opposing_push(t, x, control)
    return price_episodes(t, family, x, control)
