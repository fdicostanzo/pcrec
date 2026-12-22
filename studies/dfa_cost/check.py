#!/usr/bin/env python3
"""check.py WALK PCREC MDIR -- the prototypes' answers against the emitted matchers and against a definition.
 1 words, nth: every find of the emitted rx_search = the reference walk of the table read out of it (all subjects).
 2 json: a line holds in the product <=> every one of the k emitted row matchers takes the whole line.
 3 pw, log (no emitted matcher exists): the leftmost-longest span by brute force from the definition, on a sample.
 4 every form x order = the reference walk (`walk check`), all machines, all subjects.
 5 plants: one wrong cell must be caught by 4, on every machine it is tried on; a wrong operand by 2; a wrong rule by 3.
"""
import csv, os, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
WALK, PCREC, M = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in csv.DictReader(open(f'{M}/machines.tsv'), delimiter='\t') if r['src'] != 'FAILED']
KINDS = ('hot', 'typical', 'adversarial'); fails = []
def run(*a, env=None): return subprocess.run(a, capture_output=True, text=True, env={**os.environ, **(env or {})})
def sub(f): 
    b = open(f, 'rb').read(); n, = struct.unpack_from('<I', b); L = struct.unpack_from('<%dI' % n, b, 4); o = 4 + 4 * n; out = []
    for x in L: out.append(b[o:o + x]); o += x
    return out
def exe(c, name, *d):
    r = run('gcc', '-O2', '-w', f'-I{M}', '-I' + os.path.join(HERE, '../../lib'), f'-DART="{c}"', *d, '-o', f'{M}/{name}.exe', f'{HERE}/emitcheck.c')
    if r.returncode: raise SystemExit(r.stderr[:800])
    return f'{M}/{name}.exe'
def emitted(r):
    n = r['name']; e = exe(f'{M}/{n}.c', n); c = 0; bad = 0
    for k in KINDS:
        s = f'{M}/{r["family"]}.{k}.test.sub'; a = run(e, s).stdout.splitlines(); b = run(WALK, 'answers', f'{M}/{n}.dfa', s).stdout.splitlines()
        b = [x for x in b]; A = {tuple(x.split()[:2]): x.split()[2] for x in a}; B = {tuple(x.split()[:2]): x.split()[2] for x in b}
        both = A.keys() & B.keys(); bad += sum(A[q] != B[q] for q in both) + sum(A[q] != '-1' for q in A.keys() - B.keys()) + sum(B[q] != '-1' for q in B.keys() - A.keys()); c += len(both)
    return f'EMITTED {n}: {c} answers, {bad} differ', bad
rowans = {}
def rowjob(i):
    e = exe(f'{M}/row{i}.c', f'row{i}', '-DWHOLE'); return i, {k: [int(x.split()[2]) for x in run(e, f'{M}/json.{k}.test.sub').stdout.splitlines()] for k in KINDS}
def jsonjob(k, drop=0):
    bad = c = held = 0
    for kd in KINDS:
        ls = [len(x) for x in sub(f'{M}/json.{kd}.test.sub')]; b = [int(x.split()[2]) for x in run(WALK, 'answers', f'{M}/json{k}.dfa', f'{M}/json.{kd}.test.sub').stdout.splitlines()]
        for j, n in enumerate(ls):
            w = all(rowans[i][kd][j] == n for i in range(1, k + 1 - drop)); g = b[j] == n; c += 1; held += w; bad += w != g
    return f'JSON k={k}{" PLANT last operand dropped" if drop else ""}: {c} lines, {held} hold, {bad} differ', bad
def brute(r, plant=0):
    n = r['name']; f = r['family']; bad = c = hits = 0
    if f.startswith('pw'):
        k, hi = (4, int(n[3:])) if f == 'pwW' else map(int, n[3:].split('_')); lo = 8
        R = [lambda s: any(48 <= x <= 57 for x in s), lambda s: any(65 <= x <= 90 for x in s), lambda s: any(97 <= x <= 122 for x in s), lambda s: any(x in b'!#$%&' for x in s)][:k]
        if plant: R.pop(1)          # the upper-case rule
        ok = lambda s: lo <= len(s) <= hi and all(33 <= x <= 126 for x in s) and all(p(s) for p in R)
    else: hi = int(n[4:]); ok = lambda s: 1 <= len(s) <= hi and b'\n' not in s and b'error' in s and (plant or b'debug' not in s)
    for kd in KINDS:
        L = sub(f'{M}/{f}.{kd}.test.sub'); A = {}
        for x in run(WALK, 'answers', f'{M}/{n}.dfa', f'{M}/{f}.{kd}.test.sub').stdout.splitlines()[:3000]: a, s, e = map(int, x.split()); A.setdefault(a, []).append((s, e))
        for a, fs in A.items():
            if c > 1500 * (KINDS.index(kd) + 1): break
            for s, e in fs[:40]:
                l = L[a]; c += 1
                if f.endswith('W'): w = len(l) if ok(l) else -1; g = e if e == len(l) else -1
                else:
                    w = -1; g = e; st = s; stop = (e if e >= 0 else min(len(l), s + 400))
                    while st <= stop and w < 0:
                        for en in range(min(len(l), st + hi), st, -1):
                            if ok(l[st:en]): w = en; break
                        st += 1
                hits += w >= 0; bad += w != g
    return f'DEFINITION {n}{" PLANT one rule dropped" if plant else ""}: {c} attempts, {hits} hold, {bad} differ', bad
def forms(r, plant=False):
    o = []; bad = 0
    for k in KINDS:
        f = 'json' if r['family'] == 'row' else r['family']
        p = run(WALK, 'check', f'{M}/{r["name"]}.dfa', f'{M}/{f}.{k}.test.sub', f'{M}/{f}.typical.train.sub', env={'WALK_PLANT': '1'} if plant else None)
        l = [x for x in p.stdout.splitlines() if x.startswith('CHECK')]; o += l; bad += p.returncode != 0 or not l or 'forms=0\t' in l[0]
    return ('PLANT ' if plant else '') + r['name'] + ': ' + ' | '.join(' '.join(x.split('\t')[2:6]) for x in o), bad
with ThreadPoolExecutor(4) as ex:
    F = lambda *f: [r for r in rows if r['family'] in f]
    for t, b in ex.map(emitted, F('words', 'nth')): print(t); fails += [t] * bool(b)
    rowans.update(ex.map(rowjob, range(1, 9)))
    for t, b in ex.map(jsonjob, range(1, 9)): print(t); fails += [t] * bool(b)
    t, b = jsonjob(4, 1); print(t); fails += ['plant missed'] * (not b)
    P = F('pwW', 'pwS', 'logW', 'logS')
    for t, b in ex.map(brute, P): print(t); fails += [t] * bool(b)
    for r in (P[0], F('pwS')[2], F('logS')[1]): t, b = brute(r, 1); print(t); fails += ['plant missed'] * (not b)
    for t, b in ex.map(forms, rows): print('FORMS', t); fails += [t] * bool(b)
    for r in F('words')[3:5] + F('nth')[5:6] + F('json')[2:4] + F('pwS')[2:3]: t, b = forms(r, True); print('FORMS', t); fails += ['plant missed'] * (not b)
print('RESULT:', 'FAIL %d' % len(fails) if fails else 'PASS'); sys.exit(bool(fails))
