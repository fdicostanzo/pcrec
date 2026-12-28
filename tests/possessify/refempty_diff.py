#!/usr/bin/env python3
"""tests/possessify/refempty_diff.py -- a loop, then things that can be empty
TOGETHER: every short text against libpcre2 and Python (K265).

Possessify lets a loop keep all it took when nothing that follows can begin
with what the loop takes. What follows may then only match by taking nothing,
and the proof needs it to be able to take nothing at the loop's top too. A
reference can take nothing only while its group's text is empty, so a group
whose text a cut has fixed, or one the loop itself sets, breaks that.
run_possdiff.sh missed it: in every reference pattern it has, the group stands
before the loop or cannot be empty.

The second half (K266) is a loop whose BODY can pass a place empty in two ways
that leave a group differently: `(?:b(?:|())k){2}\\1`. Both ways read the same
letters, so "one way through the body" must ask what the ways capture too.

  refempty_diff.py                 the suite's population
  refempty_diff.py --random N [--seed S]   N random patterns instead, half of
                                   them with the reference inside a loop
  refempty_diff.py --file F        one pattern a line
  -v                               every wrong row, not the first 20
The suite runs its `++`/`*+`/atomic rows a second time under
--harness=no-possessify, in the same pool: there the marking walk cannot put
back a cut that the harmless-cut removal took away wrongly.
Env: PCREC, CC, PROCS, GENCFLAGS, PCRE2_CFLAGS, PCRE2_LIBS (run_refempty.sh
resolves them). `PCREC_ARGS` is added to every compile."""
import argparse
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
import concurrent.futures as cf
import itertools
import os
import random
import re
import shlex
import subprocess
import sys
import tempfile
import warnings

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PCREC = os.environ.get('PCREC', os.path.join(ROOT, 'build', 'pcrec'))
LEVER = os.path.join(ROOT, 'tests', 'lib', 'pcrec_lever')     # a --harness= spelling needs it
CC = shlex.split(os.environ.get('CC', 'gcc'))
CFLAGS = shlex.split(os.environ.get('GENCFLAGS', ''))
PCRE2 = shlex.split(os.environ.get('PCRE2_CFLAGS', '') + ' ' + os.environ.get('PCRE2_LIBS', '-lpcre2-8'))
EXTRA = shlex.split(os.environ.get('PCREC_ARGS', ''))
BATCH = 24
KEPT_FLOOR = 150        # loops with nothing to read their groups that stay possessive (157, 2026-12-27)
ARMED_FLOOR = 420       # rows whose stamp says arm B made a loop possessive (438, 2026-12-27)


def rand_pattern(rng):
    """One random pattern: a loop somewhere, groups with and without a cut,
    references, over the letters b, k and c. Empty branches, empty groups and
    lazy counts are written on purpose: two empty ways through one item leave a
    group differently (K266)."""
    names = []

    def atom(d):
        x = rng.random()
        if x < .42 or d > 3:
            return rng.choice('bkkc') if rng.random() < .85 else rng.choice(['[bk]', '[kc]'])
        if x < .62:
            names.append(1)
            return '(' + (alt(d + 1) if rng.random() < .85 else '') + ')'
        if x < .72:
            return '(?>' + alt(d + 1) + ')'
        if x < .80:
            return '(?:' + alt(d + 1) + ')'
        return '\\%d' % rng.randint(1, 3)

    def item(d):
        a = atom(d)
        x = rng.random()
        if x < .45:
            return a
        return a + rng.choice(['+', '*', '?', '{2}', '{1,2}', '+', '*']) + \
            rng.choice(['', '', '', '+', '+', '?'])

    def cat(d):
        return ''.join(item(d) for _ in range(rng.randint(1, 3)))

    def alt(d):
        if rng.random() < .65:
            return cat(d)
        if rng.random() < .4:
            return rng.choice(['|%s', '%s|']) % cat(d)
        return rng.choice('bkc') + cat(d) + '|' + cat(d)

    while True:
        names.clear()
        p = rng.choice(['b+', 'b*', '', '']) + ''.join(item(0) for _ in range(rng.randint(2, 4)))
        n = len(names)
        refs = [int(x) for x in re.findall(r'\\(\d)', p)]
        # short enough that a text of five letters can reach all of it
        if n and refs and max(refs) <= n and len(p) <= 20:
            return p


def rand_refloop(rng):
    """One random pattern of r403 F3's shape: a loop whose body holds a group,
    a loop that may give back and a reference, in any order, the group in a
    loop or a cut of its own now and then."""
    while True:
        g = '(' + rng.choice(['k?', 'k*', 'c?', 'k|', '|k', 'k??', 'c*', 'k?c?', 'k*+', '(?>k?)', 'k']) + ')'
        x = rng.random()
        if x < .25:
            g = '(?:' + rng.choice('bkc') + g + rng.choice(['', '', 'k', 'b']) + ')' + rng.choice(['+', '*', '{1,2}', '{2}', '?'])
        elif x < .32:
            g = '(?>' + g + rng.choice(['', 'c?']) + ')'
        parts = [g, rng.choice(['b+', 'b*', 'b{1,2}', '[bc]+', '(?:bc)+', '(?:bc?)+', 'b+?', 'k+', 'c*']),
                 rng.choice(['\\1', '\\1', '\\1', '(?:\\1|k)', '\\1?', '(?i:\\1)', '(?:\\1){0}', '(\\1)', '(?=\\1)'])]
        parts += rng.choices(['c', 'k', 'b', 'c?', 'k?', '(c?)', 'b+'], k=rng.choice([0, 1, 1, 2]))
        rng.shuffle(parts)
        p = rng.choice(['', '', '', 'b+', 'k?', 'c']) + '(?:' + ''.join(parts) + ')' + \
            rng.choice(['+', '*', '+', '*', '{1,2}', '{2}', '?', '+?', '++', '{2,}']) + \
            rng.choice(['', '', '\\1', 'c\\1', 'k', 'c', 'c?\\1', '$'])
        if len(p) <= 34:
            return p


def cquote(b):
    return '"' + ''.join('\\%03o' % x for x in b) + '"'


def run_batch(job):
    """Compiles one batch and returns its list of result tuples."""
    rows, tmp = job
    d = tempfile.mkdtemp(dir=tmp)
    refused, inc, table = [], [], []
    for r in rows:
        px = 'p%d' % r['i']
        cmd = ['bash', LEVER, PCREC, '-p', px, '--features', 'all'] + r['args'] + EXTRA + \
              ['-o', '-', '--pattern', r['p']]
        c = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if c.returncode:
            refused.append(('refused', r['i'], c.stderr.strip().split('\n')[0]))
            continue
        r['arms'] = int(re.search(r'_VM_POSS_ARMS 0x([0-9a-f]+)u', c.stdout).group(1), 16) \
            if '_VM_POSS_ARMS' in c.stdout else 0
        st = re.search(r'_VM_STRATS 0x([0-9a-f]+)u?', c.stdout)
        r['kept'] = r['keeps'] and bool(st) and bool(int(st.group(1), 16) & 1)
        inc.append(c.stdout)
        table.append('{ %d, %s_search, %s_NCAPS, %s, %d, %s, %d },' % (
            r['i'], px, px.upper(), cquote(r['p'].encode()), r['utf'],
            cquote(r['alpha'].encode()), r['ml']))
    if not table:
        return refused
    with open(os.path.join(d, 'arts.inc'), 'w') as f:
        f.write('\n'.join(inc) + '\nstatic const Row ROWS[] = {\n' + '\n'.join(table) + '\n};\n')
    exe = os.path.join(d, 't')
    c = subprocess.run(CC + ['-std=gnu11', '-O1', '-w'] + CFLAGS +
                       ['-I', d, '-o', exe, os.path.join(HERE, 'refempty_driver.c')] + PCRE2,
                       capture_output=True, text=True, timeout=600)
    if c.returncode:
        return refused + [('broken', r['i'], 'cc: ' + c.stderr[-300:]) for r in rows]
    ans = os.path.join(d, 'ans')
    c = subprocess.run([exe, ans], capture_output=True, timeout=600)
    if c.returncode:
        return refused + [('broken', r['i'], 'driver rc %d' % c.returncode) for r in rows]
    out, byi = list(refused), {r['i']: r for r in rows}
    with open(ans, 'rb') as f:
        for line in c.stdout.decode('utf-8', 'replace').splitlines():
            t = line.split('\t')
            r = byi[int(t[1])]
            if t[0] == 'bad':
                out.append(('broken', r['i'], t[2]))
                continue
            cells = int(t[2])
            ncap = 1 + re.compile(r['p'].replace('(?J)', '')).groups if r['py'] else 0
            py = None       # a batch is all Python's or none of it (main), so the file is read in step
            if r['py']:
                py = py_check(r, f.read(2 * ncap * cells))
            out.append(('row', r['i'], cells, int(t[3]), int(t[4]), t[5:], py, r['arms'], r['kept']))
    return out


def py_check(r, blob):
    """Python's answers over the row's cells against libpcre2's: how many
    differ, and the first."""
    rx = re.compile(r['p'])
    w = 2 * (rx.groups + 1)
    none = b'\xff' * w
    at, bad, first = 0, 0, None
    for n in range(r['ml'] + 1):
        for tup in itertools.product(r['alpha'], repeat=n):
            s = ''.join(tup)
            for st in range(n + 1):
                m = rx.search(s, st)
                got = bytes([x & 0xff for sp in m.regs for x in sp]) if m else none
                if got != blob[at:at + w]:
                    bad += 1
                    first = first or (s, st, got.hex(), blob[at:at + w].hex())
                at += w
    return bad, first


def py_can(p):
    try:
        re.compile(p)
        return not re.search(r'\(\?J\)|\(\?&|\(\?\d|\\K|\$|\(\?\|', p)
    except (re.error, RecursionError):
        return False


# The families. Each is a full product, so a plant in any one clause of
# possessify's `cap_index` meets patterns that need that clause.
LOOPS = ['b+', 'b*', 'b{1,2}', '(?:bc)+', '[bc]+', 'b+?']
# (group, the number the reference names); the first four have no cut
GROUPS = [('(k*)', 1), ('(k?)', 1), ('(?:(k*))', 1), ('(k*|c)', 1),
          ('(k*+)', 1), ('(k?+)', 1), ('(?>(k*))', 1), ('((?>k*)c?)', 1),
          ('(c?(?>k?))', 1), ('(?>(k)|(c*))', 2), ('(?>k|(c*))', 1),
          ('((k*+))', 1), ('((k*+)c?)', 1)]
REFS = ['\\%d', '(?i:\\%d)', '(?:\\%d)', '(?>\\%d)', '\\%d\\%d', '(?:\\%d|kk)', 'c?\\%d',
        '\\%d$', '\\%dc', '(\\%d)']
# loops that set the group themselves
BODIES = [('b(c?)k', 1), ('b(?>(c?))k', 1), ('(b(c?)k)', 2), ('bk(c?)b', 1), ('b(c*)k', 1)]
COUNTS = ['+', '*', '{1,2}', '{2}', '?', '+?', '++']
# shapes that fit neither product
OTHER = [
    '(?:cb+|(?>(?:\\1|k)(k*))){4}', '(?:cb+|(?>(?:\\1|k)(k*))){3}',
    '(?>b+(k*+)\\1|bbk)c', '(?>b+(k*)\\1|bbk)c',
    '(?J)b+(?<n>k)?+(?<n>)\\k<n>', '(?J)b+(?<n>k)?(?<n>)\\k<n>',
    '(?J)b+(?<n>k*+)(?<n>c?)\\k<n>', '(?J)(?:b(?<n>c)?k)+(?<n>)\\k<n>',
    '(b+(k*+)\\2)(?1)?', '(?(DEFINE)(b+(k*+)\\2))(?1)c?', '(?:b+(k*+)\\1)+',
    '(b+(k*+))\\2', '(b*(k*+))\\1', '(b+)(k*+)\\2\\1', '(k*+)b+\\1', '(k?)b+\\1',
    'b+(?=(k*))\\1', 'b+(?=(k*)\\1)', 'b+(k*+)(?=\\1)', 'b+(k*+)(?!\\1c)',
    'b*+(k*+)\\1', '(?>b+)(k*+)\\1', '(?>(?:b(c?)k)+)\\1',
    'b+((k*+)|c)\\2', 'b+(?:(k*+)|c)\\1',
    # review r409 F1: the loop that sets the group BESIDE the loop that holds the reference
    '(?:b(c?)k)+(?:c\\1)*\\1',
    '(?:b(c?)k)+(?:k+\\1)*\\1',
    '(?:b(c?)k)+(?:c\\1)?\\1',
    '(?:c\\1)*(?:b(c?)k)+\\1',
    # review r403
    'b+(k*+)\\1|c\\1', '(?:b+(k*+)\\1|kk\\1)', 'b+(k*+)\\1(?:c\\1)?',
    '(?:b(c?)k)+\\1|k\\1', '(?J)b+(?<n>k)?+(?<n>)\\k<n>|c\\k<n>',
    '(?J)b+(?<n>k*+)(?<n>c?)\\k<n>|c\\k<n>',
    '(?J)c\\k<n>k|b+(?<n>k)?+(?<n>)\\k<n>|k\\k<n>',
    'b++(k*+)\\1', '(?:b(c?)k)++\\1', '(?>b+)(k*+)\\1|bbk',
    '(?:(k?)b+\\1)+', '(?:(k?)b+\\1)+c\\1',
    'b+((?2))\\1(?(DEFINE)(k*+))', 'b+(?=(k*+))\\1', 'b+(?=(k*+))c?\\1',
    '(?:cb+\\1|(?=(k*))k)+', '(?:c(k?)){2}b+\\1', '(?:(?:b(c?)k){2})+\\1',
    '(?:(?:b(c?)k){1})+\\1', '(?:b(c?)k){0}b+(k*+)\\2',
    '(?>[bc]+(k*+)\\1|bbk)c', '(b+(k*+)\\2|bbk)++c',
]
# r403 F3. Loops whose BODY holds a reference, so they never give back (`%s`:
# the count), then what follows. From the fifth on the body has a loop or a cut
# of its own around the group, which still counts; the last three have a
# reference no text goes through, a cut that is no reference, and a call.
REFLOOPS = ['(?:c(k?)b+\\1)%s', '(?:(k?)cb+\\1)%s', '(?:cb+(k*)\\1)%s', '(?:c\\1b+(k?))%s',
            '(?:c(?:b(c?)k)+\\1)%s', '(?:c(?:b(c?)k)*(?:\\1|k))%s', '(?:cb+(k*+)\\1)%s',
            '(?:cb+(?>(k?))\\1)%s', '(?:c(k*+)b+\\1)%s',
            '(?:b(c?)k(?:\\1){0})%s', '(?:b(c?)(?>k))%s', '(?:b(c?)k(?1){0})%s']
REFLOOP_COUNTS = ['+', '*', '{1,2}', '{2}', '+?', '++']
REFLOOP_TAILS = ['', '\\1', 'c?\\1', 'k', 'b+\\1']
# Python answers these two differently from libpcre2 (r403, cause not looked
# for), so only libpcre2 judges them.
PY_DIFFERS = ['(ck*?|k*+b){2}+\\1+',
              '(?:b++|(?:((?>k|))){2}(?:\\1|c)){0,3}(?i:\\1)']
OTHER += PY_DIFFERS
# the rows that write a cut are run a second time with possessify denied;
# DENIED_FLOOR is how many there are at least (1635, 2026-12-27)
CUTS = re.compile(r'[+*?}]\+|\(\?>')
DENY = '--harness=no-possessify'
DENIED_FLOOR = 1600


# K266. Items a loop's body can pass empty: in two ways that leave the group
# differently, then (from `(?:(c)|)` on) in one way or in two that agree.
WAYS = ['(?:|())', '()??', '(c?)??', '(?:|(c?))', '(c?)?', '(?:()|)', '(c?){2}', '(c?){1,2}?',
        '(c?)*', '(c?)*?', '((c)?)?', '((c?))??', '(?:c|())??', '(?:|()(?:|()))', '(?:(?:|c)|())', '(?:(c?)|)',
        '(?:|()\\b)', '(?:c??(?:|()))', '(?:|c?())',
        '(?:(c)|)', '(?:|(c)){2}', '(?>|())', '(?:(c)|c?)', '(){1}', '(c)??']
WAY_LOOPS = ['(?:%sb){2}', '(?:b%sk)+', '(?:%sb)*', '(?:%sb){1,2}?', '(?:%sb){2}+', '(?:%sb)++',
             '(?:(?:%sb){2}c?)+']
WAY_READS = ['\\1', 'c\\1', '(?!\\1)', '(?i:\\1)k', '']
WAY_OTHER = [
    '(?:(?:%sb){2}\\1c?){1,2}', '(?>(?:%sb){2})\\1', '((?:%sb){2}\\2)(?1)?',
    '(?:%sb){2}(?&r)(?(DEFINE)(?<r>\\1))', '(?:%sb){2}(?=(\\1))',
]
NAMED = ['(?J)(?:b(?:(?<n>)|(?<n>c?))k){2}k\\k<n>', '(?J)(?:(?:|(?<n>))b){2}(?<n>k)?+\\k<n>',
         '(?J)(?<n>k)?(?:(?:|(?<n>))b){2}\\k<n>', '(?J)(?:(?:(?<n>c)|(?<n>)|)b){2}\\k<n>c']


def ways():
    """K266's rows. One with nothing to read its groups must KEEP its loop
    possessive (`keeps`), and is asked of the VM, the only engine with one."""
    out = [((l % w) + r, 'bkc', '', r == '' and l[-1] != '?')
           for w, l, r in itertools.product(WAYS, WAY_LOOPS, WAY_READS)]
    out += [(o.replace('%s', w), 'bkc', '', False) for w in WAYS for o in WAY_OTHER
            if o[0:2] != '((' or w.count('(') - w.count('(?') == 1]
    out += [(p, 'bkc', '', False) for p in NAMED]
    return out + [(p.replace('c', '\u00e9'), 'bk\u00e9', 'utf8', k) for p, _, _, k in out[::9]
                  if 'DEFINE' not in p]


def population():
    """The suite's rows: (pattern, alphabet, encoding[, keeps])."""
    out = []
    for q, (g, n) in itertools.product(LOOPS, GROUPS):
        out += [(q + g + r.replace('%d', str(n)), 'bkc', '') for r in REFS]
    for (b, n), c in itertools.product(BODIES, COUNTS):
        q = b + c if b[0] == '(' else '(?:' + b + ')' + c
        out += [(q + r.replace('%d', str(n)), 'bkc', '') for r in REFS]
    out += [(p, 'bkc', '') for p in OTHER]
    out += [(m % c + t, 'bkc', '') for m, c, t in
            itertools.product(REFLOOPS, REFLOOP_COUNTS, REFLOOP_TAILS)]
    # utf8: one in five, with a two-byte character for `c`
    out += [(p.replace('c', '\u00e9'), 'bk\u00e9', 'utf8') for p, _, _ in out[::5]]
    out += ways()
    rng = random.Random(265)
    return out + [(p, 'bkc', '') for p in dict.fromkeys(rand_pattern(rng) for _ in range(400))]


def main():
    warnings.simplefilter('ignore')
    ap = argparse.ArgumentParser()
    ap.add_argument('--random', type=int)
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--file')
    ap.add_argument('--ml', type=int, default=5)
    ap.add_argument('-v', action='store_true')
    a = ap.parse_args()
    if a.random:
        rng = random.Random(a.seed)
        pats = [(p, 'bkc', '') for p in dict.fromkeys(
            (rand_pattern, rand_refloop)[i & 1](rng) for i in range(a.random))]
    elif a.file:
        with open(a.file) as f:
            pats = [(p.rstrip('\n'), 'bkc', '') for p in f if p.strip()]
    else:
        pats = population()
    rows = []
    for i, (p, alpha, enc, *keeps) in enumerate(pats):
        utf = enc == 'utf8'
        keeps = keeps == [True]
        rows.append(dict(i=i, p=p, alpha=alpha, utf=int(utf), ml=a.ml,
                         args=(['-e', 'utf8'] if utf else []) + (['--engine=vm'] if keeps else []),
                         keeps=keeps, kept=False, py=not utf and p not in PY_DIFFERS and py_can(p)))
    denied = 0
    if not (a.random or a.file):
        for r in [r for r in rows if CUTS.search(r['p'])]:
            rows.append(dict(r, i=len(rows), args=r['args'] + [DENY], py=False, keeps=False))
            denied += 1
    procs = int(os.environ.get('PROCS') or os.cpu_count())
    res = []
    with tempfile.TemporaryDirectory(prefix='refempty.') as tmp:
        groups = [[r for r in rows if r['py']], [r for r in rows if not r['py']]]
        jobs = [(g[i:i + BATCH], tmp) for g in groups for i in range(0, len(g), BATCH)]
        with cf.ProcessPoolExecutor(procs) as ex:
            for x in ex.map(run_batch, jobs):
                res += x
    kind = {k: [x for x in res if x[0] == k] for k in ('row', 'refused', 'broken')}
    wrong = [x for x in kind['row'] if x[4]]
    pybad = [x for x in kind['row'] if x[6] and x[6][0]]
    for x in wrong if a.v else wrong[:20]:
        r = rows[x[1]]
        print('WRONG %s%s  %d of %d  %s' % (
            r['p'], '  [%s]' % DENY if DENY in r['args'] else '', x[4], x[2], ' '.join(x[5])))
    for x in pybad if a.v else pybad[:20]:
        print('PYTHON-DIFFERS %s  %d  %s' % (rows[x[1]]['p'], x[6][0], x[6][1]))
    for x in kind['broken'][:20]:
        print('BROKEN %s  %s' % (rows[x[1]]['p'], x[2]))
    print('refempty: %d patterns, %d compared, %d refused by pcrec, %d broken' % (
        len(rows), len(kind['row']), len(kind['refused']), len(kind['broken'])))
    print('refempty: %d cells, %d matched; %d rows checked with Python too, %d differ' % (
        sum(x[2] for x in kind['row']), sum(x[3] for x in kind['row']),
        sum(1 for x in kind['row'] if x[6]), len(pybad)))
    armed = sum(1 for x in kind['row'] if x[7] & 4)
    print('refempty: %d rows a reference made possessive; %d patterns WRONG' % (armed, len(wrong)))
    keeps, kept = sum(1 for r in rows if r['keeps']), sum(1 for x in kind['row'] if x[8])
    print('refempty: %d loops whose groups nothing reads, %d possessive' % (keeps, kept))
    print('refempty: %d rows run again with %s' % (denied, DENY))
    fails = len(wrong) + len(kind['broken'])
    lost = len(rows) - len(kind['row']) - len(kind['broken'])
    if a.random or a.file:
        print('refempty: %d refused or lost' % lost)
        return 1 if fails else 0
    # The suite's population is fixed, so every row must be compared, and the
    # arm must still fire on the rows it is right about.
    if lost:
        print('FAIL: %d of the suite\'s patterns were not compared' % lost)
        for x in kind['refused'][:5]:
            print('  refused: %s  %s' % (rows[x[1]]['p'], x[2]))
        fails += lost
    if pybad:
        print('FAIL: Python and libpcre2 differ on %d rows' % len(pybad))
        fails += len(pybad)
    if denied < DENIED_FLOOR:
        print('FAIL: %d rows ran with %s, the floor is %d' % (denied, DENY, DENIED_FLOOR))
        fails += 1
    if armed < ARMED_FLOOR and not EXTRA:
        print('FAIL: the arm fires on %d rows, the floor is %d' % (armed, ARMED_FLOOR))
        fails += 1
    if kept < KEPT_FLOOR and not EXTRA:
        print('FAIL: %d loops whose groups nothing reads are possessive, the floor is %d' % (kept, KEPT_FLOOR))
        fails += 1
    print('checks passed: %d' % (len(rows) - len(wrong) - len(kind['broken']) - lost))
    print('checks failed: %d' % fails)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
