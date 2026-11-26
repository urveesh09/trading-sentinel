"""verify36b: versioned triage of the first real-index `post` run (verify36.py / verification36.json stay as the preserved original).

Changes against verify36.post (everything else is imported unchanged from verify36):
  1. Controller identity from effective36 risk fields (CAL36:* and reference ledgers carry no r36): r36.controller when present,
     else r29.risk29 / risk21 -> PROTECTED (22,000 floor), else the inherited legacy ladder.
  2. Frozen exit reasons: HOLD_END36, CHECK_SELL36, RUNNER_BANK36, RUNNER_TAIL36, RUNNER_TIME36 (plus BANK36 / INVALID36 / ADD36),
     with reviews read from the engine's own group history (the plugin/macro review times).
  3. decide36 rules (TARGET/STOP/HORIZON/TAIL/FLAT) and the no-earlier-trigger check only on bars the engine managed the group.
  4. Per-check, per-(family, context, lane) counts and concrete examples (key, day, gid, decision bar, my values vs ledger reason).
Finance and abstention passed in the original run and are not repeated.  No fresh reruns.
Usage: python -B verify36b.py [--filter S] [--limit N]   -> verification36b.json
"""
import sys, json, gzip, math, time, collections, copy, hashlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
import verify36 as V

TOLN = V.TOLN


class Ctx2(V.Ctx):
    """Counts plus a few examples per check and per (check, family, context, lane)."""
    def __init__(self):
        super().__init__(); self.by_dim = collections.Counter(); self.ok_dim = collections.Counter(); self.ex = collections.defaultdict(list); self.exd = collections.defaultdict(int)
        self.mm = []

    def ok(self, check, dim=None):
        self.n[check + '_ok'] += 1
        if dim is not None:
            self.ok_dim[(check,) + dim] += 1

    def bad(self, check, gating=True, dim=None, **kw):
        self.n[check + '_bad'] += 1
        if dim is not None:
            self.by_dim[(check,) + dim] += 1
        if len(self.ex[check]) < 4 and (dim is None or self.exd[(check,) + dim] < 2):
            self.ex[check].append(dict(dim=dim, **kw))
        if dim is not None:
            self.exd[(check,) + dim] += 1

    def test(self, check, cond, gating=True, dim=None, **kw):
        if cond:
            self.ok(check, dim)
        else:
            self.bad(check, gating, dim=dim, **kw)
        return bool(cond)


# ---------------------------------------------------------------- 1. controller identity
def controller_kind2(ctl, eff):
    r36 = eff.get('r36') or {}
    name = str(r36.get('controller', '') or '').upper()
    if name in ('PRIMARY', 'LEGACY', 'AUTHORIZED10'):
        return 'AUTHORIZED10' if name == 'AUTHORIZED10' else ('LEGACY' if name == 'LEGACY' and not (eff.get('r29') or {}).get('risk29') else name)
    if (eff.get('r29') or {}).get('risk29') or eff.get('risk21'):
        return 'PRIMARY'
    return 'LEGACY'


# ---------------------------------------------------------------- 2/3. rules
def policy_of(r36, c):
    x = r36.get('x') or {}
    if x.get('control') == 'V0EXIT':
        return V.parse_policy('B8_050_025')
    return V.parse_policy(x.get('policy'))


def review_bars(t, hist, native):
    """Bars of the engine's own review reads (group history minutes)."""
    out = []
    for now, L in hist:
        if native:
            k = int(np.argmin(np.abs(t.minute - now)))
            if abs(t.minute[k] - now) > 1e-6:
                continue
        else:
            h = np.flatnonzero(t.minute == now)
            if not len(h):
                continue
            k = int(h[0])
        out.append((k, float(now), L))
    return out


def bar_at_minutes_before(t, k, minutes, native):
    target = float(t.minute[k]) - minutes
    if native:
        j = int(np.searchsorted(t.minute, target - 1e-9))
        return j if 0 <= j < k else None
    return k - int(round(minutes)) if k - int(round(minutes)) >= 0 else None


def check_rules2(R, cx, key, led, tapes, REG):
    case, lane, book, ctl = V.parse_key(key); eff = V.settings_of(led); native = lane == 'SECOND'
    r36 = eff.get('r36') if eff else None
    if not r36:
        return                                                  # reference / CAL36 books: no round-36 rules
    c = REG.get(case); fam = r36.get('family'); ctxname = r36.get('context'); x = r36.get('x') or {}
    manage = dict(r36.get('manage') or {}); mk = manage.get('kind'); par = dict(x, **manage)
    control = x.get('control', '') or ''
    pol_case = policy_of(r36, c)
    if fam == 380 and pol_case is None:
        pol_case = V.parse_policy('B8_050_025')              # V0 stream policy of every EN380 book (controls omit it from x)
    dim = (fam, ('CTL' if case.startswith('CTL') else 'CELL') + '|' + str(ctxname), lane)
    for arm, rec in V.day_records(led):
        if not rec['groups']:
            continue
        if not (arm.startswith('days|ordinary') or arm.startswith('days|adverse')):
            continue                                            # independent sessions are enough for rule reading
        t = tapes.get(lane, book, rec['und'], rec['day'])
        if t is None:
            cx.bad('rules_no_tape', key=key, day=rec['day']); continue
        sp = R.L4.SPECS[rec['und']]
        for g in rec['groups']:
            nt = V.Net(R, sp, rec, g, t, native)
            pol = pol_case if (fam != 380 or (g.get('stream32') == 'AUX32' and x.get('bundle') == 'B_PLUS_V0')) else None   # EN380: only the V0 stream of the B+V0 bundle carries policy36 (Amendment A item 3: the native S15+MG bundle has no V0 stream)
            buys = [e for e in nt.ev if e['side'] == 'BUY']
            if not buys:
                continue
            first = buys[0]; j = g['positions'][0]['j']; entry = first['price']; d = g['d']
            Rg = R.E.R.rupees(R.E.R.reserve(sp, first['price'], first['lots']))
            hist = review_bars(t, g.get('history', []), native)
            # plugin reviews by the stated cadence: managed bar, fresh bids, native >= 15 s since the previous plugin review
            plug = []; last_now = None
            for (kk, nn_, L_) in hist:
                if nt.bid(kk, j) is None:
                    continue
                if native and last_now is not None and nn_ - last_now < 0.25 - 1e-9:
                    continue
                plug.append((kk, nn_, L_)); last_now = nn_
            tr_rev = [e['i'] for e in rec.get('trace', []) if e.get('event') == 'REVIEW36' and e.get('gid') == g['id']]
            if tr_rev:
                cx.test('review_cadence_matches_engine_REVIEW36_trace', [p_[0] for p_ in plug if p_[0] <= max(tr_rev)] == tr_rev, dim=dim, key=key, day=rec['day'], gid=g['id'],
                        mine_first=[p_[0] for p_ in plug][:6], trace_first=tr_rev[:6], n_mine=len([p_ for p_ in plug if p_[0] <= max(tr_rev)]), n_trace=len(tr_rev))
            sells = collections.OrderedDict()
            for e in nt.ev:
                if e['side'] == 'SELL':
                    sells.setdefault((e['decision_i'], e.get('reason')), []).append(e)
            first_decision = min([k_[0] for k_ in sells], default=None)
            # ---- adds
            adds = [e for e in buys if not e['pid'].endswith(':0')]
            if adds and fam == 378 and control != 'NO_ADD':
                gain = par.get('gain_R')
                nk = nt.at(adds[0]['decision_i'])
                cx.test('rule_ADD36', len(adds) == 1 and adds[0]['lots'] == 1 and (gain is None or (nk is not None and nk >= gain * Rg - TOLN)), dim=dim,
                        key=key, day=rec['day'], gid=g['id'], decision_bar=adds[0]['decision_i'], adds=[(e['lots']) for e in adds], net_at_decision=nk, gain_R=gain, R=Rg)
            for (k, reason), evs in sells.items():
                now = float(t.minute[k])
                if not reason or not reason.endswith('36'):
                    if reason in ('STOP', 'STRUCTURE'):
                        V.confirm_inherited_safety(R, cx, key, rec, g, t, sp, k, reason, evs, native)
                    continue
                bid = nt.bid(k, j); netc = nt.at(k); netl = nt.at(k, col=2)
                if bid is None or netc is None:
                    cx.n['rule_no_fresh_bid'] += 1; continue
                tag = 'rule_' + reason
                where = dict(key=key, day=rec['day'], gid=g['id'], decision_bar=k, reason=reason, net_close=netc, net_low=netl, R=Rg, bid=bid, entry=entry)
                age = now - g['entry_minute']
                sold = sum(e['lots'] for e in evs); before = nt.open_lots(k)            # sells decided at k fill at later bars
                kind, H, a, b = pol if pol else (None,) * 4
                # reviews up to and including this decision
                rv = [r_ for r_ in plug if r_[0] <= k]
                if reason in ('BANK36', 'HOLD_END36', 'CHECK_SELL36', 'RUNNER_BANK36', 'INVALID36'):
                    cx.test('plugin_sale_on_a_plugin_review_bar', bool(rv) and rv[-1][0] == k, dim=dim, key=key, day=rec['day'], gid=g['id'], decision_bar=k, reason=reason, last_review=rv[-1][0] if rv else None)
                if reason in ('TARGET36', 'STOP36', 'HORIZON36', 'TAIL36', 'FLAT36'):
                    if pol is None:
                        cx.bad(tag, dim=dim, why='no policy36 on this case', **where); continue
                    cx.test('rule_reason_allowed_by_policy', reason in V.ALLOWED[kind], dim=dim, policy=pol, **where)
                    if reason == 'FLAT36':
                        cx.test(tag, now >= 914 - 1e-9, dim=dim, minute=now, **where)
                    elif reason == 'HORIZON36':
                        cx.test(tag, age >= H - 1e-9, dim=dim, age=age, H=H, **where)
                    elif reason == 'TARGET36':
                        cx.test(tag, kind == 'B' and netc >= a * Rg - TOLN, dim=dim, target=None if a is None else a * Rg, **where)
                    elif reason == 'STOP36':
                        cx.test(tag, kind in ('B', 'T') and netl is not None and netl <= -b * Rg + TOLN, dim=dim, stop=None if b is None else -b * Rg, **where)
                    elif reason == 'TAIL36':
                        cx.test(tag, kind == 'T' and bid >= (1 + a) * entry - 1e-9, dim=dim, tail=None if a is None else (1 + a) * entry, **where)
                    if reason in ('TARGET36', 'HORIZON36', 'TAIL36'):
                        higher = []
                        if now >= 914:
                            higher.append('FLAT36')
                        if kind in ('B', 'T') and netl is not None and netl <= -b * Rg - TOLN:
                            higher.append('STOP36')
                        if reason == 'HORIZON36':
                            if kind == 'B' and netc >= a * Rg + TOLN:
                                higher.append('TARGET36')
                            if kind == 'T' and bid >= (1 + a) * entry + 1e-9:
                                higher.append('TAIL36')
                        cx.test('rule_priority', not higher, dim=dim, higher=higher, **where)
                elif reason == 'INVALID36':
                    cx.test(tag, netc <= -0.10 * Rg + TOLN, dim=dim, **where)
                elif reason in ('BANK36', 'HOLD_END36'):
                    arm_R = par.get('arm_R'); trig = par.get('trigger'); unarmed = control == 'UNARMED'
                    # arming happens only on reviews: the first review with net >= arm_R * R
                    arm_i = None
                    for ri, (kk, nn_, L_) in enumerate(rv):
                        m_ = nt.at(kk)
                        if m_ is not None and m_ >= arm_R * Rg - TOLN:
                            arm_i = ri; break
                    good = True; info = {}
                    if reason == 'HOLD_END36':
                        if arm_i is None:
                            good = False; info['why'] = 'never armed'
                        else:
                            now_arm = rv[arm_i][1]; held = rv[-1][1] - now_arm
                            prev_held = (rv[-2][1] - now_arm) if len(rv) >= 2 else None
                            good = held >= par.get('hold', 4) - 1e-9 and (prev_held is None or prev_held < par.get('hold', 4) - 1e-9 or arm_i == len(rv) - 1 and False)
                            info.update(minutes_since_arming=held, previous_review_minutes=prev_held, arming_bar=rv[arm_i][0])
                    else:
                        if arm_R is not None and not unarmed:
                            if arm_i is None:
                                good = False; info['why'] = 'never armed'
                        if good and trig in ('STALL', 'BOTH'):
                            hits = 0; fired = None; start = (arm_i + 1) if arm_i is not None else 0
                            seq = []
                            for ri in range(start, len(rv)):
                                kk = rv[ri][0]; k4 = bar_at_minutes_before(t, kk, 4, native)
                                v = d * (float(t.close[kk]) - float(t.close[k4])) if k4 is not None and np.isfinite([t.close[kk], t.close[k4]]).all() else np.nan
                                stall = np.isfinite(v) and v <= 0
                                hits = hits + 1 if stall else 0
                                seq.append((kk, None if not np.isfinite(v) else round(float(v), 4), hits))
                                if hits >= 2 and fired is None:
                                    fired = ri
                            if trig == 'BOTH':       # stall leg must hold at this review; the value-negative leg is a model leg (unchecked)
                                good = bool(seq) and seq[-1][0] == rv[-1][0] and seq[-1][2] >= 2
                                cx.n['rule_BANK36_model_leg_not_checked'] += 1
                            else:
                                good = fired is not None and fired == len(rv) - 1
                            info.update(stall_reads=seq[-4:], first_fire_review=None if fired is None else rv[fired][0], reviews=len(rv), arming_bar=None if arm_i is None else rv[arm_i][0])
                        elif trig == 'VALUE_NEGATIVE':
                            cx.n['rule_BANK36_model_leg_not_checked'] += 1
                    cx.test(tag, good, dim=dim, trigger=trig, arm_R=arm_R, unarmed=unarmed, **info, **where)
                elif reason in ('CHECK_SELL36', 'RUNNER_BANK36'):
                    cg = par.get('checkpoint_gain'); frac = par.get('runner_fraction'); thr = (1 + cg) * entry if cg is not None else None
                    keep = 1 if before == 1 else int(math.floor((frac or 0) * before))
                    # the checkpoint is the first review whose close bid reaches the threshold
                    cp = None
                    for (kk, nn_, L_) in rv:
                        b_ = nt.bid(kk, j)
                        if b_ is not None and thr is not None and b_ >= thr - 1e-9:
                            cp = kk; break
                    good = cp == k
                    info = dict(first_checkpoint_bar=cp, threshold=thr, lots_before=before, sold=sold, keep=keep, control=control, fraction=frac)
                    if reason == 'CHECK_SELL36':
                        good = good and sold == before
                        why_ok = control == 'SELL_ALL' or keep == 0
                        if not why_ok:
                            cx.n['rule_CHECK_SELL36_model_leg_not_checked'] += 1
                    else:
                        good = good and keep >= 1 and before > keep and sold == before - keep
                    cx.test(tag, good, dim=dim, **info, **where)
                elif reason in ('RUNNER_TAIL36', 'RUNNER_TIME36'):
                    cp = [e for kk_, ee in sells.items() for e in ee if kk_[1] == 'RUNNER_BANK36']
                    if not cp:
                        cx.bad(tag, dim=dim, why='no RUNNER_BANK36 checkpoint sale in the group', **where); continue
                    kcp = cp[0]['decision_i']; bcp = nt.bid(kcp, j); nowcp = float(t.minute[kcp])
                    if reason == 'RUNNER_TAIL36':
                        cx.test(tag, bcp is not None and bid >= 2 * bcp - 1e-9, dim=dim, checkpoint_bid=bcp, checkpoint_bar=kcp, **where)
                    else:
                        cx.test(tag, now - nowcp >= 12 - 1e-9, dim=dim, minutes_after_checkpoint=now - nowcp, checkpoint_bar=kcp, **where)
                elif reason == 'RUNNER_NOT_ADAPTED36':
                    cx.n['rule_RUNNER_NOT_ADAPTED36_noted'] += 1
                else:
                    cx.bad('rule_unknown_reason36', dim=dim, **where)
            # ---- no earlier policy trigger: only bars the engine managed the group (history), first exit, simple policies
            if pol is not None and fam not in V.MODIFIED_FAMILIES and first_decision is not None and len(g['positions']) == 1:
                kind, H, a, b = pol; missed = None
                bars = [r_ for r_ in hist if r_[0] < first_decision] if hist else [(kk, float(t.minute[kk]), None) for kk in range(first['i'], first_decision)]
                for (kk, nowk, _) in bars:
                    bid = nt.bid(kk, j)
                    if bid is None:
                        continue
                    netc = nt.at(kk); netl = nt.at(kk, col=2); trig = []
                    if nowk >= 914:
                        trig.append('FLAT')
                    if kind in ('B', 'T') and netl is not None and netl <= -b * Rg - TOLN:
                        trig.append('STOP')
                    if kind == 'B' and netc is not None and netc >= a * Rg + TOLN:
                        trig.append('TARGET')
                    if kind == 'T' and bid >= (1 + a) * entry + 1e-9:
                        trig.append('TAIL')
                    if nowk - g['entry_minute'] >= H:
                        trig.append('HORIZON')
                    if trig:
                        missed = (kk, trig, dict(net_close=netc, net_low=netl, R=Rg, bid=bid, entry=entry, age=nowk - g['entry_minute'])); break
                reasons = sorted({r_ for (_, r_) in sells})
                cx.test('rule_no_missed_trigger', missed is None, dim=dim, key=key, day=rec['day'], gid=g['id'], first_decision=first_decision, ledger_reasons=reasons, missed=missed,
                        reviews_in_history=len(hist), fill_bar=first['i'])


def main(keys_filter=None, limit=None):
    t0 = time.time()
    R = V.load_round()
    import families36
    REG = families36.REG
    cache = HERE / '_local' / 'score36'; ix = json.loads((HERE / 'ledger-index36.json').read_text())
    keys = sorted(ix)
    if keys_filter:
        keys = [k for k in keys if keys_filter in k]
    if limit:
        keys = keys[:limit]
    cx = Ctx2(); tapes = V.Tapes(R); wal = 0; kinds = collections.Counter()
    for n, key in enumerate(keys):
        case, lane, book, ctl = V.parse_key(key)
        led = json.load(gzip.open(cache / ix[key]['file'])); eff = V.settings_of(led)
        kind = controller_kind2(ctl, eff); kinds[(case.split(':')[0] if case.startswith(('CAL36', 'REF34', 'CTL36')) else 'cell', kind)] += 1
        for sc, w in led.get('wallet', {}).items():
            if eff:
                wal += V.wallet_rebuild(cx, key, sc, w, eff, kind)
            else:                                       # archived byte-copy ledgers carry no settings: infer from the path itself
                for cand in (('PRIMARY', 'LEGACY') if ctl == 'PRIMARY' else ('LEGACY', 'PRIMARY')):
                    probe = V.Ctx()
                    V.wallet_rebuild(probe, key, sc, w, eff, cand)
                    if not any(k_.endswith('_bad') or k_.startswith('wallet_carry') for k_ in probe.n):
                        kinds[('archived_inferred', cand)] += 1; wal += V.wallet_rebuild(cx, key, sc, w, eff, cand); break
                else:
                    wal += V.wallet_rebuild(cx, key, sc, w, eff, kind)
        check_rules2(R, cx, key, led, tapes, REG)
        if (n + 1) % 100 == 0:
            print('b %d/%d %.0fs' % (n + 1, len(keys), time.time() - t0), flush=True)
    dims = collections.defaultdict(dict)
    for k, v in cx.by_dim.items():
        dims[k[0]]['%s|%s|%s' % k[1:]] = dict(bad=v, ok=cx.ok_dim.get(k, 0))
    bad = {k: v for k, v in cx.n.items() if k.endswith('_bad')}
    res = dict(status='PASS' if not bad else 'FAIL', ledgers=len(keys), wallet_days=wal, controller_kinds={'%s|%s' % k: v for k, v in kinds.items()},
               counts=dict(cx.n), bad=bad, bad_by_family_context_lane=dict(dims), examples=dict(cx.ex), runtime_seconds=round(time.time() - t0, 1))
    (HERE / 'verification36b.json').write_text(json.dumps(res, indent=1, default=str))
    print('B', res['status'], bad, res['runtime_seconds'], flush=True)
    return 0 if res['status'] == 'PASS' else 1


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--filter'); ap.add_argument('--limit', type=int)
    a = ap.parse_args()
    sys.exit(main(a.filter, a.limit))
