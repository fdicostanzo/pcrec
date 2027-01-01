#!/usr/bin/env python3
"""kit.py -- shared run kit of the round. TREE is base | subj | plant:ROW.
  emit TREE [pcrec flags..] PATTERN          the artifact on stdout (--features all --engine=dfa -p rx added; the harness binary if a --harness flag)
  pair [flags..] PATTERN                     base against subj: SAME / DIFFER, artifacts left in $PWD/pair.base.c, pair.subj.c
  run TREE [flags..] PATTERN SUBJECT         group vectors (find-first) by the artifact, and python re's
  sweep [--a T] [--b T] [--jobs N] FILE [flags..]   every pattern line of FILE (JSON strings, one a line) on both trees: movers, reach
  corpus > FILE                              the distinct corpus patterns, as JSON lines
  gen SEED N > FILE                          random patterns with groups, as JSON lines
At most 4 compiles at once over the whole round (slot files)."""
import sys, os, json, subprocess, fcntl, random, re, glob, contextlib, itertools
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.abspath(__file__))
T = {'base': R + '/borrow.1398e94e', 'subj': R + '/borrow.9113eeb3'}
def binof(t, harness=False):
    d = R + '/plants/' + t[6:] if t.startswith('plant:') else T[t] + '/build'
    return d + ('/pcrec-harness' if harness else '/pcrec')
@contextlib.contextmanager
def slot():
    import time
    while True:
        if open(R + '/HOLD').read().strip() == 'HOLD': time.sleep(15); continue
        for i in range(4):
            f = open(R + '/.slots/%d' % i, 'w')
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError: f.close(); continue
            try: yield
            finally: f.close()
            return
        time.sleep(.005)
def comp(t, flags, pat, limit=60):
    h = any(f.startswith('--harness') for f in flags)
    fl = list(flags)
    if not any(f.startswith('--engine') for f in fl): fl.append('--engine=dfa')
    with slot():
        try:
            r = subprocess.run([binof(t, h), '--features', 'all', '-p', 'rx', '-o', '-', *fl, '--pattern', pat], capture_output=True, timeout=limit)
            return r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired: return 'timeout', b'', b''
def sweep(a, b, pats, flags, jobs):
    def one(p):
        x, y = comp(a, flags, p), comp(b, flags, p)
        return p, x == y, x[0], y[0], b'__groups(' in x[1], b'__groups(' in y[1]
    with ThreadPoolExecutor(jobs) as ex: res = list(ex.map(one, pats))
    mv = [r for r in res if not r[1]]
    print('flags=%s patterns=%d both_ok=%d both_refuse=%d timeouts=%d with_group_step=%d MOVERS=%d (with group step %d)' % (' '.join(flags) or '-', len(res),
        sum(r[2] == 0 == r[3] for r in res), sum(r[2] not in (0, 'timeout') and r[3] not in (0, 'timeout') for r in res), sum('timeout' in (r[2], r[3]) for r in res),
        sum(r[4] for r in res), len(mv), sum(r[4] or r[5] for r in mv)))
    for r in mv[:20]: print('  MOVER rc %s/%s %s' % (r[2], r[3], json.dumps(r[0])))
def rnd(g, d):
    k = g.random()
    if d <= 0 or k < .38: return g.choice(['a','b','c','ab','[ab]','.','\\n','\\w','\\d','[^a]','[a-c]','x','=',',','(?s:.)','[^,\\n]','é'[:0] or 'd'])
    if k < .60: return '(' + rnd(g, d-1) + ')'
    if k < .72: return '(?:' + '|'.join(rnd(g, d-1) for _ in range(g.randint(2, 4))) + ')'
    if k < .86: return '(?:' + rnd(g, d-1) + ')' + g.choice(['*','+','?','{2}','{1,3}','*?','+?','{4}'])
    if k < .93: return g.choice(['^','$','\\b','\\B','(?m:^)','(?m:$)','\\z','\\Z','(?<=a)','(?<!b)','(?=a)','(?!b)']) + rnd(g, d-1)
    return rnd(g, d-1) + rnd(g, d-1)
def main(v):
    c, v = v[0], v[1:]
    if c == 'emit':
        r = comp(v[0], v[1:-1], v[-1]); sys.stdout.buffer.write(r[1]); sys.stderr.buffer.write(r[2]); sys.exit(r[0] if isinstance(r[0], int) else 124)
    elif c == 'pair':
        x, y = comp('base', v[:-1], v[-1]), comp('subj', v[:-1], v[-1])
        open('pair.base.c', 'wb').write(x[1]); open('pair.subj.c', 'wb').write(y[1])
        print('SAME' if x == y else 'DIFFER', 'rc', x[0], y[0], 'bytes', len(x[1]), len(y[1]), 'group step', b'__groups(' in y[1], x[2][:200].decode('utf8', 'replace'))
    elif c == 'run':
        t, fl, p, s = v[0], v[1:-2], v[-2], v[-1].encode().decode('unicode_escape').encode('latin1')
        r = comp(t, [*fl, '--emit-main'], p)
        if r[0]: sys.exit('refused: ' + r[2].decode())
        open('run.c', 'wb').write(r[1]); subprocess.run(['gcc', '-O1', '-w', '-o', 'run.out', 'run.c'], check=True)
        o = subprocess.run([b'./run.out', s], capture_output=True, timeout=20); print('pcrec ', o.returncode, o.stdout, o.stderr[:200])
        m = re.compile(p.encode()).search(s); print('re   ', m and [m.span(i) for i in range(m.re.groups + 1)])
    elif c == 'sweep':
        a, b, j = 'base', 'subj', 4
        while v[0].startswith('--') and v[0] in ('--a', '--b', '--jobs'):
            if v[0] == '--a': a = v[1]
            elif v[0] == '--b': b = v[1]
            else: j = int(v[1])
            v = v[2:]
        sweep(a, b, [json.loads(l) for l in open(v[0])], v[1:], j)
    elif c == 'corpus':
        sys.dont_write_bytecode = True; sys.path.insert(0, T['subj'] + '/scripts'); import emit_sweep as E
        seen = {}
        for _, _, p in E.enumerate_corpus(binof('subj'), T['subj'], 60):
            if p and b'\0' not in p: seen[p.decode('utf8', 'surrogateescape')] = 1
        for p in seen: print(json.dumps(p))
    elif c == 'gen':
        g, n, out = random.Random(int(v[0])), int(v[1]), {}
        while len(out) < n:
            p = ''.join(rnd(g, 3) for _ in range(g.randint(1, 4)))
            if '(' in p and len(p) < 120: out[p] = 1
        for p in out: print(json.dumps(p))
    else: sys.exit(__doc__)
main(sys.argv[1:])
