"""Additional fresh-process candidate coverage for the corrected population."""
import recover12 as Q

def main():
    Q.verify_source();B,_=Q.D.load();models={};ev=Q.read(Q.HERE/'evaluation12-v2.json');rs=Q.Records(ev['corrected_index']);by={c.id:c for c in Q.F.registry()};checked=[]
    for cid in ('EN144:0001','EN144:0009','EN144:0016'):
        c=by[cid];ms=Q.model_for(B,c,models);book=Q.trained_book(B,c,ms,'supported');fresh=Q.R.score_config(book,c,ms);saved=rs[cid+'|NIFTY']
        for field in ('days','metrics','wallet','entry_plus1','sell_plus1','seconds_delay','hash'):assert Q.R.clean(fresh[field])==saved[field],(cid,field)
        checked.append(cid)
    Q.atomic(Q.HERE/'verification-postfit-cells12.json',dict(status='PASS',fresh_candidates=checked,source_sha256=Q.R.source_sha(__file__)))
    print('POSTFIT CANDIDATES PASS',flush=True)

if __name__=='__main__':main()
