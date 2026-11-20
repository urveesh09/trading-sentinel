"""Outcome-free tests for interrupted-run recovery and evaluation population."""
import tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
import recover12 as Q
import families12 as F

class Recovery(unittest.TestCase):
    def test_atomic_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            for suffix in ('.json','.json.gz'):
                p=Path(d)/('state'+suffix);Q.atomic(p,{'key':[1,2]},suffix.endswith('gz'))
                self.assertEqual(Q.read(p),{'key':[1,2]});self.assertFalse(p.with_name(p.name+'.tmp').exists())
    def test_empty_date_survives_expected_manifest(self):
        jobs=[dict(name='SENSEX',kind='option',interval='1minute',start='2024-11-22 12:00:00')]
        self.assertEqual(Q.expected_transport({'manifest.json':{'jobs':jobs}}),['2024-11-22'])
    def test_geometry_gate(self):
        c=F.Config('TEST','EN140',{'allocation':'MIXED'})
        self.assertFalse(Q.geometry_eligible(c,{'cells':{'TEST':{'baskets':1}}}))
        self.assertTrue(Q.geometry_eligible(c,{'cells':{'TEST':{'baskets':5}}}))
    def test_supported_population_not_fallback(self):
        old=Q.R.build_book
        try:
            Q.R.build_book=lambda B,c,u:B[u]
            book=[SimpleNamespace(day=f'{k:03}') for k in range(100)]
            models={t.day:{'ready':i>=75} for i,t in enumerate(book)}
            c=F.Config('TEST','EN144',{})
            self.assertEqual(Q.trained_book({'NIFTY':book},c,models,'supported')[0].day,'075')
            self.assertEqual(len(Q.trained_book({'NIFTY':book},c,models,'original')),40)
        finally:Q.R.build_book=old
    def test_no_supported_population_empty(self):
        old=Q.R.build_book
        try:
            Q.R.build_book=lambda B,c,u:B[u]
            book=[SimpleNamespace(day='x')]
            self.assertEqual(Q.trained_book({'NIFTY':book},F.Config('X','EN144',{}),{'x':{'ready':False}},'supported'),[])
        finally:Q.R.build_book=old

if __name__=='__main__':unittest.main()
