"""Verifier-only correction 2: P18.trim omits the duplicated group 'anchor'.
Use a shallow audit view with anchor=positions[0]; never change the stored ledger. The first
failure is retained in _local/verify27.log. No financial rule or score is changed.
"""
import verify27b as B
OLD=B.OLD
PREDICATES=OLD.predicates
def predicates(t,d,c):
    view=dict(d,groups=[dict(g,anchor=g['positions'][0]) for g in d['groups']])
    return PREDICATES(t,view,c)
OLD.predicates=predicates
if __name__=='__main__':OLD.verify()
