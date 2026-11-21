import numpy as np
import round14
import data13 as OLD
import families14 as F

def load():
    B,bindings=OLD.load()
    for book in B.values():
        for t in book:
            t.cache14={};t.events14={};t.notes14={}
            # Scoped memoization even for retained tapes; exact audited evaluator.
            a=round14.prefix14.signal_for_prefix(t,F.native())
            t.base14={'N':a,'S':t.base13.get('S',np.zeros(t.n,np.int8)),'T':t.base13.get('T',np.zeros(t.n,np.int8)),'B1':t.base13['B1']}
    return B,bindings
