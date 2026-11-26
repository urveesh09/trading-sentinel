"""All new profiles,version-bound resumable arms,coherent clock wallets and restore."""
from collections import Counter
from contextlib import contextmanager
import hashlib,zipfile
import run35 as Q
from verify32 import records
from verify24 import finance as native_finance
import verify29 as V29


@contextmanager
def noexit(on):
    old=Q.R.P.R.V.I.execute
    if on:Q.R.P.R.V.I.execute=lambda t,i,j,side,*a,**kw:(0,None) if side=='SELL' else old(t,i,j,side,*a,**kw)
    try:yield
    finally:Q.R.P.R.V.I.execute=old


def check(t,d):
    if getattr(t,'native32',False):return native_finance(t,d)
    ev=V29.finance(t,d);_,marks=V29.VF.finance(t,d);return ev,marks


def main():
    Q.verify_freeze();assert (Q.HERE/'completed35.json').exists();ix={};n=Counter();adopted=0;new=0
    freeze=Q.R.sha(Q.HERE/'freeze35.json')
    for c in Q.REG.values():
        if c.kind=='REFERENCE':continue
        for lane,u,book in Q.jobs(c):
            modes=[('arrival',v) for v in (1,3,10,60)] if lane=='SECOND' else [('entry',1)]
            modes += [('joint',10 if lane=='SECOND' else 1),('spread',2),('participation',.05),('noexit',0)]
            if lane=='SECOND':modes += [('poll',[p,h]) for p,h in ((5,0),(5,2),(15,0),(15,7))]
            for mode,value in modes:
                key='|'.join((c.id,lane,u,mode,str(value)));name=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
                path=Q.HERE/'_local/stress35'/name;spec=dict(config=c.id,lane=lane,index=u,mode=mode,value=value,freeze=freeze)
                if path.exists():
                    payload=Q.R.read(path);assert payload['spec']==spec;adopted+=1
                else:
                    if mode=='poll' and c.family==365:
                        result={ctl:Q.score_one(book,c,ctl,override=dict(period=value[0],phase=value[1])) for ctl in Q.F.controllers(c)}
                        payload=dict(spec=spec,kind='FULL_WALLETS',result=result)
                    else:
                        ds=[];s=Q.F.settings(c,lane=='SECOND')
                        if mode=='spread':s['spread27']=value
                        if mode=='poll':s['r35'].update(period=value[0],phase=value[1])
                        kw=dict(arrival_seconds=value) if mode=='arrival' else dict(entry_delay=value) if mode=='entry' else dict(entry_delay=value,sell_delay=value) if mode=='joint' else dict(participation_override=value) if mode=='participation' else {}
                        for t in book:
                            with noexit(mode=='noexit'):
                                ds.append(Q.R.P.R.V.V.OLD.P18.trim(Q.engine_run(t,Q.F.proxy(c),s,budget=Q.R.P.R.V.V.OLD.budget0(s),**kw)))
                        payload=dict(spec=spec,kind='INDEPENDENT_DAY_STRESS',settings=Q.R.clean(s),arguments=kw,result=ds)
                    Q.R.atomic(path,Q.R.clean(payload));new+=1
                tapes={(t.und,t.day):t for t in book}
                if payload['kind']=='FULL_WALLETS':
                    for ctl,z in payload['result'].items():
                        for arm,d in records(z):
                            ev,marks=check(tapes[d['und'],d['day']],d);n['fee_events']+=ev;n['marks']+=marks;n['days']+=1
                        for w in z['wallet'].values():n['wallet_days']+=V29.wallet(w,z['effective35']);n['wallet_paths']+=1
                else:
                    for d in payload['result']:
                        ev,marks=check(tapes[d['und'],d['day']],d);n['fee_events']+=ev;n['marks']+=marks;n['days']+=1
                ix[key]=dict(file=name,sha256=Q.R.sha(path));Q.R.atomic(Q.HERE/'_local/stress-checkpoint35.json',ix)
        print('stress35',c.id,flush=True)
    Q.R.atomic(Q.HERE/'stress-index35.json',ix)
    bridge=Q.R.read(Q.HERE/'bridge-index35.json')
    files={'score35/'+v['file']:v['sha256'] for v in Q.R.read(Q.HERE/'ledger-index35.json').values()}
    files.update({'stress35/'+v['file']:v['sha256'] for v in ix.values()})
    files.update({'bridge35/'+v['file']:v['sha256'] for v in bridge.values()})
    archive=Q.HERE/'_local/ledgers35.zip';restore=Q.HERE/'_local/restore35'
    assert not archive.exists() and not restore.exists();restore.mkdir()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_STORED) as z:
        for rel,h in files.items():p=Q.HERE/'_local'/rel;assert Q.R.sha(p)==h;z.write(p,rel)
    with zipfile.ZipFile(archive) as z:
        for rel,h in files.items():p=restore/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(rel));assert Q.R.sha(p)==h
    Q.R.atomic(Q.HERE/'stress35.json',dict(status='PASS',profiles=sum(c.kind!='REFERENCE' for c in Q.REG.values()),
        primary_context_cells=31,arms=len(ix),reconstruction=dict(n),adopted_complete_arms=adopted,newly_scored_arms=new,
        archive=dict(files=len(files),sha256=Q.R.sha(archive),bytes=archive.stat().st_size,all_restored=True),
        scope='All own profiles,including named controls;full phase wallets for both EN365 clock modes;other sensitivities independent sessions'))
    print('STRESS35 PASS',len(ix),'arms',dict(n),len(files),'restored')


if __name__=='__main__':main()
