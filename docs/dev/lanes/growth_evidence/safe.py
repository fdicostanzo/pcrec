"""safe.py SCRATCH > safe.txt -- question 4: do the cut forms hold at every setting? One match of 4 KB and of 4 MB a pattern, an 8 MB stack.
A cell: ok, the KB the stack grew on the long text (page size 4); or what went wrong."""
import os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(H + '/../../../..'); sys.path[:0] = [H]
import cuts, pops
D = tempfile.mkdtemp(dir=sys.argv[1]); r = random.Random('growth safe'); F = pops.families()
ab = lambda n: bytes(r.choice(b'ab') for _ in range(n))
P = {'knot-7': (F['knot'][1][2][1], ab), 'registers-12': (F['registers'][1][3][1], lambda n: bytes(r.choice(b'abcdefgh ,') for _ in range(n))),
     'nginx-4': (F['nginx'][1][3][1], lambda n: b'2026/12/01 11:00:07 [error] 12#3: *55 ' + bytes(r.choice(b'abc de,') for _ in range(n)) + b', client: 10.0.0.1, server: a.b, request: "GET /x"'),
     'fields-32': (F['fields'][1][3][1], lambda n: b','.join(b'w' * (n // 32) for _ in range(32)))}
FLAGS = ['-O0', '-Og', '-O1', '-O2', '-O3', '-Os', '-O2 -fno-optimize-sibling-calls', '-O2 -fno-omit-frame-pointer', '-O2 -fstack-protector-all', '-O2 -finstrument-functions', '-O2 -fPIC',
         '-O0 -fsanitize=address', '-O1 -fsanitize=address', '-O2 -fsanitize=address', '-O0 -fsanitize=undefined', '-O2 -fsanitize=undefined', '-O2 -fsanitize=thread', '-O2 --coverage']
FORMS = ['one', 'tail', 'tail must', 'tailm', 'tailm must', 'parts']
def sh(a, **k): return subprocess.run(a, capture_output=True, text=True, errors='replace', **k)
def cell(j):
    name, form, cc, fl = j; d = '%s/%s' % (D, name); f, _, must = form.partition(' ')
    x = '%s/%s_%s_%s' % (d, form.replace(' ', ''), cc, re.sub(r'\W+', '', fl))
    a = sh([W + '/scripts/watchdog', '-s', '120', '-m', '4g', '-S', 'growth', '--', cc, *fl.split(), '-w', *(['-DMUST', '-Werror=attributes'] if must else []), '-DW1', '-I' + W + '/lib', d + '/' + f + '.c', H + '/safe.c', '-o', x])
    if a.returncode: return 'NO COMPILE: ' + (re.findall(r'error: ([^\n]*)', a.stderr) or [a.stderr[-80:]])[0][:90]
    out = []
    for t in ('short', 'long'):
        try: q = sh(['bash', '-c', 'ulimit -s 8192; exec "$@"', 'x', x, d + '/' + t], timeout=10, env=dict(os.environ, ASAN_OPTIONS='detect_stack_use_after_return=0', TSAN_OPTIONS='report_bugs=0', GCOV_PREFIX=D))
        except subprocess.TimeoutExpired: return 'over 10 s on ' + t
        if q.returncode or len(q.stdout.split()) != 4: return '%s on %s' % ('CRASH' if q.returncode < 0 or 'overflow' in q.stderr or 'SEGV' in q.stderr else 'rc %d %s' % (q.returncode, q.stderr[-60:]), t)
        out.append(q.stdout.split())
        if out[-1][:3] != WANT[name, t][:3]: return 'OTHER ANSWER on ' + t
    return 'ok %s' % out[1][3]
WANT = {}
for n, (p, text) in P.items():
    d = D + '/' + n; os.makedirs(d); c = sh([W + '/build/pcrec', '-p', 'rx', '--features', 'all', '--engine=dfa', '--warn-emit-bytes=0', '-o', '-', '--pattern', p]).stdout
    for f in ('one', 'tail', 'tailm', 'parts'): open(d + '/' + f + '.c', 'w').write(cuts.change(c, f))
    open(d + '/short', 'wb').write(text(4096)); open(d + '/long', 'wb').write(text(4 << 20))
    a = sh(['gcc', '-O2', '-w', d + '/one.c', H + '/safe.c', '-o', d + '/want']); assert not a.returncode, a.stderr[:300]
    for t in ('short', 'long'): WANT[n, t] = sh([d + '/want', d + '/' + t]).stdout.split()
    k = cuts.counts(c); print('# %s: %d states, largest knot %d, %d registers, %d functions of parts; match %s bytes, groups %s' % (n, k[0], k[5], k[2], k[7], WANT[n, 'long'][2], WANT[n, 'long'][1]))
J = [(n, f, cc, fl) for n in P for cc in ('gcc', 'clang') for fl in FLAGS for f in FORMS]
short = lambda v: v if v != 'ok 0' else 'ok'
print('pattern', 'compiler', 'flags', *FORMS, sep='\t')
X = ThreadPoolExecutor(4); it = X.map(cell, J); R = {}
for n in P:
    for cc in ('gcc', 'clang'):
        for fl in FLAGS:
            for f in FORMS: R[n, f, cc, fl] = next(it)
            print(n, cc, fl, *(short(R[n, f, cc, fl]).replace('\n', ' ') for f in FORMS), sep='\t', flush=True)
bad = {f: sum(not v.startswith('ok') for (n, g, c, fl), v in R.items() if g == f) for f in FORMS}
big = {f: max([int(v[3:]) for (n, g, c, fl), v in R.items() if g == f and v.startswith('ok')] or [0]) for f in FORMS}
print('# cells a form', len(J) // len(FORMS), 'not ok:', bad, 'most stack KB where ok:', big)
