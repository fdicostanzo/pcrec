"""walkerc: time the programs of an arms.py directory, pinned.   time.py OUTDIR CORE [FIRST LAST]      30 rounds of 200 microseconds, placements FIRST to LAST - 1 (0 10)
   time.py OUTDIR CORE again RUN n:kind ..     the named cells with ten other placements       time.py OUTDIR CORE dry     one placement, one round: that it runs, and how long a whole one takes
Appends to OUTDIR/raw.<FIRST>.tsv, again.tsv or dry.tsv: pattern kind arm placement cycles instructions wrong ns. dry prints no cycle."""
import sys, os, json, subprocess, time
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H]
O, CORE, *V = sys.argv[1:]; R, NS = 30, 200000; X = {x['n']: x for x in json.load(open(O + '/pop.json')) if 'bad' not in x}; tag, PL, fn = 'x', [0, 10], 'raw.0'; want = {n: list(x['len']) for n, x in X.items()}
if V[:1] == ['again']:
    import arms; tag, fn, want = 'y', 'again', {}
    for z in V[2:]: n, k = z.split(':'); want.setdefault(int(n), []).append(k)
    for n in want: d = '%s/%d' % (O, n); arms.build(d, {p: open('%s/%s.c' % (d, p), encoding='latin-1').read() for p in arms.ARMS}, V[1], 10, tag)
elif V[:1] == ['dry']: R, PL, fn = 1, [0, 1], 'dry'
elif V: PL = [int(z) for z in V[:2]]; fn = 'raw.%d' % PL[0]
t0 = time.time(); cells = sum(map(len, want.values())); print('load before', os.getloadavg(), 'patterns', len(want), 'cells', cells, flush=True)
with open('%s/%s.tsv' % (O, fn), 'a') as w:
    for j in range(*PL):
        for n, ks in want.items():
            a = [q for z in ks for q in (z, '%s/%d/%s' % (O, n, z))]
            if not a: continue
            r = subprocess.run(['setarch', '-R', 'taskset', '-c', CORE, '%s/%d/%s%d' % (O, n, tag, j), 'time', str(j), str(R), str(NS), *a], capture_output=True, text=True, timeout=300); assert r.returncode == 0, (n, r.stderr)
            for l in r.stdout.splitlines(): k, arm, *v = l.split('\t'); w.write('\t'.join([str(n), k, arm, str(j)] + v) + '\n')
        print('placement', j, 'load', os.getloadavg(), '%.0f s' % (time.time() - t0), flush=True)
if fn == 'dry': s = time.time() - t0; print('a whole placement: about %.0f s (this one %.0f s and %d cells by 3 arms by 29 more rounds of %d us); ten of them %.0f min on one core' % (s + cells * 3 * 29 * NS / 1e9, s, cells, NS // 1000, (s + cells * 3 * 29 * NS / 1e9) / 6))
