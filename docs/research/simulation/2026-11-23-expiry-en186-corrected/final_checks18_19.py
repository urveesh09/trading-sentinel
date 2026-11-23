"""Verify frozen sources, final receipts, documentation and portable-artifact hashes."""
from pathlib import Path
import hashlib,re,sys,platform,subprocess,json
import run18 as Q
sys.path.insert(0,str(Q.HERE.parent/'2026-11-23-expiry-en196-capacity'))
import run19 as X

REPO=Q.HERE.parents[3]
EXCLUDED={'artifacts18_19.json'}

def files():
    found=[]
    for root in (Q.HERE,X.HERE):
        for p in root.rglob('*'):
            if p.is_file() and '_local' not in p.parts and '__pycache__' not in p.parts and p.name not in EXCLUDED:found.append(p)
    found.append(REPO/'docs/EXPIRY_RESEARCH_EN186_EN195.md')
    return sorted(found)

def digest(p):
    raw=p.read_bytes()
    if p.suffix in ('.py','.md','.json'):raw=raw.replace(b'\r\n',b'\n')
    return hashlib.sha256(raw).hexdigest()

def docs_check(pending_manifest=False):
    paths=[p for p in files() if p.suffix=='.md'];links=tables=0
    for p in paths:
        text=p.read_text(encoding='utf-8');width=None
        for line in text.splitlines():
            if line.startswith('|'):
                n=len(re.split(r'(?<!\\)\|',line))-2
                if width is None:width=n;tables+=1
                assert n==width,(p.name,line[:120],n,width)
            else:width=None
        for match in re.finditer(r'\[[^\]\n]+\]\(([^)\n]+)\)',text):
            target=match.group(1)
            if '://' in target or target.startswith('#'):continue
            target=target.split('#')[0];dest=p.parent/target
            assert dest.exists() or pending_manifest and dest==Q.HERE/'artifacts18_19.json',(p.name,target)
            links+=1
    return dict(markdown_files=len(paths),local_links=links,tables=tables)

def main():
    Q.verify_freeze();X.verify_freeze();checks={}
    for root,names in ((Q.HERE,('verification18.json','independent-screens18.json','alias-verification18.json','restart-verification18.json','put-symmetry18.json','archive-portability18.json','stress18.json','stress-archives18.json')),
                       (X.HERE,('verification19.json','independent-screens19.json','stress19.json','stress-archives19.json'))):
        for name in names:
            a=Q.read(root/name);assert a['status']=='PASS';checks[name]=Q.sha(root/name)
    assert Q.read(Q.HERE/'results18.json')['nominated']==Q.read(X.HERE/'results19.json')['nominated']==[]
    assert Q.read(X.HERE/'independent-screens19.json')['joint_nominees']==[]
    tests={}
    for root,n in ((Q.HERE,18),(X.HERE,19)):
        p=root/f'_local/final-tests{n}.log';s=p.read_text(encoding='utf-8');count=45 if n==18 else 4
        assert f'Ran {count} tests' in s and s.rstrip().endswith('OK');tests[str(n)]=dict(count=count,log_sha=Q.sha(p),observed_exit=0)
    for root,v in ((Q.HERE,18),(X.HERE,19)):
        for part in Q.read(root/f'stress-archives{v}.json')['parts']:assert Q.sha(root/part['file'])==part['sha256']
    assert subprocess.check_output(['git','diff','--','docs/SYSTEM_CODE_ATLAS.md'],cwd=REPO)==b''
    doc=docs_check(pending_manifest=True)
    receipt=dict(status='PASS',tests=tests,receipts=checks,documentation=doc,source_freezes=['66c9686a','8a652c5d'],
        final_source_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=REPO).decode().strip(),python=sys.version,executable=sys.executable,platform=platform.platform(),
        engine_suite_run=False,runtime_modules=315,scope='Dev research only,all history exposed,no push/deployment',source_sha=Q.source_sha(__file__))
    Q.atomic(Q.HERE/'final-checks18_19.json',receipt)
    manifest={str(p.relative_to(REPO)).replace('\\','/'):dict(sha256=digest(p),bytes=p.stat().st_size,normalization='LF' if p.suffix in ('.py','.md','.json') else 'RAW') for p in files()}
    Q.atomic(Q.HERE/'artifacts18_19.json',dict(files=manifest,excludes=['self','_local','__pycache__'],status='PASS'))
    assert docs_check()==doc
    print('FINAL CHECKS PASS',len(manifest),doc,flush=True)

if __name__=='__main__':main()
