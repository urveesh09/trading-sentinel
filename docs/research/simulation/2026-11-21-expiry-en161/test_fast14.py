import unittest,json
import test14 as T
import fast14 as F
R=F.R

class Cache(unittest.TestCase):
    def test_all80_same_synthetic_receipt(self):
        for c in R.F.registry():
            if c.kind!='CELL':continue
            a=T.tape();b=T.tape();old=R.clean(R.day(a,c))
            restore=F.activate()
            try:new=R.clean(R.day(b,c))
            finally:restore()
            self.assertEqual(old,new,c.id)
    def test_different_tapes_have_separate_arrays(self):
        a=T.tape();b=T.tape();b.base14['N'][:]=0;restore=F.activate()
        try:self.assertNotEqual(int(R.P.signal(a,T.config()).sum()),int(R.P.signal(b,T.config()).sum()))
        finally:restore()
    def test_cache_owns_no_raw_id_keys(self):
        t=T.tape();restore=F.activate()
        try:
            R.P.signal(t,T.config());self.assertTrue(all(isinstance(k,str) for k in t._frozen_signals_fast14))
        finally:restore()
    def test_cached_signal_readonly(self):
        t=T.tape();restore=F.activate()
        try:self.assertFalse(R.P.signal(t,T.config()).flags.writeable)
        finally:restore()

if __name__=='__main__':unittest.main()
