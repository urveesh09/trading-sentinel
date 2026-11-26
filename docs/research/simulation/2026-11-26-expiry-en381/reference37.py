"""Reproduce the separately declared comparison books through their archived entry points."""
import replay37 as L
import run37 as Run
import repair37 as Repair
import en_lab


def main():
    out = {}
    p, r = L.P, L.R
    a = r.read(p.HERE / 'ledger-index34.json')
    for u, book in Run.books().items():
        for name, controllers in (('B', ('PRIMARY', 'LEGACY')), ('L', ('PRIMARY',)), ('P21', ('PRIMARY',))):
            case = p.REG[f'REF34:{name}']
            for ctl in controllers:
                key = f'{case.id}|MINUTE|{u}|{ctl}'
                item = a[key]
                path = p.CACHE / item['file']
                assert r.sha(path) == item['sha256']
                actual = r.clean(p.score_one(book, case, ctl))
                assert r.read(path) == actual, key
                out[key] = dict(status='EXACT_FULL_RECORD', archive=item['sha256'])
                print(key, flush=True)

    old = Repair.Old
    arch = r.read(old.HERE / 'ledger-index36.json')
    case = old.REG[old.V0]
    for u, book in Run.books().items():
        for ctl in old.controllers(case):
            key = f'{case.id}|MINUTE|{u}|{ctl}'
            item = arch[key]
            path = old.CACHE / item['file']
            assert r.sha(path) == item['sha256']
            actual = r.clean(old.score_one(old.calendar_book(u, book), case, ctl))
            assert r.read(path) == actual, key
            out[key] = dict(status='EXACT_FULL_RECORD', archive=item['sha256'])
            print(key, flush=True)
    en_lab.check()
    out['E03.2'] = dict(status='ANCESTRAL_PARITY_PASSED',
                      scope='NIFTY 2024–25, daily net at ordinary, adverse and catastrophe through the legacy E03.2 comparator.')
    r.atomic(L.HERE / 'reference-parity.json', out)


if __name__ == '__main__':
    main()
