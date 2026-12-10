#!/usr/bin/env python3
"""blocks_fix149.py -- lane predfix149 (review r149 GENFORM-7, GENFORM-8, PLAN done here): carry building_blocks.md's
data (predfix148_evidence/blocks/, never edited there) into ./blocks/ beside a verbatim copy of its blocks_check.py and
needs_waivers.tsv. GENFORM-7, the smaller change of the two the disposition allows: `label-domain` DEPENDS ON
`emptiness-equivalence` (meeting a domain with a test's set and asking whether the result is empty or whole is that
block's question), its pieces cell filled with the two pieces that define the domain, its siblings named in its reason.
GENFORM-8: its meaning gains the label's PRESENCE (the analysis's result is (presence, domain) per label). GENFORM-4:
"the domain pattern". The matching building_blocks.md edits (a CARRIED paragraph, the category-2 table row).
Every edit asserts it hit once. Run once from the worktree root: python3 -I -B <this file>; then
python3 -I -B <this dir>/blocks/blocks_check.py --root ."""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'predfix148_evidence', 'blocks')
OUT = os.path.join(HERE, 'blocks'); os.makedirs(OUT, exist_ok=True)
for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(SRC, 'blocks.tsv'), encoding='utf-8')]
C = {h: i for i, h in enumerate(rows[0])}; byid = {r[1]: r for r in rows[1:]}
r = byid['label-domain']
assert r[C['pieces']] == '-' and 'emptiness-equivalence' not in r[C['depends']].split()
r[C['meaning']] = ("A label's DOMAIN and PRESENCE: the values it holds in the domain pattern (the definition's final pattern with its "
                   "conditions removed: every `&` pattern operand, `~` and lookaround applied) and whether it can be absent where read, "
                   "the product projected onto the label; the domain met with a test's set at compile time, the result's emptiness "
                   "asked of emptiness-equivalence")
r[C['pieces']] = 'core/conditions/form/optional-entry core/conditions/form/optional-general'
r[C['depends']] = r[C['depends']] + ' emptiness-equivalence'
r[C['reason']] = r[C['reason']] + ('; its siblings on the same facts (review r149 GENFORM-7, -8): the sequence join\'s `pcrec.match.never`, '
                                   '`pcrec.test.never` and `pcrec.test.always` and a `label:` set alternative\'s `pcrec.match.never` '
                                   '(the domain), `pcrec.default.unused` and `pcrec.label.unset` (the presence), `assert`\'s emptiness '
                                   '(emptiness-equivalence itself)')
r[C['status']] = r[C['status']] + '; review r149 GENFORM-7 (PLAN: the dependency on emptiness-equivalence, the lane\'s pick of the two allowed) and GENFORM-8 (presence)'
open(os.path.join(OUT, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(x) for x in rows) + '\n')
# the pieces cell filled derives five C8 pairs; each is read order (C8's READ class), declared here with its reason
W = [('effects-capture', 'label-domain', 'core/conditions/form/optional-entry is cited by lib/structural/capture for the capture request\'s spelling `(h ?: capture("h"))`; the request never uses a domain'),
     ('label-domain', 'condition-record', 'the domain pieces need core/conditions/form for the entry\'s syntax; the domain is a projection of the product over a label, designed and built without the condition record (review r149 GENFORM-7)'),
     ('label-domain', 'label-test', 'as condition-record: core/conditions/form is cited for the entry\'s syntax, the label test is not used to compute a domain (review r149 GENFORM-7)'),
     ('label-domain', 'runtime-compare', 'core/conditions/form/value-left is cited for the left part\'s forms; a computed value\'s domain is optional-edges\', not this block\'s pieces (review r149 GENFORM-7)'),
     ('label-domain', 'defaults-optional', 'optional-general needs optional-entry for the operator the domain serves; the edge runs the other way (defaults-optional depends on label-domain), so the block is built first (review r149 GENFORM-7)')]
with open(os.path.join(OUT, 'needs_waivers.tsv'), 'a', encoding='utf-8') as f:
    for b, tg, why in W: f.write('%s\t%s\tREAD\t%s\n' % (b, tg, why))

BB = 'docs/dev/pred/building_blocks.md'; t = open(BB, encoding='utf-8').read()
def sub(old, new_):
    global t
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new_)
old = ("`docs/dev/lanes/predfix148_evidence/blocks/` (carried from predfold1202d's by `../blocks_fix148.py`, the same\n"
       "checker, its output `blocks_check.out`); one block and two edges added, no category moved.\n")
sub(old, old + "\nCARRIED by lane predfix149 (2026-12-02, review r149 GENFORM-7 and GENFORM-8, PLAN): `label-domain` now depends on\n"
    "`emptiness-equivalence` (meeting a domain with a set and asking whether the result is empty is that block's\n"
    "question; the smaller of the two changes the disposition allowed, the other one \"set facts over the product\"\n"
    "block), its pieces are the two that define the domain (core/conditions/form/optional-entry and /optional-general),\n"
    "it carries the label's PRESENCE beside its domain (the analysis's result is a pair), and its reason names its\n"
    "siblings: the join's and a `label:` set's `pcrec.match.never`, `pcrec.test.never`/`always`, `pcrec.default.unused`\n"
    "and `pcrec.label.unset`. The data is now `docs/dev/lanes/predfix149_evidence/blocks/` (carried from predfix148's\n"
    "by `../blocks_fix149.py`, the same checker, its output `blocks_check.out`); one edge and five C8 read-order\n"
    "waivers (the pieces cell's derived pairs, each with its reason) added, no block or category moved.\n")
sub('| label-domain | a label\'s value set over the final pattern (`&` operands, `~`, lookarounds applied; conditions excluded), met with a set | checker-product, lookahead-obligation, label-tags-runtime, enumerate-finite, numeral-range-set | main |',
    '| label-domain | a label\'s value set over the domain pattern (`&` operands, `~`, lookarounds applied; conditions removed) and whether it can be absent where read, met with a set | checker-product, lookahead-obligation, label-tags-runtime, enumerate-finite, numeral-range-set, emptiness-equivalence | main |')
open(BB, 'w', encoding='utf-8').write(t)
print('carried: %d rows' % (len(rows) - 1))
