#!/usr/bin/env python3
"""yesno_reads.py PROBED [N] : compiles every committed .rxt pattern (five settings) and N sweep patterns (seed 2) with a compiler
built from yesno_reads.diff, which reports each read of an accept as yes or no and stops where that accept carries a distance.
Prints, per read, how many compiles reached it and how many stopped. Run from the worktree root."""
import collections, concurrent.futures as cf, importlib.util, random, re, subprocess, sys
B = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
SET = [(), ('-e', 'utf8'), ('-fno-rev-end',), ('--engine=dfa',), ('--tune=min-size',)]
sp = importlib.util.spec_from_file_location('sw', 'tests/lookaround/k277_run_sweep.py'); sw = importlib.util.module_from_spec(sp); sp.loader.exec_module(sw)
pats = {}
for f in subprocess.run(['git', 'ls-files', '*.rxt'], capture_output=True, text=True).stdout.split():
    for l in open(f, encoding='latin-1'):
        if l.startswith('pattern '): pats[l[8:].rstrip('\n')] = 'corpus'
r = random.Random(2)
for _ in range(N): pats.setdefault(sw.gen(r)[0], 'sweep')
def one(p):
    out = []
    for s in SET:
        e = subprocess.run([B, '--features', 'all', *s, '-o', '-', '--pattern', p.encode('latin-1')], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE).stderr.decode('latin-1')
        out.append((set(re.findall(r'K277R (\w+)', e)), re.findall(r'K277DIST (\w+)', e)))
    return p, out
reach = collections.Counter(); stop = collections.Counter(); show = {}
with cf.ThreadPoolExecutor(6) as ex:
    for p, o in ex.map(one, pats):
        for a, b in o:
            for x in a: reach[pats[p], x] += 1
            for x in b: stop[pats[p], x] += 1; show.setdefault(x, []).append(p)
print('patterns', collections.Counter(pats.values())); print('reached', dict(reach)); print('stopped', dict(stop))
for x in show: print(x, sorted(set(show[x]), key=len)[:8])
