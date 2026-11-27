"""Bind all registered EN486–EN500 dispositions to local Git results."""
from hashlib import sha256

from common44 import HERE, PROPOSAL, ROOT, START, git, read, write

OUTCOMES = {
    "EN486": ("LEGACY_ZERO_REPRODUCED", "RECOVERED_OBSERVATIONS", "STRICT_INTERVALS_VERIFIED"),
    "EN487": ("OBSERVED_SOURCE_MODELED_NONFILL", "OBSERVED_SOURCE_MODELED_NONFILL", "PARTIAL_TRADE_BAR_PROXY"),
    "EN488": ("DATED_COST_PROXY", "VOLUME_UNIT_REALIZED_ALIAS", "UNVERIFIED_VOLUME_UNAVAILABLE"),
    "EN489": ("EXACT_REFERENCE", "ECONOMIC_REJECT", "ECONOMIC_REJECT"),
    "EN490": ("ASYMMETRIC_NULL_REJECTED_VALIDITY", "CONDITIONAL_VALIDITY_LOW_POWER", "UTILITY_LOW_POWER"),
    "EN491": ("EXACT_ONE_LOT_REFERENCE", "ECONOMIC_REJECT", "ECONOMIC_REJECT"),
    "EN492": ("ONE_DATE_MODELED_REFERENCE", "ONE_DATE_FILL_SELECTION", "ONE_DATE_REALIZED_ALIAS"),
    "EN493": ("SHARED_WALLET_DIAGNOSTIC", "SHARED_WALLET_DIAGNOSTIC", "SHARED_WALLET_DIAGNOSTIC"),
    "EN494": ("SYNTHETIC_OBSERVATION_DIAGNOSTIC", "SYNTHETIC_OBSERVATION_DIAGNOSTIC", "SYNTHETIC_OBSERVATION_DIAGNOSTIC"),
    "EN495": ("FIT_UNSUPPORTED",)*3,
    "EN496": ("FIT_UNSUPPORTED",)*3,
    "EN497": ("DATA_BLOCKED",)*3,
    "EN498": ("DATA_BLOCKED",)*3,
    "EN499": ("NATIVE_REFERENCE_ONLY", "PREREQUISITE_BLOCKED", "PREREQUISITE_BLOCKED"),
    "EN500": ("AUDITED_UNQUALIFIED", "AUDITED_UNQUALIFIED", "NO_ELIGIBLE_COMPOSITION"),
}


def main():
    registry = read(PROPOSAL/"families44.json")["families"]
    output={}
    assert set(OUTCOMES)=={f["id"] for f in registry}
    for row in registry:
        key=row["id"]
        path=(HERE/(key+".md")).relative_to(ROOT).as_posix()
        commit=git("log","-1","--format=%H","--",path).decode().strip()
        assert len(commit)==40,(key,commit)
        output[key]=dict(commit=commit,cells={cell["id"]:state for cell,state in zip(row["cells"],OUTCOMES[key],strict=True)})
    files={}
    for artifact in sorted(HERE.iterdir()):
        if artifact.is_file() and artifact.name!="delivery44.json":
            oid=git("hash-object","-w",artifact.relative_to(ROOT).as_posix()).decode().strip()
            files[artifact.name]=sha256(git("cat-file","blob",oid)).hexdigest()
    write(HERE/"delivery44.json",dict(proposal=START,families=output,files=files,
          receipt_scope="Dev local, exposed history, model results and feasibility records",
          prospective_policies=0, release_authorized=False))


if __name__=="__main__":
    main()
