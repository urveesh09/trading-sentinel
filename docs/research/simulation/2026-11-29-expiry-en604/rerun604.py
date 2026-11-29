"""Fresh-process reproduction of specified frozen books; not a new parameter score."""
from dataclasses import replace
import json
import subprocess
import sys
import study604 as S
import money606 as E
from docs.research.simulation.expiry_replay.bar_replay import BarRules,simulate
from docs.research.simulation.expiry_replay.engine import Settings

CASES=[('NIFTY-2026-08-25','PHASE2'),('NIFTY-2026-09-01','PHASE1'),
       ('NIFTY-2026-09-15','DELAY10'),('SENSEX-2025-11-13','CROSS1250'),
       ('SENSEX-2026-04-30','CROSS_OPEN'),('SENSEX-2026-09-17','CROSS_OPPOSITE'),
       ('SENSEX-2025-08-19','CROSS614_EACH'),('SENSEX-2026-09-17','CROSS614_EACH')]


def one(number):
    key,profile=CASES[number//2]
    b=bool(number%2)
    index,day=key.split('-',1)
    if profile.startswith('CROSS614'):
        source=S.read(S.HERE/'EN614-counts.json')['sessions'][key]['profiles'][profile]
        expected=S.read(S.LOCAL/'en614-books'/(key+'.json'))['books'][profile+'|'+S.E.scenario_key(.25,1,0,b)]
    else:
        source=(S.read(S.HERE/'EN605-results.json')['sessions']|S.read(S.HERE/'EN608-counts.json')['sessions'])[key]
        source=E.rows_for(source,profile,0)
        expected=S.read(S.LOCAL/'money-books'/(key+'.json'))['books'][profile+'|'+S.E.scenario_key(.25,1,0,b)]
    tape=S.make_tape(index,day)
    kw=dict(entry_period=10,entry_phase=1) if index=='NIFTY' else {}
    actual=simulate(tape,Settings(.25,ttl=60),BarRules(60,1,no_better_than_last=b),
                    E.entry(tape,profile,source),period=60,**kw)
    for o in actual['orders']:
        m=tape.options[o['token']];o['contract']=f"{index}-{day}-{m['strike']:g}-{m['type']}"
    if S.hash_json(actual)!=S.hash_json(expected):raise ValueError('Fresh rerun differs')
    return dict(case=number,index=index,date=day,profile=profile,no_better_than_signal=b,
                sha256=S.hash_json(actual),identical=True)


if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1].isdigit():
        print(json.dumps(one(int(sys.argv[1]))))
    else:
        from concurrent.futures import ThreadPoolExecutor
        def child(n):
            p=subprocess.run([sys.executable,'-B',str(S.HERE/'rerun604.py'),str(n)],
                             capture_output=True,text=True,check=True)
            return json.loads(p.stdout.strip().splitlines()[-1])
        with ThreadPoolExecutor(max_workers=3) as pool:
            results=list(pool.map(child,range(16)))
        S.result(S.HERE/'fresh-reruns.json',dict(scope='16 specified cases in16 fresh interpreters',cases=results))
        print('16 fresh-process book hashes identical')
