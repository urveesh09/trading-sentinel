"""Fixed opposite-premium veto on frozen CROSS cues; count, freeze, score."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import sys
import platform
import numpy as np
import study604 as S
import money606 as E
from docs.research.simulation.expiry_replay.bar_replay import BarRules,simulate,bar_cues
from docs.research.simulation.expiry_replay.audit import audit_bars
from docs.research.simulation.expiry_replay.engine import Settings
from docs.research.simulation.expiry_replay.workflow import committed

COUNTS=S.HERE/'EN614-counts.json'
FREEZE=S.HERE/'EN614-freeze.json'
PROFILES=('CROSS614_DATA','CROSS614_NET','CROSS614_EACH')


def veto(prices,volumes):
    if len(prices)!=3 or len(volumes)!=3 or not np.isfinite(prices+volumes).all():return None
    if min(prices)<=0 or min(volumes)<=0:return None
    bid=[S.M.data8.L7.L4.bid_of(float(v)) for v in prices]
    return dict(net=bool(bid[-1]<=bid[0]),each=bool(bid[1]<=bid[0] and bid[2]<=bid[1]),bids=bid)


def count():
    old=S.read(S.HERE/'EN608-counts.json')['sessions']
    sessions={};missing=0
    for tape,spec,_ in S.M.panels('SENSEX'):
        key='SENSEX-'+tape.day
        raw=old[key]['profiles_by_fee']['0']['CROSS_OPEN']
        lookup={(float(k),int(d)):j for j,(k,d) in enumerate(zip(tape.strikes,tape.kinds))}
        profiles={p:[] for p in PROFILES}
        evidence=[]
        for e in raw:
            i=e['source_index']
            if int(tape.minute[i])*60!=e['clock']:raise ValueError('Wrong source date/clock')
            j=lookup.get((e['strike'],-e['side']))
            result=None if j is None else veto(tape.q[i-2:i+1,j,3].tolist(),tape.q[i-2:i+1,j,4].tolist())
            evidence.append(dict(clock=e['clock'],result=result))
            if result is None:missing+=1;continue
            profiles['CROSS614_DATA'].append(e)
            if result['net']:profiles['CROSS614_NET'].append(e)
            if result['each']:profiles['CROSS614_EACH'].append(e)
        sessions[key]=dict(day=tape.day,index='SENSEX',profiles=profiles,evidence=evidence)
    support={}
    for p in PROFILES:
        support[p]={}
        for extra in (0,500):
            cells=[]
            for row in sessions.values():
                tape=S.make_tape('SENSEX',row['day'],extra)
                found=list(bar_cues(tape,E.entry(tape,p,row['profiles'][p]),BarRules(60,1),period=60))
                cells.append(found)
            support[p][str(extra)]=dict(episodes=sum(map(len,cells)),dates=sum(bool(c) for c in cells))
    data_alias=all(r['profiles']['CROSS614_DATA']==old[k]['profiles_by_fee']['0']['CROSS_OPEN'] for k,r in sessions.items())
    enabled=[p for p in PROFILES if all(v['episodes']>=10 and v['dates']>=3 for v in support[p].values())]
    if data_alias and 'CROSS614_DATA' in enabled:enabled.remove('CROSS614_DATA')
    return dict(family='EN614',stage='COUNTS_ONLY',sessions=sessions,support=support,
                enabled=enabled,same_data_control_alias=data_alias,missing_counterpart_cues=missing)


def freeze():
    c=S.read(COUNTS)
    files=dict(S.read(S.HERE/'money-freeze.json')['files'])
    for name in ('follow614.py','test_follow614.py','EN614-plan.md','EN614-counts.json'):
        p=S.HERE/name;files[p.relative_to(S.ROOT).as_posix()]=S.digest(p)
    for p,expected in S.M.inputs().items():
        if S.digest(p)!=expected:raise ValueError('Original source evidence changed')
        files[str(p)]=expected
    changes={p:{k:len(r['profiles']['CROSS614_DATA'])-len(r['profiles'][p]) for k,r in c['sessions'].items()
                if r['profiles']['CROSS614_DATA']!=r['profiles'][p]} for p in c['enabled']}
    enabled=[p for p in c['enabled'] if sum(changes[p].values())>=5 and len(changes[p])>=3]
    control=S.HERE/'money-results.json';files[control.relative_to(S.ROOT).as_posix()]=S.digest(control)
    return dict(family='EN614',files=files,profiles=enabled,scenarios=E.SCENARIOS,changed_cues=changes,
                count_sha256=S.digest(COUNTS),same_data_control_alias=c['same_data_control_alias'],
                python=platform.python_version(),numpy=np.__version__)


def run():
    committed(FREEZE);f=S.read(FREEZE)
    if (f['python'],f['numpy'])!=(platform.python_version(),np.__version__):raise ValueError('Runtime changed')
    for name,expected in f['files'].items():
        if S.digest(S.ROOT/name)!=expected:raise ValueError('Changed frozen dependency '+name)
    c=S.read(COUNTS);folder=S.LOCAL/'en614-books';folder.mkdir(exist_ok=True)
    aggregate={};hashes={};replayed=reused=0
    parent=S.read(S.HERE/'money-results.json')
    for key,row in c['sessions'].items():
        tape=S.make_tape('SENSEX',row['day']);sp=tape.spec;books={};reuse={}
        dest=folder/(key+'.json')
        if dest.exists():raise FileExistsError('Do not rescore '+str(dest))
        old_path=S.LOCAL/'money-books'/(key+'.json')
        if S.digest(old_path)!=parent['book_hashes'][old_path.name]:raise ValueError('Control archive changed')
        old_books=S.read(old_path)['books']
        for d,t,fee,b in f['scenarios']:
            tape.spec=replace(sp,tariff=replace(sp.tariff,fixed=sp.tariff.fixed+fee))
            scenario=S.E.scenario_key(d,t,fee,b)
            for profile in f['profiles']:
                rules=BarRules(60,t,no_better_than_last=b);cfg=Settings(d,ttl=60)
                alias=row['profiles'][profile]==row['profiles']['CROSS614_DATA'] and c['same_data_control_alias']
                if alias:
                    book=old_books['CROSS_OPEN|'+scenario]
                    reused+=1
                    reuse[profile+'|'+scenario]=dict(path=str(old_path.relative_to(S.ROOT)),
                        sha256=parent['book_hashes'][old_path.name],book='CROSS_OPEN|'+scenario)
                else:
                    book=simulate(tape,cfg,rules,E.entry(tape,profile,row['profiles'][profile]),period=60)
                    replayed+=1
                audit_bars(tape,cfg,rules,book)
                for o in book['orders']:
                    m=tape.options[o['token']];o['contract']=f"SENSEX-{row['day']}-{m['strike']:g}-{m['type']}"
                books[profile+'|'+scenario]=book
                aggregate.setdefault(profile+'|'+scenario,{})[row['day']]=book
        S.result(dest,dict(day=row['day'],books=books,reused= reuse));hashes[dest.name]=S.digest(dest)
    return dict(family='EN614',stage='SCORED_EXPOSED_SIMULATION',freeze_sha256=S.digest(FREEZE),
                summaries={k:S.archive_summary(v) for k,v in aggregate.items()},book_hashes=hashes,
                same_data_control_alias=c['same_data_control_alias'],replayed_books=replayed,reused_books=reused)


if __name__=='__main__':
    command=sys.argv[1]
    if command=='count':
        r=count();S.result(COUNTS,r);print(r['support'],'enabled',r['enabled'],'alias',r['same_data_control_alias'])
    elif command=='freeze':S.result(FREEZE,freeze());print('EN614 freeze written; commit before score')
    elif command=='run':S.result(S.HERE/'EN614-results.json',run());print('EN614 score complete')
    else:raise ValueError('Unknown command')
