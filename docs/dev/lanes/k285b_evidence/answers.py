"""answers.py BASE NEW OUTDIR FILE.jsonl..: the movers of sweep.py's files (NEW compiles, another text or BASE does not compile), both artifacts
built with gcc -O1 and asked the same subjects as libpcre2: every span, group 0 and the groups
(where libpcre2 gives up, a match or none from its DFA matcher). A text BASE gave up on and NEW answers is counted, not a difference.

Subjects are drawn from the pattern itself (most of them match), and from each one a byte
changed, a cut tail, a prefix, and texts of its alphabet. P processes (6). Prints a line per input that differs, a summary."""
import collections
import ctypes
import json
import os
import random
import re._parser as rp
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

B, N, D = sys.argv[1:4]
os.makedirs(D, exist_ok=True)
L = ctypes.CDLL('libpcre2-8.so.0')
V, SZ = ctypes.c_void_p, ctypes.c_size_t
L.pcre2_compile_8.restype = L.pcre2_match_data_create_from_pattern_8.restype = L.pcre2_match_context_create_8.restype = V
L.pcre2_match_data_create_from_pattern_8.argtypes = [V, V]
L.pcre2_match_context_create_8.argtypes = [V]
L.pcre2_set_match_limit_8.argtypes = [V, ctypes.c_uint32]
L.pcre2_match_8.argtypes = [V, ctypes.c_char_p, SZ, SZ, ctypes.c_uint32, V, V]
L.pcre2_dfa_match_8.argtypes = [V, ctypes.c_char_p, SZ, SZ, ctypes.c_uint32, V, V, V, SZ]
WS = (ctypes.c_int * 1000000)()
L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(SZ)
L.pcre2_get_ovector_pointer_8.argtypes = [V]


def draw(R, t):
    out = []
    for op, a in t:
        op = str(op)
        if op == 'LITERAL':
            out.append(chr(a))
        elif op == 'NOT_LITERAL':
            out.append(R.choice([c for c in 'abcxyz0 ' if ord(c) != a]))
        elif op == 'IN':
            ok = [c for c in 'abcfoxyz059 _\t' if in_set(a, c)]
            out.append(R.choice(ok or ['a']))
        elif op == 'ANY':
            out.append(R.choice('ab c'))
        elif op == 'BRANCH':
            out.append(draw(R, R.choice(a[1])))
        elif op == 'SUBPATTERN':
            out.append(draw(R, a[3]))
        elif op == 'ATOMIC_GROUP':
            out.append(draw(R, a))
        elif op in ('MAX_REPEAT', 'MIN_REPEAT'):
            lo, hi, x = a
            for _ in range(R.randint(lo, min(int(hi), lo + 3))):
                out.append(draw(R, x))
    return ''.join(out)


def in_set(items, c):
    neg = hit = False
    for op, a in items:
        op = str(op)
        neg |= op == 'NEGATE'
        hit |= (op == 'LITERAL' and ord(c) == a) or (op == 'RANGE' and a[0] <= ord(c) <= a[1])
        if op == 'CATEGORY':
            k = str(a)
            v = c.isdigit() if 'DIGIT' in k else c.isspace() if 'SPACE' in k else (c.isalnum() or c == '_')
            hit |= v != ('NOT_' in k)
    return hit != neg


def subjects(p):
    R = random.Random(p)
    t = rp.parse(p)
    S = [b'', b'a', b'ab c', b'\n']
    for _ in range(3):
        s = draw(R, t).encode()
        S += [s, b'zz' + s, s[:-1], s + b'\n', s + b'zz']
        if s:
            i = R.randrange(len(s))
            S += [s[:i] + b'!' + s[i + 1:], s[:i] + s[i + 1:]]
    S += [bytes(R.choice(b'abc 0x') for _ in range(R.randint(1, 60))) for _ in range(4)]
    return S


def build(b, d, tag):
    c = '%s/%d_%s.c' % (D, d['n'], tag)
    subprocess.run([b, '-p', 'rx', '-o', c, '--features', 'all', *d['o'], '--pattern', d['p']], check=True,
                   capture_output=True, timeout=120)
    subprocess.run(['gcc', '-O1', '-w', '-shared', '-fPIC', '-o', c[:-1] + 'so', c], check=True, timeout=900)
    return ctypes.CDLL(c[:-1] + 'so')


def ask(lib, s, ncaps):
    caps = ((ctypes.c_ssize_t * 2) * ncaps)()
    rc = lib.rx_search(s, SZ(len(s)), SZ(0), caps)
    return rc, [tuple(x) for x in caps] if rc == 1 else None


def one(d):
    r = collections.Counter()
    bad = []
    try:
        libs = [build(B, d, 'b') if d['b'][0] == 'ok' else None, build(N, d, 'n')]
    except subprocess.SubprocessError as e:
        return d, r, ['BUILD ' + str(e)[-200:]]
    h = open('%s/%d_n.h' % (D, d['n'])).read()
    ncaps = int(h.split('#define RX_NCAPS ')[1].split()[0])
    opt = (8 if '-i' in d['o'] else 0) | (0x80000 if 'utf8' in d['o'] else 0)
    e, eo = ctypes.c_int(), SZ()
    pb = d['p'].encode()
    code = V(L.pcre2_compile_8(pb, SZ(len(pb)), ctypes.c_uint32(opt), ctypes.byref(e), ctypes.byref(eo), None))
    md = V(L.pcre2_match_data_create_from_pattern_8(code, None)) if code else None
    mc = V(L.pcre2_match_context_create_8(None))
    L.pcre2_set_match_limit_8(mc, 300000)
    quits = 0        # a search BASE gives up on takes it seconds
    for s in subjects(d['p']):
        new = ask(libs[1], s, ncaps)
        # once BASE has given up twice it is asked only where NEW gives up
        got = [ask(libs[0], s, ncaps) if libs[0] and (quits < 2 or new[0] < 0) else None, new]
        if got[0] is None:
            r['BASE not asked'] += 1
        elif got[0][0] < 0 <= got[1][0]:
            quits += 1
            r['BASE gave up, NEW answers'] += 1
        elif got[0] != got[1]:
            bad.append('BASE/NEW %r %s %s' % (s[:80], got[0][0], got[1][0]))
        if not code:
            r['no libpcre2 answer'] += 1
            continue
        rc = L.pcre2_match_8(code, s, len(s), 0, 0, md, mc)
        if got[1][0] < 0:
            r['NEW gives up'] += 1
            continue
        if rc < -1:      # its DFA matcher does not backtrack: a match or none, no groups
            rc = L.pcre2_dfa_match_8(code, s, len(s), 0, 0, md, None, WS, len(WS))
            r['asked of pcre2_dfa_match' if rc >= -1 else 'no libpcre2 answer'] += 1
            if rc >= -1 and (rc >= 0) != (got[1][0] == 1):
                bad.append('LIBPCRE2 DFA %r %d have %d' % (s[:80], rc, got[1][0]))
            continue
        ov = L.pcre2_get_ovector_pointer_8(md)
        n = 1 if '--no-captures' in d['o'] else ncaps
        want = [(-1, -1) if i >= rc or ov[2 * i] == 2 ** 64 - 1 else (ov[2 * i], ov[2 * i + 1]) for i in range(n)] if rc > 0 else None
        have = got[1][1][:n] if got[1][1] else None
        r['match' if want else 'no match'] += 1
        if want != have:
            bad.append('LIBPCRE2 %r want %s have %s' % (s[:80], want and want[0], have and have[0]))
    return d, r, bad


if __name__ == '__main__':
    M = []
    for fn in sys.argv[4:]:
        for l in open(fn):
            d = json.loads(l)
            if d['s'][0] == 'ok' and d['b'] != d['s']:
                M.append(dict(d, n=len(M)))
    C, nbad, noneither = collections.Counter(), 0, 0
    with ProcessPoolExecutor(int(os.environ.get('P', '6'))) as ex:
        for d, r, bad in ex.map(one, M):
            C += r
            noneither += not (r['match'] and r['no match'])
            if bad:
                nbad += 1
                print('DIFFERS', d['i'], d['o'], d['p'][:90], len(bad), bad[0], flush=True)
    print('ANSWERS DONE: %d movers, %d differ, %d without both a match and a no-match; subjects %s' % (len(M), nbad, noneither, dict(C)))
