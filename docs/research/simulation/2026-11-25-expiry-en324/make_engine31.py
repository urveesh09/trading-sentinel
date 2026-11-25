"""Exact inert quote-clock hooks over immutable round30; count every replacement."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
src=(HERE.parent/'2026-11-25-expiry-en314/engine30.py').read_text(encoding='utf-8')
changes=[
 ('import hooks30 as H29','import hooks31 as H29'),
 ("    limit = plan.get('limit', 0.)","    ask = H29.ask(t, i, st, plan, ask)\n    limit = plan.get('limit', 0.)"),
 ("    if n and settings.get('spend_match'):","    n = H29.capacity(t, i, st, plan, n0, n)\n    if n and settings.get('spend_match'):"),
 ("        o = H29.presend(t, i, st, o)","        ready31 = H29.buy_ready(t, i, st, o)\n        if ready31 == 'WAIT': left.append(o); continue\n        if ready31 == 'DROP':\n            R.release(b, o['reservation']); st['trace'].append(dict(i=i, event='BUY_NO_QUOTE31', gid=o['gid'])); continue\n        o = H29.presend(t, i, st, o)"),
 ("        used = {}; process_sells(t, i, st, scenario, used); process_buys(t, i, st, scenario, used)","        H29.tick(t, i, st)\n        used = {}; process_sells(t, i, st, scenario, used); process_buys(t, i, st, scenario, used)"),
 ("and not H25.urgent(st): continue","and not H25.urgent(st) and not (settings.get('r31') or {}).get('quote'): continue"),
 ("    return final","    if (settings.get('r31') or {}).get('quote'): final['quote31'] = dict(fills=st.get('quote31_fills', []), debits=st.get('quote31_debits', {}))\n    return final"),
]
rows=[]
for a,b in changes:
 assert src.count(a)==1,(a,src.count(a));src=src.replace(a,b);rows.append(dict(before=a,after=b))
(HERE/'engine31.py').write_text(src,encoding='utf-8',newline='\n')
(HERE/'engine-changes31.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8',newline='\n')
print('ENGINE31',len(rows),'asserted inert edits')
