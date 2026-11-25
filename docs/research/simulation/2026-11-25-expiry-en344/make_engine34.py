"""Generate default-off extensions beside immutable engine32."""
from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent


def main():
    p=HERE.parent/'2026-11-25-expiry-en329/engine32.py';text=p.read_text(encoding='utf-8');edits=[]
    def edit(old,new,count=1):
        nonlocal text
        assert text.count(old)==count,(old,text.count(old));text=text.replace(old,new);edits.append(dict(old=old,new=new,count=count))
    edit('import hooks32 as H29','import hooks34 as H29')
    edit('H29.entry(t, i, raw, local_entry_settings, entry_plan)','H29.entry(t, i, raw, local_entry_settings, entry_plan, st=st)')
    edit("def submit(t, i, st, plan, cap, settings, g=None, wing=False):\n", "def submit(t, i, st, plan, cap, settings, g=None, wing=False):\n    settings = H29.order_settings(st, plan, settings, g)\n")
    edit("if settings.get('r25'): H25.add(t, i, st, submit)","if settings.get('r25') and H29.legacy_add(st): H25.add(t, i, st, submit)",2)
    start=text.index('        try:\n            if H29.closed_gate(');end=text.index('        finally:\n',start)
    block=text[start+len('        try:\n'):end]
    replacement='        try:\n            for pass34 in range(H29.admission_passes(st)):\n'+''.join('    '+line if line.strip() else line for line in block.splitlines(keepends=True))
    text=text[:start]+replacement+text[end:];edits.append(dict(kind='ADMISSION_LOOP',default_passes=1))
    (HERE/'engine34.py').write_text(text,encoding='utf-8',newline='\n')
    (HERE/'engine-changes34.json').write_text(json.dumps(dict(parent_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),edits=edits),indent=2)+'\n',encoding='utf-8',newline='\n')
    print('ENGINE34',len(edits),'asserted extension groups')


if __name__=='__main__':main()
