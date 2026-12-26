#!/usr/bin/env python3
"""tests/lookaround/k262_giveup_sweep.py [K262] -- opt-in give-up sweep: does a
search give up where the needed-byte test would have answered?

    python3 -I tests/lookaround/k262_giveup_sweep.py --base OLD_PCREC [--bin NEW]
            [-n 100000] [--seed 1] [--jobs 3] [--sample 0] [--out DIR] [--show 20]
            [--long] [--part I/K] [--work N]

Generates patterns that backtrack exponentially under a scan that finds too
much (nested repeats inside or beside a lookaround, an atomic group or a
collapsed count; every start; `$`), compiles each with both compilers, and
RUNS every pattern whose emitted C differs (equal C answers equally), plus the
first `--sample` patterns, on short texts of one repeated letter with a tail.
Each search is asked from every start position and compared, groups included,
with libpcre2 under a raised match limit; the artifacts carry a step budget of
20,000 (4,000 under --long) so a give-up costs microseconds. Counted: wrong answers (must be 0),
give-ups new against BASE (must be 0, D158), give-ups cured, give-ups left,
and ABSENT, the defect itself: a give-up where the text from the call's start on
lacks the needed byte or run the artifact stamps (0 on the new side, over 0 on BASE, or the run reached
no witness and certifies nothing). Only patterns that ran are counted: ABSENT
over ALL patterns needs `--sample` at `-n`. REFUSED-new counts the patterns the
new compiler refuses and BASE compiles; it must be 0 too (review r379 A: a byte,
a repeat, a class and an erased lookbehind ended in an internal error).

`--long`: every pattern also holds a literal of 9 to 20 bytes, on texts that
hold all of it, or only a part (review r377 F1: of a needed run over 8 bytes a
window alone was tested).
`--part I/K`: every K-th pattern from the I-th (1..K); the K parts are the whole run.
`--work N`: a work budget too. A give-up is any negative code, so -4 (work) counts
as -2 (steps) does, but at the default work budget no short text can spend it."""
import argparse
import collections
import concurrent.futures
import ctypes as C
import os
import random
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUDGET = 20000

LEADS = ['', '^', r'\A', r'\G', '(?m)^', r'(?:^|b)', r'\b']
NESTS = ['([a-z]+)+', '(a+)+', '(?:a+)+', '(a|aa)+', '([ab]*a)+', r'(\w+)+', '(a*)*']
ENDS = ['@', '#', 'b', r'\n', '@{3}', '@{2}', '(@)']
CORES = ['a', 'a+', '[ab]', r'\w+', '(a)', 'a{2}', 'ab?', '(?>a+)', 'a(?:b|@)']
TAILS = ['', '(?=(@))', '(?=@)', '(?=(b))', r'(?=(\n))', '(?!(@))', '(?<=(b)a)', '(?<=(a)a)',
         '@', '@{3}', '@@', '(@)', r'\b', '(?=(@@))', '(?=(@)#)', r'(?=(a)@)']
PINS = ['', '', '', '$', r'\z', r'\Z', r'$(?=(\n))']
FLAGS = [(), (), (), ('-fprefilter-collapse',), ('-fprefilter-collapse', '-fno-rev-end'),
         ('-fno-rev-end',), ('-e', 'utf8')]
SUBJ = [b'a' * 18, b'a' * 18 + b'@', b'a' * 17 + b'@@', b'a' * 17 + b'\n', b'b' + b'a' * 17,
        b'a' * 9 + b'@' + b'a' * 9, b'a' * 9 + b'b' + b'a' * 9 + b'@', b'a@', b'a@@@', b'']
# review r379: a byte the scan proves, a repeat, a class, and an erased
# lookaround for a byte it does not prove; or the byte in a lookbehind, where
# the needed run begins before the match does. Each with the text that holds it.
HEADS = {'Z': b'Z', '"': b'"', '@': b'@', 'q': b'q', '(?<=Z)': b'Z', '(?<=(Zx))': b'Zx',
         '(?<!(b))q': b'q', '': b''}
REPEATS = [r'(\w+)', '[ab]+', '([a-z]+)+', '(a|bc|de)', '(a+)+', '']
CLASSES = ['', '[a-z]', '[a-z]{3}', '[a-z]{8}', r'\s[A-Z]{3}', '[ab]{17}']
ENDLOOKS = ['(?<=(s))', '(?<=(a))', '(?<=(s)a)', '(?=(s))', '(?=([.!]))', r'(?=(\d))', '(?=(@))',
            '(?<=(s))(?=(@))']
LONGS = ['qxjzqxj@eeeee', 'zqxjzqxjeeeeeeee', 'eeeeeeee~#~#~#~#', 'qxjzqxjzq', '@qxjzqxjzqxjzqxjzqx#',
         'eeeeeeeeqxjz', 'abababababqx']


def subjects(pat, lit):
    """The texts of a pattern; with a long literal, also around it, cut, and split;
    with a head byte (HEADS), also behind it, with and without the other needed byte."""
    if not lit:
        h = next((t for p, t in HEADS.items() if p and pat.startswith(p)), b'')
        return SUBJ + [h + b'a' * 18 + e for e in (b'', b's', b's@', b'.', b'7', b' ABC7') if h]
    # about 12 letters in a row: a give-up at 4,000 steps, still cheap for libpcre2
    b = lit.encode()
    a = b'a' * max(2, 12 - len(re.match('[a-z]*', lit).group()))
    return [a + b, a + b + b'@', a + b + b'\n', b'aa' + b, a + b[:8], a + b[-8:], a + b[2:10] + b'@',
            a + b[:-1], a + b[1:], a + b[:len(b) // 2] + b'a' + b[len(b) // 2:], b, a]


def gen(r, long):
    if not long and r.random() < .15:
        return (r.choice(list(HEADS)) + r.choice(REPEATS) + r.choice(CLASSES) + r.choice(ENDLOOKS)
                + r.choice(PINS), r.choice(FLAGS), '')
    def look():
        return r.choice(['(?=%s%s)', '(?!%s%s)', '(?=%s%s)']) % (r.choice(NESTS), r.choice(ENDS))
    body = r.choice([
        lambda: look() + r.choice(CORES),
        lambda: r.choice(NESTS),
        lambda: r.choice(NESTS) + look(),
        lambda: '(?>%s)' % r.choice(NESTS),
        lambda: '(?:%s%s|%s)' % (look(), r.choice(CORES), r.choice(CORES)),
    ])()
    lit = r.choice(LONGS) if long else ''
    return r.choice(LEADS) + body + lit + r.choice(TAILS) + r.choice(PINS), r.choice(FLAGS), lit


P = C.CDLL('libpcre2-8.so.0')
P.pcre2_compile_8.restype = P.pcre2_match_context_create_8.restype = C.c_void_p
P.pcre2_match_data_create_from_pattern_8.restype = C.c_void_p
P.pcre2_get_ovector_pointer_8.restype = C.POINTER(C.c_size_t)


class Oracle:
    def __init__(self, pat, utf):
        e, o = C.c_int(), C.c_size_t()
        self.c = P.pcre2_compile_8(pat, C.c_size_t(len(pat)), C.c_uint32(0x80000 if utf else 0),
                                   C.byref(e), C.byref(o), None)
        self.ok = bool(self.c)
        if not self.ok:
            return
        self.x = P.pcre2_match_context_create_8(None)
        P.pcre2_set_match_limit_8(C.c_void_p(self.x), C.c_uint32(2000000000))
        P.pcre2_set_depth_limit_8(C.c_void_p(self.x), C.c_uint32(2000000000))
        self.m = P.pcre2_match_data_create_from_pattern_8(C.c_void_p(self.c), None)

    def find(self, t, at, n):
        rc = P.pcre2_match_8(C.c_void_p(self.c), t, C.c_size_t(len(t)), C.c_size_t(at),
                             C.c_uint32(0), C.c_void_p(self.m), C.c_void_p(self.x))
        if rc == -1:
            return None
        if rc < 0:
            return 'oracle%d' % rc
        v = P.pcre2_get_ovector_pointer_8(C.c_void_p(self.m))
        un = C.c_size_t(-1).value
        return tuple((-1, -1) if i >= rc or v[2 * i] == un else (v[2 * i], v[2 * i + 1])
                     for i in range(n))

    def free(self):
        P.pcre2_match_data_free_8(C.c_void_p(self.m))
        P.pcre2_match_context_free_8(C.c_void_p(self.x))
        P.pcre2_code_free_8(C.c_void_p(self.c))


WORK = []


def emit(binp, pat, fl, out, budget=BUDGET):
    r = subprocess.run([binp, '-p', 'rx', '--features', 'all', '--step-budget=%d' % budget, *WORK, *fl,
                        '-o', out, '--pattern', pat], capture_output=True, timeout=60)
    if r.returncode:
        return None, r.stderr.decode('latin1')
    return open(out, 'rb').read(), ''


def load(src):
    so = src[:-2] + '.so'
    subprocess.run(['gcc', '-O1', '-w', '-shared', '-fPIC', '-o', so, src], check=True)
    lib = C.CDLL(so)
    lib.rx_search.restype = C.c_int
    lib.rx_search.argtypes = [C.c_char_p, C.c_size_t, C.c_size_t, C.c_void_p]
    txt = open(src, encoding='latin1').read() + open(src[:-2] + '.h', encoding='latin1').read()
    return lib, int(txt.split('#define RX_NCAPS', 1)[1].split()[0].strip('()')), needed(txt)


def needed(txt):
    """The needed byte and run the artifact stamps, as one regex per item."""
    byte = re.search(r'#define RX_REQ_BYTE +"(\d+)"', txt)
    run = re.search(r'#define RX_REQ_RUN +"([^"]+)"', txt).group(1)
    out = [re.compile(re.escape(bytes([int(byte.group(1))])))] if byte else []
    if run != 'none':
        pat = b''
        for grp, one_ in re.findall(r'\[([^]]*)\]|([0-9a-f]{2})', run.split('@')[0]):
            if one_:
                pat += b'\\x' + one_.encode()
            else:
                pat += b'[' + re.sub(r'([0-9a-f]{2})', r'\\x\1', grp).encode() + b']'
        out.append(re.compile(pat, re.S))
    # a run that begins in a lookbehind may begin this far before the start
    back = re.search(r'from > (\d+) \?', txt)
    return out, bool(byte), int(back.group(1)) if back else 0


def lacks(need, t, at):
    """Is a stamped byte or the stamped run absent from `at` to the end?"""
    items, byte, back = need
    return any(not i.search(t, at if byte and k == 0 else max(0, at - back))
               for k, i in enumerate(items))


def verdict(got, want):
    old, new = (isinstance(g, str) for g in got)
    if isinstance(want, str):
        return 'oracle-gives-up'
    if not new and got[1] != want:
        return 'WRONG'
    if new:
        return 'left' if old else 'NEW'
    return 'cured' if old else 'same'


def one(job):
    pat, fl, lit, base, new, forced, scratch, WORK[:] = job
    with tempfile.TemporaryDirectory(dir=scratch) as d:
        srcs = [d + '/a/o.c', d + '/b/o.c']
        os.mkdir(d + '/a')
        os.mkdir(d + '/b')
        budget = 4000 if lit else BUDGET
        a, ea = emit(base, pat, fl, srcs[0], budget)
        b, eb = emit(new, pat, fl, srcs[1], budget)
        if a is None or b is None:
            if (a is None) != (b is None):
                return ('REFUSED-new' if b is None else 'refused-base'), pat, fl, (ea or eb)[:200]
            return ('refused-internal' if 'internal error' in ea else 'refused'), pat, fl, ''
        if a == b and not forced:
            return 'unmoved', pat, fl, ''
        orc = Oracle(pat.encode('latin1'), 'utf8' in fl)
        if not orc.ok:
            return 'oracle-refuses', pat, fl, ''
        res, first = collections.Counter(), {}
        libs = [load(s) for s in srcs]
        for t in subjects(pat, lit):
            for at in range(len(t) + 1):
                want, got = orc.find(t, at, libs[1][1]), []
                for lib, n, _ in libs:
                    sp = (C.c_ssize_t * (2 * n + 8))()
                    rc = lib.rx_search(t, len(t), at, sp)
                    got.append(None if rc == 0 else 'giveup%d' % rc if rc < 0 else
                               tuple((sp[2 * i], sp[2 * i + 1]) for i in range(n)))
                k = verdict(got, want)
                res[k] += 1
                absent = lacks(libs[1][2], t, at)
                for side, g in zip(('base', 'new'), got):
                    if absent and isinstance(g, str):
                        res['ABSENT-' + side] += 1
                        first.setdefault('ABSENT-' + side, (t, at, g))
                first.setdefault(k, (t, at, 'base', got[0], 'new', got[1], 'pcre2', want))
        orc.free()
        return ('moved' if a != b else 'sampled'), pat, fl, (res, first)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument('--base', required=True)
    ap.add_argument('--bin', default=os.path.join(ROOT, 'build', 'pcrec'))
    ap.add_argument('-n', type=int, default=100000)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=3)
    ap.add_argument('--sample', type=int, default=0)
    ap.add_argument('--show', type=int, default=20)
    ap.add_argument('--out', default=os.path.join(ROOT, 'build', 'k262'))
    ap.add_argument('--long', action='store_true')
    ap.add_argument('--part', default='1/1')
    ap.add_argument('--work', type=int)
    a = ap.parse_args()
    part, parts = map(int, a.part.split('/'))
    if not 1 <= part <= parts:
        ap.error('--part I/K needs 1 <= I <= K')
    work = ['--work-budget=%d' % a.work] if a.work else []
    os.makedirs(a.out, exist_ok=True)
    r, seen, jobs, tries = random.Random(a.seed), set(), [], 0
    while len(jobs) < a.n and tries < 50 * a.n:
        tries += 1
        g = gen(r, a.long)
        if g not in seen:
            seen.add(g)
            jobs.append((*g, a.base, a.bin, len(jobs) < a.sample, a.out, work))
    whole, jobs = len(jobs), jobs[part - 1::parts]
    tot, cells, pats, shown = (collections.Counter() for _ in range(4))
    with concurrent.futures.ProcessPoolExecutor(a.jobs) as ex:
        for kind, pat, fl, x in ex.map(one, jobs, chunksize=50):
            tot[kind] += 1
            if kind in ('REFUSED-new', 'refused-base', 'refused-internal'):
                print(kind, repr(pat), ' '.join(fl), x)
            if not isinstance(x, tuple):
                continue
            for k, n in x[0].items():
                cells[k] += n
                pats[k] += 1
            for k in ('WRONG', 'NEW', 'ABSENT-new', 'cured', 'left'):
                if k in x[1] and shown[k] < a.show:
                    shown[k] += 1
                    print(k, repr(pat), ' '.join(fl), *x[1][k])
    print('patterns:', dict(tot), 'of', len(jobs), '(part %s of %d)' % (a.part, whole))
    print('search calls:', dict(cells))
    print('patterns with such a call:', dict(pats))
    bad = cells['WRONG'] or cells['NEW'] or cells['ABSENT-new'] or tot['REFUSED-new'] or not cells['ABSENT-base']
    print('gates: WRONG %d, NEW %d, ABSENT-new %d, REFUSED-new %d (each must be 0); ABSENT-base %d (over 0)' %
          (cells['WRONG'], cells['NEW'], cells['ABSENT-new'], tot['REFUSED-new'], cells['ABSENT-base']))
    print('k262_giveup_sweep: DONE rc=%d' % bool(bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
