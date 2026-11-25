"""Generate engine29.py from the frozen engine27.py by counted, exact text edits (provenance in engine-changes29.json).
Every inserted call goes to hooks29, which is the identity unless settings carry 'r29'."""
from pathlib import Path
import hashlib, json
HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '2026-11-24-expiry-en279' / 'engine27.py'

ENTRY_START = "        if active or st['pending'] or blocked(t, i, st) or st['bank']['budget'] <= 0:\n"
ENTRY_END = "    if end < t.n: return dict(complete=False, state=st)\n"

EDITS = [
    ('"""Source-isolated round27 engine.', '"""Round-29 engine: engine27 plus inert hooks29 calls (make_engine29.py). Source-isolated round27 engine.'),
    ("import hooks27 as H25\n", "import hooks27 as H25\nimport hooks29 as H29\n"),
    ("'ADD_STOP25', 'DOUBLE_HALF27')", "'ADD_STOP25', 'DOUBLE_HALF27', 'BANK29', 'SAT_STOP29')"),
    ("    H25.opened(t, i, st, g, order)\n", "    H25.opened(t, i, st, g, order)\n    H29.opened(t, i, st, g, order)\n"),
    ("    n0 = H25.initial_lots(t, i, st, plan, settings, g, n0, limit, lotcap, room)\n",
     "    n0 = H25.initial_lots(t, i, st, plan, settings, g, n0, limit, lotcap, room)\n    n0 = H29.initial_lots(t, i, st, plan, settings, g, n0, limit, lotcap, room)\n"),
    ("    H25.submitted(t, i, st, o)\n", "    H25.submitted(t, i, st, o)\n    H29.submitted(t, i, st, o)\n"),
    ("        if i < o['due']: left.append(o); continue\n        R.release(b, o['reservation']); plan = o['plan'];",
     "        if i < o['due']: left.append(o); continue\n        o = H29.presend(t, i, st, o)\n        if o is None: continue\n        R.release(b, o['reservation']); plan = o['plan'];"),
    ("        if not valid or not n:\n", "        if valid and n: n = H29.fill(t, i, st, g, o, n, px)\n        if not valid or not n:\n"),
    ("st['trace'].append(dict(i=i, event='CAMPAIGN_COMPONENT_CLOSED', gid=g['id']))",
     "st['trace'].append(dict(i=i, event='CAMPAIGN_COMPONENT_CLOSED', gid=g['id'])); H29.closed(t, i, st, g)"),
    ("            if settings.get('r25') or settings.get('r27'): why, qty = H25.after(t, i, st, g, bids, why, qty)\n",
     "            if settings.get('r25') or settings.get('r27'): why, qty = H25.after(t, i, st, g, bids, why, qty)\n            why, qty = H29.after(t, i, st, g, bids, why, qty)\n"),
    ("        if any(g['sell'] is not None for g in st['groups']): continue\n", "        if H29.sell_wait(t, i, st, planmap): continue\n"),
    ("        additions(t, i, st)\n        if settings.get('r25'): H25.add(t, i, st, submit)\n",
     "        if not H29.late(st):\n            additions(t, i, st)\n            if settings.get('r25'): H25.add(t, i, st, submit)\n            H29.add(t, i, st, submit)\n"),
    (ENTRY_START, "        if H29.closed_gate(t, i, st, active, blocked(t, i, st), planmap, submit):\n"),
    ("        if i not in planmap or st['campaigns'] >= settings.get('campaign_limit24', 2) or t.minute[i] < st['cooldown'] or i >= t.n - 1: continue\n"
     "        raw = planmap[i]; cap = R.paise(1250 if raw.get('meta', {}).get('retry24') else settings['initial_cap'])\n",
     "        raw = H29.candidate(t, i, st, planmap)\n"
     "        if raw is None or st['campaigns'] >= settings.get('campaign_limit24', 2) or H29.cooling(t, i, st, raw) or i >= t.n - 1: continue\n"
     "        cap = R.paise(1250 if raw.get('meta', {}).get('retry24') else settings['initial_cap']); cap = H29.plan_cap(t, i, st, raw, cap)\n"),
    ("        plan = entry_plan(t, i, raw, local_entry_settings)\n", "        plan = H29.entry(t, i, raw, local_entry_settings, entry_plan)\n"),
    ("    if settings.get('r25'): final['diag25'] = st.get('diag25', [])\n",
     "    if settings.get('r25'): final['diag25'] = st.get('diag25', [])\n    if settings.get('r29'): final['diag29'] = st.get('diag29', [])\n"),
]
FINALLY = ("        finally:\n            if H29.late(st):\n                additions(t, i, st)\n"
           "                if settings.get('r25'): H25.add(t, i, st, submit)\n                H29.add(t, i, st, submit)\n")


def build():
    src = SRC.read_text(encoding='utf-8'); out = src; log = []
    for a, b in EDITS:
        assert out.count(a) == 1, (a[:80], out.count(a))
        out = out.replace(a, b); log.append(dict(old=a, new=b, count=1))
    # Wrap the entry section in try/finally so that, in late-add mode, additions run after this bar's entries
    # on every path out of the section (each `continue` included). Identity: late() is False without conc29.
    s = out.index("        if H29.closed_gate("); e = out.index(ENTRY_END)
    body = out[s:e]
    assert body.endswith('\n')
    wrapped = "        try:\n" + ''.join('    ' + ln if ln.strip() else ln for ln in body.splitlines(True)) + FINALLY
    out = out[:s] + wrapped + out[e:]
    log.append(dict(old='entry section', new='try: <entry section> finally: late additions', count=1))
    (HERE / 'engine29.py').write_text(out, encoding='utf-8')
    json.dump(dict(source=str(SRC.name), source_sha256=hashlib.sha256(src.encode()).hexdigest(),
                   output_sha256=hashlib.sha256(out.encode()).hexdigest(), edits=log), open(HERE / 'engine-changes29.json', 'w'), indent=1)
    print('engine29 written', len(log), 'edits')


if __name__ == '__main__': build()
