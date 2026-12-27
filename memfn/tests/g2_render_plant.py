#!/usr/bin/env python3
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text; adopted at R-64 U1 (lane
#   r64u1) from docs/dev/lanes/r64rev31_evidence/r31_reach_plant.py (lane
#   r64rev31, review r396 READY-U1-3).
"""memfn/tests/g2_render_plant.py -- THE RENDER DIFF's REACH PLANT.

One emitted-text byte (a trailing space) in a LEVEL line of each member the
render diff (g2_gen_render.sh) covers:
  vany   its level loop's `size_t i = pos;`;
  vrun   its block loop's `i += %u;`;
  mfind  the level helper's `if (fall)` entry line (vrun.c, mfind's level
         text), never the SWAR body's;
  V      vs_span_fn's block loop line (window_vform.c).
A render diff of a tree against its planted copy must name files of all four
members and no generic-target or default-target file (where no level renders):
run_g2_render.sh --reach reads exactly that. A string that no longer occurs
once fails here (re-aim it at the line that moved).
Usage: python3 -I g2_render_plant.py TREE   (edits TREE/memfn/src in place;
       TREE must be a copy, not a checkout)"""
import pathlib
import sys

if len(sys.argv) != 2:
    sys.exit('usage: g2_render_plant.py TREE   (a COPY of the tree, never a checkout)')
tree = pathlib.Path(sys.argv[1])
if (tree / '.git').exists():
    sys.exit('g2_render_plant.py: %s is a git checkout; plant a copy (git archive)' % tree)
src = tree / 'memfn' / 'src'
subs = {
    'vany.c': [('"    size_t i = pos;\\n"', '"    size_t i = pos; \\n"')],
    'vrun.c': [('kit_out(o, "        i += %u;\\n"', 'kit_out(o, "        i += %u; \\n"'),
               ('"    if (pos + %d >= n || %s - %s%s%s < %u)\\n    "',
                '"    if (pos + %d >= n || %s - %s%s%s < %u) \\n    "')],
    'window_vform.c': [('"    for (; i + %u < %u; i += %u) if (!%s(p + i%s)) return 0;\\n"',
                        '"    for (; i + %u < %u; i += %u) if (!%s(p + i%s)) return 0; \\n"')],
}
for f, pairs in subs.items():
    p = src / f
    t = p.read_text()
    for old, new in pairs:
        assert t.count(old) == 1, (f, old, t.count(old))
        t = t.replace(old, new)
    p.write_text(t)
print('planted', sum(len(v) for v in subs.values()), 'bytes in', len(subs), 'files')
