"""Publish the registered corrected diagnostic-reference view; raw15 untouched."""
import run16 as X

def main():
    X.verify_freeze();audit=X.read(X.HERE/'reference-audit16.json');assert audit['status']=='PASS' and audit['candidate_financial_results_and_nominations_unchanged']
    A=X.A;raw=A.Records(A.read(A.HERE/'ledger-index15.json'));fixed=X.read(X.HERE/'corrected-references15.json.gz')
    class View:
        def __iter__(self):return iter(raw)
        def __len__(self):return len(raw)
        def __contains__(self,k):return k in raw
        def __getitem__(self,k):return fixed[k] if k in fixed else raw[k]
    original=A.Records;A.Records=lambda index:View()
    try:__import__('report15').main()
    finally:A.Records=original
    note='Final presentation uses registered corrected REF:N/REF:B1 strict runner clocks. Raw15 archive is preserved; all candidate/control economics and checks are unchanged. See ../2026-11-23-expiry-en181/reference-audit16.json.\n\n'
    for name in ('ANATOMY15.md','ANATOMY15-tables.md','COMPONENTS15.md'):
        p=A.HERE/name;s=p.read_text(encoding='utf-8');i=s.index('\n')+1;p.write_text(s[:i]+'\n'+note+s[i:].lstrip('\n'),encoding='utf-8')
    X.atomic(X.HERE/'final-view15.json',dict(status='PASS',raw15_archive_sha=A.read(A.HERE/'archive15.json')['sha256'],corrected_reference_archive_sha=X.sha(X.HERE/'corrected-references15.json.gz'),replaced_reference_keys=list(fixed),candidates_unchanged=True,source_sha=X.source_sha(__file__)))
    print('PUBLISHED CORRECTED DIAGNOSTIC VIEW;raw15 untouched',flush=True)

if __name__=='__main__':main()
