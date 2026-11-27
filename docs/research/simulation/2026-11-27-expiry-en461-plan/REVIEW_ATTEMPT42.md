# Preserved review-check failure

The first `component_checks42.py` invocation exited 1 before creating its receipt. Its assertion required every saved 20-minute decomposition/control path to be equal. That was too broad: the admitted PRIMARY and FLOOR20000 paths match exactly, but the ungated research paths differ. The 40-minute paths all match.

The checker was narrowed to assert the admitted paths and record equality separately for every other path. No predecessor source, receipt, prediction or order was edited, and no new strategy was scored. The failed assertion is not evidence of an engine defect. This limitation matters: same funded behavior does not establish universally identical predictions or rules.
