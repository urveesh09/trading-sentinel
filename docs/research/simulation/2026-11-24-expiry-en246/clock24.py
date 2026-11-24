"""Elapsed-time lookups and declared observation ages; no interpolation."""
import numpy as np

def native(t):return bool(getattr(t,'native24',False))
def seconds(t,i):return int(round(float(t.minute[i])*60))
def open_minute(t,i):return float(t.raw_seconds24[i])/60 if native(t) else float(t.minute[i]-1)

def at(t,i,w):
    target=float(t.minute[i])-w;k=int(np.searchsorted(t.minute,target-1e-8))
    return k if k<=i and k<t.n and abs(float(t.minute[k])-target)<1e-7 else None

def indices(t,i,span,step=5,exclude=False):
    end=seconds(t,i)-(step if exclude else 0);start=end-span
    if start<seconds(t,0):return None
    target=np.arange(start,end+1,step,dtype=int)
    allsec=t.seconds24 if native(t) else np.rint(t.minute*60).astype(int);ks=np.searchsorted(allsec,target)
    if np.any(ks>=t.n) or np.any(allsec[ks]!=target):return None
    return ks

def valid_window(values,ks,step=5):
    if ks is None or len(ks)<2:return None
    v=np.asarray(values)[ks];good=np.isfinite(v)
    if good.mean()<.90:return None
    holes=np.flatnonzero(~good)
    if len(holes):
        runs=np.split(holes,np.flatnonzero(np.diff(holes)>1)+1)
        if max(len(a)*step for a in runs)>10:return None
    return v[good]

def rms(t,i,span=300,step=5,values=None,ages=None):
    ks=indices(t,i,span,step,True)
    if ks is None:return None
    a=np.asarray(t.close if values is None else values)[ks].copy()
    if native(t):
        age=ages if ages is not None else getattr(t,'xage24',None) if values is None else None
        if age is not None:a[np.asarray(age)[ks]>step]=np.nan
    v=valid_window(a,np.arange(len(a)),step)
    if v is None:return None
    # Missing adjacent bins never create a synthetic change over the missing interval.
    ds=np.diff(a);ds=ds[np.isfinite(ds)]
    if len(ds)<.8*(len(a)-1):return None
    r=float(np.sqrt(np.mean(ds**2)));return r if r>0 else None

def efficiency(t,i,W,values=None,step=5):
    ks=indices(t,i,W*60,step);a=valid_window(t.close if values is None else values,ks,step)
    if a is None:return None
    original=np.asarray(t.close if values is None else values)[ks]
    if not np.isfinite([original[0],original[-1]]).all():return None
    path=float(np.abs(np.diff(a)).sum())
    return abs(float(original[-1]-original[0]))/path if path>0 else 0.
