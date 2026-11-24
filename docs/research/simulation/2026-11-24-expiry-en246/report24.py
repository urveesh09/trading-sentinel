"""Frozen reporting/screen rules. Small native support is never a nomination."""
from collections import defaultdict
from pathlib import Path
import hashlib,json,math,sys,zipfile
from functools import lru_cache
import round24 as V
import run24 as Q
import families24 as F

def summary(a):
    ds=a['days']['adverse'];year=defaultdict(float)
    for d in ds:year[d['day'][:4]]=round(year[d['day'][:4]]+d['net'],2)
    pos=sorted([d['net'] for d in ds if d['net']>0],reverse=True);w=a['wallet']['adverse']
    return dict(net=round(sum(year.values()),2),years=dict(year),sessions=len(ds),campaigns=sum(d['trades'] for d in ds),
          traded=sum(bool(d['groups']) for d in ds),wins=sum(d['net']>0 for d in ds),without_best_two=round(sum(year.values())-sum(pos[:2]),2),
          continuous_net=w['P'],cash=w['wallet'],vault=w['swept'],equity=round(w['wallet']+w['swept'],2),drawdown=w['liq_dd'],
          halted=w['halted'],unresolved=sum(d['unresolved'] for d in ds),
          worst_decile=round(sum(sorted(d['net'] for d in ds)[:max(1,math.ceil(.1*len(ds)))])/max(1,math.ceil(.1*len(ds))),2),
          active_campaigns=sum(r['result']['trades'] for r in w['days']),delay_net=round(sum(d['net'] for d in a['entry_plus1']),2),
          catastrophe_net=round(sum(d['net'] for d in a['days']['catastrophe']),2))

def paired(a,b):
    aa=a['days']['adverse'];bb=b['days']['adverse'];assert [(d['und'],d['day']) for d in aa]==[(d['und'],d['day']) for d in bb]
    diff=[round(x['net']-y['net'],2) for x,y in zip(aa,bb)];positive=sorted([max(0,x) for x in diff],reverse=True)
    return dict(sum=round(sum(diff),2),without_best_two=round(sum(diff)-sum(positive[:2]),2),
                recent40=round(sum(diff[-40:]),2),year2026=round(sum(x for d,x in zip(aa,diff) if d['day'].startswith('2026')),2))

def main():
    Q.verify_freeze();idx=Q.read(Q.HERE/'ledger-index24.json');reg={c.id:c for c in F.registry()};out={};screens={};records={}
    @lru_cache(maxsize=8)
    def record(k):
        v=idx[k];assert Q.sha(Q.CACHE/v['file'])==v['sha256'];return Q.read(Q.CACHE/v['file'])
    for key in idx:out[key]=summary(record(key))
    for key in idx:
        p=key.split('|');c=reg[p[0]]
        if c.kind!='CELL':continue
        bk=F.comparator(c)+'|'+'|'.join(p[1:])
        if bk not in idx:continue
        a=record(key);b=record(bk);pa=paired(a,b);sa=out[key];sb=out[bk]
        years={d['day'][:4] for d in a['days']['adverse'] if d['trades']}
        flags=dict(support=sa['campaigns']>=30 and sa['traded']>=20 and len(years)>=2,
           paired=pa['sum']>0,continuous=sa['continuous_net']>0,drawdown=sa['drawdown']<=sb['drawdown']+.005,
           worst_decile=sa['worst_decile']>=sb['worst_decile']-.005,recent40=pa['recent40']>=0,
           latest_year=pa['year2026']>=0,without_top2=pa['without_best_two']>0,
           retention=sa['active_campaigns']>=.9*sa['campaigns'],resolved=sa['unresolved']==0)
        near=[]
        for other in reg.values():
            if other.family!=c.family or other.kind!='CELL':continue
            mism=[k for k in c.x if c.x[k]!=other.x[k]]
            if len(mism)!=1:continue
            k=mism[0];vals=F.AXES[c.family][k]
            if abs(vals.index(c.x[k])-vals.index(other.x[k]))!=1:continue
            ok=other.id+'|'+'|'.join(p[1:])
            if ok in idx:near.append(paired(record(ok),b)['sum']>0)
        flags['neighbours']=bool(near) and sum(near)*3>=2*len(near)
        # No native3-day or coarse analogue can qualify as the proposed genuine-second successor.
        fidelity='MINUTE_EXACT' if c.family==246 and p[1]=='MINUTE' else 'MINUTE_ANALOGUE' if p[1]=='MINUTE' else 'NATIVE_SMALL_SUPPORT'
        controls={}
        tests={246:['OLD_STATE'],247:['OPPOSITE','RANDOM','NO_CONTEXT'],248:['FIRST','WAIT','NO_COMPRESSION'],
               249:['FIRST','WAIT15','WAIT60','NO_HOLD'],250:['CONTINUATION','BLIND_FADE','NO_CONFIRM'],
               251:['RANDOM_THIN'],252:['NO_OPTION','SINGLE'],253:['OFF','INSTANT','TIME'],
               254:['NO_ADD','SMALL'],255:['UNRESERVED','PARENT_ONLY'],256:['AFTERNOON'],
               257:['NO_OI','RANDOM_THIN'],258:['NONE','BLIND_RETRY','BLIND_FLIP']}
        for ctl in tests.get(c.family,[]):
            ck=c.id+':'+ctl+'|'+'|'.join(p[1:])
            if ck in idx:controls[ctl]=paired(a,record(ck))['sum']>0
        if c.family==260:
            for component,on in c.x.items():
                if on:
                    oc=F.find(260,dict(c.x,**{component:False}))+'|'+'|'.join(p[1:])
                    if oc in idx:controls['component_'+component]=paired(a,record(oc))['sum']>0 and sa['continuous_net']>out[oc]['continuous_net']
        import evaluate22 as ORIGINAL
        ORIGINAL.F.SUPPORT.setdefault(c.family,'MANAGEMENT' if c.family in (253,254) else 'ALLOCATION' if c.family in (255,260) else 'ENTRY')
        original_pair=ORIGINAL.pair(a['days']['adverse'],b['days']['adverse'])
        exact_old=ORIGINAL.flags(c,a,b,original_pair);legacy=ORIGINAL.legacy(c,a,b,original_pair)
        flags.update({'control_'+k:v for k,v in controls.items()})
        screens[key]=dict(comparator=bk,paired=pa,checks=flags,fidelity=fidelity,passed_all_numeric_checks=all(flags.values()),
                         exact_round22_screen=exact_old,exact_legacy21_screen=legacy,
                         qualified=False,status='DEVELOPMENT_ONLY' if all(flags.values()) else 'SUPPORT_LIMITED' if not flags['support'] else 'FAIL')
    candidates=sorted((k for k,v in screens.items() if v['passed_all_numeric_checks'] and '|MINUTE|NIFTY|LEGACY' in k),
                      key=lambda k:(-screens[k]['paired']['without_best_two'],out[k]['drawdown'],k))
    leads=[];fam=set()
    for key in candidates:
        f=reg[key.split('|')[0]].family
        if f in fam:continue
        leads.append(key);fam.add(f)
        if len(leads)==2:break
    Q.atomic(Q.HERE/'summary24.json',out);Q.atomic(Q.HERE/'results24.json',dict(status='SCORED',checks=screens,nominated=leads,
           native_qualified=[],nomination_scope='At most two exposed minute-development hypotheses,never deployment qualification.',
           reason='Native-second evidence has only three sessions. Minute analogues and already exposed screens remain development.'))
    lines=['# ANATOMY24: complete cell ledger','',
      'All values modelled,fees included. Minute-exact,minute-analogue and native-small-support are separate.',
      'Cumulative profit is not cash balance. No family is qualified.','',
      '|Cell / cohort|Net|Trades / won days|Continuous net|DD|Without best2|','|---|---:|---:|---:|---:|---:|']
    for key,v in out.items():
        if reg[key.split('|')[0]].kind not in ('CELL','REFERENCE'):continue
        lines.append(f"|{key}|{v['net']:,.2f}|{v['campaigns']} / {v['wins']}|{v['continuous_net']:,.2f}|{v['drawdown']:,.2f}|{v['without_best_two']:,.2f}|")
    (Q.HERE/'ANATOMY24-tables.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    # Full per-day table prevents the three new dates from being hidden in an aggregate.
    days=['# ANATOMY24 per-session results','','|Book|Index|Day|Net|Campaigns|Unresolved|','|---|---|---|---:|---:|---:|']
    for key in idx:
        if reg[key.split('|')[0]].kind!='CELL' or not key.endswith('LEGACY'):continue
        for d in record(key)['days']['adverse']:
            if d['trades'] or d['unresolved']:days.append(f"|{key}|{d['und']}|{d['day']}|{d['net']:.2f}|{d['trades']}|{d['unresolved']}|")
    (Q.HERE/'ANATOMY24-days.md').write_text('\n'.join(days)+'\n',encoding='utf-8')
    # Content hashes and restore check over local ledgers; raw market inputs stay outside Git.
    zpath=Q.HERE/'_local/ledgers24.zip'
    with zipfile.ZipFile(zpath,'w',compression=zipfile.ZIP_STORED,allowZip64=True) as z:
        for fn in sorted({v['file'] for v in idx.values()}):z.write(Q.CACHE/fn,fn)
    with zipfile.ZipFile(zpath) as z:
        for v in idx.values():assert hashlib.sha256(z.read(v['file'])).hexdigest()==v['sha256']
    Q.atomic(Q.HERE/'archive24.json',dict(status='PASS',zip='_local/ledgers24.zip',sha256=Q.sha(zpath),members=len({v['file'] for v in idx.values()}),
          restoration='All archived member bytes independently read and hashed;not a physical second-directory restore.'))
    print('REPORT COMPLETE',len(out),'ledgers;zero qualified',flush=True)

if __name__=='__main__':main()
