#!/usr/bin/env python3
"""tests/vm/need_check.py BIN DRIVER_C ROOT -- the stamped default capacity held to
the entries the emitted program really pushes (K276).

`<P>_RESUME_FRAMES`/`<P>_TRAIL_FRAMES` are computed by `vm_cost` and spent by the
emitter. Each generated pattern is compiled at its DEFAULT capacity; a counter is
patched into the two stacks' own `depth++` lines, and need_driver.c runs it over
buffers so large that trail compaction never starts (it hides most shortfalls).
A deepest use above the price (the stamp less its spare entry; the stamp itself under
a ceiling), on a subject the stamp covers, is a price below
its emitter, whether or not a caller could see it: `SHORT`. The untouched entry is
run too, and a give-up it alone has is `GIVES UP`. The populations are held to floors (K35).

ceiling_check.py is the sister: it holds `subject_ceiling` at small capacities the
caller chose, so it never meets an automatic size.

Env: CC, GENCFLAGS, PROCS, TIMEOUT_BIN, NEED_N, NEED_SEED, NEED_OUT (a TSV row a pattern),
NEED_ONLY (a file of PATTERN<TAB>OPTIONS<TAB>TEXT.. lines, instead of the drawn ones)."""
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

BIN, DRIVER, ROOT = sys.argv[1:4]
CC = os.environ.get('CC', 'gcc')
N = int(os.environ.get('NEED_N', '1200'))
SEED = int(os.environ.get('NEED_SEED', '276'))
PROCS = int(os.environ.get('PROCS', '4'))
TIMEOUT = os.environ.get('TIMEOUT_BIN', 'timeout')
GENCFLAGS = os.environ.get('GENCFLAGS', '').split()
BATCH = 40
REVDET = 0x8      # PCREC_VM_RUNG_REVDET: a loop on the backward walk
LEVERS = [[], [], [], [], ['--harness=no-revdet'], ['--harness=no-counter'], ['--harness=no-possessify'],
          ['--harness=no-length-prune'], ['--unroll=1'], ['--unroll=2'], ['--unroll=3'], ['--no-captures'],
          ['--unroll=1', '--harness=no-revdet', '--harness=no-possessify'], ['-fno-splice-calls'],
          ['--harness=no-revdet', '--harness=no-counter']]

# The two witnesses of K276, and one shape for each arm of the price.
FIXED = [
    '(?:(?:((b)(b)a)|(c)){1}){1,3}?[a-c]d', '(?:(?:((b)(b)a)|([aA]b[aA]b)){1}){1,3}?a',
    '(?:(?:(a)|b){1}){0,9}?c', '(?:x(?:(a)|b){2}y){0,3}?z', '(?:x((a)|b){2}y){0,3}z', '(?:(?:(a)|b){1}){2,}?c',
    '((a)|bc){9,20}+d', '((a)|bc){9,20}?d', '(?:(a)?){9,20}b', '(?:(a|ab)(c|bcd)?){3,5}?d', '(?>(a|ab)b?){2,4}c',
    '(?:(?=(a|ab))a\\K){1,4}b', '(?:(?<=(a|b))c|a){1,5}c', '(a(?1)?b){1,2}c', '(?:(a)\\1|b){2,6}?c', '(?:(?*(a|ab)b?)a|b){1,4}c',
]

# K276 witnesses that ran short only under these switches (the default matcher answered; tests/rungselect holds the
# answers): switches, pattern, the text it gave up on.
FIXED_SWITCHED = [
    (['--unroll=1'], 'a((?:B|aBa){1}){0,2}?$', 'aaBaBa'),
    (['--unroll=1'], '(?:(?:([^a])aa[^a]|(a)aa){1}a){0,2}?(?:\\1)a{1,3}', 'baacabaaca'),
    (['--no-captures', '--unroll=1'], 'a(?:(?:(a)|(ba{1}ab)){1}b)??$', 'abaabba'),
]


class Node:
    """a pattern's text and a way to draw a text from it"""
    def __init__(self, t, f):
        self.t, self.f = t, f


class Gen:
    def __init__(self, r):
        self.r, self.groups, self.refs = r, 0, []

    def quant(self):
        r = self.r
        k = r.random()
        if k < .24:
            m = n = r.choice([1, 1, 1, 2, 3, 9])
            q = '{%d}' % m
        elif k < .74:
            m = r.choice([0, 0, 1, 1, 2, 3, 8, 9])
            n = m + r.choice([1, 1, 2, 2, 3, 5, 8, 9, 17])
            q = '{%d,%d}' % (m, n)
        else:
            q, m, n = r.choice([('?', 0, 1), ('?', 0, 1), ('*', 0, 4), ('+', 1, 4), ('{2,}', 2, 5), ('{9,}', 9, 12)])
        return q + r.choice(['', '', '?', '?', '+']), m, n

    def atom(self, d):
        r = self.r
        k = r.random()
        if d <= 0 or k < .28:
            t, m = r.choice([('a', 'a'), ('b', 'b'), ('c', 'c'), ('[ab]', 'ab'), ('[a-c]', 'abc'), ('ab', ('ab',)),
                             ('bc', ('bc',))])
            return Node(t, lambda: r.choice(m))
        if k < .54:
            self.groups += 1
            b = self.alt(d - 1)
            return Node('(' + b.t + ')', b.f)
        if k < .80:
            b = self.alt(d - 1)
            return Node('(?:' + b.t + ')', b.f)
        if k < .84:
            b = self.alt(d - 1)
            return Node('(?>' + b.t + ')', b.f)
        if k < .89:
            b = self.alt(d - 1)
            return Node(r.choice(['(?=', '(?!', '(?*']) + b.t + ')', lambda: '')
        if k < .92:
            return Node(r.choice(['(?<=(a)|b)', '(?<=a|bb)', '(?<!(b)c)', '(?<=(a){1,3})']), lambda: '')
        if k < .94:
            return Node('\\K', lambda: '')
        if k < .97:
            return Node('(?CALL)', lambda: r.choice(['a', 'b', 'ab']))
        return Node('\\REF', lambda: r.choice(['', 'a', 'b']))

    def piece(self, d):
        a = self.atom(d)
        if a.t == '\\K' or self.r.random() > .55:
            return a
        q, m, n = self.quant()
        r = self.r
        body = '(?:' + a.t + ')' if len(a.t) > 1 and a.t[0] not in '([\\' else a.t
        return Node(body + q, lambda: ''.join(a.f() for _ in range(r.choice([m, n, r.randint(m, n)]))))

    def cat(self, d):
        p = [self.piece(d) for _ in range(self.r.choice([1, 1, 2, 2, 3]))]
        return Node(''.join(x.t for x in p), lambda: ''.join(x.f() for x in p))

    def alt(self, d):
        r = self.r
        b = [self.cat(d) for _ in range(r.choice([1, 1, 2, 2, 3]))]
        if r.random() < .1:
            b[r.randrange(len(b))] = Node('', lambda: '')
        return Node('|'.join(x.t for x in b), lambda: r.choice(b).f())

    def split(self, d, ends='abc'):
        """a body with one parse in either direction, what the backward walk takes: branches told
        apart by their first and by their last letter, exact counts, captures"""
        r = self.r
        b = []
        for c in r.sample(ends, r.choice([1, 2, 2, 3])):
            t = c + r.choice(['', '', 'a', 'b', 'ab']) + c if r.random() < .5 else c
            n = Node(t, lambda t=t: t)
            if r.random() < .6:
                self.groups += 1
                n = Node('(%s)' % t, n.f)
                if len(t) == 1 and r.random() < .4:
                    n = Node(n.t + r.choice(['{1}', '{1}+', '{2}']), n.f)
            b.append(n)
        n = Node('|'.join(x.t for x in b), lambda: r.choice(b).f())
        for _ in range(r.choice([0, 1, 1, 2])):
            k = r.choice([1, 1, 2, 3])
            self.groups += (cap := r.random() < .3)
            n = Node('%s%s)%s' % ('(' if cap else '(?:', n.t, r.choice(['', '{%d}' % k])), n.f)
        if r.random() < .3:
            n = Node('x(?:%s){2}y' % n.t, lambda f=n.f: 'x' + f() + f() + 'y')
        return n

    def pattern(self):
        r = self.r
        n = self.split(1) if r.random() < .3 else self.cat(3)
        if r.random() < .5:
            q, lo, hi = self.quant()
            body, tail = n, r.choice(['', 'c', 'd', '[a-c]d'])
            n = Node('(?:%s)%s%s' % (body.t, q, tail),
                     lambda: ''.join(body.f() for _ in range(r.randint(lo, hi))) + tail[-1:])
        g = self.groups
        t = re.sub('CALL', lambda m: str(r.randint(1, g)) if g else 'R', n.t)
        t = re.sub(r'\\REF', lambda m: '\\%d' % r.randint(1, g) if g else 'a', t)
        return Node(t, n.f)


def texts(r, node):
    """texts drawn from the pattern, whole and damaged"""
    out = set()
    for _ in range(60):
        t = node.f()[:90]
        out.add(t)
        if t:
            k = r.randrange(len(t))
            out.update((t[:k] + r.choice('abcd') + t[k + 1:], t[:k], t[:-1] + 'd', t + r.choice('abc')))
    return sorted(out)


def cstr(s):
    return '"' + ''.join(c if c.isalpha() and c.isascii() else ''.join('\\%03o' % b for b in c.encode()) for c in s) + '"'


def patch(src):
    """counts the deepest use of each stack on the lines that grow it; the artifact's rung stamp"""
    s = open(src).read()
    n = 0
    for what in ('trail', 'resume'):
        grow = 'run->%s_depth++;' % what
        n += s.count(grow)
        s = s.replace(grow, grow + ' if (run->%s_depth > need_%s) need_%s = run->%s_depth;' % ((what,) * 4))
    if s.count('_depth++') != n:
        raise SystemExit('need_check: a stack grows on a line this check does not count: ' + src)
    s = 'extern unsigned long need_trail, need_resume;\n' + s
    open(src, 'w').write(s)
    return int(re.search(r'_VM_RUNGS (0x[0-9a-f]+)', s)[1], 16)


def batch(args):
    top, no, pats = args
    d = os.path.join(top, 'b%d' % no)
    os.mkdir(d)
    rows, units, srcs, rungs = {}, [], [], {}
    for i, (p, opts, tx) in pats:
        name = 'c%d' % i
        lever = os.path.join(os.path.dirname(BIN), 'pcrec-harness')
        exe = lever if any(o.startswith('--harness') for o in opts) else BIN
        src = os.path.join(d, name + '.c')
        r = subprocess.run([TIMEOUT, '20', exe, '-p', name, '--features', 'all', '--engine=vm', '--step-budget=20000',
                            *opts, '-o', src, '--pattern', p], capture_output=True, text=True)
        rows[name] = [p, ' '.join(opts), 'refused']
        if r.returncode:
            if r.returncode == 124 or r.returncode < 0 or 'internal' in r.stderr:
                rows[name][2] = 'FAILED rc %d %s' % (r.returncode, r.stderr.strip()[-100:])
            continue
        rows[name][2] = 'stamped'
        rungs[name] = patch(src)
        units.append((name, tx))
        srcs.append(src)
    for n, k in rungs.items():
        if k & REVDET:
            rows[n][1] += ' +revdet'       # in the report only
    if not units:
        return rows, ''
    with open(os.path.join(d, 'units.h'), 'w') as f:
        for n, tx in units:
            f.write('#include "%s.h"\nstatic const char *const texts_%s[] = { %s 0 };\n'
                    % (n, n, ''.join(cstr(t) + ', ' for t in tx)))
        f.write('#define NEED_UNITS ' + ' '.join('NEED_UNIT(%s, %s)' % (n, n.upper()) for n, tx in units) + '\n')
    exe = os.path.join(d, 't')
    # -O0 after GENCFLAGS: a sanitizer run's own -O1 won, and one 533 KB matcher took the 900 s (2026-12-29)
    r = subprocess.run([TIMEOUT, '900', CC, '-w', '-std=gnu11', *GENCFLAGS, '-O0', '-I', d, '-o', exe, DRIVER, *srcs],
                       capture_output=True, text=True)
    if r.returncode:
        return rows, 'FAILED batch %d does not build: %s' % (no, r.stderr[:300])
    r = subprocess.run([TIMEOUT, '900', exe], capture_output=True, text=True, errors='replace')
    return rows, r.stdout + ('' if r.returncode == 0 else '\nFAILED batch %d rc %d %s' % (no, r.returncode, r.stderr[:300]))


def draw(r, n):
    if os.environ.get('NEED_ONLY'):
        for ln in open(os.environ['NEED_ONLY']):
            p, o, *tx = ln.rstrip('\n').split('\t') + ['']
            yield p, o.split(), tx
        return
    seen = set()
    for p in FIXED:
        seen.add(p)
        yield p, [], ['bbabbaccd', 'bbabbaAbAba', 'ab' * 5 + 'c', 'xabyxabyxaayz', 'xabyxabyxaay', 'a' * 20 + 'd',
                      'abc' * 6 + 'd', 'aabbabc']
    for opts, p, t in FIXED_SWITCHED:
        seen.add(p)
        yield p, opts, [t]
    while len(seen) < n:
        node = Gen(r).pattern()
        if node.t in seen or len(node.t) > 110 or not re.search(r'[*+?{]', node.t):
            continue
        seen.add(node.t)
        p, opts, tx = node.t, r.choice(LEVERS), texts(r, node)
        if r.random() < .12:     # a class of many byte forms is an alternation of them
            opts = opts + ['-e', 'utf8']
            p = re.sub(r'c(?![^(]*\])', '[c\u00e9\u0416\u4e00-\u9fa5]', p)
            tx = [re.sub('c', lambda m: r.choice('c\u00e9\u0416\u4e00\u5b57'), t) for t in tx]
        yield p, opts, tx


def main():
    r = random.Random(SEED)
    rows, short, gave, fails = {}, [], [], []
    with tempfile.TemporaryDirectory(dir=ROOT, prefix='need') as top:
        def jobs():
            cur, k = [], 0
            for item in enumerate(draw(r, N)):
                cur.append(item)
                if len(cur) == BATCH:
                    yield top, k, cur
                    cur, k = [], k + 1
            if cur:
                yield top, k, cur
        with ThreadPoolExecutor(PROCS) as ex:
            for got, out in ex.map(batch, jobs()):
                rows.update(got)
                for ln in out.split('\n'):
                    f = ln.split(' ')
                    if f[0] == 'U':      # unit ceiling frames trail deepest-frames deepest-trail texts
                        rows[f[1]] += [int(x) for x in f[2:]]
                    elif f[0] == 'SHORT':
                        short.append(f[1:])
                    elif f[0] == 'GAVE':
                        gave.append(f[1:])
                    elif f[0] == 'FAILED':
                        fails.append(ln)
    fails += ['%s: %s' % (k, v[2]) for k, v in rows.items() if v[2].startswith('FAILED')]
    run = [v for v in rows.values() if len(v) == 9]
    lost = sum(v[2] == 'stamped' for v in rows.values()) - len(run)
    if lost:
        fails.append('%d stamped artifacts have no result line' % lost)
    for k, what, need, cap, *t in short:
        print('SHORT: %s\t%s\t%s stamped %s, %s used on "%s"' % (rows[k][0], rows[k][1], what, cap, need, ' '.join(t)))
    for k, *t in gave:
        print('GIVES UP: %s\t%s\ton "%s", not with larger buffers' % (rows[k][0], rows[k][1], ' '.join(t)))
    for f in fails:
        print(f)
    if os.environ.get('NEED_OUT'):
        with open(os.environ['NEED_OUT'], 'w') as f:
            for k, v in rows.items():
                f.write('\t'.join(map(str, [k] + v)) + '\n')
    exact = [v for v in run if v[3] == 0 and v[5] > 1]
    pop = {'run': len(run), 'sized to the exact need': len(exact),
           'of them with the trail used to the last entry': sum(v[7] == v[5] - 1 for v in exact),
           'of them with the frames used to the last entry': sum(v[4] > 1 and v[6] == v[4] - 1 for v in exact),
           'stamp a ceiling': sum(v[3] > 0 for v in run),
           'lazy': sum(re.search(r'[*+?}]\?', v[0]) is not None for v in exact),
           'lazy, on the backward walk': sum('+revdet' in v[1] and re.search(r'[*+?}]\?', v[0]) is not None for v in exact),
           'utf8': sum('utf8' in v[1] for v in exact),
           'a call or a lookaround': sum(re.search(r'\(\?(\d|R|[=!*<])', v[0]) is not None for v in exact)}
    print('population: ' + ', '.join('%s %d' % kv for kv in pop.items()))
    if N >= 1200 and SEED == 276 and not os.environ.get('NEED_ONLY'):
        for k, want in FLOORS.items():
            if pop[k] < want:
                fails.append('population')
                print('POPULATION: %s is %d, floor %d' % (k, pop[k], want))
    sys.exit(1 if short or gave or fails else 0)


FLOORS = {'run': 1080, 'sized to the exact need': 780, 'of them with the trail used to the last entry': 480,
          'of them with the frames used to the last entry': 250, 'stamp a ceiling': 180, 'lazy': 320,
          'lazy, on the backward walk': 38, 'utf8': 60, 'a call or a lookaround': 105}
if __name__ == '__main__':
    main()
