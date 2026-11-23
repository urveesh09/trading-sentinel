"""Additional post-score reproduction of the reported SENSEX lead and archive recovery."""
import json
import run14 as R
import fast14
import restore14

def main():
    fast14.verify_source(); fast14.activate()
    books,_=R.D.load(); reg=R.F.registry(); R.setup_nulls(books,reg)
    by={c.id:c for c in reg}; records=R.Records(R.read(R.HERE/'ledger-index14.json'))
    key='EN166:0004|SENSEX'
    assert R.clean(R.score_one(books['SENSEX'],by['EN166:0004']))==records[key]
    premiums={}
    for cid in ('REF:N_ONE','REF:N','EN166:0004','EN166:0004:NO_PREMIUM','EN166:0004:RANDOM_STRIKE'):
        k=cid+'|SENSEX'
        if k not in records: continue
        row=records[k]; entries=[e for d in row['days']['adverse'] for p in d['parents'] for e in p['events'] if e['side']=='BUY']
        premium=round(sum(e['price']*e['lots']*20 for e in entries),2)
        premiums[cid]=dict(metrics=row['metrics']['adverse'],total_entry_premium=premium,fee_over_premium=round(row['metrics']['adverse']['fees']/premium,6) if premium else None)
    index=R.read(R.HERE/'ledger-index14.json'); first=next(iter(index)); target=(R.CACHE/index[first]['file']).resolve()
    assert target.parent==R.CACHE.resolve() and target.is_file()
    backup=target.with_name(target.name+'.restore-test-backup'); assert not backup.exists()
    original=R.sha(target); target.rename(backup)
    try:
        restore14.main()
        assert target.exists() and R.sha(target)==original==R.sha(backup)
    except BaseException:
        if not target.exists(): backup.rename(target)
        raise
    backup.unlink()
    receipt=R.read(R.HERE/'_local/restore-receipt14.json'); assert receipt['files_restored']==1
    R.atomic(R.HERE/'verification-final14.json',dict(status='PASS',fresh_additional_record=key,archive_recovery=receipt,premium_comparisons=premiums,source_sha=R.source_sha(__file__)))
    print(json.dumps(dict(status='PASS',fresh_record=key,recovery=receipt,premium_comparisons=premiums)))

if __name__=='__main__':main()
