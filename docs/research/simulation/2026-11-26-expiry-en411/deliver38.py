"""Post-score delivery/manifest only; no hypothesis selection or trading decisions."""
import ast
from pathlib import Path
import hashlib
import json
import round38c as V
from round38c import Q,Run


def main():
    V.guard()
    verification=Q.read(Q.HERE/'verification.json');supp=Q.read(Q.HERE/'supplemental-verification.json')
    assert verification['status']==supp['status']=='PASS'
    assert verification['counts']['ledgers']==86 and verification['archive']['restored_and_decoded']==86
    results=Q.read(Q.HERE/'results.json')
    assert not any(s['verdict']=='DEVELOPMENT_SUCCESSOR_SCREEN_PASS' for s in results['screens'].values())
    for p in Q.HERE.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
    before=V.BASE_READ(Q.HERE/'ledger-index.json');after=Q.read(Q.HERE/'ledger-index.json')
    summary_changes=[k for k in after if after[k]['summary']!=before[k]['summary']]
    maximum_budget=maximum_commitment=0
    for item in after.values():
        ledger=Run.read_case(item['id'],item['underlying'])
        for rows in list(ledger['independent'].values())+[r for ctls in ledger['wallets'].values() for r in ctls.values()]:
            maximum_budget=max(maximum_budget,max(d['budget'] for d in rows))
            maximum_commitment=max(maximum_commitment,max(d['commitment'] for d in rows))
    size=sum(p.stat().st_size for p in (Q.HERE/'_local').rglob('*') if p.is_file())
    Q.atomic(Q.HERE/'qualification.json',dict(status='NO_SUCCESSOR',prospective_qualified=False,
        families=10,primary_variations=40,controls=3,accepted_books=86,
        reviewed_round37='08f51621',freeze_v1='3539c5c9',freeze_v2='72bdd70a',accepted_freeze='c6b756d2',
        scope='197 exposed NIFTY / 63 exposed SENSEX sessions; normalized bar lifecycle, separate index wallets.',
        maximum_session_budget_rupees=maximum_budget/100,maximum_session_commitment_rupees=maximum_commitment/100,
        corrected_v2_v3_summary_changes=summary_changes,
        research_evidence_local_bytes=size,runtime_changes=False,pushed=False,deployed=False,
        improvements='EN413:0004 saves one July 21 2026 entry; not successor evidence.',
        limitations=['Historical dated lot/tariff identities unverified','Synthetic candle fill/capacity, no exchange queue',
                     'All dates already studied','Inherited B feature/safety implementation, independently checked accounting/new conditions only']))
    report=Q.HERE/'REPORT.md';text=report.read_text(encoding='utf-8')
    text=text.replace('Entry +1 minute independent','All purchases +1 minute, independent')
    marker='## Accepted-version and account clarification'
    if marker not in text:
        text+='\n'+marker+'\n\n'
        text+='Accepted code freeze: **c6b756d2**; final index: **ledger-index-v3.json**. Older ledger-index.json and verification-v2.json are deliberately preserved V2 evidence. Read RECOVERY_V2.md and RECOVERY_V3.md for both corrected implementation mappings. Parameters and pass criteria were not tuned after money.\n\n'
        text+='The delayed-purchase arm moves both initial buys and additions one minute later. It is not an isolated initial-order latency experiment. PRIMARY and AUTHORIZED10 continuous wallet results are separate from independent-session results. A larger adverse net can reflect refused trades; ANATOMY.json separates common exact entry/quantity tranches and exclusive fills.\n\n'
        text+='| PRIMARY continuous account | Ordinary | Adverse | Ordinary marked DD | Studied 2026 ordinary |\n|---|---:|---:|---:|---:|\n'
        for cid,u in [('B','NIFTY'),('EN413:0004','NIFTY'),('CTL:FIXED:5000','NIFTY'),('B','SENSEX')]:
            s=after[cid+'|'+u]['summary'];a=s['ordinary']['wallets']['PRIMARY'];b=s['adverse']['wallets']['PRIMARY']
            text+=f"| {u} {cid} | {a['net']:,.2f} | {b['net']:,.2f} | {a['marked_drawdown']:,.2f} | {a['years'].get('2026',0):,.2f} |\n"
        text+='\nThe larger-size control is not a lower-risk successor. EN413:0004 changes one exposed date and weakens delayed-purchase performance relative to B. No variant is prospectively qualified. See REVIEW38.md for the diagnosis, LESSONS38.md for all family changes, and TRADE_CASE38.md for saved losses and failed tail comparisons.\n'
        report.write_text(text,encoding='utf-8',newline='\n')
    files={p.relative_to(Q.HERE).as_posix():Q.sha(p) for p in sorted(Q.HERE.rglob('*'))
           if p.is_file() and '_local' not in p.parts and '__pycache__' not in p.parts and p.name!='FINAL_MANIFEST.json'}
    Q.atomic(Q.HERE/'FINAL_MANIFEST.json',dict(status='COMPLETE_DEV_RESEARCH_NO_SUCCESSOR',files=files,
        accepted_index='ledger-index-v3.json',accepted_code_freeze='c6b756d2',
        verification=verification['counts'],supplemental=supp['counts'],v3_summary_changes=summary_changes,
        new_runtime_source_files=0,source_atlas_modules=315,raw_archive=verification['archive']))
    print('Complete:',len(files),'tracked delivery files;',len(summary_changes),'V2/V3 summary changes;',size,'local evidence bytes',flush=True)


if __name__=='__main__':main()
