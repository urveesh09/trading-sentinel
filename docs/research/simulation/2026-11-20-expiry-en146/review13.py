"""Fresh read-only audit of archived round12; output restricted to this folder."""
from pathlib import Path
import hashlib,json,sys,unittest

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'2026-11-18-expiry-en136'
sys.path.insert(0,str(OLD))
import recover12 as Q
import verify_recovery12 as V
import evaluate12_v2 as C

def main():
    Q.verify_source()
    manifest=Q.read(OLD/'final-files12.json')
    for name,h in manifest['files'].items():
        p=OLD/name;raw=p.read_bytes();raw=raw if p.suffix=='.gz' else raw.replace(b'\r\n',b'\n')
        assert hashlib.sha256(raw).hexdigest()==h,name
    suite=unittest.defaultTestLoader.loadTestsFromNames(['test12','test_recovery12','test_counter12'])
    tests=unittest.TextTestRunner(verbosity=1).run(suite);assert tests.wasSuccessful()
    original=Q.Records(Q.read(OLD/'ledger-index12.json'));ev=Q.read(OLD/'evaluation12.json');final=Q.read(OLD/'evaluation12-v2.json')
    corrected=Q.Records(ev['corrected_index']);joined=Q.Records(dict(original.index,**ev['corrected_index']))
    identities=V.arithmetic(original)+V.arithmetic(corrected)
    V.verify_checks(joined,original,ev)
    checks=Q.R.clean(ev['checks'])
    for c in Q.F.registry():
        if c.kind!='CELL' or c.family!='EN144' or c.id not in checks:continue
        r=joined[c.id+'|NIFTY'];base=original[c.deployable+'|NIFTY']
        n=C.supported_changes(r['days']['adverse'],base['days']['adverse'],r['model_support'])
        row=checks[c.id];row['supported_changed_decisions']=n
        row['checks']['support']=row['own']['changed_parents']>=20 and n>=5
        row['passed']=all(row['checks'].values())
    assert checks==final['checks'];assert not any(v['passed'] for v in checks.values());assert final['nominated']==[]
    B,_=Q.D.load();by={c.id:c for c in Q.F.registry()};models={};sample=[]
    ids=['EN136:0008','EN137:0003','EN138:0002','EN139:0009','EN140:0006','EN141:0007','EN142:0001','EN145:0005','REF:S','REF:T']
    for cid in ids:
        c=by[cid];ms=Q.model_for(B,c,models);book=Q.trained_book(B,c,ms) if ms is not None else Q.R.build_book(B,c,'NIFTY')
        fresh=Q.R.score_config(book,c,ms);saved=original[cid+'|NIFTY']
        for field in ('days','metrics','wallet','entry_plus1','sell_plus1','seconds_delay','hash'):assert Q.R.clean(fresh[field])==saved[field],(cid,field)
        sample.append(cid)
    post=[]
    for cid in ('EN144:0001','EN144:0009'):
        c=by[cid];ms=Q.model_for(B,c,models);book=Q.trained_book(B,c,ms,'supported');fresh=Q.R.score_config(book,c,ms)
        for field in ('days','metrics','wallet','entry_plus1','sell_plus1','hash'):assert Q.R.clean(fresh[field])==corrected[cid+'|NIFTY'][field]
        post.append(cid)
    native=Q.read(OLD/'native-reference-wallets12.json')['configs']
    for cid in ('REF:E032_native','REF:EN55_native'):
        r=next(c.rule() for c in Q.R.families10.registry() if c.id==cid)
        for u in B:
            for sc in ('ordinary','adverse'):assert Q.R.lab10.wallet10(B[u],r,sc)==native[cid+'|'+u][sc]
    transport=Q.read(OLD/'transport12.json');assert len(transport['expected_dates'])==44 and transport['dates']==24
    actual={d['day'] for d in transport['controls']['native']['days']}|{d['day'] for d in transport['excluded']}
    assert actual==set(transport['expected_dates'])
    assert any(d['day']=='2026-11-19' for d in transport['excluded'])
    S=original['REF:S|NIFTY'];T=original['REF:T|NIFTY'];a=original['EN139:0009|NIFTY']
    assert round(a['wallet']['adverse']['P']-S['wallet']['adverse']['P'],2)==1666.19
    assert round(a['metrics']['adverse']['net']-T['metrics']['adverse']['net'],2)==-654.49
    result=dict(status='PASS',archived_artifact_identities=len(manifest['files']),unit_tests=tests.testsRun,
        original_ledgers=len(original),postfit_ledgers=len(corrected),parent_identities=identities,fresh_original_reruns=sample,
        fresh_postfit_reruns=post,native_reference_wallets_rerun=8,final_nomination=[],transport_expected=44,transport_eligible=24,
        old_artifacts_unchanged=True,source_sha256=Q.R.source_sha(__file__),limits='same-simulator reruns validate reproducibility, not exchange fills or profitable prediction')
    (HERE/'review13.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)

if __name__=='__main__':main()
