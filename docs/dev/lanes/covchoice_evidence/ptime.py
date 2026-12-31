"""covchoice ptime: python3 -I ptime.py OUT gcc|clang ROUNDS CPU RESULT [REPS MIN_NS]   times the prebuilt objects, one process at a time on one core.
Round r uses placement r % 4 for every arm; the arm that goes first rotates. ROUNDS 0: only checks that every file is there.
A line: id arm placement round | drv.c's line. The sibling thread's busy share is read over each round and printed. MODE=pool: counts only (J processes, no pinning)."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
D, cc, K, cpu, res = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; reps, ns = (sys.argv[6:8] + ['5', '150000'])[:2] if len(sys.argv) > 7 else ('5', '150000')
LAY = (0, 16, 32, 48); T = dict(l.rstrip('\n').split('\t') for l in open(D + '/texts.tsv')); R = [l.split('\t') for l in open(D + '/rows.tsv', encoding='latin-1').read().split('\n')[1:] if l]
J = [(r[0], [a for a in r[9].split(',') if not (cc == 'clang' and a == 'C67')]) for r in R if r[9] != '-']; so = lambda i, a, z: f'{D}/so.{cc}/{i}.{a}.{z}.so'
miss = [p for i, A in J for p in [so(i, a, z) for a in A for z in LAY] + [D + '/' + x for x in T[i].split()] if not os.path.exists(p)]; NP = sum(len(A) for i, A in J)
print('rows', len(J), 'programs a round', NP, 'missing files', len(miss), *miss[:3], flush=True)
if miss or K == 0: sys.exit(bool(miss))
def busy(c):
    v = [int(x) for l in open('/proc/stat') if l.startswith('cpu%d ' % c) for x in l.split()[1:9]]; return sum(v) - v[3] - v[4], sum(v)
def run(i, a, k):
    z = LAY[k % 4]; q = subprocess.run((['taskset', '-c', str(cpu)] if cpu >= 0 else []) + [D + '/drv', so(i, a, z), reps, ns, *(D + '/' + x for x in T[i].split())], capture_output=True, text=True, timeout=120)
    return [f'{i}\t{a}\t{z}\t{k}\t{l}\n' for l in q.stdout.splitlines()] if q.returncode == 0 else ['BAD\t%s\t%s\t%d\t%s\n' % (i, a, z, q.stderr[:80].replace('\n', ' '))]
bad = 0; sib = cpu + 8 if 0 <= cpu < 8 else 0; t00 = time.time()
with open(res, 'w') as f:
    for k in range(K):
        b0 = busy(sib); t0 = time.time(); q = [(i, a, k) for i, A in J for a in A[k // 4 % len(A):] + A[:k // 4 % len(A)]]
        X = map(lambda x: run(*x), q) if cpu >= 0 else ThreadPoolExecutor(int(os.environ.get('J', '4'))).map(lambda x: run(*x), q)
        for l in X: bad += l[0].startswith('BAD'); f.writelines(l)
        b1 = busy(sib); f.write('ROUND\t%d\t%.4f\t%.1f\n' % (k, (b1[0] - b0[0]) / max(1, b1[1] - b0[1]), time.time() - t0)); f.flush(); print('round', k + 1, 'of', K, '%.0f s' % (time.time() - t0), 'sibling busy %.3f' % ((b1[0] - b0[0]) / max(1, b1[1] - b0[1])), flush=True)
print('ptime COMPLETE programs', NP * K, 'bad', bad, '%.0f s' % (time.time() - t00)); sys.exit(bad > 0)
