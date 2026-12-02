#!/usr/bin/env python3
"""blocks_fold1202c.py -- lane predfold1202c: carry building_blocks.md's data (predfold1202b_evidence/blocks/, never
edited there) into ./blocks/ beside a verbatim copy of its blocks_check.py and needs_waivers.tsv: one noblock row for
the new parked piece parked/ideas/absent-set (it extends defaults-optional on its trigger), and `assert`'s reason cell
naming its home `pcrec.assert`; and the matching building_blocks.md paragraph. Every edit asserts it hit once. Run
once from the worktree root: python3 -I -B <this file>; then python3 -I -B <this dir>/blocks/blocks_check.py --root ."""
import os, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', 'predfold1202b_evidence', 'blocks')
OUT = os.path.join(HERE, 'blocks'); os.makedirs(OUT, exist_ok=True)
for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copyfile(os.path.join(SRC, f), os.path.join(OUT, f))
rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(SRC, 'blocks.tsv'), encoding='utf-8')]
C = {h: i for i, h in enumerate(rows[0])}; byid = {r[1]: r for r in rows[1:]}
def subf(bid, col, old, new):
    v = byid[bid][C[col]]; assert v.count(old) == 1, (bid, col, old); byid[bid][C[col]] = v.replace(old, new)
subf('emptiness-equivalence', 'reason', '`assert` is its own module;', '`assert` is its own module, `pcrec.assert` (settled 2026-12-02);')
assert 'parked/ideas/absent-set' not in byid
rows.append(['noblock', 'parked/ideas/absent-set', 'parked, not in the language; on its trigger it extends the named block',
             'parked/ideas/absent-set', 'defaults-optional', '-', '-', '-', '-', '-'])
open(os.path.join(OUT, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join('\t'.join(r) for r in rows) + '\n')

BB = 'docs/dev/pred/building_blocks.md'; t = open(BB, encoding='utf-8').read()
old = "checker, its output `blocks_check.out`); no block, edge or category moved.\n"
assert t.count(old) == 1
t = t.replace(old, old + "\nCARRIED by lane predfold1202c (2026-12-02): the new parked piece parked/ideas/absent-set (a noblock row; it extends\n"
    "defaults-optional on its trigger) and `assert`'s home `pcrec.assert`. The data is now\n"
    "`docs/dev/lanes/predfold1202c_evidence/blocks/` (carried from predfold1202b's by `../blocks_fold1202c.py`, the same\n"
    "checker, its output `blocks_check.out`); no block, edge or category moved.\n")
open(BB, 'w', encoding='utf-8').write(t)
print('carried: %d rows' % (len(rows) - 1))
