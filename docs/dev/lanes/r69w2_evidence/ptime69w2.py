"""r69w2: the timer of lane r69w2's check job. python3 -I -B ptime69w2.py OUT SODIR BUNDLE TEXTS.tsv DRV CPU MIN_NS ARMS [--check]
r67time_ptime.py (git blob da34d0b9bb36d1a182e53fd791a1dfb49930a327, R-67's timer, the one job 114 ran) with ONE change: the arms are
the argument ARMS (comma-separated, e.g. O,N,O2,NH,NA,OA), not O N O2; the first arm still rotates over all of them (round k starts at
arm k mod len(ARMS)). Placements, rounds, the driver call, the line format and the exit codes are unchanged. Its header follows.

PROVENANCE: loopwhy's ptime.py (git blob 265a55fce70b525431dd1069561ee0eb4d8dd364 on origin/main,
docs/dev/lanes/loopwhy_evidence/ptime.py), with ONLY these changes: the paths are arguments (that file's are loopwhy's scratch);
the arms are O N O2 (it times O N Q F), the first arm rotating over three; one list (it reads three); taskset is used when there
is one (the Linux box), and 16 rounds with 4 placements (16-byte steps) are fixed here, not arguments (r67time_rule.md). The line
format, the placement of round k (k//4 % 4), the driver call (`drv SO 3 MIN_NS TEXT..`) and the exit codes are its.
  SODIR/ID.ARM.Z.so   ARM in O N O2, Z in 0 16 32 48 (the text starts Z bytes later)
  TEXTS.tsv           id TAB texts (`t/NAME` under BUNDLE, else BUNDLE/b/ID/NAME)
Line: `r67:ID ARM ROUND text units matches hash repeats flags cy ins jumps misses ns`.
R67T_CYCLES_FROM_NS=1 (NOT on Linux): the Mac has no counters; the cy column carries ns a unit so the program can be proved end to end."""
import os, shutil, subprocess, sys

LAY = (0, 16, 32, 48); ROUNDS = 16
out, so, B, tx, drv, cpu, ns, arms = sys.argv[1:9]
ARMS = arms.split(',')   # r69w2's one change
check = '--check' in sys.argv
ts = shutil.which('taskset') if sys.platform.startswith('linux') else None
from_ns = os.environ.get('R67T_CYCLES_FROM_NS') == '1'
if from_ns and sys.platform.startswith('linux'):
    sys.exit('r67time_ptime: R67T_CYCLES_FROM_NS is for the Mac smoke only')
if sys.platform.startswith('linux') and not ts:
    sys.exit('r67time_ptime: no taskset')
J = [(l.rstrip('\n').split('\t')) for l in open(tx)]
X = lambda i, t: [f'{B}/{x}' if x[:2] == 't/' else f'{B}/b/{i}/{x}' for x in t.split()]
if check:
    miss = [p for i, t in J for p in [f'{so}/{i}.{a}.{z}.so' for a in ARMS for z in LAY] + X(i, t) if not os.path.exists(p)]
    print('patterns', len(J), 'missing files', len(miss), *miss[:3])
    sys.exit(bool(miss) or not os.access(drv, os.X_OK))
bad = 0
with open(out, 'w') as f:
    for k in range(ROUNDS):
        for i, t in J:
            T = X(i, t)
            for a in ARMS[k % len(ARMS):] + ARMS[:k % len(ARMS)]:
                q = subprocess.run(([ts, '-c', cpu] if ts else []) + [drv, f'{so}/{i}.{a}.{LAY[k // 4 % 4]}.so', '3', ns, *T],
                                   capture_output=True, text=True)
                if q.returncode:
                    bad += 1; print('BAD', i, a, q.stderr[:80]); continue
                for l in q.stdout.splitlines():
                    p = l.split('\t')
                    if from_ns:
                        p[6] = p[10]   # drv: text units matches hash repeats flags cy ins jumps misses ns
                    f.write(f'r67:{i}\t{a}\t{k}\t' + '\t'.join(p) + '\n')
        f.flush(); print('round', k + 1, 'of', ROUNDS, flush=True)
print('ptime COMPLETE programs', len(J) * 3 * ROUNDS, 'bad', bad)
sys.exit(bad > 0)
