"""EN211 / EN219 coverage census of recorded quote packets (read only, manifests and instrument lists).

EN211 (quote-timestamp execution) and EN219 (quote-event entries) need genuine recorded packets on the
SAME sessions as the minute book, so a packet replay can be compared with its matched one-minute control.
This census counts what exists. It decodes no packet and reads no strategy result. When coverage cannot
meet the frozen support floor (10 changed states on 10 sessions over two years), both are UNAVAILABLE.
"""
from collections import Counter
from pathlib import Path
import json
import round21 as V

EXPORT = Path('C:/Users/Urveesh/sentinel-operations/tr01-export-20261118')


def day_census(folder, book_days):
    man = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    inst = [json.loads(x) for x in (folder / 'instruments.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    ev = [json.loads(x) for x in (folder / 'events.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    day = folder.name; chunks = man['chunks']
    minutes = sorted({c['file'].split('-')[1][:4] for c in chunks})
    afternoon = [m for m in minutes if '1300' <= m <= '1515']
    expiring = Counter(i['underlying'] for i in inst if i.get('expiry') == day and i.get('type') in ('CE', 'PE', 'OPT', 'OPTION'))
    if not expiring:
        expiring = Counter(i['underlying'] for i in inst if i.get('expiry') == day)
    return dict(day=day, chunks=len(chunks), records=sum(c['records'] for c in chunks), instruments=len(inst),
                first_utc=chunks[0]['first_utc'], last_utc=chunks[-1]['last_utc'], afternoon_chunk_minutes=len(afternoon),
                expiring_contracts_by_underlying=dict(expiring), events=Counter(e['event'] for e in ev),
                in_minute_book={u: day in ds for u, ds in book_days.items()},
                receipt_clock='REC header: local receipt nanoseconds per packet (tick_recorder.read_chunk)',
                exchange_clock='Kite full-mode packet fields (last-trade and exchange timestamps); not decoded here')


def main():
    import run21 as Q
    books, _ = Q.load(); book_days = {u: [t.day for t in books[u]] for u in ('NIFTY', 'SENSEX')}
    days = [day_census(f, book_days) for f in sorted(p for p in EXPORT.iterdir() if p.is_dir())] if EXPORT.exists() else []
    nifty_exp = [d['day'] for d in days if d['expiring_contracts_by_underlying'].get('NIFTY 50') or d['expiring_contracts_by_underlying'].get('NIFTY')]
    sensex_exp = [d['day'] for d in days if d['expiring_contracts_by_underlying'].get('SENSEX')]
    overlap = [d['day'] for d in days if any(d['in_minute_book'].values())]
    status = 'UNAVAILABLE' if len(overlap) < 10 else 'CANDIDATE'
    out = dict(status=status, export=str(EXPORT), days=days, nifty_expiry_days=nifty_exp, sensex_expiry_days=sensex_exp,
               days_in_minute_book=overlap, minute_book_last=dict(NIFTY=book_days['NIFTY'][-1], SENSEX=book_days['SENSEX'][-1]),
               decision=dict(EN211=status, EN219=status),
               reason=('Packets exist for %d day(s), %d NIFTY and %d SENSEX expiry day(s); %d overlap the scored minute book '
                       '(NIFTY to %s, SENSEX to %s). A matched packet-versus-minute comparison and the 10-session/two-year '
                       'support floor are impossible, so neither family is scored. One packet expiry cannot qualify.')
               % (len(days), len(nifty_exp), len(sensex_exp), len(overlap), book_days['NIFTY'][-1], book_days['SENSEX'][-1]),
               unblock=('Owner-approved read-only exports of recorder days (35-day retention) plus minute bars for the same '
                        'expiries; at least 10 expiry sessions per index before any money comparison.'),
               financial_results_inspected=False)
    V.atomic(V.HERE / 'packets21.json', out); print(json.dumps(dict(status=status, days=[d['day'] for d in days], nifty_expiry=nifty_exp, sensex_expiry=sensex_exp, overlap=overlap)))


if __name__ == '__main__':
    main()
