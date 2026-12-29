#!/usr/bin/env python3
"""tests/vm/ceiling_check.py BIN DRIVER_C ROOT -- generated patterns held to their
stamped `subject_ceiling` (K236).

Patterns are drawn from a fixed seed: nullable and plain bodies under counted,
open, lazy and possessive repeats, nested, with captures, recursion, lookarounds,
atomic groups and references. Each is compiled for the VM with a SMALL capacity
(`--backtrack-frames`), so the stamp is small and every length up to it is run,
and on a share of them the test-only levers that take a rung away, so each
rung's price is reached. tests/vm/ceiling_driver.c does the runs.

An artifact that stamps 0 promises that no length gives up: it is run as well, up
to the driver's FREE_MOST. A FIXED cell that was not run is a failure.

The populations are held to floors (K35): artifacts that stamp more than 1, or 0,
artifacts per shape, artifacts that really give up past the stamp (a check in
which nothing can give up proves nothing), and answers compared.

Env: CC, GENCFLAGS, PROCS, CEIL_N (patterns), CEIL_SEED, CEIL_PAST (lengths past the
stamp), CEIL_WORD (letters in a repeated word), CEIL_CFLAGS/CEIL_LIBS (libpcre2), CEIL_OUT (one TSV row a pattern)."""
import os
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

BIN, DRIVER, ROOT = sys.argv[1:4]    # ROOT: where the work directory is made
CC = os.environ.get('CC', 'gcc')
N = int(os.environ.get('CEIL_N', '1500'))
SEED = int(os.environ.get('CEIL_SEED', '236'))
PAST = os.environ.get('CEIL_PAST', '60')
PROCS = int(os.environ.get('PROCS', '4'))
TIMEOUT = os.environ.get('TIMEOUT_BIN', 'timeout')
LIBS = os.environ.get('CEIL_LIBS', '')
GENCFLAGS = os.environ.get('GENCFLAGS', '').split()
FULL = N >= 1500 and SEED == 236 and PAST != '0'
BATCH = 25

LEVERS = [[], [], [], ['--harness=no-revdet'], ['--harness=no-counter'],
          ['--harness=no-possessify'], ['--harness=no-length-prune'],
          ['--harness=no-revdet', '--harness=no-counter'], ['--unroll=1'],
          ['--unroll=1', '--harness=no-revdet', '--harness=no-possessify']]
MODES = [[]] * 8 + [['-i'], ['-e', 'utf8']]


class Gen:
    def __init__(self, r):
        self.r, self.groups = r, 0

    def quant(self):
        r = self.r
        m = r.choice([0, 0, 0, 1, 1, 2, 3, 8, 9])
        q = r.choice(['*', '*', '+', '+', '?', '{%d,}' % m, '{%d}' % (m or 2),
                      '{%d,%d}' % (m, m + r.choice([1, 2, 5, 9, 20]))])
        return q + r.choice(['', '', '', '?', '+'])

    def atom(self, d):
        r = self.r
        k = r.random()
        if d <= 0 or k < .30:
            return r.choice(['a', 'a', 'b', '[ab]', 'c', '\\b', 'ab'])
        if k < .52:
            self.groups += 1
            return '(' + self.alt(d - 1) + ')'
        if k < .74:
            return '(?:' + self.alt(d - 1) + ')'
        if k < .80:
            return '(?>' + self.alt(d - 1) + ')'
        if k < .87:
            return r.choice(['(?=', '(?=', '(?!', '(*napla:']) + self.alt(d - 1) + ')'
        if k < .89:
            return r.choice(['(?<=a)', '(?<=a|bb)', '(?<!b)'])
        if k < .97:
            return '(?%s)' % r.choice(['R', 'CALL', 'CALL', 'CALL'])
        return '\\REF'

    def piece(self, d):
        a = self.atom(d)
        return a + self.quant() if self.r.random() < .55 else a

    def cat(self, d):
        return ''.join(self.piece(d) for _ in range(self.r.choice([1, 1, 2, 2, 3])))

    def alt(self, d):
        r = self.r
        b = [self.cat(d) for _ in range(r.choice([1, 1, 2, 2, 3]))]
        if r.random() < .18:
            b[r.randrange(len(b))] = ''
        return '|'.join(b)

    def pattern(self):
        p = self.alt(3)
        n = self.groups
        p = re.sub('CALL', lambda m: str(self.r.randint(1, n)) if n else 'R', p)
        return re.sub(r'\\REF', lambda m: '\\%d' % self.r.randint(1, n) if n else 'a', p)


ISLAND = '(?:abc|abd|abe|bcd|bce|bab|ab|ba|a|b)'


def z(n):
    """n groups that push a frame and consume nothing where no x stands"""
    return '(?:|x)' * n


def cyc(a, b='', top='(?:a|ab|b)*c'):
    """groups A and B, called from the top, in front of a loop the per-byte figure is read from"""
    return '(?(DEFINE)(?<A>%s)%s)(?&A)%s' % (a, b and '(?<B>%s)' % b, top)


TREE = cyc(z(64) + '(?:ab{23}|b{36}' + '(?&A)' * 6 + ')')
OWN = {TREE: 'b' * 36 + ('a' + 'b' * 23) * 6}    # a text no drawn one comes near

FIXED = [  # (pattern, --backtrack-frames, None for the default, or a list of options): shapes every run holds
    ('(?:(a)?){40}x', 24), ('(?:(a)?){20}x', 60), ('(?:|a){30}x', 24),
    ('()()()()()()()()()(?>(?:(a)|b|ab)*)cccccccccc', 40), ('(?:(?:(a)?){6}b?){7}x', 40), ('((?=a|b)(?1)?(a)|b)', 40),
    ('(a(?1)?b)', 60), ('(a(?1)?b|)c', 60), (r'\((?:[^()]|(?R))*\)', 60),
    ('(?:(?=(?:(a)|b)*)[ab])*', 60), ('(?:(?=(?:(a)|b)*+)[ab])*', 60),
    ('(?:[ac]c|[ab]){9,}+', 24), ('(?:((a))|b){9,}', 60), ('(?(DEFINE)(?<v>(?&o)|a)(?<o>b(?&v)*c))(?&v)+', 60),
    ('(?:(a)?){4000}x', None), ('(?:(a)?){2100}x', None), ('((?=a|b)(?1)?(a)|b)', None),
    # one a term of the price (r350 F1, F4): with the term dropped, this one gives up below its stamp
    ('(?:(?:(a)|bc)*?){2100}x', None), ('(?:(?:a|bc)*?){2100}+x', None), ('(?:(?:(a)|bc)*?){30}x', 40),
    ('(?:(?>)|a){30}(?:(?>b|a))*', 40), ('(?:\\K|a){30}(?:(?>a|b))*', 40),
    ('(?<=a{1,3}|b{1,2}|c{1,2})' * 8 + '(?:(?>a|b))*', 40), ('(?:a|ab|b)*(?<!dc?+)', 41),
    ('(?:a|bc)*+' * 10 + '(?:(?>a|b))*', 50), (('(?*' + ISLAND * 3 + 'b)') * 8 + '(?:a|ab|b)*c', 40),
    ('a(?:|x)(?:|x)(?:|x)(?R)?bbbb', 60), ('(a(?:(?1)|))(?:a|ab|b)*c', 60),
    ('(?(DEFINE)(?<v>' + '(?:|a)' * 6 + '))(?&v){280}(?:a|ab|b)*', ['-fno-splice-calls']),
    ('(?:(?:|a)(?:|a)(?:|a)(?:|a)b)*', ['--backtrack-frames=50', '--harness=no-length-prune']),
    ('(?:()()()(?:a|ab|b))*', ['--backtrack-frames=60', '--harness=no-length-prune']),
    # the iteration under way (r358 F1): a linked call eats what the length test at the head of a counted trip saw
    ('(?:' + z(20) + 'a(?1)){8}+z(?:((?:[ab]' + z(22) + ')*)){0}', ['-fno-splice-calls']),
    ('(?:' + z(26) + 'a(?1)){8}+z(?:((?:[ab]' + z(28) + ')*)){0}', ['--backtrack-frames=320', '-fno-splice-calls']),
    # ... and (r358 F3) a cut loop of an exact count with no length tests: both rungs and the lifted atomic group
    ('(?:' + z(8) + '[ab]){12}+(?:[ab]' + z(1) + ')*z', ['--backtrack-frames=60', '--harness=no-length-prune']),
    ('(?:' + z(8) + '[ab]){7}+(?:[ab]' + z(1) + ')*z', ['--backtrack-frames=43', '--harness=no-length-prune']),
    ('(?>(?:' + z(8) + '[ab]){12})(?:[ab]' + z(1) + ')*z', ['--backtrack-frames=60', '--harness=no-length-prune']),
    # the price of a cycle (r358 F9), a term each: activations that share a byte add up,
    (cyc(z(14) + '(?&B)', z(14) + 'a(?&A)?'), 133),
    # with the first iterations of their loops,
    (cyc('(?:' + z(14) + '(?&B))+', '(?:' + z(14) + 'a(?&A)?)+'), 133),
    # and with an iteration of the caller's loop;
    (cyc('a(?:' + z(12) + '(?&A))*'), 100),
    # an inner loop's first iteration starts on its outer loop's byte;
    (cyc('a(?:' + z(9) + '(?:' + z(9) + '(?&A))+)*'), 107),
    # the last activation stands with no byte, and so does each of a chain;
    (cyc(z(14) + 'a(?:(?&A)|)'), 114), (cyc(z(24) + '(?&B)', z(24) + 'a(?:(?&A)|)'), 184),
    # finished activations whose least width leaves a remainder, in a text that ends six of them for each open one;
    (TREE, 440),
    # two bytes in front of the call do not share an odd entry;
    (cyc(z(11) + 'ab(?:(?&A)|)bb'), 200),
    # a call back from inside a lookaround reads bytes again: no price;
    (cyc(z(3) + 'a(*napla:(?&A)?)(?&A)?'), 300),
    # a linked call can take the bytes that follow it.
    ('(?:((?:[abc]' + z(4) + ')*)){0}(?1)cccccccccccccc', ['--backtrack-frames=30', '-fno-splice-calls']),
]
AT_LEAST = {  # stamps that may not fall
    # a loop whose body never consumes has no price per byte (r350 F3). The groups matter: `*` on a lookaround itself is
    # {0,1} (K275), and the witness without them lost its loop and its stamp
    ('(?:(?=(a)|b(?:(?=(a)|b(?:(?=(a)|b))*))*))*[ab]*c', 200): 13,
    # a lookahead over a bounded loop is priced for the subject's length, found by halving (r358 F6)
    ('(?=(?:(a)|b){0,45}c)(?:(a)|b)*c', 100): 30,
    # what an open activation has not written yet is off its price (r363 C1): 20 without
    ('(?(DEFINE)(?<A>a(?&A)?b))(?&A)(?:a|ab|b)*c', ('--backtrack-frames=200', '-fno-splice-calls')): 37,
    # fixed bytes that no loop can take are not paid for by the byte (r363 C1): 63 without
    ('(?:(?>a|b))*cccccccccccccccccccc', 64): 64,
}


def cstr(b):
    return '"' + ''.join('\\%03o' % c for c in b.encode()) + '"'


def alphabet(p, opts):
    """the letters of the texts; \xe9 is the driver's two-byte letter"""
    return ('ab\xe9' if '\xe9' in p else 'abA' if '-i' in opts else '()a' if '\\(' in p else 'abc' if 'c' in p else 'abx' if 'x' in p else 'ab')


def batch(args):
    top, no, pats = args
    d = os.path.join(top, 'b%d' % no)
    os.mkdir(d)
    rows, units, srcs = {}, [], []
    for i, (p, opts) in pats:
        name = 'c%d' % i
        lever = os.path.join(os.path.dirname(BIN), 'pcrec-harness')
        exe = lever if any(o.startswith('--harness') for o in opts) else BIN
        src = os.path.join(d, name + '.c')
        r = subprocess.run([TIMEOUT, '20', exe, '-p', name, '--features', 'all', '--engine=vm',
                            '-fno-req-byte', '--step-budget=20000', *opts, '-o', src, '--pattern', p],
                           capture_output=True, text=True)
        rows[name] = [p, ' '.join(opts), 'refused']
        if r.returncode:
            if r.returncode == 124 or r.returncode < 0 or 'internal' in r.stderr:
                rows[name][2] = 'FAILED rc %d %s' % (r.returncode, r.stderr.strip()[-100:])
            continue
        c = int(re.search(r'\.subject_ceiling = (-?\d+)', open(src).read())[1])
        rows[name][2] = 'stamped'
        caps = int(re.search(r'_NCAPS (\d+)', open(src[:-1] + 'h').read())[1])
        alpha = alphabet(p, opts)
        units.append((name, p, caps, (1 if '-i' in opts else 0) + (2 if 'utf8' in opts else 0), alpha))
        srcs.append(src)
    if not units:
        return rows, ''
    with open(os.path.join(d, 'units.h'), 'w') as f:
        f.write('#ifndef CEIL_HEADERS\n#define CEIL_HEADERS\n')
        for n, p, c, fl, a in units:
            f.write('#include "%s.h"\n#define CEIL_NCAPS_%s %d\n' % (n, n, c))
        f.write('#endif\n')
        for n, p, c, fl, a in units:
            f.write('CEIL_UNIT(%s, %s, %d, %d, "%s", "%s")\n'
                    % (n, cstr(p), len(p.encode()), fl, a.replace('\xe9', '\\351'), OWN.get(p, '')))
    exe = os.path.join(d, 't')
    flags = (['-DCEIL_PCRE2'] + os.environ.get('CEIL_CFLAGS', '').split()) if LIBS else []
    r = subprocess.run([TIMEOUT, '900', CC, '-O1', '-w', '-std=gnu11', *GENCFLAGS, *flags, '-I', d, '-o', exe, DRIVER,
                        *srcs, *LIBS.split()], capture_output=True, text=True)
    if r.returncode:
        return rows, 'FAILED batch %d does not build: %s' % (no, r.stderr[:300])
    r = subprocess.run([TIMEOUT, '900', exe, PAST, os.environ.get('CEIL_WORD', '4')], capture_output=True, text=True, errors='replace')
    return rows, r.stdout + ('' if r.returncode == 0 else '\nFAILED batch %d rc %d %s' % (no, r.returncode, r.stderr[:300]))


def draw(r, n):
    """the fixed cells, then random patterns up to `n`, each with its options"""
    pats = [(p, list(f) if isinstance(f, (list, tuple)) else ['--backtrack-frames=%d' % f] if f else [])
            for p, f in FIXED + list(AT_LEAST)]
    seen = set()
    while len(pats) < n:
        p = Gen(r).pattern()
        if r.random() < .5:    # an open loop round it: most stamps over 1 have one
            p = r.choice(['(?:%s)*', '(%s)+', '(?:%s)*?c', '(?:%s|c)*', 'a(?:%s|b)+']) % p
        mode = r.choice(MODES)
        if 'utf8' in mode:
            p = p.replace('c', '\xe9')
        if p in seen or len(p) > 120 or not re.search(r'[*+(]', p):
            continue
        seen.add(p)
        pats.append((p, ['--backtrack-frames=%d' % r.choice([32, 48, 64, 96])] + r.choice(LEVERS) + mode))
    return pats


def main():
    pats = draw(random.Random(SEED), N)
    items = list(enumerate(pats))
    rows, bad, diff, fails = {}, [], [], []
    with tempfile.TemporaryDirectory(dir=ROOT, prefix='ceil') as top:
        jobs = [(top, k, items[k * BATCH:(k + 1) * BATCH]) for k in range((len(items) + BATCH - 1) // BATCH)]
        with ThreadPoolExecutor(PROCS) as ex:
            for got, out in ex.map(batch, jobs):
                rows.update(got)
                for ln in out.split('\n'):
                    f = ln.split(' ')
                    if f[0] == 'U':
                        rows[f[1]] += [int(x) for x in f[2:]]
                    elif f[0] == 'BAD':
                        bad.append((f[1], f[2], ' '.join(f[3:])))    # .. from START: TEXT
                    elif f[0] == 'DIFF':
                        diff.append((f[1], ' '.join(f[2:])))
                    elif f[0] == 'FAILED':
                        fails.append(ln)
    fails += ['%s: %s' % (k, v[2]) for k, v in rows.items() if v[2].startswith('FAILED')]
    run = {k: v for k, v in rows.items() if len(v) == 7}
    lost = sum(v[2] == 'stamped' for v in rows.values()) - len(run)
    if lost:
        fails.append('%d stamped artifacts have no result line' % lost)
    for k, n, t in bad:
        print('GIVES UP BELOW THE STAMP: %s [%s] stamps %d, gives up at %s %s'
              % (rows[k][0], rows[k][1], rows[k][3], n, t))
    for k, t in diff:
        print('ANSWER DIFFERS from libpcre2: %s [%s] %s' % (rows[k][0], rows[k][1], t))
    for f in fails:
        print(f)
    for i in range(len(FIXED)):
        if len(rows['c%d' % i]) != 7:
            fails.append('FIXED CELL NOT RUN: %s [%s] %s' % tuple(rows['c%d' % i][:3]))
            print(fails[-1])
    for i, want in enumerate(AT_LEAST.values(), len(FIXED)):
        v = rows['c%d' % i]
        if len(v) != 7 or v[3] < want:    # 0 is no stamp: the witness lost its site
            fails.append('STAMP TOO LOW: %s [%s] stamps %s, at least %d expected' % (v[0], v[1], v[3:4], want))
            print(fails[-1])
    if os.environ.get('CEIL_OUT'):
        with open(os.environ['CEIL_OUT'], 'w') as f:
            for k, v in rows.items():
                f.write('\t'.join(map(str, [k] + v)) + '\n')
    more = [v for v in run.values() if v[3] > 1]
    up = [v for v in more if v[4] > 0]
    ratio = sorted(v[4] / v[3] for v in up)
    pop = {'stamped over 1': len(more), 'of them give up past the stamp': len(up),
           'with a call': sum('(?R)' in v[0] or re.search(r'\(\?\d', v[0]) is not None for v in more),
           'with a lookaround': sum(re.search(r'\(\?[=!]|napla', v[0]) is not None for v in more),
           'stamped 1': sum(v[3] == 1 for v in run.values()),
           'stamped 0': sum(v[3] == 0 for v in run.values()),
           'caseless': sum(v[1].endswith('-i') for v in run.values()),
           'utf8': sum(v[1].endswith('utf8') for v in run.values()),
           'answers compared': sum(v[6] for v in run.values())}
    print('population: ' + ', '.join('%s %d' % kv for kv in pop.items()))
    if ratio:
        print('first give-up over the stamp: median %.2f, ninth decile %.2f'
              % (ratio[len(ratio) // 2], ratio[len(ratio) * 9 // 10]))
    if FULL:
        for k, want in FLOORS.items():
            if pop[k] < want and (LIBS or k != 'answers compared'):
                fails.append('population')
                print('POPULATION: %s is %d, floor %d' % (k, pop[k], want))
    sys.exit(1 if bad or diff or fails else 0)


FLOORS = {'stamped over 1': 300, 'of them give up past the stamp': 95, 'with a call': 50,
          'with a lookaround': 45, 'stamped 1': 300, 'stamped 0': 90, 'caseless': 60, 'utf8': 50,
          'answers compared': 1500000}
if __name__ == '__main__':
    main()
