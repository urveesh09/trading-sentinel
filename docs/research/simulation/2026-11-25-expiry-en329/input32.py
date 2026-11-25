"""Read-only input identity and volume-schema evidence. No prices or returns emitted."""
import sqlite3
import round32 as V
import data32 as D


def main():
    assert V.sha(D.DB)==D.META['member_hashes']['candles-1second.sqlite']
    rows=[]
    with sqlite3.connect(D.DB.resolve().as_uri()+'?mode=ro&immutable=1',uri=True) as con:
        for u,lot in [('NIFTY',65),('SENSEX',20)]:
            count,missing,positive,nonmultiple,minimum=con.execute("SELECT count(*),sum(volume IS NULL),sum(volume>0),sum(volume>0 AND CAST(volume AS INTEGER)%?<>0),min(CASE WHEN volume>0 THEN volume END) FROM candles WHERE underlying=? AND kind='option'",(lot,u)).fetchone()
            decreases=con.execute("SELECT sum(volume<previous) FROM (SELECT volume,lag(volume) OVER(PARTITION BY expiry,strike,opt,substr(datetime,1,10) ORDER BY datetime) previous FROM candles WHERE underlying=? AND kind='option')",(u,)).fetchone()[0]
            assert missing==0 and positive>1000 and nonmultiple==0 and minimum==lot and decreases>100
            rows.append(dict(underlying=u,normalized_lot=lot,rows=count,positive_volume=positive,
                             missing_volume=missing,nonmultiple_volume=nonmultiple,minimum_positive=minimum,volume_decreases=decreases))
    out=dict(status='PASS',archive=V.sha(V.PROPOSAL/'archive32.json'),sqlite_sha256=V.sha(D.DB),volume=rows,
        official_reference='https://api.icicidirect.com/breezeapi/documents/index.html#historicalchartsv2',
        interpretation='Interval traded volume;empirical65/20 quantity multiples and repeated decreases contradict cumulative-session volume. Treat as normalized share quantities for conservative participation proxy.',
        capacity_fidelity='CONDITIONAL_BAR_VOLUME_PROXY_NOT_VISIBLE_DEPTH',dated_contract_master='UNAVAILABLE_NORMALIZED_LOTS_ONLY',
        no_price_or_return_results_inspected=True,calendar='Source declared expiry/date identity only;no broker tradability qualification',
        sessions=[dict(underlying=s['name'],date=s['date'],request_complete=s['request_windows_complete'],
                       scope='FULL_REQUEST_PROXY' if s['request_windows_complete'] and s['name']=='NIFTY' else 'PARTIAL_PROXY') for s in D.META['sessions']],
        old_and_new_archives_merged=False,api_calls=0,production_access=False)
    V.atomic(V.HERE/'input32.json',out);print('INPUT32 PASS',[(r['underlying'],r['rows'],r['volume_decreases']) for r in rows])


if __name__=='__main__':main()
