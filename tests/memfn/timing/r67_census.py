#!/usr/bin/env python3
"""tests/memfn/timing/r67_census.py -- R-67's CENSUS (docs/design/memfn/walk_loop.md rev 2 §5, §6, §2.5; unit U1).

Over a population (u2time_pop.tsv's columns id/args/pattern_esc; the 606 rows), per row, THREE artifacts:
  BASE  the BASE commit's pcrec (--base, built from the tree before R-67), its default
  OLD   the tip's pcrec with `--memfn=no-walk-loop` (the deny: today's text)
  NEW   the tip's pcrec, its default
each into its own directory under the SAME basename `a.c` (emit_sweep's `-o` trap: the name is in the text).
THE ANCHOR (the U2NOW lesson): OLD == BASE byte for byte, a.c and a.h, at every row. A row whose OLD differs is a STOP
  (the deny no longer restores today), never an exclusion. A refusal in one arm and not another is a STOP.
THE NULLS: a row whose NEW holds no `_WL(` must have NEW == OLD byte for byte; a NEW that moved there is a STOP.
COMPARED: NEW holds `_WL(`, OLD does not, the diff is the declared shape (wrap_shape_check.py wl_shape: no problem,
  else a STOP), and both build. Per compared row:
  TOKENS   `clang -E -P` of OLD and NEW, arm64 and `-target x86_64-apple-macos` (Linux: the host clang and
           `-target x86_64-linux-gnu`): the SAME C token stream, else a STOP. gcc's: listed (expected to differ).
  CODE     clang -O2 and -O3, both targets, objdump with addresses and branch-target offsets cut: equal, else a STOP;
           gcc -O2 and -O3: the MOVERS, listed in movers.tsv with id, band, class (chain or bit), d, w. A covered row
           that does NOT move on gcc is a FINDING (the hint or the loop lost).
  WARN     gcc -O2 -Wall -Wextra -Wshadow over NEW and OLD: the warning kinds, NEW's new ones a FINDING.
  FOLD     the static scan (§2.5, the r425 critic's flag): in the smallest backward loop holding a byte load, a
           FORWARD conditional branch whose target lies inside it; gcc -O2 and -O3 over NEW. A flagged row is a FINDING
           (U1's done-when: 0; on x86 main's box a STOP before part 1).
  ANSWERS  find-all on the two-sided GUARD-PAGE driver (r67_gdriver.c) at six modes (end, start, poison 0/65/97/255)
           over 404 made subjects and PLANTED ones (matches generated from the pattern by Python's sre parser, near
           misses one byte changed, at offset 0, mid and flush at N; UTF-8 plants for a `-e utf8` row sre cannot read),
           FIVE arms: gccD (OLD under gcc), gccN (NEW), clangN (NEW: today's loop through `#else`), clangF (NEW with
           R-67's own condition line edited to `#if 1`: the one loop under clang), gccF (edited to `#if 0`: today's
           loop under gcc). The forced arms are that TEXT EDIT, never `-U` (LOOP-11); the edit count is listed.
           All five equal gccD at every mode, else a STOP. FLOOR (K35, LOOP-8): gccD finds at least one match a row
           (`end` mode), else a STOP (a vacuous witness). Each forced arm must take the other loop (its preprocessed
           text holds the gcc arm's `_l; ` or not).
  PLANTS   (--plants) the answer leg CAN fail: p92 the gcc arm's limit one byte too far (S5992), p93 the stop read
           at P[0] in place of P[d] (S5993, d != 0 rows), p94 one member's bit cleared in a bit-test mask (S5994),
           each planted in NEW's TEXT; caught at a row when some mode faults or differs from gccD (the reach, listed).
THE FLOOR: --floor N, the compared rows (Mac: 365, the population's covered sites); fewer is a STOP.
SIZE (§7, a record): NEW minus OLD bytes over the compared rows (median, least, worst).

Independent control: OLD is the deny, itself proven equal to the BASE build's default; tokens are the
preprocessor's; the planted matches come from the PATTERN (sre), not from pcrec; the shape's literal is spelled in
wrap_shape_check.py from the design, not read off the kit.

Usage: r67_census.py --base BASEPCREC --pcrec PCREC --pop POP.tsv --out DIR [--floor N] [--every K] [--jobs N]
       [--plants] [--ids ID..] [--gcc gcc-16] [--clang clang]
The LAST line is `R67CENSUS PASS ...` or `R67CENSUS STOP ...`; exit 0 iff PASS. Opt-in, never run by make.
"""
import argparse
import json
import os
import random
import re
import shutil
import sre_constants as K
import sre_parse
import statistics
import struct
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import u2time_lib as L            # noqa: E402  (read_pop, unesc, args)
import wrap_shape_check as WS     # noqa: E402  (wl_shape: the declared shape)

GNUC_IF = '#if defined(__GNUC__) && !defined(__clang__)\n'
TOKRE = re.compile(r'[A-Za-z_]\w*|0[xX][0-9a-fA-F]+[uUlL]*|\d+[uUlL]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|->|\+\+|--'
                   r'|<<=|>>=|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^]=|\S')
MODES = [['end'], ['start'], ['poison', '0'], ['poison', '65'], ['poison', '97'], ['poison', '255']]
BASE = list(b'abcdefghijklmnopqrstuvwxyz0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ .,;:!?-_()[]{}<>=+*/\\\'"@#$%^&|~`\n\t')
PROSE = b'The quick brown fox, 1234 jumps over the lazy dog: 2024-12-30 at 10:45; see http://x.org/a?b=c. '
ARMBR = re.compile(r'^(b\.\w+|cbz|cbnz|tbz|tbnz)$')
X86BR = re.compile(r'^j(?!mp)\w+$')


def sh(a, cwd, t=180):
    try:
        r = subprocess.run(a, cwd=cwd, capture_output=True, timeout=t)
    except subprocess.TimeoutExpired:
        return 124, '', 'TIMEOUT'
    return r.returncode, r.stdout.decode('latin-1'), r.stderr.decode('latin-1')


def toks(cc, f, d):
    rc, o, _ = sh(cc + ['-E', '-P', f], d)
    return TOKRE.findall(o) if rc == 0 else None


def obj(cc, f, d, lv, tag):
    o = '%s/%s.o' % (d, tag)
    rc, _, _ = sh(cc + ['-O%d' % lv, '-w', '-c', '-o', o, f], d)
    return o if rc == 0 else None


def dis(o, d):
    if not o:
        return None
    rc, out, _ = sh(['objdump', '-d', '--no-show-raw-insn', o], d)
    lines = []
    for l in out.splitlines()[2:]:
        l = re.sub(r'^\s*[0-9a-f]+:\s*', '', l)
        l = re.sub(r'0x[0-9a-f]+ <([^>+]+)(\+0x[0-9a-f]+)?>', r'<\1>', l)
        l = re.sub(r'\b[0-9a-f]+ <([^>+]+)(\+0x[0-9a-f]+)?>', r'<\1>', l)
        lines.append(l)
    return '\n'.join(lines)


def fold(o, d, x86):
    """(instructions, forward branches) of the smallest backward loop holding a byte load; None: no such loop"""
    rc, out, _ = sh(['objdump', '-d', '--no-show-raw-insn', o], d)
    fn, ins = None, []
    for l in out.splitlines():
        m = re.match(r'^[0-9a-f]+ <(.*)>:$', l)
        if m:
            fn = m[1]
            continue
        m = re.match(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$', l)
        if m:
            ins.append((fn, int(m[1], 16), m[2], m[3]))
    br = X86BR if x86 else ARMBR
    isload = ((lambda op, arg: op.startswith(('movzb', 'movzx', 'movb', 'cmpb')) and '(' in arg) if x86 else
              (lambda op, arg: op in ('ldrb', 'ldurb')))
    best = None
    for (f, a, op, arg) in ins:
        if not (br.match(op) or (x86 and op == 'jmp')):
            continue
        t = re.search(r'(?:0x)?([0-9a-f]+) <', arg)
        if not t or int(t[1], 16) >= a:
            continue
        t = int(t[1], 16)
        rng = [x for x in ins if x[0] == f and t <= x[1] <= a]
        if not any(isload(x[2], x[3]) for x in rng):
            continue
        n = len([x for x in rng if x[2] != 'nop'])
        if best is None or n < best[0]:
            best = (n, rng, a)
    if not best:
        return None
    n, rng, back = best
    fwd = []
    for (f, a, op, arg) in rng:
        if br.match(op):
            t = re.search(r'(?:0x)?([0-9a-f]+) <', arg)
            if t and a < int(t[1], 16) <= back:
                fwd.append(op)
    return n, fwd


# ---- the planted subjects: matches made from the PATTERN by sre, never by pcrec ----
def members(items):
    neg, s = False, set()
    for op, av in items:
        if op == K.NEGATE:
            neg = True
        elif op == K.LITERAL:
            s.add(av)
        elif op == K.RANGE:
            s.update(range(av[0], av[1] + 1))
        elif op == K.CATEGORY:
            n = str(av)
            f = ((lambda c: chr(c).isdigit() and c < 128) if 'DIGIT' in n else
                 (lambda c: chr(c) in ' \t\n\r\f\v') if 'SPACE' in n else
                 (lambda c: c < 128 and (chr(c).isalnum() or c == 95)))
            v = {c for c in range(256) if f(c)}
            s.update(set(range(256)) - v if 'NOT' in n else v)
        else:
            raise ValueError(op)
    if neg:
        s = set(range(256)) - s
    return sorted(s)


def gen(nodes, R):
    out = []
    for op, av in nodes:
        if op == K.LITERAL:
            out.append(av)
        elif op == K.NOT_LITERAL:
            out.append(R.choice([c for c in BASE if c != av]))
        elif op == K.ANY:
            out.append(R.choice([c for c in BASE if c != 10]))
        elif op == K.IN:
            m = members(av)
            if not m:
                raise ValueError('empty')
            out.append(R.choice(m))
        elif op in (K.MAX_REPEAT, K.MIN_REPEAT):
            lo, hi, sub = av
            hi = lo + 3 if hi == K.MAXREPEAT else min(hi, lo + 3)
            for _ in range(R.randint(lo, hi)):
                out += gen(sub, R)
        elif op == K.SUBPATTERN:
            out += gen(av[-1], R)
        elif op == K.BRANCH:
            out += gen(R.choice(av[1]), R)
        elif op in (K.AT, K.ASSERT, K.ASSERT_NOT):
            pass
        elif op == K.CATEGORY:
            out.append(R.choice(members([(op, av)])))
        else:
            raise ValueError(op)
    if len(out) > 4000:
        raise ValueError('long')
    return out


def planted(pat, seed, utf8):
    """matches from the pattern and near misses, at offset 0, mid and flush at N: (subjects, how)"""
    R = random.Random(seed)
    try:
        tree = sre_parse.parse(pat.decode('latin-1'))
        ms = [bytes(gen(list(tree), R)) for _ in range(8)]
    except Exception:
        if not utf8:
            return [], 'nogen'
        allc = b''.join(chr(c).encode('utf-8') for c in range(0x80, 0x800))
        ms = [chr(R.randrange(0x80, 0x800)).encode('utf-8') for _ in range(8)]
        S = [allc, PROSE + allc + PROSE]
        for m in ms:
            S += [m, PROSE + m, m + PROSE, PROSE + m + PROSE]
        return S, 'utf8'
    S = []
    for m in ms:
        k = R.randint(1, 60)
        for x in (m, PROSE[:k] + m, m + PROSE[:k], PROSE + m + PROSE[:k], PROSE * 30 + m):
            S.append(x)
            if m:
                y = bytearray(x)
                j = x.index(m) + R.randrange(len(m))
                y[j] = R.choice(BASE)
                S.append(bytes(y))
    return S, 'gen'


def subjects(pat, seed, path, utf8):
    R = random.Random(seed)
    al = sorted(set(c for c in pat if 32 <= c < 127)) or [97]
    S = [b'', PROSE, PROSE * 20]
    for i in range(400):
        n = R.choice([1, 2, 3, 5, 8, 13, 21, 40, 80, 200]) if i < 380 else R.randint(1000, 4096)
        mix = R.random()
        S.append(bytes(R.choice(al) if R.random() < mix else R.choice(BASE) for _ in range(n)))
    S.append(bytes(range(256)))
    P, how = planted(pat, seed, utf8)
    with open(path, 'wb') as f:
        for s in S + P:
            f.write(struct.pack('<I', len(s)) + s)
    return how, len(P), (P[0] if P else b'')


def plants(t, has_d, first):
    """(name, text) answer plants of NEW's gcc arm"""
    out = []
    p, n = re.subn(r'(, \*(\w+_l) = )([^;]*);', r'\1\3 + 1;', t)
    if n:
        out.append(('p92', p))
    if has_d:
        p, n = re.subn(r'(\w+_p)\[(\d+)\]', r'\1[0]', t)
        if n:
            out.append(('p93', p))
    m = re.search(r'(!?)\(\(0x([0-9a-f]+)ull >> \(\(unsigned\)\((?:\*\w+_p|\w+_p\[(\d+)\]) - (\d+)\)', t)
    if m:
        v, dd, lo = int(m[2], 16), int(m[3] or 0), int(m[4])
        k = first[dd] - lo if len(first) > dd and 0 <= first[dd] - lo < 64 else None
        if k is not None and not (v >> k) & 1:
            k = None
        b = (1 << k) if k is not None else (v & -v)
        out.append(('p94', t.replace(m[0], m[0].replace('0x%sull' % m[2], '0x%xull' % (v ^ b)), 1)))
    return out


def run_arm(d, cc, f, tag):
    rc, _, e = sh(cc + ['-O2', '-w', '-I', '.', '-o', 'g_' + tag, 'gdriver.c', f], d)
    if rc:
        return {'*': 'NOBUILD ' + e[:160]}
    res = {}
    for m in MODES:
        rc, o, _ = sh(['./g_' + tag, 'subj.bin'] + m, d, 120)
        res[' '.join(m)] = o.strip() if rc == 0 else 'RC%d' % rc
    return res


class Census:
    def __init__(self, a):
        self.a = a
        self.gcc = [a.gcc]
        self.arm = [a.clang]
        self.x86 = [a.clang, '-target', 'x86_64-linux-gnu' if sys.platform.startswith('linux') else 'x86_64-apple-macos']

    def emit(self, pcrec, r, d, extra):
        os.makedirs(d, exist_ok=True)
        rc, err = L.compile_c(pcrec, r['args'], L.unesc(r['pattern_esc']), os.path.join(d, 'a.c'), extra)
        if rc:
            return None
        return (open(os.path.join(d, 'a.c'), 'rb').read(),
                open(os.path.join(d, 'a.h'), 'rb').read() if os.path.exists(os.path.join(d, 'a.h')) else b'')

    def row(self, r):
        i = r['id']
        top = os.path.join(self.a.out, 'rows', i)
        x = dict(id=i, stop=[], finding=[])
        B = self.emit(self.a.base, r, top + '/base', [])
        O = self.emit(self.a.pcrec, r, top + '/old', ['--memfn=no-walk-loop'])
        N = self.emit(self.a.pcrec, r, top + '/new', [])
        if (B is None) != (O is None) or (O is None) != (N is None):
            x['stop'].append('a refusal in one arm only (base %s old %s new %s)' % (B is None, O is None, N is None))
            return x
        if B is None:
            x['kind'] = 'refused'
            return x
        if O != B:
            x['stop'].append('ANCHOR: OLD (the deny) is not the BASE default byte for byte')
        if b'_WL(' not in N[0]:
            x['kind'] = 'null'
            if N != O:
                x['stop'].append('NULL: NEW moved at a row holding no loop macro')
            return x
        x['kind'] = 'compared'
        if b'_WL(' in O[0]:
            x['stop'].append('OLD holds the loop macro')
        probs = WS.wl_shape(O[0], N[0])[0]
        if probs:
            x['stop'].append('SHAPE: ' + '; '.join(probs)[:300])
        x['bytes'] = len(N[0]) - len(O[0])
        m = WS.WL_BLOCK.search(N[0])
        wv = WS.WV_WALK.match(m.group(7)) if m else None
        x['d'] = int(wv.group(3) or 0) if wv else None
        e = WS.WL_ELSE.match(m.group(10)) if m else None
        x['w'] = int(e.group(4) or 0) if e else None
        x['band'] = len(re.findall(rb'<=|>=|==', wv.group(4))) if wv else None
        x['cls'] = 'bit' if m and b'ull >> ((unsigned)(' in m.group(9) else 'chain'
        d = top + '/c'
        os.makedirs(d, exist_ok=True)
        for nm, (c, h) in (('old', O), ('new', N)):
            open(os.path.join(d, nm + '.c'), 'wb').write(c.replace(b'#include "a.h"', b'#include "a.h"'))
        open(os.path.join(d, 'a.h'), 'wb').write(N[1])
        for cc, nm in ((self.arm, 'arm'), (self.x86, 'x86'), (self.gcc, 'gcc')):
            A, Bt = toks(cc, 'old.c', d), toks(cc, 'new.c', d)
            x['tok_' + nm] = 'na' if A is None or Bt is None else ('eq' if A == Bt else 'diff')
            for lv in (2, 3):
                oa, ob = obj(cc, 'old.c', d, lv, 'O_%s%d' % (nm, lv)), obj(cc, 'new.c', d, lv, 'N_%s%d' % (nm, lv))
                A, Bm = dis(oa, d), dis(ob, d)
                x['mc_%s%d' % (nm, lv)] = 'na' if A is None or Bm is None else ('eq' if A == Bm else 'moved')
                if nm == 'gcc' and ob:
                    f = fold(ob, d, False)
                    x['fold_gcc%d' % lv] = 'noloop' if f is None else ('FLAGGED' if f[1] else 'ok')
        for k in ('tok_arm', 'tok_x86', 'mc_arm2', 'mc_arm3', 'mc_x862', 'mc_x863'):
            if x[k] != 'eq':
                x['stop'].append('CLANG %s %s' % (k, x[k]))
        for k in ('mc_gcc2', 'mc_gcc3'):
            if x[k] != 'moved':
                x['finding'].append('gcc %s %s (a covered row that does not move)' % (k, x[k]))
        for k in ('fold_gcc2', 'fold_gcc3'):
            if x.get(k) == 'FLAGGED':
                x['finding'].append('fold %s flagged' % k)
        wk = lambda s: sorted(set(re.findall(r'\[(-W[\w-]+)\]', s)))
        x['warn_new'] = wk(sh(self.gcc + ['-O2', '-Wall', '-Wextra', '-Wshadow', '-c', '-o', 'W1.o', 'new.c'], d)[2])
        x['warn_old'] = wk(sh(self.gcc + ['-O2', '-Wall', '-Wextra', '-Wshadow', '-c', '-o', 'W0.o', 'old.c'], d)[2])
        if set(x['warn_new']) - set(x['warn_old']):
            x['finding'].append('gcc warnings new in NEW: %s' % sorted(set(x['warn_new']) - set(x['warn_old'])))
        pat = L.unesc(r['pattern_esc'])
        x['gen'], x['planted'], first = subjects(pat, i, d + '/subj.bin', '-e utf8' in r['args'] or 'utf8' in r['args'])
        shutil.copy(os.path.join(HERE, 'r67_gdriver.c'), d + '/gdriver.c')
        nt = N[0].decode('latin-1')
        x['if_edits'] = nt.count(GNUC_IF)
        open(d + '/new_if1.c', 'w', encoding='latin-1').write(nt.replace(GNUC_IF, '#if 1\n'))
        open(d + '/new_if0.c', 'w', encoding='latin-1').write(nt.replace(GNUC_IF, '#if 0\n'))
        arms = {'gccD': (self.gcc, 'old.c'), 'gccN': (self.gcc, 'new.c'), 'clangN': (self.arm, 'new.c'),
                'clangF': (self.arm, 'new_if1.c'), 'gccF': (self.gcc, 'new_if0.c')}
        ans = {k: run_arm(d, cc, f, k) for k, (cc, f) in arms.items()}
        ref = ans['gccD']
        bad = [k for k, v in ans.items() if v != ref] + (['gccD'] if any(not str(v)[:1].isdigit() for v in ref.values())
                                                         else [])
        if bad:
            x['stop'].append('ANSWERS differ or fail: %s %s' % (bad, {k: ans[k] for k in bad}))
        x['matches'] = int(ref['end'].split()[0]) if ref.get('end', '')[:1].isdigit() else -1
        if x['matches'] < 1:
            x['stop'].append('FLOOR: today\'s arm finds no match over the subjects (a vacuous witness)')
        g1 = sh(self.arm + ['-E', '-P', 'new_if1.c'], d)[1]
        g0 = sh(self.gcc + ['-E', '-P', 'new_if0.c'], d)[1]
        x['forced'] = ('_l; ' in g1, '_l; ' not in g0)
        if x['forced'] != (True, True):
            x['stop'].append('a forced arm did not take the other loop %s' % (x['forced'],))
        if self.a.plants:
            pl = {}
            for nm, txt in plants(nt, bool(x['d']), first):
                open(d + '/' + nm + '.c', 'w', encoding='latin-1').write(txt)
                res = run_arm(d, self.gcc, nm + '.c', nm)
                pl[nm] = sorted(k for k in res if res[k] != ref.get(k))
            x['plants'] = pl
        if not self.a.keep:
            shutil.rmtree(d, ignore_errors=True)
        return x


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--base', required=True)
    ap.add_argument('--pcrec', required=True)
    ap.add_argument('--pop', default=os.path.join(HERE, 'u2time_pop.tsv'))
    ap.add_argument('--out', required=True)
    ap.add_argument('--floor', type=int, default=0)
    ap.add_argument('--every', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--plants', action='store_true')
    ap.add_argument('--keep', action='store_true')
    ap.add_argument('--ids', nargs='*')
    ap.add_argument('--gcc', default=os.environ.get('R67_GCC', 'gcc-16' if sys.platform == 'darwin' else 'gcc'))
    ap.add_argument('--clang', default=os.environ.get('R67_CLANG', '/usr/bin/clang' if sys.platform == 'darwin'
                                                      else 'clang'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pop = L.read_pop(a.pop)
    if a.ids:
        pop = [r for r in pop if r['id'] in a.ids]
    pop = pop[::a.every]
    C = Census(a)
    with ThreadPoolExecutor(a.jobs) as P:
        R = list(P.map(C.row, pop))
    json.dump(R, open(os.path.join(a.out, 'census.json'), 'w'), indent=0, default=str)
    kinds = Counter(x.get('kind', 'stopped') for x in R)
    comp = [x for x in R if x.get('kind') == 'compared']
    print('rows %d: %s' % (len(R), dict(kinds)))
    print('nulls (NEW == OLD, no loop macro): %d; anchor OLD == BASE: %d of %d' % (
        kinds['null'], sum(1 for x in R if x.get('kind') in ('null', 'compared') and not any(
            s.startswith('ANCHOR') for s in x['stop'])), kinds['null'] + kinds['compared']))
    for k in ('tok_arm', 'tok_x86', 'tok_gcc', 'mc_arm2', 'mc_arm3', 'mc_x862', 'mc_x863', 'mc_gcc2', 'mc_gcc3',
              'fold_gcc2', 'fold_gcc3'):
        print('%s %s' % (k, dict(Counter(x.get(k) for x in comp))))
    print('class %s; band %s; d %s' % (dict(Counter(x['cls'] for x in comp)), dict(Counter(x['band'] for x in comp)),
                                       dict(Counter(x['d'] for x in comp))))
    eq = sum(1 for x in comp if not any(s.startswith(('ANSWERS', 'FLOOR')) for s in x['stop']))
    print('answers: five arms equal at six guard modes with the floor: %d of %d; matches a row least %s median %s' % (
        eq, len(comp), min([x['matches'] for x in comp] or [0]),
        statistics.median([x['matches'] for x in comp] or [0])))
    print('planted subjects: %s' % dict(Counter(x['gen'] for x in comp)))
    print('forced arms took the other loop: %s; condition-line edits a row: %s' % (
        dict(Counter(x['forced'] for x in comp)), dict(Counter(x['if_edits'] for x in comp))))
    print('gcc warnings NEW %s OLD %s' % (dict(Counter(w for x in comp for w in x['warn_new'])),
                                          dict(Counter(w for x in comp for w in x['warn_old']))))
    by = sorted(x['bytes'] for x in comp)
    if by:
        print('bytes added: median %s least %s worst %s over %d' % (statistics.median(by), by[0], by[-1], len(by)))
    if a.plants:
        for p in ('p92', 'p93', 'p94'):
            h = [x for x in comp if p in x.get('plants', {})]
            print('plant %s: rows %d caught %d (by mode %s); NOT caught %s' % (
                p, len(h), sum(1 for x in h if x['plants'][p]), dict(Counter(m for x in h for m in x['plants'][p])),
                sorted(x['id'] for x in h if not x['plants'][p])[:30]))
    with open(os.path.join(a.out, 'movers.tsv'), 'w') as f:
        f.write('id\tband\tclass\td\tw\tgcc_O2\tgcc_O3\tfold_O2\tfold_O3\n')
        for x in comp:
            f.write('%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' % (x['id'], x['band'], x['cls'], x['d'], x['w'],
                    x.get('mc_gcc2'), x.get('mc_gcc3'), x.get('fold_gcc2'), x.get('fold_gcc3')))
    stops = [x for x in R if x['stop']]
    finds = [x for x in R if x['finding']]
    for x in stops[:40]:
        print('STOP %s: %s' % (x['id'], ' | '.join(x['stop'])[:400]))
    for x in finds[:40]:
        print('FINDING %s: %s' % (x['id'], ' | '.join(x['finding'])[:300]))
    if len(comp) < a.floor:
        print('STOP floor: %d compared rows, under the floor %d' % (len(comp), a.floor))
    ok = not stops and len(comp) >= a.floor and len(comp) > 0
    print('R67CENSUS %s rows=%d compared=%d nulls=%d stops=%d findings=%d floor=%d' % (
        'PASS' if ok else 'STOP', len(R), len(comp), kinds['null'], len(stops), len(finds), a.floor))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
