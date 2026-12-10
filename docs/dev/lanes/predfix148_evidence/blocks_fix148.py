#!/usr/bin/env python3
"""blocks_fix148.py -- lane predfix148 (review r148 GENFORM-5, PLAN done here): carry building_blocks.md's data
(predfold1202d_evidence/blocks/, never edited there) into ./blocks/ beside a verbatim copy of its blocks_check.py and
needs_waivers.tsv, adding the block `label-domain` (a label's value set over the final pattern, the product projected
onto the label, met with a set) between the product and defaults-optional, which now depends on it; and the matching
building_blocks.md edits (the CARRIED paragraph, the counts, the category-2 table). Every edit asserts it hit once.
Run once from the worktree root: python3 -I -B <this file>; then python3 -I -B <this dir>/blocks/blocks_check.py --root ."""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'predfold1202d_evidence', 'blocks')
OUT = os.path.join(HERE, 'blocks'); os.makedirs(OUT, exist_ok=True)
for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(SRC, 'blocks.tsv'), encoding='utf-8')]
C = {h: i for i, h in enumerate(rows[0])}; byid = {r[1]: r for r in rows[1:]}
assert 'label-domain' not in byid
DEPS = 'checker-product lookahead-obligation label-tags-runtime enumerate-finite numeral-range-set'
new = ['block', 'label-domain',
       'A label\'s DOMAIN: the values it holds in the final pattern (every `&` pattern operand, `~` and lookaround applied, conditions excluded), the product projected onto the label, met with a test\'s set at compile time',
       '-', ', '.join(DEPS.split()), '2',
       'deciding `?:`\'s absent case needs it (absent-domain (a), RULED 2026-12-02: "this is part of the functionality we need to build"); the same intersection machinery as the can-never-match emptiness at a sequence join (the manager\'s reading); the shared analysis of parked/ideas/absent-set\'s third unlock',
       'none stated (a projection of the product pcrec builds for `&`)',
       'reading (review r148 GENFORM-5, PLAN: the block boundary is the lane\'s); the need ruled (absent-domain); owner: domain-context (ASKED 2026-12-02: the stretch alone or any surrounding text)',
       'main: a projection of the product\'s graph (the manager\'s reading; who-orders-shared: main orders shared blocks)']
assert len(new) == len(rows[0])
new[C['depends']] = ' '.join(DEPS.split()) if ' ' in byid['checker-product'][C['depends']] and ',' not in byid['checker-product'][C['depends']] else ', '.join(DEPS.split())
i = rows.index(byid['defaults-optional']); rows.insert(i, new)
d = byid['defaults-optional'][C['depends']]; assert d == 'condition-record', d
sep = ', ' if ',' in byid['checker-product'][C['depends']] else ' '
byid['defaults-optional'][C['depends']] = 'condition-record' + sep + 'label-domain'
open(os.path.join(OUT, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(r) for r in rows) + '\n')

BB = 'docs/dev/pred/building_blocks.md'; t = open(BB, encoding='utf-8').read()
def sub(old, new_):
    global t
    assert t.count(old) == 1, old[:60]
    t = t.replace(old, new_)
old = ("now `docs/dev/lanes/predfold1202d_evidence/blocks/` (carried from predfold1202c's by `../blocks_fold1202d.py`, the\n"
       "same checker, its output `blocks_check.out`); no block, edge or category moved.\n")
sub(old, old + "\nCARRIED by lane predfix148 (2026-12-02, review r148 GENFORM-5, PLAN): a new category-2 block `label-domain`, a\n"
    "label's value set over the final pattern (the product projected onto the label, met with a test's set), between the\n"
    "product and defaults-optional, which now depends on it: the owner's \"this is part of the functionality we need to\n"
    "build\" (absent-domain) as an edge; its builder main (the manager's reading). The data is now\n"
    "`docs/dev/lanes/predfix148_evidence/blocks/` (carried from predfold1202d's by `../blocks_fix148.py`, the same\n"
    "checker, its output `blocks_check.out`); one block and two edges added, no category moved.\n")
sub('73 blocks: 33 in category 1, 27 in category 2, 13 in category 3.', '74 blocks: 33 in category 1, 28 in category 2, 13 in category 3.')
sub('### 3.2 Category 2 (27): core, added later as units', '### 3.2 Category 2 (28): core, added later as units')
sub('| defaults-optional | the default `h = v` and the optional entry `?:` | condition-record | pred |\n',
    '| label-domain | a label\'s value set over the final pattern (`&` operands, `~`, lookarounds applied; conditions excluded), met with a set | %s | main |\n'
    '| defaults-optional | the default `h = v` and the optional entry `?:` | condition-record, label-domain | pred |\n' % ', '.join(DEPS.split()))
open(BB, 'w', encoding='utf-8').write(t)
print('carried: %d rows' % (len(rows) - 1))
