#!/usr/bin/env python3
"""tests/captures/fixed_check.py -- [ENG-TDFA] U4c: a DFA artifact reports its groups, every one at the place an engine
outside pcrec gives it (docs/design/dfa_engine/fixcap_design.md section 4.6).

What is compared, for every subject: the search from every start, match-here at every start, find-all one match at a
time and three at a time, and the whole text (the artifact of `(?:P)\\z`); every group of every match, and that nothing is
written where there is no match (fixed_drv.c). The expected answers come from libpcre2 (fixed_oracle.c), and for a program
with an `&`, which PCRE2 does not have, from the brute-force definition below. None comes from pcrec.

Populations, each counted and held to a floor:
  cases    fixed_cases.tsv, by hand: one row or more per arm of the arithmetic; the `refused` arm holds the whole message
  corpus   every distinct pattern of tests/**/*.rxt that pcrec's `--engine=dfa` compiles into an artifact that writes a group's
           place. pcrec says WHICH patterns those are; it says nothing about the answer. --stride N takes one in N of them
  amp      the `&` programs, against the definition

Subjects of a corpus pattern: its block's own, the same cut, joined and surrounded, and short strings over their characters.

Usage: fixed_check.py PCREC WORKDIR [--only cases,corpus,amp] [--stride N] [-j N] [--dump-cases FILE] [--from FILE]
  --from FILE  more patterns with exactly these subjects, a line `opts TAB pattern_hex TAB subject_hex,..` each (the opt-in census run)
Env: CC, GENCFLAGS, PCRE2_CFLAGS, PCRE2_LIBS. Prints PASS:/FAIL: lines and the trailer; exit 1 on a FAIL."""
import argparse, collections, itertools, os, random, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.dirname(HERE)
ROOT = os.path.dirname(TESTS)
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import emit_sweep  # noqa: E402  (corpus_rows, the one walk of the corpus: known_issues K257)
# what the compile of 2026-12-25 gives, less a margin: a fall means the population was lost, not that an answer is wrong
FLOOR = {'cases': 40, 'arms': 26, 'byte': 430, 'utf8': 22, 'matched': 0.93, 'whole': 0.95, 'amp': 9}
# a group's own place in the emitted text (the fill's `per-group` row)
PLACE = re.compile(rb'\n *capture_spans(?:_out)?\[[1-9]\d*\]\[[01]\] = \(ptrdiff_t\)')

npass = nfail = 0
def ok(m):
    global npass
    npass += 1
    print('PASS: ' + m)
def bad(m):
    global nfail
    nfail += 1
    print('FAIL: ' + m)


def secs(what):
    """The suite's own budget for one compile or run (tests/lib/gen_timeout.sh)."""
    return float(subprocess.run(['bash', os.path.join(TESTS, 'lib', 'gen_timeout.sh'), what],
                                capture_output=True, text=True, check=True).stdout)


class Tools:
    def __init__(self, pcrec, work):
        self.pcrec, self.work = pcrec, work
        self.cc = shlex.split(os.environ.get('CC') or 'gcc')
        self.cflags = shlex.split(os.environ.get('GENCFLAGS') or '-O1 -std=gnu11 -Wall -Wextra -Werror')
        self.t_cc, self.t_run = secs('secs'), secs('runsecs')
        self.oracle = os.path.join(work, 'oracle')
        subprocess.run(self.cc + self.cflags + shlex.split(os.environ.get('PCRE2_CFLAGS', '')) +
                       ['-o', self.oracle, os.path.join(HERE, 'fixed_oracle.c')] +
                       shlex.split(os.environ.get('PCRE2_LIBS') or '-lpcre2-8'), check=True)

    def emit(self, prefix, opts, pat, out, feats='all', engine='dfa'):
        """pcrec's compile: (returncode, artifact bytes, message)."""
        a = [self.pcrec, '-p', prefix, '--features', feats, '--engine=' + engine, '-o', '-']
        a += (['-e', 'utf8'] if 'u' in opts else []) + (['-i'] if 'i' in opts else []) + (['--ucp'] if 'p' in opts else [])
        r = subprocess.run(a + ['--pattern', pat], capture_output=True, timeout=self.t_cc)
        if out and r.returncode == 0:
            with open(out, 'wb') as f: f.write(r.stdout)
        return r.returncode, r.stdout, r.stderr.decode('utf8', 'replace').strip()


def answers(t, name, opts, pat, subs, feats='all', engine='dfa', on='dfa'):
    """(pcrec's lines, has the whole-text column, the artifact) for one pattern, or a string saying what went wrong."""
    d = os.path.join(t.work, name)
    os.makedirs(d, exist_ok=True)
    rc, art, msg = t.emit('rx', opts, pat, d + '/rx.c', feats, engine)
    if rc: return 'refused: ' + msg
    if b'\n#define RX_ENGINE "%s"' % on.encode() not in art: return 'not a %s artifact' % on.upper()
    # a leading (*VERB) must stay first
    head = re.match(rb'(?:\(\*[A-Z_0-9=]+\))*', pat).group()
    wrc, _, _ = t.emit('wh', opts, head + b'(?:' + pat[len(head):] + b')\\z', d + '/wh.c', feats, engine)
    c = t.cc + t.cflags + ['-DART="%s/rx.c"' % d] + (['-DWHOLE="%s/wh.c"' % d] if wrc == 0 else [])
    r = subprocess.run(c + ['-o', d + '/drv', os.path.join(HERE, 'fixed_drv.c')], capture_output=True, text=True, timeout=t.t_cc)
    if r.returncode: return 'does not build: ' + r.stderr[:600]
    r = subprocess.run([d + '/drv', opts], input=feed(subs), capture_output=True, text=True, timeout=t.t_run)
    if r.returncode: return 'the matcher ended with %d: %s' % (r.returncode, r.stderr[:600])
    return r.stdout.split('\n')[:-1], wrc == 0, art


def feed(subs): return ''.join(s.hex() + '\n' for s in subs)


def libpcre2(t, opts, pat, subs):
    r = subprocess.run([t.oracle, opts, pat.hex()], input=feed(subs), capture_output=True, text=True, timeout=t.t_run)
    return r.stdout.split('\n')[:-1] if r.returncode == 0 else 'libpcre2: ' + r.stderr.strip()


COLS = ('search', 'match-here', 'find-all', 'find-all by 3', 'whole')
Verdict = collections.namedtuple('Verdict', 'why matches whole nsub')
def compare(got, want, subs):
    """Verdict for one pattern: `why` None when every column of every subject is equal."""
    if isinstance(got, str): return Verdict(got, 0, False, 0)
    if isinstance(want, str): return Verdict(want, 0, False, 0)
    lines, whole, _ = got
    if len(lines) != len(subs) or len(want) != len(subs):
        return Verdict('%d answers, %d expected, for %d subjects' % (len(lines), len(want), len(subs)), 0, whole, 0)
    n = 0
    for s, g, w in zip(subs, lines, want):
        gc, wc = g.split('|'), w.split('|')
        for i in range(5 if whole else 4):
            if gc[i] != wc[i]: return Verdict('%s on %r: pcrec%s, expected%s' % (COLS[i], s, gc[i], wc[i]), n, whole, len(subs))
        n += wc[2].count(' ') - 1
    return Verdict(None, n, whole, len(subs))


def valid(s, opts):
    if 'u' not in opts: return True
    try: s.decode('utf8'); return True
    except UnicodeDecodeError: return False


def near(subs, opts, pat, most=150):
    """The given subjects, then others near them; the same for the same pattern in every run."""
    rnd = random.Random(pat)
    subs = [s for s in dict.fromkeys(subs) if len(s) <= 48 and valid(s, opts)]
    base = subs[:16] or [b'']
    text = [s.decode('utf8') if 'u' in opts else s.decode('latin-1') for s in base]
    enc = 'utf8' if 'u' in opts else 'latin-1'
    alpha = list(dict.fromkeys(''.join(text)))[:9] + ['a', ' ', '\n'] + (['é', '€'] if 'u' in opts else [])
    out = list(subs)
    for x in text:
        for y in (x + x, x[1:], x[:-1], x + ' ' + x, rnd.choice(alpha) + x + rnd.choice(alpha), x + '\n'):
            out.append(y.encode(enc))
    for n in range(3):
        out += [''.join(p).encode(enc) for p in itertools.product(alpha[:7], repeat=n)]
    while len(out) < 2 * most:
        k = rnd.randint(1, 10)
        out.append(''.join(rnd.choice(alpha) for _ in range(k)).encode(enc))
    return [s for s in dict.fromkeys(out) if len(s) <= 100][:most]


# ---- the corpus population ----
SUBJ = re.compile(rb'(?:m|n|ms|ns|mg)\b[^"]*"((?:[^"\\]|\\.)*)"')
ESC = {b'n': b'\n', b't': b'\t', b'r': b'\r', b'f': b'\f', b'v': b'\v', b'"': b'"', b'\\': b'\\'}
def unesc(s):
    return re.sub(rb'\\(x[0-9a-fA-F]{2}|.)', lambda m: bytes([int(m[1][1:], 16)]) if m[1][:1] == b'x' and len(m[1]) == 3
                  else ESC.get(m[1], m[1]), s, flags=re.S)
def walk_order(item):
    """os.walk's order: a directory's own files before its subdirectories. The subjects of a pattern seen in two files are
    joined in this order and `near` takes the first ones, so it is part of what is asked."""
    *dirs, name = item[0].split(os.sep)
    return [(1, d) for d in dirs] + [(0, name)]
def corpus(t):
    """[(opts, pattern, the block's subjects)] of every distinct pattern with a `(`, read through the one shared walk."""
    out, lines = collections.OrderedDict(), {}
    for rel, row in sorted(emit_sweep.corpus_rows(t.pcrec, ROOT, t.t_cc), key=walk_order):
        pat = emit_sweep.decode_escape(row['pattern'])
        if b'(' not in pat or b'\0' in pat: continue
        fl = row['flags']
        opts = ('u' if row['encoding'].startswith('utf') else '') + ('i' if 'i' in fl else '') + ('p' if 'u' in fl else '')
        subs = out.setdefault((opts or '-', pat), [])
        if rel not in lines:
            with open(os.path.join(ROOT, rel), 'rb') as f: lines[rel] = f.read().split(b'\n')
        for x in lines[rel][int(row['line']):]:
            if x.startswith(b'pattern'): break
            m = SUBJ.match(x)
            if m: subs.append(unesc(m[1]))
    return [(o, p, s) for (o, p), s in out.items()]


# ---- `&`, by its definition (docs/spec/pattern_language.md 7.13) ----
# (pattern, the left operand, the filters that must match the stretch, those that must not, alphabet). Every left operand
# here takes its longest end first and matches no empty text, so the definition is: the leftmost start, its longest end that
# every filter accepts. Python's `re` gives the operand's groups on that stretch.
AMP = [('(ab)c&[a-c]+', '(ab)c', ['[a-c]+'], [], 'abcx'), ('(a+)b&a*b', '(a+)b', ['a*b'], [], 'abx'),
       ('(a+)&aa', '(a+)', ['aa'], [], 'ab'), ('x(a)&..', 'x(a)', ['..'], [], 'xab'),
       ('(a*b)&~aab', '(a*b)', [], ['aab'], 'ab'), ('a(b+)c&.{4}', 'a(b+)c', ['.{4}'], [], 'abc'),
       ('(a)[ab]*(b)&~(?:ab)*', '(a)[ab]*(b)', [], ['(?:ab)*'], 'ab'),
       ('(?:(a)b)+&.{4}', '(?:(a)b)+', ['.{4}'], [], 'abx'), ('((a)[ab]*)&.*b&~.b', '((a)[ab]*)', ['.*b'], ['.b'], 'abx'),
       ('(?<l>x[a-b]*)y&~.{3}', '(?P<l>x[a-b]*)y', [], ['.{3}'], 'xaby')]
AMP_REFUSED = [('(a)b&(c|a)b', 5), ('(a+)(b+)&a*b', 0), ('(a)&~(b)', 5), ('x(a)b(c|d)?&x.*', 5), ('(a)b&(?<n>a)b', 5),
               ('(a)(?:b(c)|d)&...?', 7)]
def definition(A, yes, no, subs):
    A, yes, no = re.compile(A), [re.compile(x) for x in yes], [re.compile(x) for x in no]
    def at(s, a):
        for b in range(len(s), a, -1):
            x = s[a:b]
            m = A.fullmatch(x)
            if m and all(y.fullmatch(x) for y in yes) and not any(y.fullmatch(x) for y in no):
                return ' ' + ';'.join('~' if p < 0 else '%d,%d' % (a + p, a + q) for p, q in m.regs), b
        return None
    def search(s, a): return next((m for m in (at(s, i) for i in range(a, len(s) + 1)) if m), None)
    out = []
    for s in subs:
        s = s.decode()
        c = [''.join((f(s, i) or (' -',))[0] for i in range(len(s) + 1)) for f in (search, at)]
        every, m = '', search(s, 0)
        while m: every += m[0]; m = search(s, m[1])
        x = A.fullmatch(s)
        w = at(s, 0)
        c += [every + ' -', every + ' -', w[0] if w and w[1] == len(s) else ' -']
        out.append('|'.join(c))
    return out


def report(what, rows, verdicts):
    """One FAIL per wrong pattern, five at most; the number wrong."""
    wrong = [(r, v) for r, v in zip(rows, verdicts) if v.why]
    for r, v in wrong[:5]: bad('%s: %s %r: %s' % (what, r[0], r[1], v.why))
    if len(wrong) > 5: bad('%s: %d more patterns are wrong' % (what, len(wrong) - 5))
    return len(wrong)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pcrec'); ap.add_argument('work')
    ap.add_argument('--only', default='cases,corpus,amp')
    ap.add_argument('--stride', type=int, default=1)
    ap.add_argument('--from', dest='more')
    ap.add_argument('-j', type=int, default=os.cpu_count() or 4)
    a = ap.parse_args()
    t = Tools(os.path.abspath(a.pcrec), os.path.abspath(a.work))
    only = a.only.split(',')
    with ThreadPoolExecutor(a.j) as pool:
        def run(tag, rows):
            """rows: (opts, pattern, subjects, engine)"""
            def one(ir):
                i, (opts, pat, subs, eng) = ir
                try: return compare(answers(t, '%s%d' % (tag, i), opts, pat, subs, engine=eng), libpcre2(t, opts, pat, subs), subs)
                except subprocess.TimeoutExpired as e: return Verdict('ran out of time: %s' % e.cmd[0], 0, False, 0)
            return list(pool.map(one, enumerate(rows)))
        if 'cases' in only:
            rows, arm_of, refuse, arms = [], [], [], set()
            for l in open(os.path.join(HERE, 'fixed_cases.tsv'), encoding='utf8'):
                if l.startswith('#') or not l.strip(): continue
                arm, opts, pat, subs = l.rstrip('\n').split('\t')
                p = pat.encode('utf8')
                arms.add(arm)
                if arm == 'refused': refuse.append((opts, p, subs)); continue
                text = [x.encode('latin-1', 'backslashreplace').decode('unicode_escape') for x in subs.split('|')]
                arm_of.append(arm)
                given = [x.encode('utf8') for x in text]
                # `near` drops a long subject; a row that writes one is asked it (a large constant needs it)
                rows.append((opts, p, near(given, opts, p) + [x for x in given if len(x) > 48], 'auto' if arm == 'no-vm' else 'dfa'))
            v = run('case', rows)
            whole = [r[1] for r, arm in zip(rows, arm_of) if arm == 'split' and
                     b'\n#define RX_COMPOUND "split"' not in t.emit('rx', r[0], r[1], None)[1]]
            if whole: bad('cases: a `split` pattern whose artifact is not one: %r' % whole)
            quiet = [r[1] for r, x in zip(rows, v) if not x.matches]
            w = report('cases', rows, v)
            if quiet != [b'((?=abc)z)', b'(a)?(?!)b']: bad('cases: matched on no text: %r' % quiet)
            if len(rows) < FLOOR['cases'] or len(arms) < FLOOR['arms']: bad('cases: %d rows in %d arms' % (len(rows), len(arms)))
            elif not w:
                ok('cases: %d patterns in %d arms, %d subjects, %d matches: every group as libpcre2 has it' %
                   (len(rows), len(arms) - 1, sum(x.nsub for x in v), sum(x.matches for x in v)))
            # nobody asked: the VM keeps the pattern, unless no match can set a group
            asked = [r for r, arm in zip(rows, arm_of) if arm not in ('no-vm', 'never', 'dead-only')]
            moved = [r[1] for r in asked if b'\n#define RX_ENGINE "vm"' not in t.emit('rx', r[0], r[1], None, engine='auto')[1]]
            if moved or len(asked) < 35: bad('unasked: not on the VM by default: %r (of %d)' % (moved, len(asked)))
            else: ok('unasked: %d of the same patterns are on the VM where nobody asks for the DFA' % len(asked))
            n = 0
            for opts, p, want in refuse:
                rc, _, msg = t.emit('rx', opts, p, None)
                if rc != 1 or msg != 'pcrec: ' + want: bad('refused: %r: exit %d, %s' % (p, rc, msg))
                else: n += 1
            if n and n == len(refuse): ok('refused: %d patterns with a group at no fixed place, each with its whole message' % n)
        if 'corpus' in only or a.more:
            rows = []
            if 'corpus' in only:
                pop = corpus(t)
                arts = list(pool.map(lambda r: t.emit('rx', r[0], r[1], None)[1], pop))
                # one that also has moving groups is moving_check.py's
                fixed = [r for r, x in zip(pop, arts) if PLACE.search(x) and b'__groups(const' not in x]
                nu = sum('u' in r[0] for r in fixed)
                if len(fixed) - nu < FLOOR['byte'] or nu < FLOOR['utf8']:
                    bad('corpus: of %d patterns with a `(` only %d byte and %d utf8 ones report a group at a fixed place' %
                        (len(pop), len(fixed) - nu, nu))
                else: ok('corpus: %d of %d patterns with a `(` report a group at a fixed place, %d of them in utf8' % (len(fixed), len(pop), nu))
                rows = [(o, p, near(s, o, p), 'dfa') for o, p, s in fixed[::a.stride]]
            if a.more:
                for l in open(a.more):
                    o, p, s = l.rstrip('\n').split('\t')
                    p = bytes.fromhex(p)
                    rows.append((o, p, [bytes.fromhex(x) for x in s.split(',')], 'dfa'))
            v = run('corpus', rows)
            w = report('corpus', rows, v)
            hit, wh = sum(x.matches > 0 for x in v), sum(x.whole for x in v)
            if hit < FLOOR['matched'] * len(rows) or wh < FLOOR['whole'] * len(rows):
                bad('corpus: of %d patterns only %d matched on a subject and %d have the whole-text column' % (len(rows), hit, wh))
            elif not w:
                ok('corpus: %d patterns, %d subjects, %d matches (%d patterns matched, %d with the whole-text column): every group as '
                   'libpcre2 has it' % (len(rows), sum(x.nsub for x in v), sum(x.matches for x in v), hit, wh))
            for r, x in zip(rows, v):
                if not x.matches and not x.why: print('note: matched on no subject: %s %r' % (r[0], r[1]))
        if 'amp' in only:
            def one(ir):
                i, (pat, A, yes, no, alpha) = ir
                subs = [''.join(p).encode() for n in range(7 if len(alpha) < 3 else 6) for p in itertools.product(alpha, repeat=n)]
                return compare(answers(t, 'amp%d' % i, '-', pat.encode(), subs, 'all,bool-ops', 'auto'), definition(A, yes, no, subs), subs)
            v = list(pool.map(one, enumerate(AMP)))
            w = report('&', [('-', r[0]) for r in AMP], v)
            if len(AMP) < FLOOR['amp'] or any(not x.matches and not x.why for x in v): bad('&: a program matched on no text')
            elif not w:
                ok('&: %d programs, %d subjects, %d matches: every group as the definition has it' %
                   (len(AMP), sum(x.nsub for x in v), sum(x.matches for x in v)))
            n = 0
            for pat, at in AMP_REFUSED:
                rc, _, msg = t.emit('rx', '-', pat.encode(), None, 'all,bool-ops', 'auto')
                want = "pcrec: captures need the VM engine, which cannot run '&'; pass --no-captures (pattern offset %d)" % at
                if rc != 1 or msg != want: bad('& refused: %r: exit %d, %s, not offset %d' % (pat, rc, msg, at))
                else: n += 1
            if n == len(AMP_REFUSED): ok('& refused: %d programs, each about its first group at no fixed place' % n)
    print('checks passed: %d\nchecks failed: %d' % (npass, nfail))
    return 1 if nfail else 0


if __name__ == '__main__':
    sys.exit(main())
