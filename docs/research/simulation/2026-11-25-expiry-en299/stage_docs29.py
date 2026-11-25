"""Prefix-only staging of a round-29 section into the four shared guides, preserving other agents' dirty working tails.

    python -B stage_docs29.py stage <PHASE> <section.md>   # prepend to the HEAD blob (index) and to the working copy
    python -B stage_docs29.py verify                       # after the commit: prefix in HEAD and working copy, tails unchanged
The index must hold nothing else staged in these files. Unstaged diffs keep exactly their previous line counts."""
from pathlib import Path
import hashlib, json, subprocess, sys
ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / '_local'
NAMES = ['SYSTEM_GUIDE.md', 'NEXT_AGENT_PLAN.md', 'HANDOVER_CHECKLIST.md', 'EXPIRY_RESEARCH_EN.md']


def git(*a, **kw): return subprocess.check_output(['git', *a], cwd=ROOT, **kw)


def numstat():
    return git('diff', '--numstat', '--', *['docs/' + n for n in NAMES], text=True)


def stage(phase, section):
    staged = git('diff', '--cached', '--name-only', '--', *['docs/' + n for n in NAMES], text=True).strip()
    assert not staged, staged
    text = Path(section).read_text(encoding='utf-8')
    prefix = ('<!-- EXPIRY_' + phase + ' -->\n' + text.rstrip('\n') + '\n\n\n').encode('utf-8'); rows = {}
    before = numstat()
    for name in NAMES:
        p = ROOT / 'docs' / name; working = p.read_bytes(); committed = git('show', 'HEAD:docs/' + name)
        rows[name] = dict(working_tail=hashlib.sha256(working).hexdigest(), committed_tail=hashlib.sha256(committed).hexdigest())
        p.write_bytes(prefix + working)
        oid = git('hash-object', '-w', '--stdin', input=prefix + committed).decode().strip()
        subprocess.run(['git', 'update-index', '--cacheinfo', '100644,' + oid + ',docs/' + name], cwd=ROOT, check=True)
    after = numstat(); assert before == after, (before, after)
    (OUT / f'doc-prefix-{phase}.bin').write_bytes(prefix)
    (OUT / f'doc-receipt-{phase}.json').write_text(json.dumps(dict(phase=phase, files=rows, numstat=after), indent=2) + '\n', encoding='utf-8')
    print('staged', phase, 'numstat unchanged')


def verify(phase):
    r = json.loads((OUT / f'doc-receipt-{phase}.json').read_text(encoding='utf-8')); prefix = (OUT / f'doc-prefix-{phase}.bin').read_bytes()
    for name, v in r['files'].items():
        a = (ROOT / 'docs' / name).read_bytes(); b = git('show', 'HEAD:docs/' + name)
        assert a.startswith(prefix) and b.startswith(prefix)
        assert hashlib.sha256(a[len(prefix):]).hexdigest() == v['working_tail'] and hashlib.sha256(b[len(prefix):]).hexdigest() == v['committed_tail']
    assert numstat() == r['numstat']
    print(git('rev-parse', 'HEAD', text=True).strip(), phase, 'documentation prefix and preserved tails PASS')


if __name__ == '__main__':
    stage(sys.argv[2], sys.argv[3]) if sys.argv[1] == 'stage' else verify(sys.argv[2])
