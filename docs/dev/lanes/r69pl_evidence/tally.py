#!/usr/bin/env python3
"""r69pl tally.py OUT.txt..: place.py's output per file -> how many DISTINCT placements of the search function's loops the
four pads gave (1 = PINNED, 2 = half-pinned by a .p2align 5, 4 = moved), then a count per arm (the file name's 2nd field)."""
import collections, re, sys
for f in sys.argv[1:]:
    cur = None; rows = {}
    for ln in open(f):
        m = re.match(r'^(\S+)\.s (A|B) fn=(\S+) text_align=2\*\*(\d+)', ln)
        if m: cur = m.group(1); rows[cur] = [int(m.group(4)), []]; continue
        m = re.match(r'\s+Z=\s*(\d+) (.*)', ln)
        if m and cur: rows[cur][1].append(m.group(2).strip())
    t = collections.Counter()
    for k, (al, zs) in sorted(rows.items()):
        p = k.split('.', 1); arm = p[1] if len(p) > 1 else 'O'
        n = len(set(zs)); t[(arm, n)] += 1
        print('%s %s placements=%d align=2**%d' % (f.split('/')[-1], k, n, al))
    print('TALLY', f.split('/')[-1], ' '.join('%s:%d-placements=%d' % (a, n, c) for (a, n), c in sorted(t.items())))
