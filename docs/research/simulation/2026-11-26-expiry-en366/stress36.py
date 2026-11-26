"""Round-36 stress (after the score): every active primary context and its comparator.

Arms (each a complete ledger: three fill scenarios, independent sessions and continuous wallets):
  SPREAD2      doubled synthetic spread (inherited spread27 scope)
  PART5        5% bar-volume participation
  JOINT1       minute: entry +1 and sell +1 minute together; native: arrival +3 s on both sides
  EXIT_LATE5   every sale request delayed 5 bars (minute) / 60 s (native): exits unavailable for a while
  POLL_p_f     native only: coherent outer polling period p, phase f (polling34b) for 5/0, 5/2, 15/0, 15/7
Ordinary/adverse/catastrophe, entry/sell +1 and native arrival 1/3/10/60 are already arms of the
primary ledgers. Controllers: PRIMARY and LEGACY (AUTHORIZED10 too for EN379/EN380).
Atomic files are checkpointed by (case, arm, lane, index, controller); a completed file is reused.
"""
from concurrent.futures import ProcessPoolExecutor
from contextlib import nullcontext
from copy import deepcopy
import hashlib, sys
import round36 as R
import families36 as F
import run36 as Q

P = R.P; OUT = R.HERE / '_local/stress36'; INDEX = R.HERE / 'stress-index36.json'
ARMS = ('SPREAD2', 'PART5', 'JOINT1', 'EXIT_LATE5', 'POLL_5_0', 'POLL_5_2', 'POLL_15_0', 'POLL_15_7')


def active():
    """Cases with >=1 funded primary campaign, plus their comparators (from the primary index)."""
    ix = R.read(R.HERE / 'ledger-index36.json'); live = set()
    for k, v in ix.items():
        cid = k.split('|')[0]
        z = R.read(Q.CACHE / v['file'])
        if any(d['groups'] for d in z['days']['ordinary']): live.add(cid)
    out = set(live)
    for cid in live:
        c = F.REG.get(cid)
        if c is not None and c.comparator: out.add(c.comparator)
    return sorted(x for x in out if x in F.REG and F.REG[x].kind != 'REFERENCE')


def run_arm(c, arm, book, ctl):
    s0 = Q.settings(c, bool(book and getattr(book[0], 'native32', False)), ctl)
    native = bool(book and getattr(book[0], 'native32', False))
    if arm.startswith('POLL') and not native: return None
    orig = Q.engine_run
    def er(t, cc, s, scenario='adverse', cash=30000, budget=None, **kw):
        s = deepcopy(s)
        if arm == 'SPREAD2': s['spread27'] = 2
        if arm == 'PART5': kw['participation_override'] = .05
        if arm == 'JOINT1':
            if native: kw['arrival_seconds'] = kw.get('arrival_seconds', 1) + 3
            else: kw['entry_delay'] = kw.get('entry_delay', 0) + 1; kw['sell_delay'] = kw.get('sell_delay', 0) + 1
        if arm == 'EXIT_LATE5': kw['sell_delay'] = kw.get('sell_delay', 0) + (60 if native else 5)
        poll = nullcontext()
        if arm.startswith('POLL'):
            import polling34b as POLL
            _, p, f = arm.split('_'); poll = POLL.polling(int(p), int(f))
        with poll: return orig(t, c, s, scenario, cash, budget, **kw)
    Q.engine_run = er
    try: return Q.score_one(book, c, ctl)
    finally: Q.engine_run = orig


def worker(cid):
    Q.load_heads(); c = F.REG[cid]; ix = {}
    for lane, u, b in Q.jobs(c):
        for arm in ARMS:
            for ctl in Q.controllers(c):
                k = '|'.join((cid, arm, lane, u, ctl)); name = hashlib.sha256(k.encode()).hexdigest()[:24] + '.json.gz'; p = OUT / name
                if not p.exists():
                    z = run_arm(c, arm, b, ctl)
                    if z is None: continue
                    R.atomic(p, R.clean(z))
                ix[k] = dict(file=name, sha256=R.sha(p))
    return cid, ix


def main(workers=1):
    Q.verify_freeze(); OUT.mkdir(parents=True, exist_ok=True); ids = active(); ix = R.read(INDEX) if INDEX.exists() else {}
    with ProcessPoolExecutor(workers) as ex:
        for cid, items in ex.map(worker, ids):
            ix.update(items); R.atomic(INDEX, ix); print('stress36', cid, len(items), flush=True)
    R.atomic(R.HERE / 'stress36.json', dict(status='PASS', cases=len(ids), files=len(ix), arms=list(ARMS)))


if __name__ == '__main__':
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
