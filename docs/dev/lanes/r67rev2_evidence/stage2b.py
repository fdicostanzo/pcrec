"""r67rev2 prototype census, stage 2 (THROWAWAY; walk_loop.md rev 2 §5, §6). Over census2's rows (a.c = main's default,
r.c = the R-67 rev 2 text made from it by text):
  NULL  every row WITHOUT a rewritten site (tables, five compares, no walk): r.c byte-identical to a.c
  TOK   clang -E -P (arm64 and -target x86_64) of a.c and r.c: the same C tokens; gcc-16 -E -P: tokens differ
  MC    objdump -d, addresses and branch-target offsets cut: clang arm64 O2/O3, clang x86 O2/O3 (equal expected),
        gcc-16 O2/O3 (moved expected: the movers, listed in movers.tsv)
  WARN  gcc-16 -O2 -Wall -Wextra -Wshadow over r.c
  ANS   find-all on the TWO-SIDED GUARD-PAGE driver (gdriver.c, the r425 critic's): modes end (last byte against a
        PROT_NONE page), start (first byte after one), poison 0/65/97/255 (bytes past N set). Subjects: 404 made (r67
        stage 2's) + PLANTED: matches generated from the pattern (sre_parse walk) and near misses (one byte changed),
        at offset 0, mid and flush at N. Five arms: gccD (today's text under gcc = the deny), gccR (one loop),
        clangR (today's loop by #else), clangRf (the condition line edited to `#if 1`: one loop under clang), gccRf (edited
        to `#if 0`: today's loop under gcc). Floor: gccD finds >= 1 match over the subjects (a row under it is listed: a vacuous witness).
  PLANT the answer legs CAN fail: p92 = the gcc arm's limit one byte too far (S5992); p93 = the stop read at P[0] in
        place of P[d] (S5993, d != 0 rows); p94 = one member bit cleared in a bit-test stop's mask (S5994's answer
        half, BT rows). A plant is CAUGHT at a row when some mode faults or differs from gccD.
python3 -I stage2b.py POPDIR [every] [ids..]"""
import os, re, sys, json, subprocess, random, struct, shutil
import sre_parse, sre_constants as K
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
KIT = os.path.dirname(os.path.abspath(__file__))
DIR = sys.argv[1]; EVERY = int(sys.argv[2]) if len(sys.argv) > 2 else 1
X86 = ['/usr/bin/clang', '-target', 'x86_64-apple-macos']
ARM = ['/usr/bin/clang']
GCC = ['gcc-16']
TOKRE = re.compile(r'[A-Za-z_]\w*|0[xX][0-9a-fA-F]+[uUlL]*|\d+[uUlL]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|->|\+\+|--|<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|\S')
MODES = [['end'], ['start'], ['poison', '0'], ['poison', '65'], ['poison', '97'], ['poison', '255']]
BASE = list(b'abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ .,;:!?-_()[]{}<>=+*/\\\'"@#$%^&|~`\n\t')
PROSE = b'The quick brown fox, 1234 jumps over the lazy dog: 2024-12-30 at 10:45; see http://x.org/a?b=c. '


def sh(a, cwd, t=120):
    r = subprocess.run(a, cwd=cwd, capture_output=True, timeout=t)
    return r.returncode, r.stdout.decode('latin-1'), r.stderr.decode('latin-1')


def toks(cc, f, d, extra=()):
    rc, o, e = sh(cc + list(extra) + ['-E', '-P', f], d)
    return TOKRE.findall(o) if rc == 0 else None


def dis(cc, f, d, lv, tag):
    o = '%s/%s.o' % (d, tag)
    rc, _, e = sh(cc + ['-O%d' % lv, '-w', '-c', '-o', o, f], d)
    if rc: return None
    rc, out, _ = sh(['objdump', '-d', '--no-show-raw-insn', o], d)
    L = []
    for l in out.splitlines()[2:]:
        l = re.sub(r'^\s*[0-9a-f]+:\s*', '', l)
        l = re.sub(r'0x[0-9a-f]+ <([^>+]+)(\+0x[0-9a-f]+)?>', r'<\1>', l)
        L.append(l)
    return '\n'.join(L)


def members(items, R):
    neg = False; s = set()
    for op, av in items:
        if op == K.NEGATE: neg = True
        elif op == K.LITERAL: s.add(av)
        elif op == K.RANGE: s.update(range(av[0], av[1] + 1))
        elif op == K.CATEGORY:
            n = str(av)
            f = (lambda c: chr(c).isdigit() and c < 128) if 'DIGIT' in n else (lambda c: chr(c) in ' \t\n\r\f\v') if 'SPACE' in n else (lambda c: c < 128 and (chr(c).isalnum() or c == 95))
            v = {c for c in range(256) if f(c)}
            s.update(set(range(256)) - v if 'NOT' in n else v)
        else: raise ValueError(op)
    if neg: s = set(range(256)) - s
    return sorted(s)


def gen(nodes, R, depth=0):
    out = []
    for op, av in nodes:
        if op == K.LITERAL: out.append(av)
        elif op == K.NOT_LITERAL: out.append(R.choice([c for c in BASE if c != av]))
        elif op == K.ANY: out.append(R.choice([c for c in BASE if c != 10]))
        elif op == K.IN:
            m = members(av, R)
            if not m: raise ValueError('empty')
            out.append(R.choice(m))
        elif op in (K.MAX_REPEAT, K.MIN_REPEAT):
            lo, hi, sub = av
            hi = lo + 3 if hi == K.MAXREPEAT else min(hi, lo + 3)
            for _ in range(R.randint(lo, hi)): out += gen(sub, R, depth + 1)
        elif op == K.SUBPATTERN: out += gen(av[-1], R, depth + 1)
        elif op == K.BRANCH: out += gen(R.choice(av[1]), R, depth + 1)
        elif op in (K.AT, K.ASSERT, K.ASSERT_NOT): pass
        elif op == K.CATEGORY: out.append(R.choice(members([(op, av)], R)))
        else: raise ValueError(op)
    if len(out) > 4000: raise ValueError('long')
    return out


def planted(pat, seed, utf8=False):
    """matches made from the pattern and near misses, at offset 0, mid and flush at N; [] if the pattern is not sre's"""
    R = random.Random(seed)
    try:
        tree = sre_parse.parse(pat.decode('latin-1'))
        ms = [bytes(gen(list(tree), R)) for _ in range(8)]
    except Exception:
        if not utf8: return [], 'nogen'
        # a UTF-8 row sre cannot read (\p{Block=..}, wide ranges): every two-byte character U+0080..U+07FF, then
        # a sample of them planted in prose
        allc = b''.join(chr(c).encode('utf-8') for c in range(0x80, 0x800))
        ms = [chr(R.randrange(0x80, 0x800)).encode('utf-8') for _ in range(8)]
        S = [allc, PROSE + allc + PROSE]
        for m in ms: S += [m, PROSE + m, m + PROSE, PROSE + m + PROSE]
        return S, 'utf8'
    S = []
    for m in ms:
        k = R.randint(1, 60)
        for x in (m, PROSE[:k] + m, m + PROSE[:k], PROSE + m + PROSE[:k], PROSE * 30 + m):
            S.append(x)
            if m:
                y = bytearray(x); j = x.index(m) + R.randrange(len(m)); y[j] = R.choice(BASE); S.append(bytes(y))
    return S, 'gen'


def subjects(pat, seed, path, utf8=False):
    R = random.Random(seed)
    al = sorted(set(c for c in pat if 32 <= c < 127)) or [97]
    S = [b'', PROSE, PROSE * 20]
    for i in range(400):
        n = R.choice([1, 2, 3, 5, 8, 13, 21, 40, 80, 200]) if i < 380 else R.randint(1000, 4096)
        mix = R.random()
        S.append(bytes(R.choice(al) if R.random() < mix else R.choice(BASE) for _ in range(n)))
    S.append(bytes(range(256)))
    P, how = planted(pat, seed, utf8)
    global FIRST
    FIRST = P[0] if P else b''
    with open(path, 'wb') as f:
        for s in S + P: f.write(struct.pack('<I', len(s)) + s)
    return how, len(P), FIRST


def plants(t, meta, first=b''):
    """(name, text) plants of r.c's gcc arm"""
    out = []
    p, n = re.subn(r'(, \*(\w+_l) = )([^;]*);', r'\1\3 + 1;', t)
    if n: out.append(('p92', p))
    if any(s.get('d') for s in meta['sites'] if s.get('block')):
        p, n = re.subn(r'(\w+_p)\[(\d+)\]', r'\1[0]', t)
        if n: out.append(('p93', p))
    m = re.search(r'(!?)\(\(0x([0-9a-f]+)ull >> \(\(unsigned\)\((?:\*\w+_p|\w+_p\[(\d+)\]) - (\d+)\)', t)
    if m:
        v = int(m[2], 16); dd = int(m[3] or 0); lo = int(m[4])
        k = first[dd] - lo if len(first) > dd and 0 <= first[dd] - lo < 64 else None
        if k is not None and not (v >> k) & 1: k = None   # aim at a MEMBER's bit only (r67rev2 run 2: c0312 aimed at a non-member)
        b = (1 << k) if k is not None else (v & -v)     # the first planted match's stop byte, else the least member
        out.append(('p94', t.replace(m[0], m[0].replace('0x%sull' % m[2], '0x%xull' % (v ^ b)), 1)))
    return out


def run(d, cc, f, ex, tag):
    rc, _, e = sh(cc + ['-O2', '-w'] + ex + ['-o', 'g_' + tag, 'gdriver.c', f], d)
    if rc: return {'*': 'NOBUILD ' + e[:120]}
    res = {}
    for m in MODES:
        rc, o, e = sh(['timeout', '60', './g_' + tag, 'subj.bin'] + m, d, 90)
        res[' '.join(m)] = o.strip() if rc == 0 else 'RC%d' % rc
    return res


def row(x):
    i = x['id']; d = os.path.join(DIR, i); r = dict(id=i)
    a = open(d + '/a.c', 'rb').read(); b = open(d + '/r.c', 'rb').read()
    if not x.get('rewritten'):
        r['null'] = 'identical' if a == b else 'DIFF'
        return r
    for cc, nm in ((ARM, 'arm'), (X86, 'x86')):
        A, B = toks(cc, 'a.c', d), toks(cc, 'r.c', d)
        r['tok_' + nm] = 'na' if A is None or B is None else ('eq' if A == B else 'DIFF')
    A, B = toks(GCC, 'a.c', d), toks(GCC, 'r.c', d)
    r['tok_gcc'] = 'na' if A is None or B is None else ('eq' if A == B else 'diff')
    for cc, nm in ((ARM, 'arm'), (X86, 'x86'), (GCC, 'gcc')):
        for lv in (2, 3):
            A, B = dis(cc, 'a.c', d, lv, 'A_%s%d' % (nm, lv)), dis(cc, 'r.c', d, lv, 'R_%s%d' % (nm, lv))
            r['mc_%s%d' % (nm, lv)] = 'na' if A is None or B is None else ('eq' if A == B else 'moved')
    rc, _, e = sh(GCC + ['-O2', '-Wall', '-Wextra', '-Wshadow', '-c', '-o', 'W.o', 'r.c'], d)
    rc0, _, e0 = sh(GCC + ['-O2', '-Wall', '-Wextra', '-Wshadow', '-c', '-o', 'W0.o', 'a.c'], d)
    k = lambda e: sorted(set(re.findall(r'\[(-W[\w-]+)\]', e)))
    r['warn_r'] = k(e); r['warn_a'] = k(e0)
    pat = re.search(rb'Pattern: (.*?) \*/', a.split(b'\n', 1)[0])
    r['gen'], r['planted'], first = subjects(pat[1] if pat else b'x', i, d + '/subj.bin', '-e utf8' in x.get('args', ''))
    shutil.copy(KIT + '/gdriver.c', d + '/gdriver.c')
    # the forced arms by the TEXT EDIT of R-67's own condition line (LOOP-11: it touches no other #if), not by -U
    cond = '#if defined(__GNUC__) && !defined(__clang__)\n'
    bt = b.decode('latin-1')
    open(d + '/r_if1.c', 'w', encoding='latin-1').write(bt.replace(cond, '#if 1\n'))
    open(d + '/r_if0.c', 'w', encoding='latin-1').write(bt.replace(cond, '#if 0\n'))
    r['if_edits'] = bt.count(cond)
    arms = {'gccD': (GCC, 'a.c', []), 'gccR': (GCC, 'r.c', []), 'clangR': (ARM, 'r.c', []),
            'clangRf': (ARM, 'r_if1.c', []), 'gccRf': (GCC, 'r_if0.c', [])}
    ans = {k2: run(d, cc, f, ex, k2) for k2, (cc, f, ex) in arms.items()}
    r['ans'] = ans
    ref = ans['gccD']
    r['ans_eq'] = all(v == ref for v in ans.values()) and not any(str(v).startswith(('NOBUILD', 'RC')) for v in ref.values())
    r['matches'] = int(ref['end'].split()[0]) if ref.get('end', '')[:1].isdigit() else -1
    pl = {}
    for nm, txt in plants(b.decode('latin-1'), x, first):
        open(d + '/' + nm + '.c', 'w', encoding='latin-1').write(txt)
        res = run(d, GCC, nm + '.c', [], nm)
        pl[nm] = sorted(m for m in res if res[m] != ref.get(m))
    r['plants'] = pl
    r['forced_check'] = (len(re.findall(r'_l; ', sh(ARM + ['-E', '-P', 'r_if1.c'], d)[1])) > 0,
                         len(re.findall(r'_l; ', sh(GCC + ['-E', '-P', 'r_if0.c'], d)[1])) == 0)
    return r


if __name__ == '__main__':
    S1 = json.load(open(DIR + '/stage1.json'))
    rows = [x for x in S1 if x.get('state') == 'ok']
    if len(sys.argv) > 3: rows = [x for x in rows if x['id'] in sys.argv[3:]]
    rows = rows[::EVERY]
    meta = {x['id']: x for x in rows}
    with ThreadPoolExecutor(8) as P: R = list(P.map(row, rows))
    json.dump(R, open(DIR + '/stage2b_%d.json' % EVERY, 'w'), indent=0)
    nul = [r for r in R if 'null' in r]; C = [r for r in R if 'null' not in r]
    print('rows', len(R), '| not rewritten', len(nul), dict(Counter(r['null'] for r in nul)), '| compared', len(C))
    for k in ('tok_arm', 'tok_x86', 'tok_gcc', 'mc_arm2', 'mc_arm3', 'mc_x862', 'mc_x863', 'mc_gcc2', 'mc_gcc3'):
        print(k, dict(Counter(r[k] for r in C)))
    print('answers equal (5 arms x 6 guard modes)', sum(r['ans_eq'] for r in C), 'of', len(C))
    print('forced arms took the other loop', dict(Counter(r['forced_check'] for r in C)))
    print('warnings R', dict(Counter(w for r in C for w in r['warn_r'])), 'warnings D', dict(Counter(w for r in C for w in r['warn_a'])))
    print('planted subjects: generated at', sum(r['gen'] == 'gen' for r in C), 'rows; matches a row (gccD, end mode): 0 at',
          sum(r['matches'] == 0 for r in C), 'rows', sorted(r['id'] for r in C if r['matches'] == 0))
    for p in ('p92', 'p93', 'p94'):
        h = [r for r in C if p in r['plants']]
        print('plant %s: rows %d caught %d (by mode: %s); NOT caught at %s' % (
            p, len(h), sum(1 for r in h if r['plants'][p]), dict(Counter(m for r in h for m in r['plants'][p])),
            sorted(r['id'] for r in h if not r['plants'][p])[:40]))
    with open(DIR + '/movers.tsv', 'w') as f:
        f.write('id\tcmps\tclass\td\tw\tgcc_O2\tgcc_O3\tpattern\n')
        for r in C:
            s = [s for s in meta[r['id']]['sites'] if s.get('block')][0]
            f.write('%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' % (r['id'], s['cmps'], s['why'], s['d'], s['w'], r['mc_gcc2'], r['mc_gcc3'], meta[r['id']]['pattern']))
    for r in C:
        if not r['ans_eq'] or 'DIFF' in (r['tok_arm'], r['tok_x86']) or 'moved' in (r['mc_arm2'], r['mc_arm3'], r['mc_x862'], r['mc_x863']) \
                or r['mc_gcc2'] != 'moved' or r['mc_gcc3'] != 'moved':
            print('ATTN', r['id'], {k: v for k, v in r.items() if k not in ('ans',)}, r['ans'] if not r['ans_eq'] else '')
