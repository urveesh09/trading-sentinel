"""Targeted family rule fixtures on the shared policy clocks."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, main

from docs.research.simulation.expiry_replay.bar_replay import FilledBarPosition, bar_cues
from docs.research.simulation.expiry_replay.engine import Intent

from price_events import Changes, match
from retest import Retest, contract_menu
from stall import factory
from witness import FEE, RULES, T, fixture


def view(t, spot, option=1., *, spot_age=1, option_age=1):
    def latest(token, width):
        if token == 1:
            return SimpleNamespace(close=spot,end=t-spot_age)
        return SimpleNamespace(close=option,end=t-option_age)
    return SimpleNamespace(clock=t,spot=1,latest=latest,options={},tick=5)


class Pilots(TestCase):
    def test_setup_includes_liquidation_fee_in_risk(self):
        option = SimpleNamespace(close=197.05,observed_end=T-1,volume=1)
        evidence = SimpleNamespace(clock=T,tick=5,options={2:{"type":"CE","strike":100}},
                                   recent=lambda *args: [option])
        routes, menu = contract_menu(evidence,100,replace(FEE,lot=50),1_000_000,50)
        self.assertIn(1,menu["chosen"])
        self.assertNotIn(1,routes["near"])

    def test_stall_requires_elapsed_time_retreat_and_fees(self):
        pos = FilledBarPosition(Intent(2,10000,"funded",anchor=80,direction=1),100,65,10000,2400)
        hard = factory({80:1.},False)(view(100,50.,spot_age=5),pos)
        paid = factory({80:1.},True)(view(100,50.,spot_age=5),pos)
        for check in (hard,paid):
            self.assertIsNone(check(view(101,55.),100_000))
            self.assertIsNone(check(view(150,55.),100_000))  # equal high never resets
            self.assertIsNone(check(view(160,52.),100_000)) # last strict improvement available at 101
            self.assertIsNone(check(view(161,53.,option_age=6),100_000))
            self.assertIsNone(check(view(161,53.,spot_age=6),100_000))
        self.assertEqual(hard(view(161,54.),pos.cost-1), "STALL")
        self.assertIsNone(paid(view(161,54.),pos.cost))
        self.assertEqual(paid(view(161,54.),pos.cost+1), "PAID_STALL")

    def test_shared_calendar_and_active_cross_window_episode(self):
        with TemporaryDirectory() as folder:
            tape = fixture(folder)
            source = Retest("STRICT",FEE,50)
            common = list(bar_cues(tape,source,RULES,period=1))
            tape.spec = replace(tape.spec,calendar=replace(tape.spec.calendar,entry_open=T))
            standalone = list(bar_cues(tape,Retest("STRICT",FEE,50),RULES,period=1))
            self.assertEqual(common,standalone)
            short = list(bar_cues(tape,Retest("STRICT",FEE,50,end=T+15),RULES,period=1))
            self.assertEqual(short,[])
            self.assertEqual(common[0][0],T+18)

    def test_hysteresis_uses_confirmation_clock_and_gap_resets(self):
        c = Changes("STRICT",FEE,50)
        c.seed,c.extreme,c.direction,c.delta,c.previous = 100.,106.,1,5.,T+2
        c.feature = {"atr":3.}
        c(view(T+3,103.))
        self.assertEqual(c.events,[])
        c(view(T+4,101.))
        self.assertEqual((c.events[-1]["clock"],c.events[-1]["direction"],c.delta),(T+4,-1,3.))
        c(view(T+11,110.))
        self.assertEqual(len(c.events),1)
        self.assertEqual(c.direction,0)

    def test_minute_match_needs_executable_identity(self):
        def event(clock):
            return dict(clock=clock,direction=1,cues={"change":dict(clock=clock,execution_fresh=True,
                intent=Intent(2,1000,"change",anchor=clock))})
        m=match([event(T+2)],[event(T+61)])
        self.assertEqual(len(m["pairs"]),1)
        self.assertEqual(m["exact"],0)
        self.assertFalse(m["first_six_equal"])


if __name__=="__main__":
    main()
