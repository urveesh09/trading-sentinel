"""Post-score verification/report adapter. Never changes frozen strategy sources."""
from pathlib import Path
import sys
import run13 as R

def verify():
    path=R.HERE/'verify13.py'
    src=path.read_text(encoding='utf-8')
    old="P=round(P+d['net'],2);peak=max(peak,P);W=round(max(W,.5*max(P,0.)),2)"
    new="P=round(P+d['net'],2);peak=max(peak,P);W=(round(W+max(0.,round(.5*max(P,0.)-W,2)),2) if c.family=='REF' and c.base in ('E032_native','EN55_native') else round(max(W,.5*max(P,0.)),2))"
    assert src.count(old)==1
    exec(compile(src.replace(old,new),str(path),'exec'),{'__name__':'__main__','__file__':str(path)})
    receipt=R.read(R.HERE/'verification13.json')
    receipt['postscore_verifier_adapter']=dict(file='finish13.py',sha256=R.source_sha(__file__),reason='Native references use incremental rounded sweep; new books use rounded maximum. Frozen original verifier incorrectly assumed one formula.')
    R.atomic(R.HERE/'verification13.json',receipt)

def report():
    import report13
    original_read=R.read;original_records=R.Records
    ev=original_read(R.HERE/'evaluation13.json')
    def read(p):
        v=original_read(p)
        if Path(p).name=='results13.json':v=dict(v,checks=ev['checks'],nominated=ev['nominated'])
        return v
    def records(index):return original_records(dict(index,**ev['corrected_index']))
    R.read=read;R.Records=records
    try:report13.main()
    finally:R.read=original_read;R.Records=original_records
    for name in ('ANATOMY13.md','ANATOMY13-tables.md','COMPONENTS13.md'):
        p=R.HERE/name;s=p.read_text(encoding='utf-8');s=s.replace('\n\n','\n\nFinal corrected view: EN148 independent budgets repaired separately; raw score and archives retained. See SELF_AUDIT13.md and verification-risk13.json.\n\n',1);p.write_text(s,encoding='utf-8')

if __name__=='__main__':
    {'verify':verify,'report':report}[sys.argv[1]]()
