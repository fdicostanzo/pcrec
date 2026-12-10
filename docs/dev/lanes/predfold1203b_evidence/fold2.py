#!/usr/bin/env python3
r"""fold2.py -- lane predfold1203b, step 3 (run once, after fold.py): two details readings items the model's fold census
(RETIRE1203B) found carrying the reversed rule's words unmarked: default-set's R2 item ("hide a family ... by the shadow
rule") and parked/ideas/namespace-node's GENFORM item ("a library `rx` hiding pcrec's `rx`"). Each gains a bracketed
REVERSED mark at its end; nothing else moves."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); DP = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'design', 'predicates')) + '/'
def mark(f, old, add):
    p = DP + f; t = open(p, encoding='utf-8').read(); assert t.count(old) == 1, (f, old[:60])
    open(p, 'w', encoding='utf-8').write(t.replace(old, old + add))
mark('core_details.md', "user names that now hide a family under the line by the shadow rule (core/operators/bindings) — the manager's reading, UNTESTED (no matching involved).",
     " [this sentence REVERSED 2026-12-03 by no-shadowing: such names are the compile error; the printed `date` bindings and parameters are renamed `ymd` (lane predfold1203b), a parameter `text` is printed in prose only]")
mark('parked_details.md', "import cycles, a library `rx` hiding pcrec's `rx`) unstated — PARKED with the critic's trigger \"the first library with two sub-namespaces sharing a helper\" (the manager's PLAN); UNTESTED.",
     " [its `rx` edge REVERSED 2026-12-03 by no-shadowing: no hiding is left; restated in the base, the manager's reading]")
print('fold2.py: 2 items marked')
