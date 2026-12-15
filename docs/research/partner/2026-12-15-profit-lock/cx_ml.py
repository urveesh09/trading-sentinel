"""The learned ("calculated") sell: at each 15-s look of an armed trade, estimate the rupees gained by selling now
instead of holding on (to the 25% stop or the 60-min end), from causal features; sell when the estimate is above a
threshold. Trained on the tuning days' synthetic trades only; scored on the test days and on the partner's trades."""
import json, sys, os
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cx_lib as L

FEATS = ['gain', 'rise', 'give', 'give_sig', 'sig_rel', 'mins_in', 'mins_since_peak', 'mins_left', 'expiry',
         'vw_atr', 'ema_atr', 'mom1_atr', 'mom3_atr', 'eff15', 'ext_atr', 'off']


def feats(t, expiry, off, t0_sec):
    """One row per grid step of a trade (all steps; the caller keeps the armed ones)."""
    b, e, pk, R, G, armed = L.base(t)
    n = len(b); sd = t['side']; atr = np.where(t['atr'] > 0, t['atr'], np.nan)
    step = np.arange(n)
    peak_at = np.maximum.accumulate(np.where(b >= pk - 1e-9, step, 0))
    sec = t0_sec + (step + 1) * L.STEP
    sig = np.nan_to_num(t['sig'], nan=np.nanmedian(t['sig']) if np.isfinite(t['sig']).any() else 1.0)
    ext = np.where(sd > 0, t['f'] - t.get('dayhi', t['f']), t.get('daylo', t['f']) - t['f'])
    return pd.DataFrame(dict(
        gain=b / e - 1, rise=R / e, give=np.where(R > 0, G / np.maximum(R, 1e-9), 0), give_sig=G / np.maximum(sig, 0.05),
        sig_rel=sig / e, mins_in=(step + 1) * L.STEP / 60, mins_since_peak=(step - peak_at) * L.STEP / 60,
        mins_left=(22500 - sec) / 60, expiry=float(expiry), vw_atr=sd * (t['f'] - t['vw']) / atr,
        ema_atr=sd * (t['emaF'] - t['emaS']) / atr, mom1_atr=sd * t['mom1'] / atr, mom3_atr=sd * t.get('mom3', t['mom1']) / atr,
        eff15=t.get('eff15', np.full(n, np.nan)), ext_atr=ext / atr, off=float(off))), armed


def hold_value(t, j):
    """Selling at step j (+latency) vs holding from j to the 25% stop / end: rupees per lot (positive: sell is better)."""
    b = t['b']; n = len(b)
    sell_px = b[min(j + L.LAT_STEPS, n - 1)]
    rest = b[j + 1:]
    s = L.first(rest <= t['e'] * 0.75)
    k = n - 1 if s is None else min(j + 1 + s + L.LAT_STEPS, n - 1)
    hold_px = b[k]
    return (sell_px - hold_px) * L.LOT - 0.00192 * (sell_px - hold_px) * L.LOT
