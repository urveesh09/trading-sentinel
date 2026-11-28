"""New-path regressions for sizing, quotes, and liquidation."""
from dataclasses import replace
import json
import unittest

from study49 import fee_profile
from book49 import Ledger, SellDepth, paired, liquidate, replay, size
from dispatch46 import Cue
from quotes46 import Quote, LOT, OPEN, LAST, FLAT
from sources49 import BidState, Thesis
from verify46 import audit_q

class Tape:
    spot=2
    def __init__(self, rows):
        self.rows=rows
    def at(self, token, clock, strict=False):
        return next((q for q in reversed(self.rows) if q.token==token and
                     (q.recv<clock if strict else q.recv<=clock) and clock-q.exch<=2),None)
    def events(self,token,start,end):
        return (q for q in self.rows if q.token==token and start<=q.recv<end)
    def row(self,token,packet):
        return next((q for q in self.rows if q.token==token and packet==q.packet),None)

def quote(packet, seconds, bid=1000, qty=130, ask=1005, token=1, start=OPEN):
    clock=start+seconds
    return Quote(token,packet,clock,int(clock),((bid,qty),) if qty else (),((ask,130),),bid/100)

class Mechanics(unittest.TestCase):
    def setUp(self):
        self.fee=fee_profile()
    def test_changed_stamp_without_changed_book_cannot_confirm(self):
        logic=BidState()
        self.assertIsNone(logic.observe(quote(0,0),self.fee))
        self.assertIsNone(logic.observe(quote(1,1,1200,ask=1205),self.fee))
        self.assertIsNone(logic.observe(quote(2,2,1200,ask=1205),self.fee))
        self.assertEqual(logic.observe(quote(3,3,1210,ask=1215),self.fee),OPEN)
    def test_full_uses_whole_lots_and_respects_room(self):
        q=quote(0,0)
        self.assertEqual(size(q,1010,self.fee,1_000_000,"full"),2)
        self.assertEqual(size(q,1010,self.fee,120_000,"full"),1)
        self.assertEqual(size(q,1010,self.fee,60_000,"full"),0)
    def test_funded_nonfill_unresolved_use_real_dispatch(self):
        base=quote(0,0)
        cue=Thesis(Cue(1,OPEN,0,OPEN,"fixture",1010),"fixture",1)
        for suffix,expected in (([],0),([quote(1,1)],1),([quote(1,1),quote(2,482)],2)):
            tape=Tape([base,*suffix])
            row,_=replay(tape,[cue],self.fee,.25,"one")
            self.assertEqual(len(row["orders"]),expected)
            from audit49 import audit
            self.assertEqual(audit(tape,row,self.fee),expected)
            self.assertEqual(row["open_lots"],int(expected==1))
    def test_morning_dispatch_has_explicit_window(self):
        from sources49 import MORNING
        tape=Tape([quote(0,0,start=MORNING),quote(1,1,start=MORNING)])
        setup=Thesis(Cue(1,MORNING,0,MORNING,"fixture",1010),"EN522:fixture",1)
        self.assertEqual(replay(tape,[setup],self.fee,.25,"one",family="EN522")[0]["open_lots"],1)
        self.assertEqual(replay(tape,[setup],self.fee,.25,"one")[0]["open_lots"],0)
    def test_restart_requires_capacity_debit_and_cursor(self):
        bank=Ledger(3_000_000,1_000_000,"FIFO_LOT",1,self.fee.fixed,"fixture","NFO")
        bank.record("buy_intent","B1","1",2,70_000)
        bank.record("buy_fill","B1",2,130_000,2500)
        start=LAST-10
        q=quote(1,0,start=start)
        later=[quote(2,1,qty=65,start=start),quote(3,2,qty=65,start=start),
               quote(4,3,qty=130,start=start)]
        tape=Tape([q,*later])
        decision={"decided":start,"reason":"FLAT"}
        depth=SellDepth()
        filled,n=liquidate(tape,q,"1",2*LOT,decision,.25,depth,self.fee,bank,True,stop_after=1)
        self.assertEqual((n,filled[0]["packet"]),(LOT,2))
        payload=json.loads(json.dumps({"bank":bank.snapshot(),"depth":depth.snapshot(),"cursor":filled[0]["packet"]}))
        restored=Ledger.restore(payload["bank"])
        levels=SellDepth.restore(payload["depth"])
        resumed,n=liquidate(tape,q,"1",n,decision,.25,levels,self.fee,restored,True,after=payload["cursor"])
        self.assertEqual((n,resumed[0]["packet"]),(0,4))
        self.assertEqual(len(restored.campaigns["1"].lots),0)
        self.assertEqual(restored.fixed_paid,2*self.fee.fixed)
    def test_absolute_deadline_advance(self):
        # Deliberately owned at 15:13; this fixture isolates the hard-flat path.
        t=FLAT-2
        tape=Tape([quote(1,0,start=t)])
        entry=quote(0,0,start=FLAT-100)
        for clock,expected in ((FLAT,1),(FLAT-5,0)):
            bank=Ledger(3_000_000,1_000_000,"FIFO_LOT",1,self.fee.fixed,"fixture","NFO")
            bank.record("buy_intent","B1","1",1,70_000)
            bank.record("buy_fill","B1",1,65_000,2500)
            fills,remaining=liquidate(tape,entry,"1",LOT,{"decided":clock,"reason":"FLAT"},
                                      3,SellDepth(),self.fee,bank,True)
            self.assertEqual(remaining,expected*LOT)

if __name__=="__main__":
    unittest.main()
