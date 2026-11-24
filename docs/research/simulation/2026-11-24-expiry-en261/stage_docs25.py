"""Prepend one marked round-25/26 section to shared docs without touching other agents' unstaged edits.

Staged blob  = HEAD blob bytes with the section prepended (git hash-object + update-index).
Working copy = working bytes with the same section prepended (bytes, CRLF runs preserved).
Asserts the index holds nothing else for these files and that each file's unstaged diff stat is unchanged.
Usage: python -B stage_docs25.py <section.md>
"""
import subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
DOCS = ['docs/SYSTEM_GUIDE.md', 'docs/NEXT_AGENT_PLAN.md', 'docs/HANDOVER_CHECKLIST.md', 'docs/EXPIRY_RESEARCH_EN.md']
BEGIN, END = b'<!-- EN261_278_COMPLETE_BEGIN -->', b'<!-- EN261_278_COMPLETE_END -->'


def git(*a, inp=None):
    return subprocess.run(['git', *a], cwd=ROOT, input=inp, capture_output=True, check=True).stdout


def unstaged(f): return git('diff', '--numstat', '--', f).decode().strip()


def main():
    body = Path(sys.argv[1]).read_bytes().replace(b'\r\n', b'\n').strip(b'\n')
    block = BEGIN + b'\n' + body + b'\n' + END + b'\n\n'
    for f in DOCS: assert not git('diff', '--cached', '--name-only', '--', f).strip(), f
    before = {f: unstaged(f) for f in DOCS}
    for f in DOCS:
        head = git('show', 'HEAD:' + f); assert BEGIN not in head, f
        sha = git('hash-object', '-w', '--stdin', inp=block + head).decode().strip()
        mode = git('ls-files', '-s', '--', f).decode().split()[0]
        git('update-index', '--cacheinfo', f'{mode},{sha},{f}')
        p = ROOT / f; work = p.read_bytes(); assert BEGIN not in work, f
        p.write_bytes(block + work)
    after = {f: unstaged(f) for f in DOCS}
    for f in DOCS:
        print(f, 'unstaged before', before[f] or '(none)', 'after', after[f] or '(none)')
        assert before[f] == after[f], f
    print('STAGED', len(DOCS))


if __name__ == '__main__':
    main()
