#!/usr/bin/env python3
"""blocks_fold1202d.py -- lane predfold1202d: carry building_blocks.md's data (predfold1202c_evidence/blocks/, never
edited there) into ./blocks/ beside a verbatim copy of its blocks_check.py and needs_waivers.tsv: the new principle
piece core/principles/source-terms-diagnostics joins the pieces of compile-error-refusal and warning-framework (the
two blocks whose messages it governs), and the noblock row lib/builtin/eval names its home `pcrec.eval`; and the
matching building_blocks.md paragraph. Every edit asserts it hit once. Run once from the worktree root:
python3 -I -B <this file>; then python3 -I -B <this dir>/blocks/blocks_check.py --root ."""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'predfold1202c_evidence', 'blocks')
OUT = os.path.join(HERE, 'blocks'); os.makedirs(OUT, exist_ok=True)
for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(SRC, 'blocks.tsv'), encoding='utf-8')]
C = {h: i for i, h in enumerate(rows[0])}; byid = {r[1]: r for r in rows[1:]}
P = 'core/principles/source-terms-diagnostics'
assert all(P not in r[C['pieces']] for r in rows[1:])
for bid in ('compile-error-refusal', 'warning-framework'):
    byid[bid][C['pieces']] += ' ' + P
v = byid['lib/builtin/eval'][C['meaning']]; old = 'under construction: a module that would link a runtime'
assert v.count(old) == 1
byid['lib/builtin/eval'][C['meaning']] = v.replace(old, 'under construction: a module, `pcrec.eval` (settled 2026-12-02), that would link a runtime')
open(os.path.join(OUT, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(r) for r in rows) + '\n')

BB = 'docs/dev/pred/building_blocks.md'; t = open(BB, encoding='utf-8').read()
old = ("`docs/dev/lanes/predfold1202c_evidence/blocks/` (carried from predfold1202b's by `../blocks_fold1202c.py`, the same\n"
       "checker, its output `blocks_check.out`); no block, edge or category moved.\n")
assert t.count(old) == 1
t = t.replace(old, old + "\nCARRIED by lane predfold1202d (2026-12-02): the new principle piece\n"
    "core/principles/source-terms-diagnostics joins compile-error-refusal and warning-framework (the messages it governs;\n"
    "its point 1 is main's graph-form requirement, P-79), and the noblock lib/builtin/eval names `pcrec.eval`. The data is\n"
    "now `docs/dev/lanes/predfold1202d_evidence/blocks/` (carried from predfold1202c's by `../blocks_fold1202d.py`, the\n"
    "same checker, its output `blocks_check.out`); no block, edge or category moved.\n")
open(BB, 'w', encoding='utf-8').write(t)
print('carried: %d rows' % (len(rows) - 1))
