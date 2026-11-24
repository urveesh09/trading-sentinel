"""Post-selection falsification only;no strategy rules or frozen screens changed."""
import hashlib,sys
import numpy as np
import run24 as Q
import families24 as F
import data24 as D
import signals24 as S
import stress24 as ST
import verify24 as VF
import engine24 as E

FILES=['FOLLOWUP_STRESS24.md','followup_stress24.py']

def prepare():
    assert not (Q.HERE/'followup-started24.json').exists()
    assert not (Q.HERE/'followup-freeze24.json').exists()
    Q.atomic(Q.HERE/'followup-freeze24.json',dict(source={n:Q.source_sha(Q.HERE/n) for n in FILES},
      parent=Q.sha(Q.HERE/'freeze24.json'),index=Q.sha(Q.HERE/'ledger-index24.json'),stress=Q.source_sha(Q.HERE/'stress24.py'),
      cell='EN251:0002',dates=[['SENSEX','2026-11-19'],['NIFTY','2026-11-23']],cases=ST.CASES,
      status='POST_SELECTION_FALSIFICATION_ONLY',qualified=False))
    print('Supplementary stress frozen',flush=True)

def run():
    freeze=Q.read(Q.HERE/'followup-freeze24.json')
    for n,h in freeze['source'].items():assert Q.source_sha(Q.HERE/n)==h
    assert Q.sha(Q.HERE/'ledger-index24.json')==freeze['index'] and Q.sha(Q.HERE/'freeze24.json')==freeze['parent']
    assert Q.source_sha(Q.HERE/'stress24.py')==freeze['stress']
    assert not Q.git('status','--porcelain','--',*[str(Q.HERE/n) for n in FILES+['followup-freeze24.json']])
    assert not (Q.HERE/'followup-started24.json').exists()
    Q.atomic(Q.HERE/'followup-started24.json',dict(head=Q.git('rev-parse','HEAD'),kind=freeze['status']))
    c=next(c for c in F.registry() if c.id==freeze['cell']);out={};restart=[]
    folder=Q.HERE/'_local/followup-stress24';folder.mkdir(exist_ok=True)
    for u,date in freeze['dates']:
        t=D.load_native(u,date,allow_reserved=True)
        for name,kw in ST.CASES.items():
            a,tt=ST.scenario(t,c,name,kw);VF.finance(tt,a);VF.local_rules(tt,a,c)
            key=u+'|'+date+'|'+name;fn=hashlib.sha256(key.encode()).hexdigest()[:24]+'.json.gz'
            Q.atomic(folder/fn,Q.clean(a));out[key]=dict(file=fn,sha256=Q.sha(folder/fn),net=a['net'],unresolved=a['unresolved'],max_committed=a['bank']['max_committed'],budget=a['bank']['budget'])
        pm=dict(S.planmap(t,c));settings=F.settings(c)
        with Q.native_scope(t):
            full=E.run(t,settings,F.signature(c),c.id,entry_delay=2,sell_delay=2,planmap=dict(pm))
            buys=[e for e in full['bank']['events'] if e['side']=='BUY'];sells=[e for e in full['bank']['events'] if e['side']=='SELL']
            assert buys and sells
            cuts=[('BUY_PENDING',buys[0]['decision_i']+1),('INVENTORY_OPEN',(buys[0]['i']+sells[-1]['decision_i'])//2),('SELL_PENDING',sells[-1]['decision_i']+1)]
            for label,cut in cuts:
                first=E.run(t,settings,F.signature(c),c.id,entry_delay=2,sell_delay=2,planmap=dict(pm),stop_at=cut)
                state=first['state']
                if label=='BUY_PENDING':assert state['pending']
                if label=='INVENTORY_OPEN':assert any(p['open'] for g in state['groups'] for p in g['positions'])
                if label=='SELL_PENDING':assert any(g['sell'] for g in state['groups'])
                resumed=E.run(t,settings,F.signature(c),c.id,entry_delay=2,sell_delay=2,planmap=dict(pm),state=E.decode(E.encode(state)))
                assert E.encode(full)==E.encode(resumed),(u,date,label)
                restart.append(dict(underlying=u,date=date,phase=label,cut=cut,byte_identical=True))
        print('Followup stress/recovery complete',u,date,flush=True)
    Q.atomic(Q.HERE/'followup-stress24.json',dict(status='PASS',post_selection=True,qualified=False,ledgers=out,restarts=restart))

if __name__=='__main__':{'prepare':prepare,'run':run}[sys.argv[1]]()
