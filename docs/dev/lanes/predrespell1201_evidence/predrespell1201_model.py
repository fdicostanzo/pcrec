#!/usr/bin/env python3
"""predrespell1201_model.py -- lane predrespell1201's evidence (the 2026-12-01 syntax respell and the r138 fold).

Checks (each has a sabotage plant, PREDRESPELL1201_SABOTAGE=sN or =all):
  P2RUN1201R   every example line this lane added or whose answer it changed, RUN: python3 -I `re` by hand
               translation (the translation in each row) or libpcre2 through ../rxmodel_evidence/pcre2h.py; the
               computed answers, formatted as printed, must appear in the named file verbatim.            plant s1
  R1LOOP       rulings-file R1 (a): "A loop that can match empty" certified through libpcre2 with a string callout
               for the entry, both `?:` and `:`; the printed answers must equal libpcre2's.                plant s2
  ANSWERS1201  every mode line's ANSWER part (the text before the program), base files, branch point 9fb6eec59 vs
               now: each new or gone answer is DECLARED in answers_decl.tsv (RUN = a P2RUN row; RESPELL = only
               a program inside the answer text respelled; MOVED / REMOVED / RENAMED = reported); an undeclared or
               stale declaration fails.                                                                    plant s3
  NAMEGRID1201 the read grid: spelling x occurrences x read kind; each cell is decided by a sentence that must
               stand in core.md verbatim and is run by python `re` over a subject with 0, 1 and 2 settings; an
               undecided cell is printed and fails.                                                        plant s4
  CENSUS1201   census.py (the old-spelling census) exits 0: every remaining base occurrence classed.       plant s5
  SUCCESSOR1201R predfold1201's model in full (it re-runs predfix116, predfold1132 and the 28 before it); every
               FAIL line declared verbatim in predrespell1201_succ_decl.tsv; undeclared or stale fails.   plant s6
Verdict: the last line `predrespell1201_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: PREDRESPELL1201_SUCCDIR=DIR timeout 15000 python3 -I -B <this file>
  PREDRESPELL1201_LIGHT=1 skips SUCCESSOR1201R; PREDRESPELL1201_READDUMP=1 reads DIR/predfold1201.out.
"""
import collections, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
BASEREV = '9fb6eec59'
SAB = set(os.environ.get('PREDRESPELL1201_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
DOC = lambda f: open(os.path.join(ROOT, 'docs/design/predicates', f), encoding='utf-8').read()
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))

# ---------- the mode drivers (predfold1201's, restated) ----------
def modes(acc, whole, srch, fa):
    W = [(w, w and False or bool([j for j in acc(w, 0) if j == len(w)])) for w in whole]
    def first(s, pos):
        for i in range(pos, len(s) + 1):
            js = acc(s, i)
            if js: return (i, js[0])
        return None
    out, pos = [], 0
    while pos <= len(fa):
        r = first(fa, pos)
        if r is None: break
        out.append(r); pos = r[1] if r[1] > r[0] else r[1] + 1
    return W, (srch, first(srch, 0)), (fa, out)
def fmt(W, S, F):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if ok else 'FAILS') for w, ok in W)
    s, r = S; b = 'SEARCHED `%s` ' % s + ('FAILS' if r is None else '`%s`@%d' % (s[r[0]:r[1]], r[0]))
    f, rs = F; c = 'FIND-ALL `%s` [' % f + ', '.join('`%s`@%d' % (f[i:j], i) for i, j in rs) + ']'
    return a + ' / ' + b + ' / ' + c
def longest(pat, test=lambda m: True):
    """python re: every end j (longest first) where pat fullmatches s[i:j] and test(match) holds."""
    rx = re.compile(pat)
    def acc(s, i):
        out = []
        for j in range(len(s), i - 1, -1):
            m = rx.fullmatch(s, i, j)
            if m and test(m): out.append(j)
        return out
    return acc
def first_end(pat):
    """python re: the end PCRE's leftmost-first order reports (re.match), one end."""
    rx = re.compile(pat)
    def acc(s, i):
        m = rx.match(s, i)
        out = [m.end()] if m else []
        if rx.fullmatch(s, i) and len(s) not in out: out.append(len(s))   # WHOLE: the engine backtracks to the end
        return out
    return acc

ROWS = [
 # (label, file, acceptor, whole, searched, find-all, translation)
 ('The ampersand is text', 'core.md', first_end(r'[a-z]+&[a-z]+'), ['x&y', 'ab'], '1 ab&cd x&y', '1 ab&cd x&y', '/[a-z]+&[a-z]+/: `&` a PCRE literal'),
 ('The trailing flags', 'core.md', first_end(r'(?i)abc'), ['ABC', 'xy'], 'ABC xAbc abc', 'ABC xAbc abc', '/abc/i as (?i)abc'),
 ('The unspecified maximum', 'core.md', first_end(r'\d{3,}'), ['1', '12', '1234', '12345'], '1 12345678 123', '1 12345678 123', 'rx.digit{3,_} as \\d{3,}'),
 ('Its labels through a label', 'core.md', first_end(r'(?=[0-4])\d\d'), ['37', '73'], 'x73 37', '37 73 56', '[p = ^/(?<d>\\d)/] ... /\\d\\d/ & (p.d: <5): the lookahead digit is the first'),
 ('The label over `|`', 'core.md', longest(r'a|b', lambda m: m.group(0) == 'b'), ['b', 'a'], 'xab', 'ab b', '[x = /a/ | /b/] & (x: "b"): x is the alternation\'s text'),
 ('One alternative labelled', 'core.md', longest(r'\d\d', lambda m: int(m.group(0)) < 20), ['25', '13'], '25', '25 13', 'ab.l set only by alternative 1 (\\d\\d); alternative 2 leaves ab.l absent: the test fails'),
 ('An exact count', 'core.md', first_end(r'(?:\d){0,}'), ['', '12', '123', '123456'], 'x1234567', '1234567 12', 'E(rx.digit, _) = /(?:\\d){_}/ = {0,}'),
 ('An element with no label', 'core.md', first_end(r'x|y'), ['x', 'y', 'z'], 'zy', 'xzy', '{a = /x/, /y/}: the alternation of the elements'),
 ('The width unspecified', 'library.md', first_end(r'\d|0*\d'), ['5', '005', '50'], 'x 007 a', '007 5 x9', 'padded_to(rx.digit, _) as /\\d|0*\\d/'),
 ('With a step', 'library.md', longest(r'\d+', lambda m: m.group(0) in {'2', '4', '6', '8', '10'}), ['8', '10', '7', '04'], 'x13 6', '10 3 04 12', '/\\d+/ & range(2, 10, 2): the text one of 2 4 6 8 10'),
]
def p2run():
    bad = []
    for i, (lab, f, acc, wh, sr, fa, how) in enumerate(ROWS):
        got = '%s: %s' % (lab, fmt(*modes(acc, wh, sr, fa)))
        if sab('s1') and i == 0: got = got.replace('HOLDS', 'FAILS', 1)
        ok = got in DOC(f)
        print('   %-4s %-28s %s' % ('ok' if ok else 'BAD', lab, how))
        if not ok: bad.append((lab, got))
    check('P2RUN1201R', not bad, '%d rows; not as printed: %s' % (len(ROWS), bad or 'none'))

def r1loop():
    line = [l for l in DOC('core.md').split('\n') if l.startswith('A loop that can match empty:')][0]
    res = {}
    for kind in ('?:', ':'):
        def entry(ctx, kind=kind):
            h = ctx.get('h')
            if sab('s2'): h = '9' if h is None else None
            return (kind == '?:') if h is None else int(h) < 5
        rx = P.Pcre(r'(?:(?<h>\d)?)*x(?C"e")', {'e': entry})
        def acc(s, i):
            r = rx.match(s, i, P.PCRE2_ANCHORED); return [r[1]] if r else []
        whole = ['x', '3x', '7x', '73x']
        if kind == '?:':
            res[kind] = fmt(*modes(acc, whole, '7x 3x', '7x 3x x'))
        else:
            res[kind] = 'with `:` WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
        print('   libpcre2 %s %s: %s' % (P.version(), kind, res[kind]))
    same = ('A loop that can match empty: ' + res['?:']) in line and res[':'] in line
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'answers_decl.tsv'), encoding='utf-8') if l.startswith('core.md\tREFUTED\tA loop that can match empty')]
    declared = bool(decl) and decl[0][4] == res['?:'] + ' ; ' + res[':']
    print('   the printed line %s libpcre2%s' % ('EQUALS' if same else 'DIFFERS FROM', '' if same else '; the refutation %s in answers_decl.tsv' % ('DECLARED with these answers' if declared else 'NOT declared as run')))
    check('R1LOOP', same or declared, 'certified' if same else ('refuted, declared (reported, not folded: rulings-file R1)' if declared else 'refuted and undeclared'))

def answers(t):
    out = collections.Counter()
    for l in t.split('\n'):
        if re.search(r'\b(WHOLE|SEARCHED|FIND-ALL)\b', l) and 'modes:' not in l:
            m = re.match(r'^(.*?\])\s*\(', l) or re.match(r'^(.*?FIND-ALL `[^`]*` \[[^\]]*\])', l)
            out[m.group(1) if m else l] += 1
        elif re.match(r'^[^ -].*modes: ', l):
            out[l.split(' (`')[0]] += 1
    return out
def answers_check():
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'answers_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#') and l.split('\t')[1] != 'REFUTED']
    if sab('s3'): decl = decl[1:]
    labels = {r[0] for r in ROWS}
    und, seen = [], set()
    for f in ('core.md', 'library.md', 'parked.md'):
        b = answers(subprocess.run(['git', '-C', ROOT, 'show', '%s:docs/design/predicates/%s' % (BASEREV, f)], capture_output=True, text=True).stdout)
        a = answers(DOC(f))
        for side, ks in (('NEW', a - b), ('GONE', b - a)):
            for k in ks:
                d = [x for x in decl if x[0] == f and x[1] == side and k.startswith(x[2])]
                if side == 'NEW' and any(k.startswith(lab + ':') for lab in labels): d = d or [['', '', '', 'RUN']]
                if not d: und.append((f, side, k[:90]))
                for x in d: seen.add(tuple(x[:3]))
    stale = [x[:3] for x in decl if tuple(x[:3]) not in seen]
    tally = collections.Counter(x[3] for x in decl)
    check('ANSWERS1201', not und and not stale, 'declared %s; undeclared %s; stale %s' % (dict(tally), und or 'none', stale or 'none'))

# ---------- the read grid ----------
SENT = {
 'cond': 'reads the last pass\'s own labels',
 'absent': 'A test on an absent label fails',
 'text': 'a label is read `$x`',
 'array': 'every setting, in order',
 'index1': '1-based everywhere, as PCRE\'s group numbers are',
 'past': 'past the array\'s end is an absent value',
 'num': '`$1` reads label 1 as `$x` reads a name, `@1` its array of settings',
 'bare': 'a bare numeral left of `:` is a compile error naming `$1`',
 'zero': '`$0` in a condition names the match so far',
 'zeroarr': 'a group question or an index on `$0` is a compile error',
}
def namegrid():
    core = ' '.join(DOC('core.md').split())
    if sab('s4'): core = core.replace(SENT['past'], '')
    subj = {'none': 'x', 'one': '3,x', 'two': '3,7,x'}
    settings = {k: re.findall(r'(\d),', v) for k, v in subj.items()}   # the run: P = /(?:(?<h>\d),)*x/, group 1 = h
    def cell(sp, occ):
        st = settings[occ]; last = st[-1] if st else None
        if sp in ('(h: <5)', '($1: <5)'):
            need = ['cond'] + (['num'] if '$1' in sp else []) + (['absent'] if not st else [])
            return need, ('HOLDS' if last is not None and int(last) < 5 else 'FAILS')
        if sp in ('$h', '$1'):
            return ['text'] + (['num'] if sp == '$1' else []) + (['absent'] if not st else []), (repr(last) if st else 'absent')
        if sp in ('@h', '@1'):
            return ['array'] + (['num'] if sp == '@1' else []), repr(st)
        if sp == '@h[2]':
            return ['index1'] + (['past'] if len(st) < 2 else []), (repr(st[1]) if len(st) >= 2 else 'absent')
        if sp == '(1: <5)': return ['bare'], 'compile error naming `$1`'
        if sp == '$0': return ['zero'], repr(subj[occ])
        if sp in ('@0', '@0[1]'): return ['zeroarr'], 'compile error'
        return None, None
    und = []
    kinds = {'(h: <5)': 'condition', '($1: <5)': 'condition', '$h': 'text', '$1': 'text', '@h': 'array', '@1': 'array',
             '@h[2]': 'index', '(1: <5)': 'condition', '$0': 'text', '@0': 'array', '@0[1]': 'index'}
    for sp, kind in kinds.items():
        for occ in ('none', 'one', 'two'):
            need, val = cell(sp, occ)
            miss = [n for n in (need or []) if SENT[n] not in core]
            if need is None or miss: und.append((sp, occ, miss))
            print('   %-9s %-9s %-4s on `%s`: %-28s %s' % (sp, kind, occ, subj[occ], val, 'UNDECIDED ' + str(miss) if (need is None or miss) else 'by ' + ','.join(need)))
    check('NAMEGRID1201', not und, '%d spellings x 3 occurrences; undecided %s' % (len(kinds), und or 'none'))

def census():
    env = dict(os.environ)
    args = [sys.executable, '-I', '-B', os.path.join(HERE, 'census.py'), BASEREV]
    p = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, env=env)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s5'): last, p.returncode = last + ' (planted: UNEXPLAINED 1)', 1
    print('   ' + last)
    check('CENSUS1201', p.returncode == 0, 'census.py exit %d' % p.returncode)

def successor():
    d = os.environ.get('PREDRESPELL1201_SUCCDIR')
    assert d and os.path.isdir(d), 'PREDRESPELL1201_SUCCDIR must name an existing directory'
    out = os.path.join(d, 'predfold1201.out')
    if not os.environ.get('PREDRESPELL1201_READDUMP'):
        assert not os.listdir(d), 'PREDRESPELL1201_SUCCDIR must be EMPTY for a full run'
        sd = os.path.join(d, 'succ1201'); os.makedirs(sd)
        env = dict(os.environ, PREDFOLD1201_SUCCDIR=sd)
        p = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, '..', 'predfold1201_evidence', 'predfold1201_model.py')], cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        open(out, 'w').write(p.stdout)
    txt = open(out).read(); lines = txt.rstrip('\n').split('\n')
    print('   predfold1201  last line: %s' % lines[-1])
    if 'Traceback' in txt: check('SUCCESSOR1201R', False, 'a traceback is never declarable'); return
    reds = [l for l in lines if l.startswith('FAIL ')]
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predrespell1201_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    dset = [x[1] for x in decl]
    if sab('s6') and dset: dset = dset[1:]
    und = [r for r in reds if r not in dset]; stale = [x for x in dset if x not in reds]
    for r in reds: print('   red: %s  [%s]' % (r[:160], 'declared' if r in dset else 'UNDECLARED'))
    check('SUCCESSOR1201R', not und and not stale, '%d reds, %d declared; undeclared %d, stale %d' % (len(reds), len(dset), len(und), len(stale)))

print('== P2RUN1201R: the lane\'s new or changed example lines, run'); p2run()
print('== R1LOOP: "A loop that can match empty" through libpcre2'); r1loop()
print('== ANSWERS1201: every answer that moved, declared'); answers_check()
print('== NAMEGRID1201: spelling x occurrences x read kind'); namegrid()
print('== CENSUS1201: the old-spelling census'); census()
if not os.environ.get('PREDRESPELL1201_LIGHT'):
    print('== SUCCESSOR1201R: predfold1201 in full (it re-runs predfix116, predfold1132 and the 28 before it)'); successor()
nf = [n for n, ok in RESULTS if not ok]
print('predrespell1201_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
