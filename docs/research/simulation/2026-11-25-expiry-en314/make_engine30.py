"""Counted extension of immutable engine29, generated before the executable freeze."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
src=(HERE.parent/'2026-11-25-expiry-en299/engine29.py').read_text(encoding='utf-8')
edits=[
 ('import hooks29 as H29','import hooks30 as H29'),
 ('    cap = H25.quota_cap(t, i, st, plan, cap, g)','    cap = H25.quota_cap(t, i, st, plan, cap, g)\n    cap = H29.quota_cap(t, i, st, plan, cap, g)'),
 ("    if settings.get('r29'): final['diag29'] = st.get('diag29', [])", "    if settings.get('r29'): final['diag29'] = st.get('diag29', [])\n    if settings.get('r30'): final['diag30'] = st.get('diag30', [])"),
]
rows=[]
for a,b in edits:
 assert src.count(a)==1,(a,src.count(a))
 src=src.replace(a,b);rows.append(dict(before=a,after=b))
(HERE/'engine30.py').write_text(src,encoding='utf-8',newline='\n')
(HERE/'engine-changes30.json').write_text(json.dumps(dict(edits=rows),indent=2)+'\n',encoding='utf-8',newline='\n')
print('ENGINE30',len(rows),'asserted edits')
