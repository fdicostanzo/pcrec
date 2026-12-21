#!/usr/bin/env python3
"""machines.py PCREC OUTDIR -- build the ordinary machines of the study as binary table files.

Two sources, named in OUTDIR/machines.tsv column `src`:
  pcrec   -- the table is READ OUT of the C that pcrec emits (forward or anchored machine, -fno-scan-edge)
  product -- pcrec has no `&` and refuses these as stacked lookaheads, so the table is the minimal product of
             operand tables (JSONL: operands read out of pcrec; the value filters: small tables written here),
             whole-match ("W") or searched, leftmost ("S").
File format (little endian): u32 magic 0x44464131, n, ncls, start; u8 map[256]; i32 T[n*ncls] (-1 dead); u8 acc[n].
Also writes subjects: OUTDIR/<family>.<kind>.<seed>.sub = u32 nlines, u32 len[nlines], bytes.
"""
import json, os, random, re, struct, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np

PCREC, OUT = sys.argv[1], sys.argv[2]
MAGIC = 0x44464131
DEADSET = ()

def compile_c(name, pat, extra=()):
    c = f'{OUT}/{name}.c'
    t = time.time()
    r = subprocess.run([PCREC, '-p', 'rx', '--no-captures', '--features', 'all', '--engine=dfa', '-fno-scan-edge',
                        '--max-emit-bytes=200000000', '--warn-emit-bytes=0', *extra, '-o', c, '--pattern', pat],
                       capture_output=True, text=True, timeout=300)
    if r.returncode: raise RuntimeError(name + ': ' + r.stderr[:200])
    return c, time.time() - t

def read_tables(cfile, which):
    """(n, ncls, map, T, acc) of machine `which` (forward|anchored) in an emitted artifact."""
    src = open(cfile).read()
    def arr(sym):
        m = re.search(r'static const (?:unsigned char|unsigned short|short) rx_%s_%s\[(\d+)\] = \{(.*?)\};' % (which, sym), src, re.S)
        body = re.sub(r'/\*.*?\*/|//[^\n]*', '', m.group(2), flags=re.S)
        a = np.array([int(x) for x in body.replace('\n', ' ').split(',') if x.strip()], dtype=np.int64)
        assert len(a) == int(m.group(1)), (sym, len(a), m.group(1))
        return a
    cmap, nxt, acc = arr('byte_class'), arr('next_state'), arr('is_accepting')
    ncls = int(cmap.max()) + 1
    assert len(nxt) % ncls == 0
    n = len(nxt) // ncls
    if len(acc) == n and ncls > 1:                       # indexed
        T = nxt
    else:                                                # premultiplied: 65535 dead
        assert len(acc) == len(nxt)
        T = np.where(nxt == 65535, -1, nxt // ncls); assert ((nxt == 65535) | (nxt % ncls == 0)).all()
        acc = acc[::ncls]
    assert T.max() < n and T.min() >= -1
    return n, ncls, cmap.astype(np.uint8), T.reshape(n, ncls).astype(np.int32), acc.astype(np.uint8)

def minimize(T, acc):
    """Hash refinement on complete-with-dead(-1) tables; also merges states that cannot accept into dead."""
    n, k = T.shape
    live = acc.astype(bool).copy()
    while True:
        nxt = live | np.where(T >= 0, live[T], False).any(axis=1)
        if (nxt == live).all(): break
        live = nxt
    T = np.where((T >= 0) & live[T], T, -1)
    part = np.where(live, acc.astype(np.int64) + 1, 0); nb = len(np.unique(part))
    while True:
        sig = np.concatenate([part[:, None], np.where(T >= 0, part[T], 0)], axis=1)
        _, new = np.unique(sig, axis=0, return_inverse=True)
        new = new.reshape(-1); c = len(np.unique(new))
        part = new
        if c == nb: break
        nb = c
    return T, part, live

def finish(T, acc, start, cmap):
    """minimal machine, breadth-first numbered from the start (as pcrec's own numbering starts at 0), classes merged"""
    T, part, live = minimize(T, acc)
    rep = {}
    for q in range(len(part)):
        rep.setdefault(int(part[q]), q)
    order, num = [start], {int(part[start]): 0}
    rows, i = [], 0
    while i < len(order):
        row = T[order[i]]; i += 1; r = []
        for t in row:
            t = int(t)
            if t < 0: r.append(-1); continue
            b = int(part[t])
            if b not in num: num[b] = len(order); order.append(t)
            r.append(num[b])
        rows.append(r)
    R = np.array(rows, dtype=np.int32); A = np.array([acc[q] for q in order], dtype=np.uint8)
    # renumber classes by byte order, merged where every state agrees
    _, inv = np.unique(R, axis=1, return_inverse=True); inv = inv.reshape(-1)
    ids, cols, m2 = {}, [], np.zeros(256, np.uint8)
    for b in range(256):
        g = int(inv[cmap[b]])
        if g not in ids: ids[g] = len(ids); cols.append(int(cmap[b]))
        m2[b] = ids[g]
    return len(R), len(cols), m2, R[:, cols], A

def product(ms, pol=None):
    """reachable product of whole-match machines (n,ncls,map,T,acc[,start=0]); pol[i]=False complements operand i"""
    pol = pol or [True] * len(ms)
    keys, cmap, reps = {}, np.zeros(256, np.int64), []
    for b in range(256):
        k = tuple(int(m[2][b]) for m in ms)
        if k not in keys: keys[k] = len(reps); reps.append(k)
        cmap[b] = keys[k]
    Ts = [m[3].tolist() for m in ms]
    start = (0,) * len(ms); ids = {start: 0}; order = [start]; rows = []; acc = []
    i = 0
    while i < len(order):
        s = order[i]; i += 1
        acc.append(all((q >= 0 and bool(ms[j][4][q])) == pol[j] for j, q in enumerate(s)))
        r = []
        for k in reps:
            t = tuple(Ts[j][q][k[j]] if q >= 0 else -1 for j, q in enumerate(s))
            if any(q < 0 and pol[j] for j, q in enumerate(t)): r.append(-1); continue
            if t not in ids: ids[t] = len(order); order.append(t)
            r.append(ids[t])
        rows.append(r)
        if len(order) * len(reps) > 40_000_000: raise RuntimeError('product too large')
    return finish(np.array(rows, dtype=np.int32), np.array(acc, dtype=np.uint8), 0, cmap)

def searched(m, cap=1_500_000):
    """leftmost search machine: ordered live starts, those behind an accepting one cut (last accept = match end)"""
    n, ncls, cmap, T, acc = m
    TT, A = T.tolist(), acc.tolist()
    def norm(l, matched):
        out = []; seen = set()
        for q in l:
            if q < 0 or q in seen: continue
            seen.add(q); out.append(q)
            if A[q]: return tuple(out), True, True
        return tuple(out), matched, False
    s0 = norm([0], False); ids = {s0: 0}; order = [s0]; rows = []; ac = []
    i = 0
    while i < len(order):
        l, mt, a = order[i]; i += 1; ac.append(a); r = []
        for c in range(ncls):
            nx = [TT[q][c] for q in l] + ([] if mt else [0])
            t = norm(nx, mt)
            if not t[0]: r.append(-1); continue
            if t not in ids: ids[t] = len(order); order.append(t)
            r.append(ids[t])
        rows.append(r)
        if len(order) > cap: raise RuntimeError('searched: over %d built states' % cap)
    built = len(order)
    f = finish(np.array(rows, dtype=np.int32), np.array(ac, dtype=np.uint8), 0, cmap)
    return f, built

def write(name, m):
    n, k, cmap, T, acc = m
    with open(f'{OUT}/{name}.dfa', 'wb') as f:
        f.write(struct.pack('<4I', MAGIC, n, k, 0)); f.write(bytes(cmap.astype(np.uint8)))
        f.write(np.ascontiguousarray(T).astype('<i4').tobytes()); f.write(acc.astype(np.uint8).tobytes())

# ---- the patterns ---------------------------------------------------------------------------------------------
ws = r'[ \t]*'; st = r'"(?:[^"\\\n]|\\.)*"'
MA = f'{ws}{st}{ws}:{ws}(?:{st}|-?\\d+(?:\\.\\d+)?|(?:true|false|null)){ws}'
def jrow(k, V): return r'\{' + f'(?:{MA},)*{ws}"{k}"{ws}:{ws}{V}{ws}(?:,{MA})*' + r'\}'
# the eight rows of docs/dev/lanes/predfind1_evidence/lockstep.py
JROWS = [jrow(*x) for x in [('ts', r'"2024-0[1-3]-(?:0[1-9]|[12]\d|3[01])"'), ('level', '"error"'),
    ('msg', r'"(?:[^"\\\n]|\\.)*timeout(?:[^"\\\n]|\\.)*"'), ('host', r'"web\d"'), ('code', r'5\d\d'), ('user', st),
    ('svc', '"(?:auth|billing)"'), ('lat', r'[1-9]\d{2,}')]]

def wordlist(n, seed=7):
    rng = random.Random(seed); s = []; seen = set()
    while len(s) < n:
        w = ''.join(rng.choice('etaoinshrdlucmfwypvbgkqjxz') for _ in range(rng.randint(4, 9)))
        if w not in seen: seen.add(w); s.append(w)
    return s

def tiny(rows, acc, cmap): return len(rows), len(rows[0]), np.array(cmap, np.uint8), np.array(rows, np.int32), np.array(acc, np.uint8)
def cls_of(pred): return [1 if pred(b) else 0 for b in range(256)]
def run_of(pred, lo, hi): return tiny([[-1, i + 1 if i < hi else -1] for i in range(hi + 1)], [i >= lo for i in range(hi + 1)], cls_of(pred))
def has(pred): return tiny([[0, 1], [1, 1]], [0, 1], cls_of(pred))
def contains(w):
    al = sorted(set(w)); cm = [al.index(chr(b)) + 1 if chr(b) in al else 0 for b in range(256)]; L = len(w); rows = []
    for i in range(L + 1):
        r = []
        for c in range(len(al) + 1):
            if i == L: r.append(L); continue
            if c == 0: r.append(0); continue
            s = w[:i] + al[c - 1]
            while not w.startswith(s): s = s[1:]
            r.append(len(s))
        rows.append(r)
    return tiny(rows, [i == L for i in range(L + 1)], cm)
graph = lambda b: 33 <= b <= 126
RULES = [has(lambda b: 48 <= b <= 57), has(lambda b: 65 <= b <= 90), has(lambda b: 97 <= b <= 122), has(lambda b: b in b'!#$%&')]

def job(spec):
    name, fam, kind, a = spec; t = time.time()
    try:
        built = 0
        if kind == 'words':
            c, sec = compile_c(name, '(?:' + '|'.join(wordlist(a)) + ')'); m = read_tables(c, 'forward'); src = 'pcrec'
        elif kind == 'nth':
            c, sec = compile_c(name, '[ab]*a[ab]{%d}' % a); m = read_tables(c, 'forward'); src = 'pcrec'
        elif kind == 'row':
            c, sec = compile_c(name, JROWS[a - 1]); m = read_tables(c, 'anchored'); src = 'pcrec'
        elif kind == 'json':
            ms = []
            for i in range(a):
                c, _ = compile_c(f'{name}_op{i+1}', JROWS[i]); ms.append(read_tables(c, 'anchored'))
            m = product(ms); src = 'product'
        elif kind in ('pwW', 'pwS'):
            k, hi = a; m = product([run_of(graph, 8, hi)] + RULES[:k]); src = 'product'
            if kind == 'pwS': m, built = searched(m)
        elif kind in ('logW', 'logS'):
            m = product([run_of(lambda b: b != 10, 1, a), contains('error'), contains('debug')], [True, True, False]); src = 'product'
            if kind == 'logS': m, built = searched(m)
        write(name, m)
        return [name, fam, src, m[0], m[1], m[0] * m[1], int(m[4].sum()), built, '%.2f' % (time.time() - t)]
    except Exception as e:
        return [name, fam, 'FAILED', 0, 0, 0, 0, 0, repr(e)[:160]]

SPECS = [(f'words{n}', 'words', 'words', n) for n in (12, 25, 50, 100, 200, 400, 800, 1200, 3000)]
SPECS += [(f'nth{n}', 'nth', 'nth', n) for n in (5, 6, 7, 8, 9, 10, 11, 12, 13)]
SPECS += [(f'row{k}', 'row', 'row', k) for k in range(1, 9)]
SPECS += [(f'json{k}', 'json', 'json', k) for k in range(1, 9)]
SPECS += [(f'pwW{hi}', 'pwW', 'pwW', (4, hi)) for hi in (20, 40, 80)]
SPECS += [(f'pwS{k}_{hi}', 'pwS', 'pwS', (k, hi)) for k, hi in ((1, 20), (2, 20), (3, 20), (4, 20), (3, 30), (3, 40), (3, 60), (3, 70))]
SPECS += [(f'logW{hi}', 'logW', 'logW', hi) for hi in (20, 80)] + [(f'logS{hi}', 'logS', 'logS', hi) for hi in (10, 20, 40, 80)]

# ---- subjects ---------------------------------------------------------------------------------------------------
def jline(rng, good, dup):
    g = lambda: rng.random() < good
    f = [('ts', '"2024-%02d-%02d"' % ((rng.randint(1, 3) if g() else rng.randint(4, 12)), rng.randint(1, 28))),
         ('level', '"error"' if g() else '"%s"' % rng.choice(['warn', 'info', 'debug', 'Error'])),
         ('msg', '"%s"' % (rng.choice(['db timeout after 3s', 'timeout', 'upstream \\"timeout\\" (retry)', 'read timeout on /api/v1']) if g()
                           else rng.choice(['ok', 'slow query', 'time out', 'connection reset', 'timeou']))),
         ('host', '"web%d"' % rng.randint(0, 9) if g() else '"%s"' % rng.choice(['db1', 'web12', 'cache3'])),
         ('code', str(rng.choice([500, 502, 503, 599])) if g() else str(rng.choice([200, 404, 301, 5000]))),
         ('user', '"u%d"' % rng.randint(1, 999) if g() else rng.choice(['null', '42', 'true'])),
         ('svc', '"%s"' % (rng.choice(['auth', 'billing']) if g() else rng.choice(['search', 'Auth', 'bill']))),
         ('lat', str(rng.randint(100, 9999)) if g() else rng.choice(['7', '42', '099', '12.5']))]
    f = [x for x in f if rng.random() >= 0.04]
    for _ in range(dup): f.append((rng.choice(['levem', 'mst', 'cod', 'hosts', 'use', 'late', 'sv', 't']), '"%s"' % rng.choice(['x1', 'eu', 'a b'])))
    for e in ('req', 'region'):
        if rng.random() < .5: f.append((e, '"%s"' % rng.choice(['x1', 'eu-west', 'a b'])))
    rng.shuffle(f); sp = rng.choice(['', ' '])
    return ('{' + (',' + sp).join('"%s"%s:%s%s' % (k, sp, sp, v) for k, v in f) + '}').encode()

def subjects(fam, kind, seed, total):
    rng = random.Random(f'{fam}/{kind}/{seed}'); out = []; size = 0
    W = wordlist(3000)
    def one():
        if fam in ('json', 'row'):
            if kind == 'hot': return jline(random.Random(5), 1, 0)          # one line, repeated
            return jline(rng, .78, 0) if kind == 'typical' else jline(rng, .5, 6)
        if fam == 'words':
            if kind == 'hot': return bytes(rng.choice(b'0123456789 .,:') for _ in range(4000))
            if kind == 'typical': return ' '.join(rng.choice(W) if rng.random() < .2 else ''.join(rng.choice('etaoinshrdlucmfwypvbgkqjxz') for _ in range(rng.randint(2, 9))) for _ in range(600)).encode()
            return ''.join((lambda w: w[:-1] if rng.random() < .9 else w)(rng.choice(W)) for _ in range(600)).encode()
        if fam == 'nth':
            if kind == 'hot': return b'b' * 4000
            if kind == 'typical': return bytes(rng.choice(b'abcdefghij') for _ in range(4000))
            return bytes(rng.choice(b'ab') for _ in range(4000))
        if fam.startswith('pw'):
            if kind == 'hot': return bytes(rng.choice(b'abcdefgh') for _ in range(12)) if fam == 'pwW' else bytes(rng.choice(b'abcdefgh') for _ in range(4000))
            if kind == 'typical':
                w = lambda: rng.choice(W) + rng.choice(['', '1', '2024', '!', '#7']); w1 = lambda: (w().capitalize() if rng.random() < .4 else w()) + rng.choice(['', w()])
                return w1().encode() if fam == 'pwW' else ' '.join(w1() for _ in range(250)).encode()
            n = rng.randint(8, 80) if fam == 'pwW' else 4000
            return bytes(rng.choice(b'abcdefghijklmnopqrstuvwxyz' * 6 + b'ABCDEFG' + b'0123' + b'!#(') for _ in range(n))
        if kind == 'hot': return b'x' * (60 if fam == 'logW' else 4000)
        if kind == 'typical':
            l = lambda: ' '.join(rng.choice(W + ['error', 'debug'] * 150) for _ in range(8))
            if fam == 'logW' and rng.random() < .5: return ' '.join(rng.sample([rng.choice(W), 'error'], 2)).encode()
            return l().encode() if fam == 'logW' else '\n'.join(l() for _ in range(70)).encode()
        n = 70 if fam == 'logW' else 4000
        s = ''
        while len(s) < n: s += rng.choice(['error', 'erro', 'err', 'debug', 'debu', 'de', 'x', 'ee', 'd'])
        return s.encode()
    while size < total:
        l = one(); out.append(l); size += len(l)
    with open(f'{OUT}/{fam}.{kind}.{seed}.sub', 'wb') as f:
        f.write(struct.pack('<I', len(out))); f.write(np.array([len(x) for x in out], dtype='<u4').tobytes()); f.write(b''.join(out))

def subj_job(a): subjects(*a); return a

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    fams = sorted({s[1] for s in SPECS})
    with ProcessPoolExecutor(4) as ex:
        r = list(ex.map(job, SPECS))
        list(ex.map(subj_job, [(f, k, sd, 1 << 20) for f in fams for k in ('hot', 'typical', 'adversarial') for sd in ('test', 'train')]))
    with open(f'{OUT}/machines.tsv', 'w') as f:
        print('name\tfamily\tsrc\tstates\tclasses\tcells\taccepting\tbuilt\tseconds', file=f)
        for x in r: print(*x, sep='\t', file=f)
    print(open(f'{OUT}/machines.tsv').read())
    sys.exit(any(x[2] == 'FAILED' for x in r))
