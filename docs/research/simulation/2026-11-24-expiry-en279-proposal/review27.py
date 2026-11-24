"""Read-only audit of archived rounds 25/26; never regenerate strategy scores or old receipts."""
from pathlib import Path
import gzip
import hashlib
import json
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
R26 = HERE.parent / '2026-11-24-expiry-en274'
R25 = HERE.parent / '2026-11-24-expiry-en261'
sys.dont_write_bytecode = True
sys.path.insert(0, str(R26))
import run26 as Q


def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def read(p):
    if p.suffix == '.gz':
        with gzip.open(p, 'rt', encoding='utf-8') as f:
            return json.load(f)
    return json.loads(p.read_text(encoding='utf-8'))


def summarise(rec):
    out = {}
    checked = 0
    for sc, days in rec['days'].items():
        vals = []
        years = {}
        camps = wins = active = 0
        for d in days:
            b = d['bank']
            cash = b['opening']
            by = {}
            for e in b['events']:
                assert e['side'] in ('BUY', 'SELL')
                sign = -1 if e['side'] == 'BUY' else 1
                cash += sign * e['premium'] - e['fees']
                assert cash == e['cash'], (d['day'], 'event_cash')
                by[e['gid']] = by.get(e['gid'], 0) + sign * e['premium'] - e['fees']
                checked += 1
            assert cash == b['cash'], (d['day'], 'final_cash')
            if not d['unresolved'] and not d['assumed_writeoff']:
                assert abs((cash - b['opening']) / 100 - d['net']) < .011, (d['day'], 'net')
            vals.append(d['net'])
            years[d['day'][:4]] = years.get(d['day'][:4], 0) + d['net']
            camps += len(by)
            wins += sum(v > 0 for v in by.values())
            active += bool(by)
        desc = sorted(vals, reverse=True)
        net = sum(vals)
        w = rec['wallet'].get(sc)
        if w is not None:
            assert abs(w['wallet'] + w['swept'] - 30000 - w['P']) < .021, 'wallet_plus_vault'
        out[sc] = dict(net=round(net, 2), sessions=len(days), campaigns=camps,
                       campaign_wins=wins, active_expiries=active,
                       without_best_two=round(net - sum(max(0, v) for v in desc[:2]), 2),
                       years={k: round(v, 2) for k, v in sorted(years.items())},
                       wallet={k: v for k, v in w.items() if k != 'days'} if w else None,
                       nonzero_2026=[dict(day=d['day'], net=d['net'], campaigns=len(d['groups']))
                                     for d in days if d['day'] >= '2026' and d['net']],
                       entry_plus1_adverse_only=round(sum(d['net'] for d in rec['entry_plus1']), 2))
    return out, checked


def selection(rec, sc):
    out = {}
    for d in rec['days'][sc]:
        es = d['bank']['events']
        for buy in (e for e in es if e['side'] == 'BUY'):
            key = (d['day'], buy['decision_i'], buy['j'])
            assert key not in out, 'lead has no adds; expected one initial buy per key'
            net = sum((1 if e['side'] == 'SELL' else -1) * e['premium'] - e['fees']
                      for e in es if e['gid'] == buy['gid']) / 100
            out[key] = dict(lots=buy['lots'], net=net)
    return out


def main():
    started = time.time()
    Q.Q25.verify_freeze()
    Q.verify_freeze()
    indexes = {}
    indexed = {}
    for num, folder in ((25, R25), (26, R26)):
        ix = read(folder / f'ledger-index{num}.json')
        for k, item in ix.items():
            p = folder / f'_local/score{num}' / item['file']
            assert digest(p) == item['sha256'], (num, k)
        indexes[num] = ix
        indexed[str(num)] = dict(entries=len(ix), all_hashes_match=True,
                                  index_sha256=digest(folder / f'ledger-index{num}.json'))
        print('indexed hashes', num, len(ix), flush=True)
    ids = ['EN275:0001', 'EN275:0003', 'EN275:0005', 'REF26:TL50', 'REF26:TL55',
           'REF26:TL60', 'REF26:P21', 'REF26:S60', 'EN274:0001', 'EN278:0006']
    summaries = {}
    checked = 0
    for cid in ids:
        key = f'{cid}|MINUTE|NIFTY|LEGACY'
        rec = read(R26 / '_local/score26' / indexes[26][key]['file'])
        summaries[cid], n = summarise(rec)
        checked += n
    lead = summaries['EN275:0005']
    base = summaries['REF26:TL60']
    assert lead['adverse']['net'] == 34454.15
    assert lead['adverse']['years']['2026'] == 4351.91
    assert lead['adverse']['wallet']['liq_dd'] == 2443.31
    def get(cid):
        return read(R26 / '_local/score26' / indexes[26][f'{cid}|MINUTE|NIFTY|LEGACY']['file'])
    a, b = get('EN275:0005'), get('REF26:TL60')
    select = {}
    for sc in a['days']:
        A, B = selection(a, sc), selection(b, sc)
        common = set(A) & set(B)
        select[sc] = dict(lead_buys=len(A), control_buys=len(B), matched=len(common),
                         candidate_only=len(set(A) - set(B)), control_only=len(set(B) - set(A)),
                         changed_quantity=[dict(key=list(k), lead_lots=A[k]['lots'], control_lots=B[k]['lots'])
                                           for k in sorted(common) if A[k]['lots'] != B[k]['lots']],
                         removed_control_net=round(sum(B[k]['net'] for k in set(B) - set(A)), 2),
                         matched_net_difference=round(sum(A[k]['net'] - B[k]['net'] for k in common), 2),
                         candidate_only_net=round(sum(A[k]['net'] for k in set(A) - set(B)), 2))
    out = dict(status='PASS', scope='Archived artifact/hash and selected cash/fee audit; no new strategy score',
               freezes_25_26='PASS', ledger_hashes=indexed, selected_summaries=summaries,
               independently_summed_cash_events=checked,
               lead_vs_control={sc: round(lead[sc]['net'] - base[sc]['net'], 2) for sc in lead},
               admission_and_quantity_decomposition=select,
               walk_forward_60_nifty=next(z for z in read(R26 / 'results26.json')['walk_forward']
                                         if z['cohort'] == 'NIFTY' and z['fixed'] == {'b': .60}),
               source_observations=[
                   'admission compares scenario-padded fill price with limit, so stressed scenarios change sample',
                   'minute spread stress is ignored; reported PASS means panel execution, not resilience',
                   'family sign flips do not account for prior adaptive rounds or establish fresh validation'],
               seconds=round(time.time() - started, 2))
    (HERE / 'review27.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(dict(status=out['status'], hashes=indexed, cash_events=checked,
                          paired=out['lead_vs_control'], lead=lead['adverse']['net'], seconds=out['seconds'])))


if __name__ == '__main__':
    main()
