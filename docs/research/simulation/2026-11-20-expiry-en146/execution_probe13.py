"""Outcome-free reproduction of minute/second liquidity aggregation confounding."""
from pathlib import Path
import sys,json,hashlib
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-11-18-expiry-en136'))
import test12,engine12 as E,seconds12

def main():
    t=test12.tape();sp=E.L4.spec_of(t);i=230;j=10
    # Every second trades one full lot, with identical prices. Both resolutions
    # see precisely the same summed volume; no invalid fractional-lot tape.
    seconds=np.tile([10.,10.,10.,10.,float(sp.lot)],(60,1))
    t.q[i,j]=[10.,10.,10.,10.,float(sp.lot*60)];t.active_second12=True
    minute_fill,px=E.execute(sp,t,i,j,'SELL','ordinary',1,{})
    second_fills=[seconds12.price(sp,row,'ordinary',1)[0] for row in seconds]
    assert minute_fill==1 and sum(second_fills)==0
    assert seconds[:,4].sum()==t.q[i,j,4]
    result=dict(status='REPRODUCED',minute_fill_lots=minute_fill,second_fill_lots=sum(second_fills),
        matched_total_volume=int(seconds[:,4].sum()),lot=sp.lot,participation=.2,
        issue='minute execute ignores active_second12; whole-lot participation resets each second in fine executor',
        implication='fine/close timing comparison mixes execution resolution; match executor/arrival/capacity before attributing gains to speed',
        affected='EN137/EN142 fine-versus-minute contrasts; not the minute-only S/T/EN139 financial ledgers',
        no_strategy_scored=True,source_sha256=hashlib.sha256(Path(__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest())
    (HERE/'execution-probe13.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))

if __name__=='__main__':main()
