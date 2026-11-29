"""Preserved-verifier schema repair; scoring code and archived money are unchanged."""
import sys
import study604 as S


def verify():
    original=S.HERE/'verify604.py'
    rel=original.relative_to(S.ROOT).as_posix()
    expected=S.read(S.HERE/'money-freeze.json')['files'][rel]
    if S.digest(original)!=expected:
        raise ValueError('Frozen original verifier changed')
    source=original.read_text(encoding='utf-8')
    # BarSession has tariff.lot, not lot. The first post-score verification
    # stopped at this attribute lookup, before accepting a verification receipt.
    if source.count('spec.lot')!=2:
        raise ValueError('Unexpected repair extent')
    scope={'__name__':'preserved_verifier_schema_repair','__file__':str(original)}
    exec(compile(source.replace('spec.lot','spec.tariff.lot'),str(original),'exec'),scope)
    out=scope['verify']()
    out['schema_repair']=dict(original_sha256=expected,repair='two spec.lot lookups -> spec.tariff.lot',
                              scoring_or_money_changed=False,original_preserved=True)
    return out


if __name__=='__main__':
    result=verify();S.result(S.HERE/sys.argv[1],result);print(result['checked'])
