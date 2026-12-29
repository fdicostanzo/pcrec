#!/usr/bin/env python3
"""movers.py BEFORE AFTER : every pattern line of the committed .rxt files, five settings each, compiled by both
compilers; lists the patterns whose C differs, by file. Run from the worktree root."""
import collections, concurrent.futures as cf, subprocess, sys
B, A = sys.argv[1:3]
SET = [(), ('-e', 'utf8'), ('-fno-rev-end',), ('--engine=dfa',), ('--tune=min-size',)]
pats = collections.OrderedDict()
for f in subprocess.run(['git', 'ls-files', '*.rxt'], capture_output=True, text=True).stdout.split():
    for l in open(f, encoding='latin-1'):
        if l.startswith('pattern '): pats.setdefault(l[8:].rstrip('\n'), f)
def one(p):
    out = []
    for i, s in enumerate(SET):
        r = [subprocess.run([b, '--features', 'all', *s, '-o', '-', '--pattern', p.encode('latin-1')], capture_output=True) for b in (B, A)]
        if (r[0].returncode, r[0].stdout) != (r[1].returncode, r[1].stdout): out.append(i)
    return p, out, r[0].returncode
n = collections.Counter(); setn = collections.Counter()
with cf.ThreadPoolExecutor(6) as ex:
    for p, o, rc in ex.map(one, pats):
        if o:
            n[pats[p]] += 1; print(pats[p], p, o)
            for i in o: setn[SET[i]] += 1
print('patterns', len(pats), 'moved', sum(n.values()), dict(n), dict(setn))
