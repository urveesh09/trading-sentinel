"""PRESENCE ONLY: real-quote snapshots and 1s option rows near CROSS cues. No price field read. Exact admitted dates only."""
import cross608, study604 as S, intent44 as I, policies15, json, gzip, glob, collections, sqlite3, os
from docs.research.simulation.expiry_replay.protection import protected
OUT=os.path.join(os.environ['SP'],'cross-cues.json')
EX="C:/Users/Urveesh/sentinel-operations/fno-forward-panel-20261028/docs/research/fno/2026-10-28-forward-panel/_local/exports/20261127T103004Z/quotes/"
cfg=I.parent.config('LEASE',type('T',(),{'und':'SENSEX'})());sett=None;allc=[]
for idx in ('SENSEX','NIFTY'):
    for tape,spec,_ in S.M.panels(idx):
        if sett is None: sett=policies15.base(cfg,tape).settings
        assert not protected(idx,tape.day)
        for e in cross608.events(tape,sett,S.M.data8.L7.L4.spec_of(tape),None):
            allc.append(dict(index=idx,day=tape.day,clock=e['clock'],strike=e['strike'],right=e['right'],side=e['side']))
json.dump(allc,open(OUT,'w'))
src=json.load(open('C:/Users/Urveesh/Desktop/trading-sentinel/docs/research/simulation/2026-11-28-expiry-en564/roster.json'))['source']
conn=sqlite3.connect('file:'+src.replace(chr(92),'/')+'?mode=ro',uri=True)
def st(day,s): return f"{day} {s//3600:02d}:{s%3600//60:02d}:{s%60:02d}"
res=collections.defaultdict(lambda:[0,0,set(),set()])
for e in allc:
    r=conn.execute("select count(*) from candles where kind='option' and underlying=? and expiry=? and strike=? and opt=? and interval='1second' and datetime>=? and datetime<? and volume>0",(e['index'],e['day'],e['strike'],e['right'],st(e['day'],e['clock']),st(e['day'],e['clock']+6))).fetchone()[0]
    x=res[(e['index'],e['day'][:4])];x[0]+=1;x[1]+=r>0;x[2].add(e['day']);
    if r: x[3].add(e['day'])
for k,v in sorted(res.items()): print('1s',k,'cues',v[0],'covered',v[1],'dates',len(v[2]),'covered dates',len(v[3]))
hit=collections.Counter();tot=collections.Counter();near=collections.defaultdict(list);cache={}
for e in allc:
    f=glob.glob(EX+e['day']+'/*.jsonl.gz')
    if not f: continue
    key=(e['index'],e['day'])
    if key not in cache:
        T=collections.defaultdict(list)
        for line in gzip.open(f[0],'rt'):
            r=json.loads(line);c=r['contract']
            if c['underlying']!=e['index'] or c['instrument_type']=='FUT' or c['expiry']!=e['day']: continue
            ts=r.get('provider_timestamp_raw')
            if ts and ts.startswith(e['day']): T[(c['instrument_type'],float(c['strike']))].append(int(ts[11:13])*3600+int(ts[14:16])*60+int(ts[17:19]))
        cache[key]=T
    tot[e['index']]+=1
    a=[t-e['clock'] for t in cache[key].get((e['right'],float(e['strike'])),[])]
    b=[x for x in a if 0<=x<60]
    hit[e['index']]+=bool(b)
    if b: near[e['index']].append(min(b))
print('quotes',dict(tot),'snapshot in [T,T+60)',dict(hit),'first offsets',{k:sorted(v) for k,v in near.items()})
