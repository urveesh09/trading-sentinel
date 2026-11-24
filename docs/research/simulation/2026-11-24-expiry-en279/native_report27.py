"""Date-explicit native report supplement; no new score or selection."""
import run27 as Q
import report27 as R
def main():
    ix=Q.read(Q.HERE/'ledger-index27.json');rows=['# Native candle results, date-explicit','','One-second BAR_LIFECYCLE proxy, not depth fills. All three dates exposed development.','',
      '| Configuration | Index | Date | Net | Campaigns | Entry +1 second |','|---|---|---|---:|---:|---:|']
    for k,v in sorted(ix.items()):
        if '|NATIVE_DAY|' not in k:continue
        cid,scope,und,day,controller=k.split('|');p=Q.CACHE/v['file'];assert Q.sha(p)==v['sha256'];r=Q.read(p);a=R.stats(r)
        rows.append(f"| {cid} | {und} | {day} | {a['net']:.2f} | {a['campaigns']} | {a['entry_plus1']:.2f} |")
    rows +=['','The inherited L bridge has no campaigns on these dates. Newly generated EN282 events','are separately evaluated opportunities. Missing depth does not make these executable-quote tests.']
    (Q.HERE/'NATIVE27.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
if __name__=='__main__':main()
