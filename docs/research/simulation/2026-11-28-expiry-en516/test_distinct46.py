from dataclasses import replace
from unittest import TestCase

from distinct46 import changed_book
from quotes46 import Quote

class ConfirmationTest(TestCase):
    def test_new_timestamp_and_ltp_do_not_refresh_same_display(self):
        q=Quote(1,10,20.25,20,((1000,65),),((1005,65),),10)
        next_q=replace(q,packet=11,recv=21.25,exch=21,trade=10.01)
        self.assertFalse(changed_book(q,next_q))
        self.assertTrue(changed_book(q,replace(next_q,bid=((1000,130),))))
