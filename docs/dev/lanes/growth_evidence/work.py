"""work.py SCRATCH OUT.tsv scale|big|real [CC] -- the compiler's work (user instructions, M) and the object's bytes for each form of the group walk.
scale: pops.py; big: tests/captures/finish_big.py; real: gccwork's population, the forms only where the walk has 64 states or more or parts cuts it. 120 s, 4 GB a compile; 4 at a time.
Waits while a timing holds the box lock."""
import os, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H, W + '/tests/captures']
import cuts, pops
CC = sys.argv[4] if len(sys.argv) > 4 else 'gcc'
FORMS = ['stub', 'one', 'door', 'tail', 'tailm', 'parts', 'parts:16', 'parts:256']
D = tempfile.mkdtemp(dir=sys.argv[1])
def calm():
    while re.search(r'label=\S*(timing|bench|time)', (subprocess.run([W + '/scripts/boxlock', 'status'], capture_output=True, text=True).stdout + '\n').split('\n')[0]): time.sleep(20)
def work(c, o):
    open(o + '.c', 'w', encoding='latin-1').write(c); calm()
    r = subprocess.run(['nice', W + '/scripts/watchdog', '-s', '120', '-m', '4g', '-S', 'growth', '--', 'perf', 'stat', '-x,', '-o', o + '.p', '-e', 'instructions:u', CC, '-O2', '-w', '-I' + W + '/lib', '-c', o + '.c', '-o', o + '.o'], capture_output=True, text=True)
    if r.returncode: return ('>120s' if r.returncode in (124, 137) else 'rc%d' % r.returncode), '-'
    z = subprocess.run(['size', o + '.o'], capture_output=True, text=True).stdout.split()
    return int(re.search(r'^(\d+),', open(o + '.p').read(), re.M)[1]) // 10**6, int(z[6]) + int(z[7])
def emit(opts, pat):
    r = subprocess.run([W + '/build/pcrec', '-p', 'rx', '--features', 'all', '--engine=dfa', '--warn-emit-bytes=0', *opts, '-o', '-', '--pattern', pat], capture_output=True, timeout=90)
    return (r.stdout.decode('latin-1'), '') if r.returncode == 0 else (None, r.stderr.decode('latin-1')[7:150].strip())
def one(j):
    i, (fam, n, opts, pat) = j
    c, why = emit(opts, pat); show = pat.decode('utf8', 'backslashreplace').replace('\n', '\\n').replace('\t', '\\t')[:90]
    if not c: return [(fam, n, *['-'] * 8, 'refused', why, '-', show)]
    if '__groups(const' not in c: return []
    k = cuts.counts(c); out = []
    for f in FORMS:
        if sys.argv[3] == 'real' and f not in ('stub', 'one') and k[0] < 64 and k[7] < 2: continue
        out.append((fam, n, *k, f, *work(cuts.change(c, f), '%s/%d_%s' % (D, i, f.replace(':', ''))), show))
    return out
def rows():
    if sys.argv[3] == 'scale': return [(f, n, [], p) for f, (_, L) in pops.families().items() for n, p in L]
    if sys.argv[3] == 'big':
        import finish_big; return [('big', r[0], [], (b'(?m)' if 'm' in r[1] else b'') + r[2]) for r in finish_big.rows()]
    sys.argv[1:] = [sys.argv[1]]; sys.path[:0] = [H + '/../gccwork_evidence']; import real
    return [('real', w.split(':')[0], list(o), p) for w, (o, p) in real.population()]
if __name__ == '__main__':
    mode = sys.argv[3]; out = open(sys.argv[2], 'w'); R = rows(); sys.argv[1:] = [sys.argv[1], '', mode]
    print('family', 'n', 'states', 'jumps', 'registers', 'writes', 'C bytes', 'largest knot', 'knots', 'parts', 'form', CC + ' M', 'object bytes', 'pattern', sep='\t', file=out)
    with ThreadPoolExecutor(4) as X:
        for rs in X.map(one, enumerate(R)):
            for r in rs: print(*r, sep='\t', file=out)
            out.flush()
    print('done', len(R), file=sys.stderr)
