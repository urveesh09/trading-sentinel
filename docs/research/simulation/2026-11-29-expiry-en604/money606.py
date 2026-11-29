"""Shared-engine afternoon entry pilots. Count, committed freeze, one accepted score."""
from collections import Counter, defaultdict
from dataclasses import replace
from math import floor
from pathlib import Path
import json
import platform
import sys
import numpy as np

import study604 as S
from docs.research.simulation.expiry_replay.bar_replay import BarRules,bar_cues,simulate
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.bars import BarView
from docs.research.simulation.expiry_replay.engine import Intent,Settings,reserve
from docs.research.simulation.expiry_replay.workflow import committed

FREEZE=S.HERE/'money-freeze.json'
COUNTS=S.HERE/'money-counts.json'
BOOKS=S.LOCAL/'money-books'
SCENARIOS=[(d,t,f,b) for d in (.25,3) for t in (1,3) for f in (0,500) for b in (False,True)]


def rows_for(session,profile,fee):
    if session['index']=='NIFTY':
        base='PHASE1' if profile.startswith('DELAY') else profile
        events=[dict(e) for e in session['profiles'][base]]
        if profile.startswith('DELAY'):
            delay=int(profile[5:])
            events=[dict(e,clock=e['clock']+delay) for e in events if e['clock']+delay<900*60]
        return events
    base='CROSS_OPEN' if profile=='CROSS_OPPOSITE' else profile
    events=[dict(e) for e in session['profiles_by_fee'][str(fee)][base]]
    if profile=='CROSS_OPPOSITE':
        events=[dict(e,side=-e['side'],right='PE' if e['right']=='CE' else 'CE') for e in events]
    return events


def entry(tape,profile,events):
    by_clock={e['clock']:e for e in events}
    if len(by_clock)!=len(events):raise ValueError('Duplicate decision clock')
    tariff=tape.spec.tariff
    def enter(view):
        e=by_clock.get(view.clock)
        if e is None:return None
        choices=[]
        for token,meta in view.options.items():
            if meta['type']!=('CE' if e['side']==1 else 'PE'):continue
            if profile.startswith('CROSS'):
                if meta['strike']!=e['strike']:continue
                distance=0
            else:
                distance=e['side']*(meta['strike']-e['spot'])
                if not 0<distance<=200:continue
            bar=view.latest(token)
            if bar is None or bar.volume is None or bar.volume<=0:continue
            if not 0<=view.clock-(bar.observed_end+tape.spec.availability_lag)<60:continue
            limit=floor(bar.close*108/view.tick+1e-8)*view.tick
            if limit<=0 or reserve(1,limit,tariff)>1_000_000:continue
            choices.append((distance,token,limit))
        if choices:
            _,token,limit=min(choices)
            return Intent(token,limit,profile,direction=e['side'],entry_deadline=900*60)
    return enter


def options_for(session):
    if session['index']=='NIFTY':return ['PHASE0','PHASE1','PHASE2','PHASE3','DELAY10','DELAY30']
    return ['CROSS1250','CROSS_OPEN','CROSS_OPPOSITE']


def counts():
    phase=S.read(S.HERE/'EN605-results.json')['sessions']
    cross=S.read(S.HERE/'EN608-counts.json')['sessions']
    sessions=phase|cross
    # SENSEX phase counts stay count-only; the supported SENSEX source is CROSS.
    sessions={k:r for k,r in sessions.items() if r['index']=='NIFTY' or 'profiles_by_fee' in r}
    out={}
    for key,session in sessions.items():
        info={}
        tape=S.make_tape(session['index'],session['day'])
        original_spec=tape.spec
        for fee in (0,500):
            tape.spec=replace(original_spec,tariff=replace(original_spec.tariff,fixed=original_spec.tariff.fixed+fee))
            for profile in options_for(session):
                events=rows_for(session,profile,fee)
                p=10 if session['index']=='NIFTY' else 60
                ph=1 if p==10 else 0
                found=list(bar_cues(tape,entry(tape,profile,events),BarRules(60,1),
                                    period=p,phase=ph,allow_subnative_decisions=p<60))
                info[profile+'|'+str(fee)]=[c for c,_ in found]
        out[key]=dict(index=session['index'],day=session['day'],actionable=info)
    support={}
    for index in ('NIFTY','SENSEX'):
        support[index]={}
        for profile in (options_for(next(r for r in sessions.values() if r['index']==index))):
            support[index][profile]={}
            for fee in (0,500):
                cells=[r['actionable'][profile+'|'+str(fee)] for r in out.values() if r['index']==index]
                support[index][profile][str(fee)]=dict(episodes=sum(map(len,cells)),dates=sum(bool(x) for x in cells))
    enabled={
        'NIFTY':['PHASE0','PHASE1'],
        'SENSEX':['CROSS1250'],
    }
    def enough(index,profile,n=5):
        return all(v['episodes']>=n and v['dates']>=3 for v in support[index][profile].values())
    if enough('NIFTY','PHASE2'):
        enabled['NIFTY']+=['PHASE2','DELAY10','DELAY30']
    if enough('NIFTY','PHASE3'):enabled['NIFTY'].append('PHASE3')
    if enough('SENSEX','CROSS_OPEN',10):enabled['SENSEX'].append('CROSS_OPEN')
    # Paired common support, not just standalone opposite affordability.
    common={}
    for fee in (0,500):
        rows=[(r,set(r['actionable']['CROSS_OPEN|'+str(fee)])&set(r['actionable']['CROSS_OPPOSITE|'+str(fee)]))
              for r in out.values() if r['index']=='SENSEX']
        common[str(fee)]=dict(episodes=sum(len(c) for _,c in rows),dates=sum(bool(c) for _,c in rows))
    if 'CROSS_OPEN' in enabled['SENSEX'] and all(v['episodes']>=10 and v['dates']>=3 for v in common.values()):
        enabled['SENSEX'].append('CROSS_OPPOSITE')
    return dict(stage='COUNTS_ONLY_NO_MONEY',support=support,enabled=enabled,sessions=out,
                paired_cross_common=common,eligible_source_files=['EN605-results.json','EN608-counts.json'])


def freeze():
    c=S.read(COUNTS)
    files=S.bound_files()
    for name in ('EN605-results.json','EN608-counts.json','money-counts.json','harness-parity.json'):
        path=S.HERE/name;files[path.relative_to(S.ROOT).as_posix()]=S.digest(path)
    native=Path(S.read(S.SIM/'2026-11-28-expiry-en564/roster.json')['source'])
    files[str(native)]=S.digest(native)
    for row in c['sessions'].values():
        spec=S.snapshot_spec(row['index'],row['day'])
        files[spec.database.path.relative_to(S.ROOT).as_posix()]=spec.database.sha256
    return dict(kind='EN606-609 fixed afternoon entry studies',files=files,enabled=c['enabled'],
                scenarios=SCENARIOS,python=platform.python_version(),numpy=np.__version__,
                lanes=dict(NIFTY='HYBRID_NATIVE_SIGNAL_MINUTE_EXECUTION_PROXY',SENSEX='MINUTE_TRADE_BAR_PROXY'),
                risk=dict(opening=3_000_000,shared_allowance=1_000_000,physical_lots=1),
                afternoon_only=True,exposure='ALREADY_EXPOSED_DEVELOPMENT')


def verify_freeze():
    committed(FREEZE)
    f=S.read(FREEZE)
    for name,expected in f['files'].items():
        if S.digest(S.ROOT/name)!=expected:raise ValueError('Frozen file changed: '+name)
    if f['python']!=platform.python_version() or f['numpy']!=np.__version__:
        raise ValueError('Scientific runtime changed')
    return f


def run(selected=None):
    f=verify_freeze()
    if selected is not None and selected not in f['enabled']:raise ValueError('Unknown index batch')
    phase=S.read(S.HERE/'EN605-results.json')['sessions']
    cross=S.read(S.HERE/'EN608-counts.json')['sessions']
    sessions={k:r for k,r in (phase|cross).items() if r['index']=='NIFTY' or 'profiles_by_fee' in r}
    if selected is not None:sessions={k:r for k,r in sessions.items() if r['index']==selected}
    BOOKS.mkdir(parents=True,exist_ok=True)
    summaries={i:{} for i in f['enabled'] if selected is None or i==selected}
    stored={}
    for key,session in sessions.items():
        dest=BOOKS/(key+'.json')
        if dest.exists():raise FileExistsError('Do not rescore or overwrite: '+str(dest))
        books={}
        index,day=session['index'],session['day']
        tape=S.make_tape(index,day)
        original_spec=tape.spec
        for d,t,fee,nblp in f['scenarios']:
            tape.spec=replace(original_spec,tariff=replace(original_spec.tariff,fixed=original_spec.tariff.fixed+fee))
            settings=Settings(d,ttl=60)
            rules=BarRules(60,t,no_better_than_last=nblp)
            scenario=S.E.scenario_key(d,t,fee,nblp)
            for profile in f['enabled'][index]:
                events=rows_for(session,profile,fee)
                enter=entry(tape,profile,events)
                kw=dict(entry_period=10,entry_phase=1) if index=='NIFTY' else {}
                book=simulate(tape,settings,rules,enter,period=60,**kw)
                audit_bars(tape,settings,rules,book)
                for o in book['orders']:
                    meta=tape.options[o['token']]
                    o['contract']=f"{index}-{day}-{meta['strike']:g}-{meta['type']}"
                books[profile+'|'+scenario]=book
                summaries[index].setdefault(profile+'|'+scenario,{})[day]=book
        S.result(dest,dict(index=index,day=day,books=books))
        stored[dest.name]=S.digest(dest)
        print('scored',key,'books',len(books),flush=True)
    final={i:{p:S.archive_summary(days) for p,days in rows.items()} for i,rows in summaries.items()}
    return dict(stage='SCORED_EXPOSED_SIMULATION',freeze_sha256=S.digest(FREEZE),summaries=final,
                book_hashes=stored,book_count=sum(len(f['enabled'][r['index']])*16 for r in sessions.values()),
                lanes=f['lanes'],no_broker_execution=True)


def merge():
    panels=[S.read(S.HERE/('money-results-'+i+'.json')) for i in ('NIFTY','SENSEX')]
    if any(p['freeze_sha256']!=S.digest(FREEZE) for p in panels):raise ValueError('Batch freeze mismatch')
    if set(panels[0]['book_hashes'])&set(panels[1]['book_hashes']):raise ValueError('Duplicate scored batch')
    return dict(stage='SCORED_EXPOSED_SIMULATION',freeze_sha256=S.digest(FREEZE),
                summaries=panels[0]['summaries']|panels[1]['summaries'],
                book_hashes=panels[0]['book_hashes']|panels[1]['book_hashes'],
                book_count=sum(p['book_count'] for p in panels),lanes=panels[0]['lanes'],no_broker_execution=True)


if __name__=='__main__':
    command=sys.argv[1]
    if command=='count':
        r=counts();S.result(COUNTS,r);print(json.dumps(dict(support=r['support'],enabled=r['enabled'])))
    elif command=='freeze':
        S.result(FREEZE,freeze());print('Monetary freeze written; commit before run')
    elif command=='run':
        index=sys.argv[2] if len(sys.argv)>2 else None
        name='money-results-'+index+'.json' if index else 'money-results.json'
        S.result(S.HERE/name,run(index));print('Money batch complete',index)
    elif command=='merge':
        S.result(S.HERE/'money-results.json',merge());print('Batch summaries merged without rescoring')
    else:raise ValueError('Unknown command')
