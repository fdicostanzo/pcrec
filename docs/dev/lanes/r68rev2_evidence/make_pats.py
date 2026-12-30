"""r68rev2: the byte corpus pattern list hors_census.py reads (COORD-2: the command beside the number).

Every `pattern` row of tests/**/*.rxt whose encoding column is empty or `byte`, via `pcrec --list-source FILE`
(column 5 the pattern in the .rxt escape vocabulary, column 6 the flags); distinct (pattern, flags) pairs, sorted.

python3 -I make_pats.py PCREC TREE OUT.tsv    -> OUT.tsv (pattern TAB flags), the count on stdout
"""
import os, subprocess, sys

PCREC, TREE, OUT = sys.argv[1:4]
rows = set()
for d, _, fs in os.walk(os.path.join(TREE, 'tests')):
    for f in fs:
        if not f.endswith('.rxt'): continue
        r = subprocess.run([PCREC, '--list-source', os.path.join(d, f)], capture_output=True, timeout=60)
        for l in r.stdout.decode('latin-1').splitlines():
            if l.startswith('#'): continue
            c = l.split('\t')
            if len(c) > 8 and c[0] == 'pattern' and c[8] in ('', 'byte'):
                rows.add((c[4], c[5]))
with open(OUT, 'w', encoding='latin-1') as o:
    for p, fl in sorted(rows): o.write('%s\t%s\n' % (p, fl))
print('distinct byte-corpus patterns', len(rows))
