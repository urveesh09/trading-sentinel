"""Corrected round-26 verifier entry point; verify26.py is frozen (freeze26.json) and stays unchanged.

Correction (first run retained as _local/verify26-failed1.log): verify26.rules capped a retried EN276 fill at the
retry bar's ask, but a retry deliberately keeps the limit fixed at the campaign's FIRST decision. The limit check
now uses the first BUY_INTENT bar of the campaign. Every other check is unchanged. No ledger, score or screen
is touched."""
import verify26 as VV
L4 = VV.L4; F = VV.F
ORIG = VV.rules


def rules(t, d, c):
    s = F.settings(c)
    if not s.get('retry26'): return ORIG(t, d, c)
    x = s['limit26']; n = 0; first = {}
    for e in d['trace']:
        if e['event'] == 'BUY_INTENT': first.setdefault(e['gid'], e['i'])
    for e in d['bank']['events']:
        if e['side'] != 'BUY': continue
        i0 = first[e['gid']]; cap0 = L4.E.down(L4.ask_of(float(t.q[i0, e['j'], 3])) * (1 + x['cap']))
        assert e['price'] <= cap0 + 1e-9, (c.id, t.day, e); n += 1
    return n + ORIG_RETRY(t, d, c)


def ORIG_RETRY(t, d, c):
    """The retry-window / trend-state checks of verify26.rules (limit part replaced above)."""
    s = F.settings(c); y = s['retry26']; n = 0; first = {}
    assert sum(e['event'] == 'BUY_INTENT' for e in d['trace']) <= 6 and len(d['groups']) <= 2
    for e in d['trace']:
        if e['event'] == 'BUY_INTENT': first.setdefault(e['gid'], e['i'])
        if e['event'] == 'RETRY26':
            i = e['i']; gs = [g for g in d['groups'] if g['id'] == e['gid']]
            assert float(t.minute[i]) - float(t.minute[first[e['gid']]]) <= y['W']
            assert VV.G.router_states(t, y['b'], y['w']).get(i) == 'TREND'
            if gs:
                dd = gs[0]['d']; assert dd * (t.close[i] - t.close[i - 10]) > 0 and dd * (t.f[i, 3] - t.f[i - 10, 3]) > 0
            n += 1
    return n


VV.rules = rules
if __name__ == '__main__': VV.main()
