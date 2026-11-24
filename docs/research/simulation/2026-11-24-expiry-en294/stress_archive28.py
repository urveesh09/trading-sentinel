"""Declared fixed stress/restore supplement. Never selects a new parameter or changes the score."""
from contextlib import contextmanager
import zipfile
import run28 as Q
import families28 as F
import engine27 as E

@contextmanager
def noexit(enabled):
    import inventory24 as I
    old=I.execute
    if enabled:I.execute=lambda t,i,j,side,*a,**kw: (0,None) if side=='SELL' else old(t,i,j,side,*a,**kw)
    try:yield
    finally:I.execute=old

def main():
    Q.verify_freeze();books=Q.load();rows=[];restarts=[]
    targets=[F.central(n) for n in range(294,299)]+[next(c for c in Q.REG.values() if c.family==292 and not c.control and c.x['slot_policy']=='OWNED_TWO_EACH')]
    for c in targets:
        for a in [c,Q.REG[F.comparator(c)]]:
            for mode,v in [('entry',1),('entry',2),('sell',1),('joint',1),('spread',1),('spread',2),('noexit',1)]:
                total=0;unresolved=0
                for t in books['NIFTY']:
                    s=F.settings(a);kw={}
                    if mode in ('entry','joint'):kw['entry_delay']=v
                    if mode in ('sell','joint'):kw['sell_delay']=v
                    if mode=='spread':s['spread27']=v
                    with noexit(mode=='noexit'):z=Q.engine_run(t,a,s,F.signature(a),a.id,'adverse',30000,10000,**kw)
                    total+=z['net'];unresolved+=z['unresolved']
                rows.append(dict(config=a.id,mode=mode,value=v,net=round(total,2),unresolved=unresolved,scope='Independent expiry sessions, normalized minute model'))
        # Every funded day: restart just after each first BUY/EXIT intent or BUY fill.
        ix=Q.read(Q.HERE/'ledger-index28.json');k=c.id+'|MINUTE|NIFTY|LEGACY';r=Q.read(Q.CACHE/ix[k]['file'])
        for d in r['days']['adverse']:
            if not d['groups']:continue
            t=next(t for t in books['NIFTY'] if t.day==d['day']);s=F.settings(c);full=Q.engine_run(t,c,s,F.signature(c),c.id)
            checkpoints=sorted(set(e['i']+1 for e in d['trace'] if e['event'] in ('BUY_INTENT','BUY_FILLED','EXIT_INTENT')))
            for K in checkpoints:
                first=Q.engine_run(t,c,s,F.signature(c),c.id,stop_at=K)
                restored=Q.engine_run(t,c,s,F.signature(c),c.id,state=E.decode(E.encode(first['state'])))
                assert E.encode(restored)==E.encode(full);restarts.append(dict(config=c.id,day=t.day,after_index=K,exact=True))
        print('stress/restarts',c.id,flush=True)
    Q.atomic(Q.HERE/'stress28.json',dict(status='PASS',rows=rows,restarts=restarts,limits='No-exit marks remaining premium at full possible loss, never as a sale; minute delays are minutes, not seconds.'))
    ix=Q.read(Q.HERE/'ledger-index28.json');files={v['file']:v['sha256'] for v in ix.values()};p=Q.HERE/'_local/ledgers28.zip';out=Q.HERE/'_local/restore28'
    assert not p.exists() and not out.exists();out.mkdir()
    with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_STORED) as z:
        for name,h in files.items():assert Q.sha(Q.CACHE/name)==h;z.write(Q.CACHE/name,name)
    with zipfile.ZipFile(p) as z:
        for name,h in files.items():
            t=out/name;assert t.resolve().parent==out.resolve();t.write_bytes(z.read(name));assert Q.sha(t)==h
    Q.atomic(Q.HERE/'archive28.json',dict(status='PASS',files=len(files),sha256=Q.sha(p),bytes=p.stat().st_size,all_restored=True))
    print('all28 archive/restore PASS',len(files))
if __name__=='__main__':main()
