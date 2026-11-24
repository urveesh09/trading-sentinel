"""Engine hooks for EN261-EN273. Each is inert unless the settings carry 'r25' (or 'upfront25')."""
from copy import deepcopy
from dataclasses import replace
import math
import numpy as np
import round25 as V
import families25 as F
import exit25 as E
L4 = V.L4; C = V.C24; S = V.S24; D24 = V.D24
import risk17 as R
import inventory24 as I24
import decisions24 as DEC

QUOTE = {}   # EN261 quote state for the day being replayed (set by run25.quote_scope)


def comps(s): return F.components(s) if s.get('r25') else {}


def diag(st, **kw): st.setdefault('diag25', []).append(kw)


# ------------------------------------------------------------------ entry
def entry_plan(t, i, z, settings):
    c = comps(settings)
    if not c: return z
    j = z['j']; P0 = L4.ask_of(float(t.q[i, j, 3])); z['decision_ask25'] = P0
    if 266 in c:
        y = c[266]; orig = z['limit']; sig = E.opt_sigma(t, i, j); cost = max(.05, .01 * P0)
        lim = P0 * (1 + y['cap']) if sig is None else min(P0 * (1 + y['cap']), P0 + cost + y['k'] * sig)
        z['limit'] = min(L4.E.down(lim), orig)
        if y.get('control') == 'FIXED_LOT': z['lots_limit25'] = orig
        z['meta'] = dict(z['meta'], limit25=dict(P0=P0, sigma=sig, original=orig, limit=z['limit']))
    return z


def initial_lots(t, i, st, plan, settings, g, n0, limit, lotcap, room):
    if g is not None: return n0
    sp = L4.spec_of(t); b = st['bank']
    if plan.get('lots_limit25'): n0 = R.fit(sp, plan['lots_limit25'], room, R.free(b), lotcap)
    if settings.get('upfront25'):
        big = min(R.paise(5000), R.room(b), R.free(b))
        n0 = min(R.fit(sp, limit, big, R.free(b), lotcap), n0 + 1)
    return n0


def quote_resize(t, i, st, plan, n, settings, g):
    """EN261 HYBRID / QUOTE: the decision quote must show n whole lots within the limit (limit-resized)."""
    c = comps(settings)
    if 261 not in c or c[261]['mode'] == 'CANDLE' or not QUOTE: return n
    QUOTE['st_ref']['st'] = st; QUOTE['limits'][plan['j']] = float(plan['limit'])
    book = QUOTE['book'](i, plan['j'], 'BUY')
    if book is None: diag(st, kind='QUOTE_UNAVAILABLE25', i=i, j=int(plan['j'])); return 0
    m, px = QUOTE['walk'](book, n, plan['limit'])
    if m < n: diag(st, kind='QUOTE_RESIZED25', i=i, want=n, lots=m)
    return m


def rejected(t, i, st, o, left, submit):
    """EN268: filled-campaign counting, bounded same-episode retries (each a new submission)."""
    s = st['settings']; r = s.get('r25')
    if not r or r['family'] != 268: return
    x, ctl = r['x'], r['control']; plan = o['plan']; first = o.get('first25', o['decided'])
    alive = (C.seconds(t, i) - C.seconds(t, first) <= x['life'] and C.open_minute(t, i) < plan['r'].end
             and i < t.n - 1)
    if ctl == 'FIXED_WAIT' and alive and R.room(st['bank']) >= o['reservation'] and R.free(st['bank']) >= o['reservation']:
        R.pending(st['bank'], o['reservation']); left.append(dict(o, due=i + 1, first25=first))
        diag(st, kind='WAIT25', i=i, gid=o['gid']); return
    if ctl == '' and alive and st['buys'] < 6 and context_valid(t, i, plan['d']):
        q = deepcopy(plan); q['i'] = i
        if x['reprice'] == 'WITHIN_CAP' and DEC.bid(t, i, q['j']) is not None:
            q['limit'] = min(plan['limit'], L4.E.down(L4.ask_of(float(t.q[i, q['j'], 3])) * (1 + q['r'].chase)))
        saved = st['pending']; st['pending'] = []
        try: ok = submit(t, i, st, q, R.paise(s['initial_cap']), s)
        finally: new = st['pending']; st['pending'] = saved
        if ok:
            for z in new: left.append(dict(z, first25=first))
            diag(st, kind='RETRY25', i=i, gid=o['gid'], limit=float(q['limit'])); return
    st['campaigns'] -= 1; diag(st, kind='FAILED_INTENT25', i=i, gid=o['gid'])


def context_valid(t, i, d):
    if C.native(t) and (not np.isfinite(t.close[i]) or t.xage24[i] > 5): return False
    v = D24.feature_view(t, 5); _, ep = S.trend(v, need_future=False)
    k = i - (C.seconds(t, i) % 5) if C.native(t) else i
    return ep.get(int(k), {}).get('d') == d


# ------------------------------------------------------------------ open / manage
def opened(t, i, st, g, order):
    c = comps(g['settings'])
    if not c: return
    p = g['anchor']; p['stop0_25'] = float(p['stop']); x25 = {}; native = C.native(t)
    if 262 in c:
        y = c[262]
        if y.get('control') == 'LOCK_OFF': x25['ladder'] = True; x25['lock'] = dict(anchor='FILL', uplift=0., ref=None, off=True)
        else: x25['ladder'] = True; x25['lock'] = dict(anchor=y['anchor'], uplift=y['uplift'], ref=order['plan'].get('decision_ask25', p['entry']))
    if 263 in c:
        y = c[263]; x25['ladder'] = True
        x25['warn'] = dict(kind='FIXED_DELAY' if y.get('control') == 'FIXED_DELAY' else 'PERSIST', persist=y['persist'], buffer=y['buffer'])
    if 264 in c:
        y = c[264]; ctl = y.get('control', '')
        if ctl in ('', 'SOFT_PROFIT_ONLY'): x25['ladder'] = True; x25['warn'] = dict(kind='DAMAGE', wait=10)
        if ctl == 'FIXED_WAIT10': x25['ladder'] = True; x25['warn'] = dict(kind='FIXED_DELAY', persist=10, buffer=0.)
        if ctl not in ('PREMIUM_ONLY', 'FIXED_WAIT10'): E.damage_open(t, i, p, g['d'], y['k'], y['persist'] if native else 0)
        x25['thesis'] = dict(loss=ctl in ('', 'LOSS_ONLY'), structure=ctl == 'STRUCTURE_ONLY', premium=ctl == 'PREMIUM_ONLY',
                             persist=y['persist'] if native else 0)
    if 265 in c:
        y = c[265]; ctl = y.get('control', '')
        x25['lease'] = dict(kind=ctl or 'EVIDENCE', renew=y['renew'], hurdle=y['hurdle'],
                            underlying='INDEX' if g['settings']['r25'].get('underlying', 'INDEX') == 'INDEX' else 'FUTURES')
    if 271 in c:
        y = c[271]; x25['floor'] = dict(retain=y['retain'], when=y['when'])
        if y['when'] == 'ONLY_AFTER_DAMAGE' and 'dmg25' not in p:
            dm = y['damage']; E.damage_open(t, i, p, g['d'], dm['k'], dm['persist'] if native else 0)
    if 272 in c:
        y = c[272]; kind = y.get('control') or 'COMMON_INTACT'
        E.basket_open(t, i, p, y['W'], y['thr'], kind)
        if kind == 'RANDOM_TIME' and p.get('bk25') is not None:
            p['bk25']['random_age'] = int(60 + S.G.coin('RANDOM_EXIT25', t.day, int(i)) * (24 * 60 - 60))
        x25['basket'] = True
    if 273 in c and c[273].get('control') != 'UPFRONT_PLUS1': g['add25cfg'] = dict(c[273])
    if x25: p['x25'] = x25
    E.mark(p, i, 'OPEN25', components=sorted(c))


def urgent(st):
    for g in st['groups']:
        if g['closed_i'] is not None: continue
        p = g['anchor']
        if p.get('warn25') is not None: return True
        z = p.get('dmg25')
        if z and z.get('since') is not None: return True
        if p.get('prem25') is not None: return True
    return False


def before(t, i, st, g, bids):
    p = g['anchor']
    if 'x25' not in p and 'dmg25' not in p: return
    if p['j'] not in bids and p.pop('warn25', None) is not None: E.mark(p, i, 'WARNING_RESET25', why='MISSING')
    if p.get('dmg25'): E.damage_step(t, i, p)


def after(t, i, st, g, bids, why, qty):
    """Engine-level round-25 exits after the inherited decision found none. Returns (why, qty)."""
    opened = sum(z['open'] for z in g['positions'])
    if why is not None:
        return (why, opened) if g.get('add25cfg') and len(g['positions']) > 1 else (why, qty)
    p = g['anchor']; x = p.get('x25') or {}; sp = L4.spec_of(t)
    if i >= t.n - 1 or g['sell'] is not None: return why, qty
    have = all(z['j'] in bids for z in g['positions'] if z['open'])
    L = I24.net(sp, g, bids) if have else None
    gain = p['peak'] / p['entry'] - 1; unarmed = gain < g['r'].lock_arm and not p.get('lease15')
    th = x.get('thesis')
    if th and L is not None:
        dm = p.get('dmg25') or {}
        if th['loss'] and unarmed and L < 0 and dm.get('confirmed'):
            E.mark(p, i, 'THESIS25', part='LOSS', L=round(L, 2)); return 'THESIS25', opened
        if th['structure'] and dm.get('confirmed'):
            E.mark(p, i, 'THESIS25', part='STRUCTURE', L=round(L, 2)); return 'THESIS25', opened
        if th['premium']:
            now = E.now_s(t, i)
            if unarmed and L <= -.25 * g['R']:
                if p.get('prem25') is None: p['prem25'] = now
                if now - p['prem25'] >= th['persist']:
                    E.mark(p, i, 'PREMIUM25', L=round(L, 2)); return 'PREMIUM25', opened
            else: p['prem25'] = None
    fl = x.get('floor')
    if fl and L is not None:
        z = p.get('floor25')
        if z is None and gain >= g['r'].lock_arm:
            z = p['floor25'] = dict(peak=L, at=int(i)); E.mark(p, i, 'FLOOR_ARM25', L=round(L, 2))
        if z is not None:
            z['peak'] = max(z['peak'], L); floor = fl['retain'] * max(z['peak'], 0.)
            if L < floor and (fl['when'] == 'ALWAYS_AFTER_ARM' or (p.get('dmg25') or {}).get('confirmed')):
                E.mark(p, i, 'CASH_FLOOR25', L=round(L, 2), floor=round(floor, 2)); return 'CASH_FLOOR25', opened
    if x.get('basket') and E.basket_exit(t, i, g): return 'COMMON25', opened
    if g.get('add25cfg'):
        for z in g['positions'][1:]:
            if not z['open']: continue
            b = bids.get(z['j'])
            if b is not None and b <= z['stop0_25']:
                g['sell'] = dict(decided=i, due=i + 1 + st['sell_delay'], reason='ADD_STOP25', remaining=[dict(pid=z['pid'], qty=z['open'])])
                st['trace'].append(dict(i=i, gid=g['id'], event='EXIT_INTENT', reason='ADD_STOP25', lots=z['open'])); E.mark(p, i, 'ADD_STOP25', pid=z['pid'])
                return None, qty
    return why, qty


def add(t, i, st, submit):
    """EN273: at most one paid whole lot on the existing strike after the campaign net reaches arm x R0."""
    if st['pending']: return
    for g in st['groups']:
        y = g.get('add25cfg')
        if not y or g.get('add25_done') or g['closed_i'] is not None or g['sell'] is not None: continue
        p = g['anchor']; r = g['r']; sp = L4.spec_of(t)
        if p.get('warn25') is not None or C.open_minute(t, i) >= min(r.end, 895, r.flat - 4) or i >= t.n - 2: continue
        bids = {z['j']: DEC.bid(t, i, z['j']) for z in g['positions'] if z['open']}
        if any(v is None for v in bids.values()) or not E.fresh_q(t, i, p['j']): continue
        L = I24.net(sp, g, bids)
        if L < y['arm'] * g['R']: continue
        if y['confirm'] == 'INDEX_PROGRESS':
            k = C.at(t, i, 3); a = E.under(t, i, 'INDEX'); b = E.under(t, k, 'INDEX') if k is not None else None
            if a is None or b is None or g['d'] * (a - b) <= 0: continue
        g['add25_done'] = True
        plan = dict(i=i, d=g['d'], r=r, meta={}, tag='ADD25', j=p['j'],
                    limit=L4.E.down(L4.ask_of(float(t.q[i, p['j'], 3])) * (1 + r.chase)), atr=p['dec_atr'], parent=st['settings']['parent'])
        local = dict(st['settings'], add_lots20='ONE')
        if submit(t, i, st, plan, R.paise(2500), local, g=g):
            E.mark(p, i, 'ADD_INTENT25', L=round(L, 2), confirm=y['confirm'])
        return


def filled_add(g, p):
    """Freeze the added lot's own hard initial safety level at its fill."""
    if g.get('add25cfg'): p['stop0_25'] = float(p['stop']); p['add25'] = True
