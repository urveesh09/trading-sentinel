# Shared-account parent-add correction

The first shared-account score from e99f1831 exited 1 during paired label construction. The parent-only paid-add handler temporarily filters the live campaign view to B, while the actual bank retains past auxiliary purchases. The reserve helper unnecessarily tried to look up a removed auxiliary campaign when approving a B add. No paired results were published or inspected.

B purchases had access to remaining overall risk without an auxiliary reservation in this case. Apply that explicit parent branch before calculating auxiliary quota. Keep the previous freeze and local attempt. The new fixture reaches the actual quota callback with a filtered parent view and an earlier auxiliary fill. Recheck earlier-date invariance, original B parity and restart before committing the v2 freeze.
