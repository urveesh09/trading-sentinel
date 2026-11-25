"""Generate asserted inert extension; immutable engine31 is never edited."""
from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent


def main():
    source=HERE.parent/'2026-11-25-expiry-en324/engine31.py'
    text=source.read_text(encoding='utf-8');edits=[]
    def edit(old,new,count=1):
        nonlocal text
        assert text.count(old)==count,(old,text.count(old),count)
        text=text.replace(old,new);edits.append(dict(old=old,new=new,count=count))
    edit('import hooks31 as H29','import hooks32 as H29')
    edit("if o is None or i < o['due'] or C24.open_minute(t, i) >= 930: continue",
         "if o is None or i < o['due'] or C24.open_minute(t, i) >= 930 or not H29.sell_ready(t, i, st): continue")
    edit("        for g in active:\n", "        if not H29.policy_due(t, i, st, planmap): continue\n        for g in active:\n")
    edit("else decide22(t, i, st, g, bids)","else H29.native_decide(t, i, st, g, bids, decide22)")
    edit("DATA24.original_pick(t, i, raw, R.rupees(room), R.rupees(R.free(b)))",
         "H29.original_pick(t, i, raw, R.rupees(room), R.rupees(R.free(b)))")
    (HERE/'engine32.py').write_text(text,encoding='utf-8',newline='\n')
    out=dict(parent_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),edits=edits)
    (HERE/'engine-changes32.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('engine32 generated',len(edits),'asserted inert edits')


if __name__=='__main__':main()
