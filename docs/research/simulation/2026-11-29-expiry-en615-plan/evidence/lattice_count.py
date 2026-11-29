"""SIGNAL COUNTS ONLY on the exposed rosters. No outcome after any signal is read."""
import math, numpy as np, collections
import study604 as S
L4=S.M.data8.L7.L4
STEP={'NIFTY':50,'SENSEX':100}
def scan(tape,spec,lo,hi,shift,premium,fut,confirm_n=2):
    step=spec.step; look={(float(k),int(d)):j for j,(k,d) in enumerate(zip(tape.strikes,tape.kinds))}
    out=[];seen=set()
    for i in range(31,tape.n):
        m=tape.minute[i]
        if m<=lo or m>=hi: continue
        a,b=tape.close[i-1],tape.close[i]
        basis=tape.f[i-10:i,3]-tape.close[i-10:i]
        if not np.isfinite([a,b,tape.f[i,3],tape.noise13[i],*basis]).all() or tape.noise13[i]<=0: continue
        d=1 if b>a else -1 if b<a else 0
        if not d: continue
        x=step*shift
        lv=[k*step+x for k in range(int(math.floor((min(a,b)-x)/step)),int(math.ceil((max(a,b)-x)/step))+1)]
        cand=[]
        for L in lv:
            if not (d*(L-a)>0 and d*(L-b)<=0): continue
            if fut and not d*(L-(tape.f[i,3]-float(np.median(basis))))<=0: continue
            if (L,d) in seen: continue
            if premium:
                j=look.get((float(L-x if d==1 else L-x if x==0 else L-x+step),d))
                if j is None: continue
                p=[L4.bid_of(float(v)) if np.isfinite(v) and v>0 else math.nan for v in tape.q[i-confirm_n:i+1,j,3]]
                if not np.isfinite(p).all() or not all(q>r for r,q in zip(p,p[1:])): continue
            cand.append((abs(L-b),L))
        if cand:
            L=min(cand)[1]; seen.add((L,d)); out.append((int(m),d,L))
    return out
V={'LATTICE_prem_fut':(780,900,0,1,1),'LATTICE_nofut':(780,900,0,1,0),'LATTICE_noprem_fut':(780,900,0,0,1),'PLACEBO_half_noprem_fut':(780,900,.5,0,1),'LATTICE_noprem_1200':(720,780,0,0,1)}
for idx in ('SENSEX','NIFTY'):
    c={k:[0,0,collections.Counter()] for k in V};n=0
    for tape,spec,_ in S.M.panels(idx):
        sp=L4.spec_of(tape);n+=1
        for k,v in V.items():
            e=scan(tape,sp,*v);c[k][0]+=len(e);c[k][1]+=bool(e)
            for m,d,L in e:c[k][2][(m//30)]+=1
    for k,v in c.items(): print(idx,n,k,'cues',v[0],'dates',v[1],sorted(v[2].items()),flush=True)
