"""Sample vintage-level independent state and hazard refits on retained inputs."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

from common42 import ARMS, HERE, OUT, F, R, sha, tapes
from execution42 import evaluate
from hazard42 import panel


def receipt(n,key):
    ix=R.read(HERE/f"EN{n}-index.json")[key]
    p=OUT/ix["file"]
    assert sha(p)==ix["sha256"]
    return R.read(p)


def vintages(rows):
    return [rows[i] for i in sorted({0,len(rows)//2,len(rows)-1})] if rows else []


def likelihood(obs,initial,phi,half):
    center,cov,q,r=initial
    latent=np.zeros(obs.shape[0])
    variance=np.zeros(obs.shape[0])+cov
    factor=2**(1/half)
    total=0.
    count=0
    for y in obs.T:
        ok=np.isfinite(y)
        latent*=phi
        variance*=phi*phi*factor
        variance+=q*factor
        if ok.any():
            error=y[ok]-(center+latent[ok])
            s=r+variance[ok]
            total+=(np.log(s)+error*error/s).sum()
            weight=variance[ok]/s
            latent[ok]+=weight*error
            variance[ok]=weight*r
            count+=int(ok.sum())
    return total/(2*count)


def drift(mp):
    results={}
    for u in ("NIFTY","SENSEX"):
        for idx in (1,2,3,4):
            key=f"{u}|EN463:{idx:04d}"
            data=[w for w in receipt(463,key)["windows"] if w.get("transform",{}).get("theta")]
            values=[]
            for w in vintages(data):
                x=w["transform"]
                prices=np.array([mp[u,d].close for d in x["fit_dates"]])
                with np.errstate(divide="ignore",invalid="ignore"):
                    ret=np.diff(np.log(prices)*10000,axis=1,prepend=np.nan)
                phi=x["phi"]
                theta=x["theta"]
                current=likelihood(ret,theta,phi,x["half"])
                np.testing.assert_allclose(current,x["likelihood"],rtol=1e-10,atol=1e-10)
                guess=np.r_[theta[0],np.log(theta[1:])] if idx<3 else np.r_[theta[0],np.log(theta[1:]),phi]
                bounds=[(-20,20),*[(-12,12)]*3]
                if idx>=3:
                    bounds.append((0,.99))

                def objective(p):
                    return likelihood(ret,(p[0],*np.exp(p[1:4])),p[4] if len(p)==5 else 1.,x["half"])

                independent=minimize(objective,guess,method="L-BFGS-B",bounds=bounds,
                                     options=dict(maxiter=35,ftol=1e-10))
                assert np.isfinite(independent.fun)
                values.append(dict(outer=w["outer_dates"][0],likelihood=current,
                                   checked_objective=independent.fun,objective_improvement=current-independent.fun,
                                   above_provisional_tolerance=current-independent.fun>=.0005,
                                   optimizer_status=int(independent.status)))
            results[key]=values
    return results


def weights(rows,mp,arm):
    xs,ages,z,sw=[],[],[],[]
    w=F.train_weights(rows)
    for r,weight in zip(rows,w,strict=True):
        t=mp[r.index,r.date]
        a=r.action
        out=evaluate(t,a,arm)
        if out.filled is None:
            continue
        available=t.minute[out.decision] if out.decision is not None else min(a.flat,t.minute[-1])
        n=max(1,available-t.minute[out.filled]+1)
        age=min(3,sum(n>v for v in (5,10,20)))
        end=0 if out.reason not in ("TARGET","LOSS") else 1 if out.reason=="TARGET" else 2
        risk=[0]*age
        if end or n==(5,10,20,40)[age]:
            risk.append(end)
        for interval,reason in enumerate(risk):
            xs.append(r.features)
            ages.append(interval)
            z.append(reason)
            sw.append(weight/len(risk))
    return np.array(xs),np.array(ages),np.array(z),np.array(sw)


def refit_hazard(mp):
    results={}
    for u in ("NIFTY","SENSEX"):
        for i in (1,2):
            key=f"{u}|EN466:{i:04d}"
            out={}
            for w in vintages([x for x in receipt(466,key)["windows"] if x.get("model",{}).get("arms")]):
                tr=[r for d in w["fit_dates"] for r in panel(3)[u,d] if r.grid]
                stats=w["model"]
                for arm,state in zip(ARMS,stats["arms"],strict=True):
                    x,a,y,weight=weights(tr,mp,arm)
                    assert len(y)==state["risk_count"]
                    x=(x-np.asarray(stats["center"]))/np.asarray(stats["scale"])
                    a=a/3
                    columns=(x,a,*(a*x[:,j] for j in (0,3,4))) if i==2 else (x,a)
                    xx=np.column_stack((np.ones(len(x)),*columns))
                    original=np.column_stack((state["intercept"],state["coef"]))
                    actual=np.eye(3)[y]
                    total=weight.sum()
                    dim=original.shape

                    def loss(flat):
                        beta=flat.reshape(dim)
                        penalty=beta.copy()
                        penalty[:,0]=0.
                        log=xx@beta.T
                        intensity=logsumexp(log,axis=1)
                        l=(weight@(intensity-log[np.arange(len(y)),y])+.05*np.sum(penalty**2))/total
                        gradient=((weight[:,None]*(np.exp(log-intensity[:,None])-actual)).T@xx+.1*penalty)/total
                        return l,gradient.ravel()

                    checked=minimize(loss,original.ravel(),jac=True,method="L-BFGS-B",
                                     options=dict(gtol=1e-9,ftol=1e-12,maxiter=150))
                    delta=loss(original.ravel())[0]-checked.fun
                    assert np.isfinite(checked.fun) and delta>=-1e-12
                    original_logits=xx@original.T
                    refit_logits=xx@checked.x.reshape(dim).T
                    def proba(logits):
                        return np.exp(logits-logsumexp(logits,axis=1)[:,None])
                    error=np.max(np.abs(proba(original_logits)-proba(refit_logits)))
                    out[w["outer_dates"][0]+"|"+arm]=dict(intervals=len(y),objective_improvement=delta,
                                                          maximum_probability_change=float(error),
                                                          optimizer_status=int(checked.status))
            results[key]=out
    return results


def main():
    mp=tapes()
    d=drift(mp)
    print("State-space objective samples",sum(map(len,d.values())),flush=True)
    h=refit_hazard(mp)
    print("Multinomial objective samples",sum(map(len,h.values())),flush=True)
    R.atomic(HERE/"fit-verification42.json",dict(drift=d,hazard=h,
               method="Independent likelihood reevaluation and numerical refit initialized by submitted fit",
               scope="Sampled vintages, same retained tapes, same outcome contract, no complete independent forecast reconstruction"))


if __name__=="__main__":
    main()
