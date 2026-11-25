"""Regression: full real quote result must survive the exact financial archive codec."""
import json
import quote_run31 as Q
from verify31 import quoted

def main():
    z,a=Q.run(.25,.02);stored=Q.Q.V.OLD.P18.trim(z)
    # Raw g.r contains Rule11 and cannot be handed directly to the generic JSON writer.
    failed=False
    try:json.dumps(Q.Q.clean(z),allow_nan=False)
    except TypeError:failed=True
    assert failed
    p=Q.P.HERE/'_local/archive-regression31.json.gz';Q.Q.atomic(p,stored);back=Q.Q.read(p)
    assert stored==back and stored['quote31']==Q.Q.clean(z['quote31']) and stored['bank']==Q.Q.clean(z['bank'])
    checks=quoted(back)
    Q.Q.atomic(Q.P.HERE/'archive-test31.json',dict(status='PASS',checks=checks,quote_fields_preserved=True,ledger_sha=Q.Q.sha(p)))
    print('QUOTE ARCHIVE ROUNDTRIP / FINANCE / DEPTH PASS',checks)

if __name__=='__main__':main()
