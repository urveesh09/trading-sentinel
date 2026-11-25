"""Quote lifecycle clock, whole-lot, partial-depth and restart tests; no profit output."""
from types import SimpleNamespace
from copy import deepcopy
import unittest,sys
import numpy as np
import packet31 as P
sys.path.insert(0,str(P.HERE))
import engine31 as E
import hooks31 as H

class PacketMechanics(unittest.TestCase):
    def make(self,delay=.25):
        t=SimpleNamespace(q=np.zeros((5,1,5)),qage24=np.zeros((5,1)),seconds24=np.arange(10,15),raw_seconds24=np.arange(8,13))
        a=dict(token=1,recv=np.array([9.9,10.4,11.4,12.4]),exch=np.array([9.,10.,11.,12.]),
               ap=np.array([[10]*5]*4,float),aq=np.array([[65,0,0,0,0]]*4),
               bp=np.array([[9]*5]*4,float),bq=np.array([[65,0,0,0,0]]*4))
        p=P.Adapter(t,{1:a},{0:1},delay,.01);p.st={'quote31_debits':{},'groups':[]}
        return p
    def test_fractional_arrival_uses_later_received_packet(self):
        p=self.make();o=dict(decided=0,plan=dict(j=0,limit=11))
        self.assertEqual(p.buy_ready(1,o),'READY');n,px=p.execute(p.t,1,0,'BUY','QUOTE',1,{})
        self.assertEqual(n,1);f=p.st['quote31_fills'][0]
        self.assertGreaterEqual(f['recv'],10.25);self.assertLessEqual(f['recv'],f['recognized'])
        self.assertEqual(f['packet'],1)
    def test_one_second_latency_cannot_use_earlier_packet(self):
        p=self.make(1);o=dict(decided=0,plan=dict(j=0,limit=11))
        self.assertEqual(p.buy_ready(1,o),'WAIT');self.assertEqual(p.buy_ready(2,o),'READY')
        p.execute(p.t,2,0,'BUY','QUOTE',1,{})
        self.assertEqual(p.st['quote31_fills'][0]['packet'],2)
    def test_same_quote_not_reused_after_restart(self):
        p=self.make();o=dict(decided=0,plan=dict(j=0,limit=11));p.buy_ready(1,o)
        self.assertEqual(p.execute(p.t,1,0,'BUY','QUOTE',1,{})[0],1)
        state=deepcopy(p.st);p2=self.make();p2.st=state;p2.buy_ready(1,o)
        self.assertEqual(p2.execute(p2.t,1,0,'BUY','QUOTE',1,{})[0],0)
    def test_limit_and_single_share_refuse(self):
        p=self.make();o=dict(decided=0,plan=dict(j=0,limit=9));p.buy_ready(1,o)
        self.assertEqual(p.execute(p.t,1,0,'BUY','QUOTE',1,{})[0],0)
        p.arrays[1]['aq'][:]=1;o['plan']['limit']=11;p.buy_ready(1,o)
        self.assertEqual(p.execute(p.t,1,0,'BUY','QUOTE',1,{})[0],0)
    def test_no_fresh_packet_expiration(self):
        p=self.make();p.arrays[1]['exch'][:]=0
        self.assertEqual(p.buy_ready(4,dict(decided=0,plan=dict(j=0,limit=11))),'DROP')

def main():
    r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PacketMechanics))
    P.Q.atomic(P.HERE/'packet-tests31.json',dict(status='PASS' if r.wasSuccessful() else 'FAIL',tests=r.testsRun))
    if not r.wasSuccessful():raise SystemExit(1)

if __name__=='__main__':main()
