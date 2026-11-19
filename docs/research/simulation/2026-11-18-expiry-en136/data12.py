"""Sealed evidence only; exposure-separated old books and post-freeze transport."""
from pathlib import Path
import hashlib,json,pickle,sqlite3,zipfile
import numpy as np
import round12
import data11, data8
HERE=round12.HERE
DB=HERE/'_local/request12-sealed.sqlite'
ZIP=Path(r'C:/Users/Urveesh/sentinel-operations/breeze-history-20261029/data/request12-20261119.zip')

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()

def connect():return sqlite3.connect(DB.resolve().as_uri()+'?mode=ro',uri=True)

def load():
    cache=HERE/'_local/prepared-old12.pkl'
    # This cache is locally produced from pinned predecessor source, never external pickle.
    if cache.exists():B,bindings=pickle.loads(cache.read_bytes())
    else:
        # Only literal E03 and REF OI inputs, not unused earlier research models.
        import families9,signals9,families10
        from data8 import L7
        B,bindings=data8.historical_books()
        for u,book in B.items():
            history=signals9.Threshold(20,80)
            for t in book:
                t.e03=signals9.e03_dirs(t,L7.E03_ENV);t.e032=signals9.e03_dirs(t,L7.E032)
                t.frame8={'components':data8.oi_series(t)}
                S=signals9.rep_series(t,signals9.REF_REP) if u=='NIFTY' else np.full(t.n,np.nan)
                t.S9={families9.skey(signals9.REF_REP):S};t.q9={'REF':history.value()}
                history.update(t,S)
                t.sig11={'B0':families10.en87_dirs(t),'B1':families10.e03w(t,870)}
                import policies11
                t.sig11['B2']=policies11.gate(t,900,'REQUIRE_AGREEMENT','NONE')
        tmp=cache.with_suffix('.partial');tmp.write_bytes(pickle.dumps((B,bindings),protocol=5));tmp.replace(cache)
    for book in B.values():
        for t in book:t.signals12={};t.innovation12={};t.sec12={};t.active_second12=False
    return B,bindings

def metadata():
    with zipfile.ZipFile(ZIP) as z:
        return {n:json.loads(z.read(n)) for n in ('coverage.json','contract-selection.json','manifest.json','warmup-addendum.json')}

def sec_contracts():
    with connect() as c:
        return c.execute("select underlying,substr(datetime,1,10),strike,opt,count(*) from candles where kind='option' and interval='1second' group by 1,2,3,4").fetchall()

def attach_seconds(t):
    if getattr(t,'seconds_attached12',False):return
    t.seconds_attached12=True
    with connect() as c:
        rows=c.execute("select kind,expiry,strike,opt,datetime,open,high,low,close,volume from candles where underlying=? and interval='1second' and datetime between ? and ? order by datetime",(t.und,t.day+' 09:15:00',t.day+' 15:29:59')).fetchall()
    front=min((r[1] for r in rows if r[0]=='future' and r[1]>=t.day),default='')
    cols={(float(k),'CE' if d==1 else 'PE'):j for j,(k,d) in enumerate(zip(t.strikes,t.kinds))}
    t.sec_future12=np.full(t.n*60,np.nan)
    for kind,expiry,K,opt,stamp,o,h,l,cl,v in rows:
        s=(int(stamp[11:13])*3600+int(stamp[14:16])*60+int(stamp[17:19]))-33300
        if not 0<=s<t.n*60:continue
        if kind=='future' and expiry==front:t.sec_future12[s]=cl
        if kind!='option' or expiry!=t.day or (float(K),opt) not in cols:continue
        j=cols[float(K),opt]
        if j not in t.sec12:t.sec12[j]=np.full((t.n*60,5),np.nan)
        vals=[o,h,l,cl,v]
        if all(a is not None and np.isfinite(a) for a in vals) and 0<l<=min(o,cl)<=max(o,cl)<=h and v>=0:
            t.sec12[j][s]=vals
    t.second_quality12={}
    for j,a in t.sec12.items():
        fine=a[np.arange(59,len(a),60),3];minute=t.q[:,j,3]
        ok=np.isfinite(fine)&np.isfinite(minute);matches=abs(fine[ok]-minute[ok])<=np.maximum(.05,.001*minute[ok])
        t.second_quality12[j]=dict(comparable=int(ok.sum()),matched=int(matches.sum()),ratio=float(matches.mean()) if len(matches) else 0.)

def fresh_transport():
    """Only after freeze: fixed price-only controls on supplied SENSEX minute evidence."""
    from data8 import L7
    import en4_data as D4
    D=D4._D();out=[];excluded=[]
    with connect() as c:
        c.row_factory=sqlite3.Row
        days=[r[0] for r in c.execute("select distinct substr(datetime,1,10) from candles where kind='option' and underlying='SENSEX' and interval='1minute' order by 1")]
        for day in days:
            front=c.execute("select min(expiry) from candles where kind='future' and underlying='SENSEX' and interval='1minute' and expiry>=? and substr(datetime,1,10)=?",(day,day)).fetchone()[0]
            rows=c.execute("select kind,underlying,expiry,strike,opt,datetime,open,high,low,close,volume,oi from candles where underlying='SENSEX' and interval='1minute' and substr(datetime,1,10)=? and (kind='index' or (kind='option' and expiry=?) or (kind='future' and expiry=?))",(day,day,front)).fetchall()
            counts={k:sum(r['kind']==k and r['datetime'][11:16]>='12:00' and r['datetime'][11:16]<='15:29' for r in rows) for k in ('index','future','option')}
            contracts={(r['strike'],r['opt']) for r in rows if r['kind']=='option'}
            if counts['index']<200 or counts['future']<200 or len(contracts)<42:
                excluded.append(dict(day=day,counts=counts,contracts=len(contracts)));continue
            m=sqlite3.connect(':memory:');m.row_factory=sqlite3.Row
            m.execute('create table candles(kind,underlying,expiry,strike,opt,datetime,open,high,low,close,volume,oi)')
            m.executemany('insert into candles values(?,?,?,?,?,?,?,?,?,?,?,?)',[tuple(r) for r in rows])
            t=D4.build(m,'SENSEX',day,D);m.close()
            t.oi8=np.full((t.n,len(t.strikes)),np.nan);t.oi_source8={'available':False,'identity':'request12 SENSEX OI all zero'}
            # E03's primary contract/entry functions use t.features. Price-only does not read new OI.
            import signals9
            t.e03=signals9.e03_dirs(t,L7.E03_ENV);t.e032=signals9.e03_dirs(t,L7.E032)
            t.sig11={'B1':t.e03.copy()}
            t.signals12={};t.innovation12={};t.sec12={};t.active_second12=False
            out.append(t)
    return out,excluded
