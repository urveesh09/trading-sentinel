"""Presentation corrections only; frozen scorers, archives and gates untouched."""
import re
import run16 as X
import publish15
import report16


def main():
    X.verify_freeze()
    publish15.main()
    report16.main()
    # Frozen report16 inherited two report15 labels. Correct their presentation
    # explicitly here rather than changing registered source after scoring.
    old = X.HERE / 'ANATOMY15-tables.md'
    new = X.HERE / 'ANATOMY16-tables.md'
    old.replace(new)
    p = X.HERE / 'ANATOMY16.md'
    s = p.read_text(encoding='utf-8')
    p.write_text('# EN181–EN185 anatomy\n' + s.split('\n', 1)[1], encoding='utf-8')
    outputs = []
    pattern = r'((?:EN\d+:\d+|REF:[A-Z0-9_]+)(?::[A-Z0-9_]+)*)\|(NIFTY|SENSEX_TRANSPORT|SENSEX|BOTH)'
    for module, version in ((X.A, 15), (X, 16)):
        for name in (f'ANATOMY{version}.md', f'ANATOMY{version}-tables.md', f'COMPONENTS{version}.md'):
            path = module.HERE / name
            text = re.sub(pattern, lambda m: m[1] + r'\|' + m[2], path.read_text(encoding='utf-8'))
            width = None
            for line in text.splitlines():
                if not line.startswith('|'):
                    continue
                n = len(re.split(r'(?<!\\)\|', line))
                if width is None:
                    width = n
                assert n == width, (name, n, width, line)
            path.write_text(text, encoding='utf-8')
            outputs.append(dict(file=str(path.relative_to(X.HERE.parents[3])), sha256=X.source_sha(path)))
    X.atomic(X.HERE / 'presentation-corrections16.json', dict(
        status='PASS', financial_changes=False, nomination_changes=False,
        changes=['Correct extra-family title/table filename', 'Escape cohort separators inside Markdown table cells'],
        outputs=outputs, source_sha=X.source_sha(__file__)))
    print('FINAL PRESENTATION PASS', flush=True)


if __name__ == '__main__':
    main()
