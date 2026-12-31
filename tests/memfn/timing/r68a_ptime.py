"""r68a: the timer (docs/dev/lanes/r68time_rule.md rev 3.1 "The units and the figure").
  python3 -I -B r68a_ptime.py OUT SODIR BUNDLE TIMED.tsv DRV CPU ROUNDS [--check]

PROVENANCE: r67time_ptime.py (itself loopwhy's ptime.py, blob 265a55fce70b), with these changes only: the arms are per row
(TIMED.tsv: id TAB arms TAB texts; H W H2 for an M, N or fixed-point row, H W for a corpus-report row), the first arm rotating
over them; EVERY placement gets ROUNDS rounds (the rule: "for each placement the median over 35 rounds"), the order being
round-major, then placement, then row, so the four placements interleave in time; each round is a new process, the median of
5 samples of at least 1 ms (`drv SO 5 1000000 TEXT..`, loopmend's driver). Every call is bounded (timeout=600, K37).
  SODIR/ID.ARM.Z.so   Z in 0 16 32 48 (the text starts Z bytes later)
Line: `r68:ID ARM ROUND Z text units matches hash repeats flags cy ins jumps misses ns` (drv's columns after ARM ROUND Z).
The figure is read by r68a_ana.py: cy (x86, LM_PERF) or ns (the Mac); flags bit 1 is perf multiplexing, bit 2 an answer that
moved between the driver's own passes."""
import os, shutil, subprocess, sys

LAY = (0, 16, 32, 48); REPS, MIN_NS = '5', '1000000'
out, so, B, tx, drv, cpu, rounds = sys.argv[1:8]
ROUNDS = int(rounds); LAYS = LAY[:int(os.environ.get('R68A_PLACEMENTS', '4'))]
check = '--check' in sys.argv
ts = shutil.which('taskset') if sys.platform.startswith('linux') else None
if sys.platform.startswith('linux') and not ts:
    sys.exit('r68a_ptime: no taskset')
J = [l.rstrip('\n').split('\t') for l in open(tx) if l.strip()]
X = lambda i, t: [f'{B}/{x}' if x[:2] == 't/' else os.path.normpath(f'{B}/b/{i}/{x}') for x in t.split()]
if check:
    miss = [p for i, a, t in J for p in [f'{so}/{i}.{x}.{z}.so' for x in a.split() for z in LAYS] + X(i, t) if not os.path.exists(p)]
    print('rows', len(J), 'missing files', len(miss), *miss[:3])
    sys.exit(bool(miss) or not os.access(drv, os.X_OK))
bad = n = 0
with open(out, 'w') as f:
    for k in range(ROUNDS):
        for z in LAYS:
            for i, arms, t in J:
                T = X(i, t); A = arms.split(); r = k % len(A)
                for a in A[r:] + A[:r]:
                    try:
                        q = subprocess.run(([ts, '-c', cpu] if ts else []) + [drv, f'{so}/{i}.{a}.{z}.so', REPS, MIN_NS, *T],
                                           capture_output=True, text=True, timeout=600)
                        rc = q.returncode
                    except subprocess.TimeoutExpired:
                        rc = 124
                    n += 1
                    if rc:
                        bad += 1; print('BAD', i, a, k, z, rc, flush=True); continue
                    for l in q.stdout.splitlines():
                        f.write(f'r68:{i}\t{a}\t{k}\t{z}\t{l}\n')
        f.flush(); print('round', k + 1, 'of', ROUNDS, 'programs', n, flush=True)
print('ptime COMPLETE programs', n, 'bad', bad)
sys.exit(bad > 0)
