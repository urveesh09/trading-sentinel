"""Post-score descriptive reports for round 23 (never selections), reusing report22 with the round-23 registry,
ledger index and paths: summary23.json, attribution23.json, ANATOMY23-tables.md, ANATOMY23-days.md, YEAR23.md, Y2026-23.md."""
import run23 as Q
import families23 as F
import report22 as RP

NAMES = {'summary22.json': 'summary23.json', 'attribution22.json': 'attribution23.json', 'ledger-index22.json': 'ledger-index23.json',
         'results22.json': 'results23.json', 'ANATOMY22-tables.md': 'ANATOMY23-tables.md', 'YEAR22.md': 'YEAR23.md',
         'Y2026-22.md': 'Y2026-23.md', 'ANATOMY22-days.md': 'ANATOMY23-days.md'}


class Path23:
    def __truediv__(self, n): return Q.HERE / NAMES.get(n, n)


class Q23:
    HERE = Path23(); COHORTS = Q.COHORTS; read = staticmethod(Q.read); atomic = staticmethod(Q.atomic); Records = Q.Records


def years(reg, S):
    fams = sorted({c.family for c in reg if c.kind == 'CELL'}); L = ['# Round 23 by year (adverse, independent sessions)', '']
    for u in ('NIFTY', 'SENSEX', 'BOTH'):
        ys = sorted({y for k, z in S.items() if k.endswith('|' + u) for y in z['by_year']})
        L += [f'## {u}', '', '| Book | ' + ' | '.join(ys) + ' | Total | Campaigns 2026 (won) |', '|---|' + '---:|' * (len(ys) + 2)]
        rows = [(r, S[r + '|' + u]) for r in ('REF23:P21', 'REF23:NO_ADD', 'REF23:NATIVE', 'REF23:PARENT_FIXED')]
        for c in reg:
            if c.kind == 'CELL': rows.append((f'{c.id} {c.x}', S[c.id + '|' + u]))
        for name, z in rows:
            L.append(f"| {name} | " + ' | '.join(RP.fmt(z['by_year'].get(y, 0.)) for y in ys) + f" | {RP.fmt(z['net'])} | {z['c2026']} ({z['w2026']}) |")
        L.append('')
    (Q.HERE / 'YEAR23.md').write_text('\n'.join(L) + '\n', encoding='utf-8')


def main():
    RP.Q = Q23; RP.F = F; RP.years = years
    RP.main()
    for n in ('ANATOMY23-tables.md', 'Y2026-23.md', 'ANATOMY23-days.md'):
        p = Q.HERE / n; p.write_text(p.read_text(encoding='utf-8').replace('Round 22', 'Round 23'), encoding='utf-8')


if __name__ == '__main__':
    main()
