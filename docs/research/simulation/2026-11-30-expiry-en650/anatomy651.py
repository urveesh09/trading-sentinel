"""EN651 anatomy: which past trades "E03.2 buys NIFTY only" removes, and what that changes (description only; no price is scored).

    python -B anatomy651.py anatomy651.json

Reads the saved prompt-fill books of the used SENSEX dates (the 15 trades and the -Rs 2,957 of EN647, the same saved files EN643 priced) and the NIFTY at-once
lane of EN643 (`results643.json`). Sealed dates are never listed by `common643.used_days`.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026-11-30-expiry-en643"))
import common643 as C  # noqa: E402

KEY = "E032|CHOSEN|PROMPT|1"


def main(out_path):
    days = []
    for day in C.used_days("SENSEX"):
        book = C.pf_book("SENSEX", day, KEY)
        if book and book.get("orders"):
            buys = [o for o in book["orders"] if o.get("side") == "BUY"]
            days.append(dict(day=day, trades=book["closed_campaigns"], orders=len(book["orders"]), net=book["realized_net"] / 100, fees=book["total_fees"] / 100,
                             contracts=[o["contract"] for o in buys]))
    total = sum(d["net"] for d in days)
    wins, losses = [d for d in days if d["net"] > 0], [d for d in days if d["net"] <= 0]
    by_year = {y: dict(days=sum(d["day"][:4] == y for d in days), trades=sum(d["trades"] for d in days if d["day"][:4] == y),
                       net=round(sum(d["net"] for d in days if d["day"][:4] == y), 2)) for y in sorted({d["day"][:4] for d in days})}
    nifty = C.read_json(HERE.parent / "2026-11-30-expiry-en643" / "results643.json")
    out = dict(
        note="description only; the 15 SENSEX trades of E03.2's at-once (prompt-fill) replay on used dates, one tick each way; the live paper book is not part of this",
        removed=dict(trades=sum(d["trades"] for d in days), days=len(days), net=round(total, 2), fees=round(sum(d["fees"] for d in days), 2),
                     gross_before_fees=round(total + sum(d["fees"] for d in days), 2)),
        winning_days=dict(n=len(wins), net=round(sum(d["net"] for d in wins), 2)), losing_days=dict(n=len(losses), net=round(sum(d["net"] for d in losses), 2)),
        best_day=max(days, key=lambda d: d["net"]), worst_day=min(days, key=lambda d: d["net"]), by_year=by_year, per_day=days,
        whole_book=dict(nifty_at_once_net=nifty["lanes"]["A_1tick"]["saved_net_paise"] / 100, nifty_at_once_trades=nifty["lanes"]["A_1tick"]["break_even"]["trades"],
                        sensex_at_once_net=round(total, 2), sensex_at_once_trades=sum(d["trades"] for d in days),
                        both_before=round(nifty["lanes"]["A_1tick"]["saved_net_paise"] / 100 + total, 2),
                        both_trades_before=nifty["lanes"]["A_1tick"]["break_even"]["trades"] + sum(d["trades"] for d in days),
                        nifty_only_after=nifty["lanes"]["A_1tick"]["saved_net_paise"] / 100))
    C.write_json(out_path, out)
    print("removed trades", out["removed"], "winning", out["winning_days"], "losing", out["losing_days"], by_year)


if __name__ == "__main__":
    main(sys.argv[1])
