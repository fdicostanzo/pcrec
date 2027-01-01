"""r70why tcheck: the ONE-CHANGE hand timings (cause.md's predictions), on main's Linux box, from the night run's own objects.
  python3 -I tcheck.py NRLEG OUT PLAN      NRLEG: the night's leg dir ($PCREC_TMPDIR/scratch/r70time/gcc); PLAN: plan.tsv
PLAN rows: id  variant  texts   (variant `night` = the night's own x{j}, unchanged; any other = the night's tn.c with ONE
substitution (VARIANTS below) compiled by the leg's cc -O2 -w -c into tn.o, linked exactly as x{j} (the night's drv.o, its
pads, its arm order); texts = comma list of the night's text names and/or mktexts' denseK names (texts/ID/denseK.txt)).
Each program: placements 0..3 (one per placement group's first), `time FLAGS PAT j 9 5e7` (9 rounds of >= 50 ms a unit, the
night's driver: direct calls, all arms in one process), pinned `setarch -R taskset -c 6`, one process at a time.
Refuses to start, and stops, when the 1-minute load is over 1.5. Out: OUT/times.tsv  id variant j text bytes arm cycles_a_byte"""
import json, os, platform, random, re, subprocess, sys
LINUX = platform.system() == 'Linux'
H = os.path.dirname(os.path.abspath(__file__))
ROT = re.compile(r'^( *)if \((.*)\) do (landmark_position)\+\+; while \(\2\);$', re.M)
def _sub(f):
    def g(s):
        assert len(ROT.findall(s)) == 1; return ROT.sub(f, s)
    return g
VARIANTS = {   # name -> (tn.c text -> tn.c text): ONE change each at the rotated walk line (cause.md section 3)
    'plain': _sub(lambda m: '%swhile (%s) %s++;' % (m[1], m[2], m[3])),                       # B's line under N's prefix (the pipeline's control)
    'exp1': _sub(lambda m: '%sif (__builtin_expect(%s, 1)) do %s++; while (%s);' % (m[1], m[2], m[3], m[2])),   # N, its guard hinted taken
    'guardwhile': _sub(lambda m: '%sif (%s) while (%s) %s++;' % (m[1], m[2], m[2], m[3])),      # B's loop behind N's guard
}
def load():   # the Mac (a dry test of the pipeline only: its driver reads no cycle counter) has no /proc
    return float(open('/proc/loadavg').read().split()[0]) if LINUX else 0.0
def tool(*a):
    q = subprocess.run(a, capture_output=True, text=True, timeout=600)
    if q.returncode: raise SystemExit('%s rc %d: %s' % (a[0], q.returncode, (q.stdout + q.stderr)[-400:]))
    return q.stdout
def main(nr, out, plan):
    os.makedirs(out, exist_ok=True); cc = os.path.basename(nr.rstrip('/'))
    if load() > 1.5: raise SystemExit('tcheck: load %.2f > 1.5: refused' % load())
    P = [l.rstrip('\n').split('\t') for l in open(plan) if l.strip() and not l.startswith('#')]
    with open(os.path.join(out, 'times.tsv'), 'a') as f:
        for i, var, texts in P:
            d = os.path.join(nr, i); a = json.load(open(d + '/args.json')); arms = ['ta', 'tb', 'tn']
            T = dict(zip(a['args'][0::3], zip(a['args'][1::3], a['args'][2::3])))
            args = []
            for t in texts.split(','):
                k, p = T[t] if t in T else ('e', os.path.join(H, 'texts', i, t + '.txt'))
                args += [t, k, p]
            progs = []
            for j in range(4):
                if var == 'night': progs.append((j, d + '/x%d' % j)); continue
                v = os.path.join(out, 'var', i, var); os.makedirs(v, exist_ok=True)
                if j == 0:
                    s = open(d + '/tn.c', encoding='latin-1').read(); s2 = VARIANTS[var](s); assert s2 != s, var
                    open(v + '/tn.c', 'w', encoding='latin-1').write(s2)
                    tool(cc, '-O2', '-w', '-c', '-I', d, v + '/tn.c', '-o', v + '/tn.o')
                    tool(cc, '-O2', '-w', '-g', '-S', '-I', d, v + '/tn.c', '-o', v + '/tn.s')
                R = random.Random('%s %d' % (i, j)); o = arms[:]; R.shuffle(o); x = []
                for q in o: x += [f'{d}/pad_{q}_{j}.s', (v + '/tn.o') if q == 'tn' else f'{d}/{q}.o']
                tool('gcc' if LINUX else 'clang', d + '/drv.o', *x, '-o', f'{v}/x{j}', '-lpcre2-8', *(['-z', 'noexecstack'] if LINUX else ['-L/opt/homebrew/lib']))
                if j == 0: tool(f'{v}/x0', 'check', a['flags'], a['pat'], '0', *args)
                progs.append((j, f'{v}/x{j}'))
            for j, x in progs:
                if load() > 1.5: raise SystemExit('tcheck: load %.2f > 1.5: stopped before %s %s %d' % (load(), i, var, j))
                r = tool('timeout', '300', *(['setarch', '-R', 'taskset', '-c', '6'] if LINUX else []), x, 'time', a['flags'], a['pat'], str(j), '9', '5e7', *args)
                for l in r.splitlines():
                    t, m, arm, ns, cy = l.split('\t'); n = os.path.getsize(dict(zip(args[0::3], args[2::3]))[t])
                    f.write('%s\t%s\t%d\t%s\t%d\t%s\t%.3f\n' % (i, var, j, t, n, arm, float(cy) / n)); f.flush()
            print('tcheck', i, var, 'done', flush=True)
    print('tcheck COMPLETE', flush=True)
if __name__ == '__main__': main(*sys.argv[1:])
