"""EN651 (2026-11-30, owner-agreed after EN647): E03.2 opens new tickets on NIFTY only; one setting turns SENSEX buys back on;
a SENSEX ticket that is already open is still managed, sold and settled.

The expiry replay of E03.2 on SENSEX had an expected gain per trade of +Rs 4 against Rs 150 of cost, and its paper book lost Rs 2,957
on 15 trades (docs/research/simulation/2026-11-30-expiry-en643/EN643.md, EN647). This is a scope decision on costs, not a loss block.
"""
from datetime import date,datetime,timedelta
from types import SimpleNamespace
from fno_models import Contract
import json,sqlite3
import expiry_e02 as X
import expiry_paper as xp
import expiry_paper as EP
from tests.test_expiry_e02 import add,contract,quote,source,stamp
from tests.test_expiry_paper import TUESDAY,_at,_insert_legs

THURSDAY=date(2026,11,5)
FLAT=datetime(2026,11,5,15,14,5,tzinfo=EP.IST)


def sensex_leg(strike=79900.):
    return Contract(name='SENSEX',expiry=THURSDAY,lot_size=20,instrument_type='PE',strike=strike,tradingsymbol='X',token=7)


def enable_sensex(monkeypatch,value=True):
    monkeypatch.setattr(xp.settings,'EXPIRY_E032_SENSEX_ENABLED',value)


def put_e032(base,state,position=None):
    with sqlite3.connect(X.path_for(base,X.E032)) as db:
        db.execute('CREATE TABLE IF NOT EXISTS e02_state(id INTEGER PRIMARY KEY,payload TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS e02_positions(id INTEGER PRIMARY KEY,day TEXT,status TEXT,payload TEXT NOT NULL)')
        if position is not None:
            X._save_position(db,position)
        db.execute('INSERT OR REPLACE INTO e02_state VALUES(1,?)',(json.dumps(state),))


def read_e032(base):
    with sqlite3.connect(X.path_for(base,X.E032)) as db:
        state=json.loads(db.execute('SELECT payload FROM e02_state WHERE id=1').fetchone()[0])
        rows=[json.loads(r[0]) for r in db.execute('SELECT payload FROM e02_positions ORDER BY id')]
    return state,rows


def open_sensex_book(base,day=THURSDAY,entered=datetime(2026,11,5,13,20,tzinfo=EP.IST),symbol_price=20.):
    """An E03.2 book with one open SENSEX put ticket (2 lots), as it would stand when the change lands."""
    p=EP._new_position(day.isoformat(),'SENSEX','E032','BFO',sensex_leg(),symbol_price,2,entered)
    p.update(stop=round(symbol_price*.65,2),direction=-1,underlying_stop=80100.,e02_version=X.E032.version,data_basis='SAMPLED_10S_FORWARD',e02_policy=X.policy_for(X.E032))
    s=X._new_state(entered-timedelta(minutes=30),X.E032)
    s['day']=dict(date=day.isoformat(),budget=5000.,spent=p['max_loss'],trades=1)
    s['position']=p
    put_e032(base,s,p)
    return p


# ---------------------------------------------------------------------------- the default and the setting
def test_default_is_nifty_only_and_the_setting_turns_sensex_back_on(monkeypatch):
    assert X.E032.underlyings==('NIFTY','SENSEX')                  # the whole set E03.2 can manage, not what it may buy
    assert X.entry_underlyings(X.E032)==('NIFTY',)
    for variant in (X.E02,X.E03,X.E031):
        assert X.entry_underlyings(variant)==variant.underlyings==('NIFTY',)
    enable_sensex(monkeypatch)
    assert X.entry_underlyings(X.E032)==('NIFTY','SENSEX')
    assert X.entry_underlyings(X.E031)==('NIFTY',)                 # the setting is E03.2's only


def test_the_default_in_config_is_off():
    from config import Settings
    assert Settings().EXPIRY_E032_SENSEX_ENABLED is False


# ---------------------------------------------------------------------------- no new SENSEX buy by default
def test_a_sensex_day_with_nothing_open_buys_nothing_and_says_so(tmp_path):
    base=source(tmp_path);now=datetime(2026,11,5,13,5,tzinfo=EP.IST);add(base,now,spot=80000.,underlying='SENSEX')
    out=X.run_tick(base,enabled=True,now=now,book=SimpleNamespace(by_symbol={}),variant=X.E032)
    assert out=={'status':'NOT_BUYING_SENSEX','underlying':'SENSEX','variant':'E032','notices':[]}
    assert not (tmp_path/'app.db.expiry-e032.db').exists()         # nothing was written: a choice, not an error


def test_a_waiting_sensex_plan_is_never_filled_by_default(tmp_path):
    base=source(tmp_path);now=datetime(2026,11,5,13,15,tzinfo=EP.IST);add(base,now,spot=80000.,price=20.,underlying='SENSEX')
    s=X._new_state(now-timedelta(minutes=10),X.E032)
    s['day']=dict(date='2026-11-05',budget=5000.,spent=0.,trades=0)
    s['pending']=dict(symbol='X',limit=21.6,lots=2,at=now.isoformat(),expires=(now+timedelta(minutes=1)).isoformat(),direction=-1,underlying_stop=80100.)
    put_e032(base,s)
    before=read_e032(base)
    out=X.run_tick(base,enabled=True,now=now,book=SimpleNamespace(by_symbol={'X':sensex_leg()}),variant=X.E032)
    assert out['status']=='NOT_BUYING_SENSEX'
    assert read_e032(base)==before and before[1]==[]


def test_with_the_setting_on_sensex_buys_as_before(tmp_path,monkeypatch):
    enable_sensex(monkeypatch)
    base=source(tmp_path);now=datetime(2026,11,5,13,15,tzinfo=EP.IST);add(base,now,spot=80000.,price=20.,underlying='SENSEX')
    s=X._new_state(now-timedelta(minutes=10),X.E032)
    s['day']=dict(date='2026-11-05',budget=5000.,spent=0.,trades=0)
    s['pending']=dict(symbol='X',limit=21.6,lots=2,at=now.isoformat(),expires=(now+timedelta(minutes=1)).isoformat(),direction=-1,underlying_stop=80100.)
    put_e032(base,s)
    out=X.run_tick(base,enabled=True,now=now,book=SimpleNamespace(by_symbol={'X':sensex_leg()}),variant=X.E032)
    (key,text),=out['notices']
    assert out['status']=='OPEN' and out['underlying']=='SENSEX' and key.endswith(':BUY') and '2 lots X' in text


def test_nifty_is_unchanged_by_the_default_and_by_the_setting(tmp_path,monkeypatch):
    """The same NIFTY buy and flat sale, run with the setting off and on, gives byte-identical results and saved state."""
    runs=[]
    for flag in (False,True):
        enable_sensex(monkeypatch,flag)
        folder=tmp_path/('on' if flag else 'off');folder.mkdir()
        base=source(folder)
        now=stamp(13,15);add(base,now)
        s=X._new_state(now-timedelta(minutes=10),X.E032)
        s['day']=dict(date=now.date().isoformat(),budget=5000.,spent=0.,trades=0)
        s['pending']=dict(symbol='X',limit=8.6,lots=2,at=now.isoformat(),expires=(now+timedelta(minutes=1)).isoformat(),direction=1,underlying_stop=9990.)
        put_e032(base,s)
        buy=X.run_tick(base,enabled=True,now=now,book=SimpleNamespace(by_symbol={'X':contract()}),variant=X.E032)
        later=stamp(15,14,5);add(base,later,price=9.)
        sell=X.run_tick(base,enabled=True,now=later,variant=X.E032)
        runs.append((buy,sell,read_e032(base)))
    assert runs[0]==runs[1]
    assert runs[0][0]['status']=='OPEN' and 'FLAT_TIME' in runs[0][1]['notices'][0][0]


# ---------------------------------------------------------------------------- an open SENSEX leg is still managed
def test_an_open_sensex_leg_still_exits_and_is_told_with_the_default(tmp_path):
    base=source(tmp_path);p=open_sensex_book(base)
    add(base,FLAT,spot=80000.,price=9.,underlying='SENSEX')
    out=X.run_tick(base,enabled=True,now=FLAT,variant=X.E032)
    (key,text),=out['notices']
    assert out['underlying']=='SENSEX' and out['status']=='OBSERVING' and 'FLAT_TIME' in key and key.startswith('2026-11-05:SENSEX:E032:')
    assert 'sold 2 lots X at Rs 8.95 (FLAT_TIME); ticket closed' in text
    state,rows=read_e032(base)
    assert state['position'] is None and len(rows)==1 and rows[0]['status']=='CLOSED' and rows[0]['lots_open']==0
    assert state['cash']==round(25000.+rows[0]['net_pnl'],2)
    assert state['day']['trades']==1 and state['pending'] is None            # no new SENSEX ticket after the exit


def test_a_stop_latched_on_an_open_sensex_leg_is_sold_with_the_default(tmp_path):
    base=source(tmp_path);p=open_sensex_book(base)
    state,_=read_e032(base);p['exit_pending']='STOP';state['position']=p
    put_e032(base,state,p)
    now=datetime(2026,11,5,14,2,tzinfo=EP.IST);add(base,now,spot=80300.,price=11.,underlying='SENSEX')
    out=X.run_tick(base,enabled=True,now=now,variant=X.E032)
    (key,text),=out['notices']
    assert 'STOP' in key and 'sold 2 lots X at Rs 10.95' in text
    assert read_e032(base)[0]['position'] is None


def test_no_new_sensex_ticket_is_bought_in_the_tick_that_closes_the_old_one(tmp_path):
    base=source(tmp_path);p=open_sensex_book(base)
    state,_=read_e032(base);p['exit_pending']='STOP';state['position']=p
    now=datetime(2026,11,5,14,2,tzinfo=EP.IST)
    state['pending']=dict(symbol='X',limit=21.6,lots=2,at=now.isoformat(),expires=(now+timedelta(minutes=1)).isoformat(),direction=-1,underlying_stop=80100.)
    put_e032(base,state,p)
    add(base,now,spot=80300.,price=11.,underlying='SENSEX')
    out=X.run_tick(base,enabled=True,now=now,book=SimpleNamespace(by_symbol={'X':sensex_leg()}),variant=X.E032)
    state,rows=read_e032(base)
    assert out['status']=='OBSERVING' and state['position'] is None and len(rows)==1 and rows[0]['status']=='CLOSED'      # sold, and nothing new bought on SENSEX


def test_narrowing_the_tuple_alone_would_strand_an_open_sensex_leg(tmp_path):
    """Why E032.underlyings stays the whole set it can manage: a variant that only knew NIFTY never reads SENSEX's source."""
    from dataclasses import replace
    narrowed=replace(X.E032,underlyings=('NIFTY',))
    base=source(tmp_path);open_sensex_book(base)
    add(base,FLAT,spot=80000.,price=9.,underlying='SENSEX')
    assert X.run_tick(base,enabled=True,now=FLAT,variant=narrowed)['status']=='NO_NIFTY_SOURCE'
    assert read_e032(base)[0]['position'] is not None                                  # still open: never sold
    assert X.run_tick(base,enabled=True,now=FLAT,variant=X.E032)['status']=='OBSERVING'   # the shipped variant sells it
    assert read_e032(base)[0]['position'] is None


def test_an_open_sensex_leg_is_read_from_sensex_when_both_indexes_tick(tmp_path):
    base=source(tmp_path);open_sensex_book(base)
    add(base,FLAT,spot=80000.,price=9.,underlying='SENSEX')
    add(base,FLAT+timedelta(seconds=2),spot=24000.,price=3.,underlying='NIFTY')           # the later tick is NIFTY's, with another price for X
    out=X.run_tick(base,enabled=True,now=FLAT+timedelta(seconds=3),variant=X.E032)
    (key,text),=out['notices']
    assert out['underlying']=='SENSEX' and 'sold 2 lots X at Rs 8.95' in text                # SENSEX's bid, not NIFTY's 2.95


def test_a_sensex_leg_left_open_is_settled_by_the_next_nifty_tick_with_the_default(tmp_path):
    base=source(tmp_path);open_sensex_book(base)
    tuesday=datetime(2026,11,10,13,5,tzinfo=EP.IST);add(base,tuesday,spot=24000.,price=8.)
    out=X.run_tick(base,enabled=True,now=tuesday,book=SimpleNamespace(by_symbol={}),variant=X.E032)
    (key,text),=out['notices']
    assert out['underlying']=='NIFTY' and key.startswith('2026-11-05:SENSEX:E032:') and 'Expiry paper SENSEX E03.2' in text and 'could not be sold before the close' in text
    state,rows=read_e032(base)
    assert state['position'] is None and rows[0]['status'] in X.SETTLED[1:] and rows[0]['assumed_pnl']<0
    assert state['cash']==round(25000.+X.booked(rows[0]),2)


def test_the_hourly_reconcile_settles_an_open_sensex_leg_with_the_default(tmp_path):
    base=source(tmp_path);open_sensex_book(base)
    notes=X.reconcile(str(base),X.E032,datetime(2026,11,5,16,5,tzinfo=EP.IST),True)
    assert len(notes)==1 and notes[0][0].startswith('2026-11-05:SENSEX:E032:')
    assert read_e032(base)[0]['position'] is None


def test_a_held_leg_keeps_its_quote_in_the_primary_batch(tmp_path):
    base=source(tmp_path);open_sensex_book(base)
    book=SimpleNamespace(by_symbol={'X':sensex_leg()})
    assert X.held_contracts(str(base),book)==[sensex_leg()]


# ---------------------------------------------------------------------------- what the summary says
def test_the_sensex_day_summary_says_plainly_that_e032_is_not_buying_sensex(tmp_path,monkeypatch):
    base=source(tmp_path)
    lines=X.summary_lines(str(base),'2026-11-05','SENSEX',X.E032)
    text='\n'.join(lines)
    assert 'not buying SENSEX since EN651' in text and 'a decision, not an error' in text and 'EXPIRY_E032_SENSEX_ENABLED' in text
    assert '  E03.2: no trade (not buying SENSEX today, by choice)' in lines
    assert 'untested on SENSEX' not in text
    nifty='\n'.join(X.summary_lines(str(base),'2026-11-03','NIFTY',X.E032))
    assert 'not buying' not in nifty and 'E03.2: no trade' in nifty
    enable_sensex(monkeypatch)
    again='\n'.join(X.summary_lines(str(base),'2026-11-05','SENSEX',X.E032))
    assert 'untested on SENSEX until now' in again and 'not buying' not in again


def test_the_whole_day_summary_on_a_sensex_day(tmp_path,monkeypatch):
    base=source(tmp_path);monkeypatch.setattr(xp.settings,'DB_PATH',str(base))
    monkeypatch.setattr(xp.settings,'EXPIRY_MAIN_STRATEGY','E032')
    with xp._store(xp.expiry_db_path(str(base))) as conn:
        new=xp.new_day_state()
        xp._save_state(conn,'2026-11-05','SENSEX',new,datetime(2026,11,5,15,45,tzinfo=EP.IST))
        summary=xp.format_day_summary(conn,'2026-11-05','SENSEX',new)
    assert 'MAIN E03.2 (expiry-v5)' in summary and 'not buying SENSEX since EN651' in summary
    assert 'E03.2: no trade (not buying SENSEX today, by choice)' in summary
    assert 'main day: E03.2 filled net Rs +0.00' in summary


def test_other_variants_and_expiry_paper_still_trade_sensex(tmp_path):
    """A, B and C (expiry_paper) are separate from E03.2 and keep their SENSEX shadows; the other E02 variants are NIFTY only as before."""
    assert xp.settings.EXPIRY_PAPER_UNDERLYINGS=='NIFTY,SENSEX'
    base=source(tmp_path);now=stamp(13,5);add(base,now,underlying='SENSEX')
    assert X.run_tick(base,enabled=True,now=now,variant=X.E031)['status']=='NO_NIFTY_SOURCE'
