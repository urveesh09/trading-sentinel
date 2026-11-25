"""Regression: full real quote result must survive the exact financial archive codec."""
import json
import quote_run31 as Q
import run31 as RUN
from verify31 import quoted

def main():
    z,a=Q.run(.25,.02);stored=RUN.quote_payload(z)
    # Raw g.r contains Rule11 and cannot be handed directly to the generic JSON writer.
    failed=False
    try:json.dumps(Q.Q.clean(z),allow_nan=False)
    except TypeError:failed=True
    assert failed
    p=Q.P.HERE/'_local/archive-regression31.json.gz';Q.Q.atomic(p,stored);back=Q.Q.read(p)
    assert stored==back and stored['quote31']==Q.Q.clean(z['quote31']) and stored['bank']==Q.Q.clean(z['bank'])
    checks=quoted(back)
    # Exercise the EXACT worker/module namespace/writer as well as the codec helper.
    old=RUN.CACHE;out=Q.P.HERE/'_local/actual-worker-archive-regression31';out.mkdir(exist_ok=True)
    RUN.CACHE=out
    try:idx=RUN.worker('EN324:0001')
    finally:RUN.CACHE=old
    item=next(iter(idx.values()));raw=RUN.Q.read(out/item['file']);assert RUN.Q.sha(out/item['file'])==item['sha256'];worker_checks=quoted(raw)
    Q.Q.atomic(Q.P.HERE/'archive-test31.json',dict(status='PASS',checks=checks,actual_worker_checks=worker_checks,actual_worker=True,quote_fields_preserved=True,ledger_sha=Q.Q.sha(p)))
    print('QUOTE ARCHIVE ROUNDTRIP / FINANCE / DEPTH PASS',checks)

if __name__=='__main__':main()
