"""Separate independent marked-equity reconstruction, registered before score."""
from pathlib import Path
import run14 as R
import numpy as np

def worst(t,parents,sp):
    if not parents:return 0.
    first=min(p['entry_i'] for p in parents);last=max(p.get('exit_i') if p.get('exit_i') is not None else t.n-1 for p in parents);low=0.
    for i in range(first,last+1):
        equity=0.
        for p in parents:
            cash=0.;qty=0
            for e in p['events']:
                if e['i']>i:continue
                value=e['price']*e['lots']*sp.lot
                cash+=value*(-1 if e['side']=='BUY' else 1)-e['fees'];qty+=e['lots']*(1 if e['side']=='BUY' else -1)
            if qty:
                v=t.q[i,p['j'],2];bid=R.E.L4.bid_of(float(v)) if np.isfinite(v) and v>0 else 0.
                if bid>0:cash+=max(0.,bid*qty*sp.lot-round(sp.order+bid*qty*sp.lot*sp.sell_rate,2))
            equity+=cash
        low=min(low,equity)
    return round(low,2)

def main():
    R.verify_freeze();f=R.read(R.HERE/'freeze14-additional.json');assert R.source_sha(__file__)==f['verify_marks14.py']
    B,_=R.D.load();tapes={u:{t.day:t for t in book} for u,book in B.items()};records=R.Records(R.read(R.HERE/'ledger-index14.json'));checked=days=0
    for key in records:
        cid,u=key.split('|');r=records[key]
        if cid in ('REF:E032_native','REF:EN55_native'):continue
        sp=R.E.L4.spec_of(B[u][0])
        for sc,w in r['wallet'].items():
            total=peak=drawdown=0.
            for d in w['days']:
                mark=worst(tapes[u][d['day']],d['parents'],sp);drawdown=max(drawdown,peak-total-min(0.,mark));total=round(total+d['net'],2);peak=max(peak,total);days+=1
            assert abs(round(drawdown,2)-w['liq_dd'])<.025,(key,sc,drawdown,w['liq_dd']);checked+=1
    R.atomic(R.HERE/'verification-marks14.json',dict(status='PASS',wallet_paths=checked,day_marks=days,native_external_paths='not independently marked here; no embedded parent events',source_sha=R.source_sha(__file__)))
    print('MARK VERIFICATION PASS',checked,days)

if __name__=='__main__':main()
