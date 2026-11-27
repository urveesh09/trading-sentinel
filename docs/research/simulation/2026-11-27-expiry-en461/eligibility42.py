"""EN475 safeguard: only preserved controls run without an eligible source."""
from common42 import CELLS, HERE, R, sha
from capital39 import Ledger
from integration41 import Intent, reserve_intents


def fixture():
    b=Intent("book","B","B_CONTRACT",1,370000,800)
    aux=Intent("aux","AUX","AUX_CONTRACT",1,500000,1810)
    duplicate=Intent("duplicate","AUX","B_CONTRACT",1,150000,400)
    result={}
    for policy in ("FIFO","VALUE_RANKING"):
        ledger=Ledger(3_000_000,800_000,"FIFO_LOT",1,2000,"NORMALIZED_M","NFO")
        if policy=="FIFO":
            # In arrival order, use the same one-wallet reservation endpoint.
            admitted=[]
            reasons={}
            symbols=[]
            for event in (b,aux,duplicate):
                accepted,rejected=reserve_intents(ledger,[event],"B_FIRST",symbols)
                admitted.extend(accepted)
                reasons.update(rejected)
                if accepted:
                    symbols.append(event.symbol)
        else:
            admitted,reasons=reserve_intents(ledger,[b,aux,duplicate],"INCREMENTAL_NET")
        assert admitted==(["book"] if policy=="FIFO" else ["aux"])
        assert ledger.amounts()["used"]<=800_000
        restored=Ledger.restore(ledger.snapshot())
        assert restored.amounts()==ledger.amounts()
        restored.record("cancel","BUY_"+admitted[0])
        assert restored.amounts()["used"]==0 and restored.cash==3_000_000
        result[policy]=dict(admitted=admitted,reasons=reasons,restart=True)
    return result


def check():
    shortlist=R.read(HERE/"outcomes42.json")["robust_history"]
    assert not any(shortlist.values()), "An eligible history needs a separately frozen full stress and same-wallet evaluation"
    parity=R.read(HERE/"parity42.json")["B_L_and_entries"]
    status={}
    for c in CELLS["EN475"]:
        baseline=c["parameters"]["policy"]=="B_ONLY"
        status[c["id"]]=dict(policy=c["parameters"]["policy"],
                             stage="EXACT_REFERENCE" if baseline else "PREREQUISITE_NOT_MET",
                             funded_baseline_indexes=[x for x in parity if x.startswith("REF34:B|")] if baseline else [])
    assert sum(x["stage"]=="EXACT_REFERENCE" for x in status.values())==1
    R.atomic(HERE/"EN475-index.json",dict(variants=status,overlap_fixture=fixture(),
                shortlist=shortlist,diagnosis_sha256=sha(HERE/"outcomes42.json"),
                same_wallet_historical=False,historical_displaced_B_winners=None))


if __name__=="__main__":
    check()
