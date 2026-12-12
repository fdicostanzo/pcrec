import sys, os, subprocess, itertools, concurrent.futures as cf
W, B, N = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, W + '/scripts'); import emit_sweep as es
pats = sorted(set(p for _r, _k, p in es.enumerate_corpus(N, W, 60)))
every = int(sys.argv[4]) if len(sys.argv) > 4 else 1
pats = pats[::every]
seed = set(p for r, _k, p in es.enumerate_corpus(N, W, 60) if r.endswith('span_seed.rxt'))
layers = [[], ['-fno-memfn-simd'], ['-fmemfn-simd=x86-64'], ['-fmemfn-simd=x86-64-v3'], ['-fmemfn-simd=generic'], ['-fmemfn-simd=armv8-a']]
jobs = [(p, l, e, g, w) for p in pats for l in layers for e in ([], ['-e', 'utf8']) for g in ([], ['--engine=vm']) for w in ([],)]
jobs += [(p, l, [], [], ['--window-search-width=4095']) for p in sorted(seed) for l in layers]
def one(j):
    p, l, e, g, w = j
    out = []
    for b in (B, N):
        r = subprocess.run([b, '-p', 'rx', '--features', 'all'] + l + e + g + w + ['-o', '-', '--pattern', p.decode('utf-8', 'surrogateescape')], capture_output=True, timeout=120)
        out.append((r.returncode, r.stdout, r.stderr))
    return j, out[0] == out[1], out[1][0]
n = bad = ok_c = 0
by = {}
with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
    for j, same, rc in ex.map(one, jobs):
        n += 1; ok_c += rc == 0
        k = ' '.join(j[1]) or 'default'
        by.setdefault(k, [0, 0]); by[k][0] += 1
        if not same:
            bad += 1; by[k][1] += 1
            if bad <= 10: print('MOVER', j[1], j[2], j[3], j[4], j[0][:60])
for k, (c, m) in sorted(by.items()): print('layer %-26s compiles %6d movers %d' % (k, c, m))
print('patterns %d (every %d) compared %d (compiled ok %d) movers %d' % (len(pats), every, n, ok_c, bad))
