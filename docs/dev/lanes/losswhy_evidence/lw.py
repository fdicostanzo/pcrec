"""losswhy: builds, checks (every group, against libpcre2) and times one pattern's arms; an arm may be another arm's emitted C with ONE change.
  lw.py OUTDIR ID ..      OUTDIR a fresh directory; ids: capnight's set (c15, g66 ..) or a name of tests/captures/finish_big.py
Five code layouts (LAY=n), core 4: the lowest of 25 rounds in each layout, then the median of the layouts (range beside it); per arm one UNIT of work (every match of the text, or one search): cycles, ns, instructions, taken jumps, wrong guesses."""
import sys, os, re, json, random, subprocess, statistics as st
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/../../../..'; N = H + '/../capnight_evidence'
sys.path[:0] = [H, N, W + '/tests/captures']
import night, finish_big, onechange as changes
CORE, LAY = '4', int(os.environ.get('LAY', 5))
EV = {'cycles': '', 'instr': '1', 'jumps': 'rc4', 'wrong': '5'}
def must(*a, **k):
    q = subprocess.run(['nice', '-n', '5', *a], capture_output=True, timeout=300, **k)
    if q.returncode: raise RuntimeError('%s: %s' % (a[:3], (q.stdout + q.stderr).decode('latin-1')[-400:]))
    return q.stdout.decode('latin-1')
def driver(d):
    s = open(N + '/drv.c').read()
    for a, b in (('for (uint32_t g = 0; g <= ng; g++) if (o[g][0]', "for (uint32_t g = 0; g <= (A[a].n[0] == 'n' ? 0 : ng); g++) if (o[g][0]"),
                 ('a.exclude_kernel = 1;', 'a.exclude_kernel = 1; { const char *q = getenv("LW_EV"); if (q && *q == \'r\') { a.type = PERF_TYPE_RAW; a.config = strtoul(q + 1, 0, 16); } else if (q && *q) a.config = strtoul(q, 0, 10); }')):
        assert s.count(a) == 1, a; s = s.replace(a, b)
    k = 'med(ns[a], R), med(cy[a], R)'; assert k in s   # the box is shared: the lowest of the rounds, not their median
    s = s.replace(k, '(med(ns[a], R), ns[a][0]), (med(cy[a], R), cy[a][0])')
    open(d + '/drv.c', 'w').write(s)
def big(d, name):
    row = [r for r in finish_big.rows() if r[0] == name][0]; n, f, p, _, text = row; pat = (b'(?m)' if 'm' in f else b'') + p
    must(W + '/build/pcrec', '-p', 'nc', '--features', 'all', '-o', d + '/nc.c', '--no-captures', '--pattern', pat)
    src = open(H + '/../groups1_evidence/build.py').read()
    find = re.search(r"write\('(#include \"nc\.h\".*?)'\)", src)[1].replace('\\n', '\n')
    open(d + '/find.c', 'w').write(find); must('gcc', '-O2', '-w', '-I' + d, '-o', d + '/find', d + '/find.c', d + '/nc.c')
    def hit(t):
        open(d + '/probe', 'wb').write(t); r = must(d + '/find', d + '/probe'); return tuple(map(int, r.split())) or None
    g = {}; exec(re.search(r'^MANGLE = .*$', src, re.M)[0], g); exec(re.search(r'^def cut.*?(?=^def one)', src, re.M | re.S)[0], g); cut = g['cut']
    prose = [l for l in open(W + '/APPROACH.md', encoding='ascii', errors='ignore').read().split('\n') if len(l) > 30]
    x = hit(text); rec = text[x[0]:x[1]]; T = {}
    fill = '\n'.join(l for l in prose[:150] if not hit(l.encode())).encode()[:4000]
    if len(fill) > 3000 and not hit(fill + b'\n'): T['S'] = fill + b'\n' + rec + b'\n'; T['N'] = fill
    c = cut(text, 4096); sep = b'\n' if b'\n' in text else b' '
    for m in g['MANGLE']:
        t = sep.join(map(m, c.split(sep)))
        if len(t) > 1000 and not hit(t): T['D'] = t; break
    return pat, '-', T, {k: 'e' for k in T}, {'ta': [], 'sp': ['--engine=dfa'], 'nc': ['--no-captures']}
def fixed(d, i):
    r = {x['id']: x for x in night.the_set()}[i]; T = night.texts(r); T['Z'] = T.get('F', b'')
    return night.dec(r['pattern_esc']), r['flags'], T, {k: night.MATCH.get(k, 'c') for k in T}, {'ta': [], 'sp': ['--harness=vm-free-search'], 'nc': ['--no-captures']}
def build(out, i):
    d = f'{out}/{i}'; os.makedirs(d); pat, flags, T, kinds, arms = (fixed if re.fullmatch(r'[a-z]\d\d', i) else big)(d, i)
    want = changes.TEXTS.get(i); T = {k: t for k, t in T.items() if not want or k in want}; driver(d)
    def emit(a, o): must(W + '/build/pcrec-harness', *o, '-p', a, '--features', 'all', *(['-i'] if 'i' in flags else []), *(['-e', 'utf8'] if '8' in flags else []), '-o', f'{d}/{a}.c', '--pattern', pat)
    for a, o in arms.items(): emit(a, o)
    for a, (base, fn) in changes.ARMS.get(i, {}).items():   # emitted again under its own name, then one change
        emit(a, arms[base]); s = open(f'{d}/{a}.c').read(); t = fn(s, a); assert t != s, (i, a, 'no change'); open(f'{d}/{a}.c', 'w').write(t); arms[a] = arms[base]
    arms = list(arms)
    for a in arms: must('gcc', '-O2', '-w', '-c', f'{d}/{a}.c', '-o', f'{d}/{a}.o')
    open(d + '/arms.h', 'w').write(''.join('X(%s)\n' % a for a in arms)); must('gcc', '-O2', '-w', *(['-DUTF8'] if '8' in flags else []), '-I', d, '-c', d + '/drv.c', '-o', d + '/drv.o')
    args = []
    for n, t in T.items(): open(f'{d}/{n}.txt', 'wb').write(t); args += [n, kinds[n], f'{d}/{n}.txt']
    for j in range(LAY):
        R = random.Random('%s %d' % (i, j)); o = arms[:]; R.shuffle(o); fs = []
        for n, a in enumerate(arms): open(f'{d}/pad_{a}.s', 'w').write('.text\n.p2align 6\n.skip %d, 0x90\n' % (16 * ((j + n * (j // 4)) % 4) + 64 * R.randrange(256)))
        for a in o: fs += [f'{d}/pad_{a}.s', f'{d}/{a}.o']
        must('gcc', d + '/drv.o', *fs, '-o', f'{d}/x{j}', '-lpcre2-8', '-z', 'noexecstack')
        must(f'{d}/x{j}', 'check', flags.replace('-', '') or '-', pat.hex(), '0' if j else '1', *args)
    return arms, [flags.replace('-', '') or '-', pat.hex()], args, pat
def go(out, i):
    try: return build(out, i)
    except Exception as e: return repr(e)[:600]
def main():
    out, ids = sys.argv[1], sys.argv[2:]; os.makedirs(out)
    with ThreadPoolExecutor(4) as P: B = list(P.map(lambda i: go(out, i), ids))
    for i, b in zip(ids, B):
        if isinstance(b, str): print(i, 'NOT BUILT', b); continue
        arms, fp, args, pat = b; C = {}; M = {}
        for ev, code in EV.items():
            for j in range(LAY if ev == 'cycles' or LAY > 5 else 3):
                q = subprocess.run(['timeout', '100', 'setarch', '-R', 'taskset', '-c', CORE, f'{out}/{i}/x{j}', 'time', *fp, str(j), '25' if ev == 'cycles' else '5', '200000', *args], capture_output=True, text=True, env=dict(os.environ, LW_EV=code))
                assert q.returncode == 0, q.stdout + q.stderr
                for l in q.stdout.splitlines():
                    k, m, a, ns, cy = l.split('\t'); M[k] = m; C.setdefault((k, a, ev), []).append(float(cy)); ev == 'cycles' and C.setdefault((k, a, 'ns'), []).append(float(ns))
        print('\n%s  %s' % (i, pat.decode('latin-1')[:90]))
        for k in M:
            for a in arms:
                y = sorted(C[k, a, 'cycles']); print('  %s m%-5s %-4s cycles %9.1f (%9.1f..%9.1f)  ns %8.1f | instr %9.1f  jumps %8.1f  wrong %7.2f' % (k, M[k], a, st.median(y), y[0], y[-1], *(st.median(C[k, a, e]) for e in ('ns', 'instr', 'jumps', 'wrong'))))
                if LAY > 5: print('       cycles/wrong by placement: ' + ' '.join('%.0f/%.0f' % x for x in sorted(zip(C[k, a, 'cycles'], C[k, a, 'wrong']))))
        sys.stdout.flush()
if __name__ == '__main__': main()
