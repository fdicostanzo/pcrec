#!/usr/bin/env python3
r"""fold2.py -- lane predfix152, run ONCE after fold.py: the four details `readings:` items RETIRE152's fold census
found carrying the retired diagnostics' old trigger words unmarked (review r152 lesson 1: the census greps the old
trigger words over all six files, not only the record's tags). Each item gets a leading bracketed verdict; its text
is kept. Historical after the lane's commit; never re-run.
"""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'docs', 'design', 'predicates', 'core_details.md'))
t = open(P, encoding='utf-8').read()
MARKS = (
    ("- (R-4 of lane predfix151) the manager's four readings of label-rhs-binding",
     "- [its (3), \"the clash keeps only names from outside\", NOT SUPPORTED after one-label-rule and one-kind-per-name (review r152 A3): the clash has no case left] (R-4 of lane predfix151) the manager's four readings of label-rhs-binding"),
    ("- the bare-name grid (a bare name only a label, only a binding, both,",
     "- [its \"both\" cells have NO CASE after one-kind-per-name (2026-12-03): docs/dev/lanes/predfix152_evidence/predfix152_model.py NAMEGRID152] the bare-name grid (a bare name only a label, only a binding, both,"),
    ("- (review r83 D11, record-directed:",
     "- [NO CASE LEFT 2026-12-03 by one-kind-per-name: the hide-label warning has no trigger, its row removed] (review r83 D11, record-directed:"),
    ("- a program's own binding or parameter named like a name `{*} := pcrec` brings",
     "- [its `pcrec.label.hidden` clause has NO CASE after one-kind-per-name (2026-12-03); the shadow rule itself stands, no-shadowing pending] a program's own binding or parameter named like a name `{*} := pcrec` brings"),
)
for old, new in MARKS:
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new, 1)
open(P, 'w', encoding='utf-8').write(t)
print('fold2.py: %d items marked' % len(MARKS))
