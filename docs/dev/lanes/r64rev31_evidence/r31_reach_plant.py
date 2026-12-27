"""r64rev31 (review r396 READY-U1-3): the render diff's REACH plant, re-aimed.
One emitted-text byte (a trailing space) in a LEVEL line of each U1 member:
  vany   its level loop's `size_t i = pos;` (r64rev3's, kept);
  vrun   its block loop's `i += %u;` (r64rev3's, kept);
  mfind  the level helper's `if (fall)` entry line (vrun.c, mfind's level text),
         NOT rev 3's `else` line, which is the SWAR body's (mfind-generic-1 moved);
  V      vs_span_fn's block loop line (window_vform.c), not planted by rev 3.
The parent-against-plant render diff must name files of all four members, and
no generic-target directory (where no level renders).
Usage: python3 -I r31_reach_plant.py TREE   (edits TREE/memfn/src in place: a copy only)"""
import pathlib
import sys

src = pathlib.Path(sys.argv[1]) / 'memfn' / 'src'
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
