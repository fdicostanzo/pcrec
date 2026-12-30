"""onewriter2: time the programs of a pop.py directory, pinned.   time.py OUTDIR ROUNDS NS CORE [FIRST LAST]
   or, a second time with other placements: time.py OUTDIR ROUNDS NS CORE again RUN n:kind ..      (appends to OUTDIR/raw.<FIRST>.tsv or again.tsv: pattern kind arm placement cycles instructions wrong ns)"""
import sys, os, json, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
O, R, NS, CORE = sys.argv[1:5]; X = {x['n']: x for x in json.load(open(O + '/pop.json')) if 'bad' not in x}; again = len(sys.argv) > 5 and sys.argv[5] == 'again'
if again:
    import pop; tag = 'y'; PL = [0, 10]; want = {}
    for z in sys.argv[7:]: n, k = z.split(':'); want.setdefault(int(n), []).append(k)
    for n in want: d = '%s/%d' % (O, n); pop.build(d, {p: open('%s/%s.c' % (d, p), encoding='latin-1').read() for p, _ in pop.ARMS}, sys.argv[6], 10, tag)
else: tag = 'x'; PL = [int(z) for z in sys.argv[5:7]] or [0, 10]; want = {n: list(x['len']) for n, x in X.items()}
print('load before', os.getloadavg(), flush=True)
with open(O + ('/again.tsv' if again else '/raw.%d.tsv' % PL[0]), 'a') as w:
    for j in range(*PL):
        for n, ks in want.items():
            a = [q for z in ks for q in (z, '%s/%d/%s' % (O, n, z))]
            if not a: continue
            r = subprocess.run(['setarch', '-R', 'taskset', '-c', CORE, '%s/%d/%s%d' % (O, n, tag, j), 'time', str(j), R, NS, *a], capture_output=True, text=True, timeout=300); assert r.returncode == 0, r.stderr
            for l in r.stdout.splitlines(): k, arm, *v = l.split('\t'); w.write('\t'.join([str(n), k, arm, str(j)] + v) + '\n')
        print('placement', j, 'load', os.getloadavg(), flush=True)
