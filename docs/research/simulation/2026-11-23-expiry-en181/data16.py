"""Same immutable data; explicit restricted union calendar for one-wallet test."""
import round16 as V
P=V.R15

def load():
    books,bindings=P.D.load()
    for u,b in books.items():
        for t in b:t.cache16={};t.null16={}
    both={t.day:t for t in books['SENSEX']}
    both.update({t.day:t for t in books['NIFTY']});books['BOTH']=[both[d] for d in sorted(both)]
    return books,bindings

def choose(books,c):
    if c.family!='EN185':return None
    n={t.day:t for t in books['NIFTY']};s={t.day:t for t in books['SENSEX']};out=[];ctl=c.settings.get('control','')
    priority='NIFTY' if ctl=='NIFTY_ONLY' else 'SENSEX' if ctl=='SENSEX_ONLY' else c.settings['priority']
    for day in sorted(set(n)|set(s)):
        primary,other=(n,s) if priority=='NIFTY' else (s,n);out.append(primary.get(day,other.get(day)))
    assert len(out)==len({t.day for t in out})
    return out
