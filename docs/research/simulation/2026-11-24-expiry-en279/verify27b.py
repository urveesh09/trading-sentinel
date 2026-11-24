"""Versioned verifier-only correction. Frozen verify27.py stays byte-identical.

The partial audit found the native tape loader at round26.V25.D24, not round26.D24.
This alias repairs verification's loader lookup only; no strategy, score or ledger changes.
Original failure: _local/preaudit27.log. The full verifier invokes its unchanged arithmetic
and predicate code; fresh minute-day subprocess checks need no alias.
"""
import verify27 as OLD
OLD.V.V.D24=OLD.V.V.V25.D24
if __name__=='__main__':OLD.verify()
