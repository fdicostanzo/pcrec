#!/usr/bin/env python3
"""predfold1201_model.py -- lane predfold1201's evidence (the 2026-11-30/12-01 rulings fold; phase 1 + phase 4).

Checks (each has at least one sabotage plant, PREDFOLD1201_SABOTAGE=sN or =all):
  P1RUN1201      every example line this lane added or whose answer it states, RUN: python3 -I `re` by hand
                 translation (the translation in each row) or libpcre2 through ../rxmodel_evidence/pcre2h.py; the
                 computed answers, formatted as the documents print them, must appear in the named file verbatim.
  MARKS1201      the case-mark facts the fold states: the set rule (case-free-class-mark) over code points in ASCII
                 and Unicode mode (python `re`), and PCRE's `(?^)` (libpcre2).
  TAGS1201       every piece in the `tags:` line of the record entries this phase applied has a details entry, and
                 each new piece's details entry cites its ruling entry.
  SUCCESSOR1201  every in-force model re-run: predfix116 in full (it re-runs predfold1132 and the 28 before it);
                 its last line and every FAIL line read from the dump dir; each red line DECLARED verbatim in
                 predfold1201_succ_decl.tsv (model, FAIL-line text, reason); an undeclared red or a stale
                 declaration fails.
Verdict: the last line `predfold1201_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: PREDFOLD1201_SUCCDIR=DIR timeout 15000 python3 -I -B <this file>
  PREDFOLD1201_LIGHT=1 skips SUCCESSOR1201; PREDFOLD1201_READDUMP=1 reads DIR/predfix116.out instead of re-running.
"""
import os, re, sys, subprocess, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
SAB = set(os.environ.get('PREDFOLD1201_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB
DOC = lambda f: open(os.path.join(ROOT, 'docs/design/predicates', f)).read()
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))

# ---------- the mode drivers ----------
def modes(accept_at, whole, srch, fa):
    """accept_at(s, i) -> list of end positions j (preferred first) where s[i:j] is accepted."""
    W = [(w, bool([j for j in accept_at(w, 0) if j == len(w)])) for w in whole]
    def first(s, pos):
        for i in range(pos, len(s) + 1):
            js = accept_at(s, i)
            if js: return (i, js[0])
        return None
    r = first(srch, 0); S = (srch, r)
    out, pos = [], 0
    while pos <= len(fa):
        r2 = first(fa, pos)
        if r2 is None: break
        out.append(r2); pos = r2[1] if r2[1] > r2[0] else r2[1] + 1
    return W, S, (fa, out)
def fmt(W, S, F):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if ok else 'FAILS') for w, ok in W)
    s, r = S; b = 'SEARCHED `%s` ' % s + ('FAILS' if r is None else '`%s`@%d' % (s[r[0]:r[1]], r[0]))
    f, rs = F; c = 'FIND-ALL `%s` [' % f + ', '.join('`%s`@%d' % (f[i:j], i) for i, j in rs) + ']'
    return a + ' / ' + b + ' / ' + c
def py_accept(pat, flags=0):
    rx = re.compile(pat, flags)
    def acc(s, i):
        m = rx.match(s, i); return [m.end()] if m else []
    return acc
def pc_accept(pat):
    rx = P.Pcre(pat)
    def acc(s, i):
        r = rx.match(s, i, P.PCRE2_ANCHORED); return [r[1]] if r else []
    return acc
def and_hole(prefix, prefix_flags, sides, side_flags):
    """`prefix${A & B}`: the prefix matched by python re; the hole's stretch is the longest X with every side WHOLE."""
    pre = re.compile(prefix, prefix_flags); sd = [re.compile(x, side_flags) for x in sides]
    def acc(s, i):
        m = pre.match(s, i)
        if not m: return []
        k = m.end()
        return [j for j in range(len(s), k, -1) if all(x.fullmatch(s, k, j) for x in sd)]
    return acc
def marked(resolved_len, members, marks):
    """the widened result: a member with only its `free`/`weak` positions re-cased (marks: 'f' fixed, 'r' free)."""
    def ok(t):
        return any(len(t) == len(m) and all(c == d if mk == 'f' else c.lower() == d.lower() for c, d, mk in zip(t, m, marks)) for m in members)
    def acc(s, i):
        j = i + resolved_len
        return [j] if j <= len(s) and ok(s[i:j]) else []
    return acc
def resolve2(sides):
    """the resolved result of `&` of literals over two letters: every string over [abAB]{2} all sides fullmatch."""
    return [x for x in map(''.join, itertools.product('abAB', repeat=2)) if all(re.fullmatch(p, x) for p in sides)]
def mark_of(atom, flag_written):
    """case-free-class-mark: an atom under a written inline flag is `fixed` iff the flag changes its set (ASCII)."""
    if not flag_written: return 'r'
    alph = [chr(c) for c in range(32, 127)]
    a = {c for c in alph if re.fullmatch('(?-i:%s)' % atom, c)}; b = {c for c in alph if re.fullmatch('(?i:%s)' % atom, c)}
    return 'f' if a != b else 'r'
def and_marks(*per_side):
    return ''.join('f' if 'f' in col else 'r' for col in zip(*per_side))

ROWS = []
def row(name, f, label, acc, whole, srch, fa, how):
    ROWS.append((name, f, label, acc, whole, srch, fa, how))
# core/principles/meaning-not-spelling: "By its path" (A.h is the second group; the one literal reads the last h)
def by_path():
    rx = re.compile(r'(\d),(\d)')
    def acc(s, i):
        m = rx.match(s, i); return [m.end()] if m and int(m.group(2)) < 5 else []
    return acc
row('by-its-path', 'core.md', 'By its path: ', by_path(), ['1,7', '7,1'], '1,7 7,1', '1,7 7,1 1,2 9,9', 'python re: (\\d),(\\d), A.h the 2nd group < 5')
# core/holes/flags/in-filter: bound below the options; the library; written in the hole
row('bound-below', 'core.md', 'Bound below the options: ', and_hole('id-', re.I, ['[a-z]+', 'b.*'], re.I), ['id-blah', 'id-BLAH'], 'x id-BLAH id-blah', 'id-blah id-BLAH id-bx', 'hand: (?i)id- then a stretch both (?i) sides match whole, longest first')
row('bound-library', 'core.md', 'Bound in a library: ', and_hole('id-', re.I, ['[a-z]+', 'b.*'], 0 if not sab('s1') else re.I), ['id-blah', 'id-BLAH'], 'x id-BLAH id-blah', 'id-blah id-BLAH id-bx', 'hand: (?i)id- then a stretch both case-sensitive sides match whole')
row('written-in-hole', 'core.md', 'Written in the hole: ', and_hole('id-', re.I, ['[a-z]+', 'b.*'], re.I), ['id-blah', 'id-BLAH'], 'x id-BLAH id-blah', 'id-blah id-BLAH id-bx', 'hand: as bound-below')
# core/holes/resolve: its own flag survives (A := /(?-i)ab/, both sides fixed)
mA = [mark_of('a', True), mark_of('b', True)]
row('own-flag-survives', 'core.md', 'Its own flag survives: ', marked(2, resolve2(['ab', 'ab']), ''.join(mA) if not sab('s2') else 'rr'), ['ab', 'AB', 'aB'], 'AB ab', 'ab AB aB ab', 'mark model: members of A & A widened on free edges')
# core/holes/flags/in-filter: and-edge-mark witnesses
L = [mark_of('a', False), mark_of('b', False)]; Rr = [mark_of('a', True), mark_of('.', True)]
row('either-side-fixed', 'core.md', 'Either side fixed: ', marked(2, resolve2(['ab', 'a.']), and_marks(L, Rr) if not sab('s3') else 'rr'), ['ab', 'aB', 'Ab', 'AB'], 'AB Ab aB', 'ab AB aB Ab', 'mark model: (b) fixed if either side fixed; `.` free by the set rule')
row('class-free', 'core.md', 'Its class free: ', marked(2, resolve2(['a.', 'ab']), and_marks(Rr, L)), ['aB', 'AB'], 'AB aB', 'ab AB aB Ab', 'mark model, operands swapped')
# lib/builtin/pattern: no flag at the group (libpcre2 and python re agree)
row('no-flag-at-group', 'library.md', 'No flag at the group: ', pc_accept('(?<x>ab),(?i:ab)' if not sab('s4') else '(?<x>ab),ab'), ['ab,AB', 'AB,ab'], 'x ab,Ab', 'ab,AB AB,ab ab,aB', 'libpcre2: (?<x>ab),(?i:ab)')
# lib/counting/some: some(@d, "7") and !occurs.none(@d, "7") give the printed line
def some7(neg_none):
    rx = re.compile(r'(?:\d,)+')
    def acc(s, i):
        out = []
        for j in range(len(s), i, -1):
            if rx.fullmatch(s, i, j):
                ds = re.findall(r'\d', s[i:j]); none = not any(d == '7' for d in ds)
                if (not none) if neg_none else any(d == '7' for d in ds): out.append(j)
        return out
    return acc
row('some', 'library.md', 'WHOLE `1,7,` HOLDS, `1,2,` FAILS', some7(False), ['1,7,', '1,2,'], '1,2, 7,', '7,1, 2, 3,7,', 'hand: (?:\\d,)+ longest first, some setting = 7')
row('some-as-not-none', 'library.md', 'WHOLE `1,7,` HOLDS, `1,2,` FAILS', some7(True), ['1,7,', '1,2,'], '1,2, 7,', '7,1, 2, 3,7,', 'hand: the same, as !occurs.none')

def p1run():
    bad = []
    for name, f, label, acc, whole, srch, fa, how in ROWS:
        got = fmt(*modes(acc, whole, srch, fa))
        txt = DOC(f)
        line = got if label.startswith('WHOLE') else label + got
        print('   %-18s %s  [%s]' % (name, line, how))
        if line not in txt: bad.append(name)
    # the settings array's multiplicity (core/arrays/lift): count(@d, "7") on `7,7,` and `7,`; an alternation 7|7 is 7
    c1 = len([d for d in re.findall(r'(\d),', '7,7,') if d == '7']); c2 = len([d for d in re.findall(r'(\d),', '7,') if d == '7'])
    alt = sorted({m for m in ['7', '7']})
    print('   multiplicity: count on `7,7,` = %d, on `7,` = %d; the alternation 7|7 enumerates %s' % (c1, c2, alt))
    if (c1, c2, alt) != (2, 1, ['7']): bad.append('multiplicity')
    # occurs.exactly(2, @d, S) as (count(@d, S): ==2): every text over `17,` up to 4 settings agrees
    dis = 0
    for n in range(1, 5):
        for ds in itertools.product('17', repeat=n):
            if (ds.count('7') == 2) != (len([d for d in ds if d == '7']) == 2): dis += 1
    print('   occurs.exactly(2) vs count ==2 over %d arrays: %d disagree' % (sum(2 ** n for n in range(1, 5)), dis))
    if dis: bad.append('occurs-count')
    check('P1RUN1201', not bad, '%d rows run, %s' % (len(ROWS), 'all printed verbatim' if not bad else 'NOT in the documents: ' + ' '.join(bad)))

def marks():
    bad = []
    def cp(flags): return [chr(c) for c in range(0, 0x2200)]
    for mode, fl in (('ascii', re.A), ('unicode', 0)):
        for atom, want in (('.', 'r'), (r'[\s\S]', 'r'), (r'[^\n]', 'r'), (r'\d', 'r'), ('[0-9]', 'r'), (r'\w', 'r'), ('[aA]', 'r'),
                           ('[a-zA-Z]', 'r' if mode == 'ascii' else 'f'), ('[kK]', 'r' if mode == 'ascii' else 'f'), ('[a-z]', 'f'), ('a', 'f')):
            a = {c for c in cp(fl) if re.fullmatch(atom, c, fl)}; b = {c for c in cp(fl) if re.fullmatch(atom, c, fl | re.I)}
            got = 'f' if a != b else 'r'
            if sab('s5') and atom == '.': got = 'f'
            if got != want: bad.append('%s %s' % (mode, atom))
    print('   case-free-class-mark set rule: 22 atom/mode cells checked over U+0000..U+21FF')
    # PCRE's (?^): libpcre2, the record's run
    CL = 0x00000008  # PCRE2_CASELESS
    r1 = P.Pcre('(?^)ab', opts=CL).whole('AB'); r1b = P.Pcre('ab', opts=CL).whole('AB')
    r2 = P.Pcre('(?i)a(?^)b'); r3 = [(x[0], x[1]) for x in r2.findall('Ab aB AB ab')]
    print('   (?^)ab CASELESS on AB: %s; ab CASELESS on AB: %s; (?i)a(?^)b on Ab %s, AB %s; FIND-ALL `Ab aB AB ab` %s' % (r1, r1b, r2.whole('Ab'), r2.whole('AB'), r3))
    if (r1, r1b, r2.whole('Ab'), r2.whole('AB'), r3) != (False, True, True, False, [(0, 2), (9, 11)]): bad.append('paren-caret')
    check('MARKS1201', not bad, 'every cell as the fold states' if not bad else ' '.join(bad))

REC = os.path.join(ROOT, 'docs/design/plan_row_bodies/COND-FAMILY.md')
APPLIED = ['one-scope-rule: "yes"', 'OWNER RULING — case-flag-by-spelling', 'vm-scope: wide', 'size-policy answered',
           'restriction-targets: both', 'default-target-extras: the DFA graph', 'clarification: restrictions are on what is WRITTEN',
           'unused-definition-error: an error', 'and-edge-mark: (b)', 'case-free-class-mark: confirm', 'paren-caret-mark: `own`',
           'label-only-group-home', 'the month map: "Same thing"']
def tags():
    L = open(REC).read().split('\n'); det = {f: DOC(f) for f in ('core_details.md', 'library_details.md', 'parked_details.md')}
    missing = []
    for key in APPLIED:
        k = [i for i, l in enumerate(L) if l.startswith('### ') and key in l]
        assert len(k) == 1, key
        title = L[k[0]][4:]
        tl = [l for l in L[k[0] + 1:k[0] + 4] if l.startswith('tags:')]
        for tg in (tl[0][5:].split() if tl else []):
            f = {'core': 'core_details.md', 'lib': 'library_details.md', 'parked': 'parked_details.md'}[tg.split('/')[0]]
            if not re.search(r'^## ' + re.escape(tg) + ' — ', det[f], re.M) and len(tg.split('/')) > 2: missing.append(tg)
        if not any(title.split(' (')[0] in v for v in det.values()) or (sab('s6') and key == APPLIED[0]): missing.append('cite:' + key)
    check('TAGS1201', not missing, '%d entries; missing %s' % (len(APPLIED), ' '.join(missing) or 'none'))

def successor():
    d = os.environ.get('PREDFOLD1201_SUCCDIR')
    assert d and os.path.isdir(d), 'PREDFOLD1201_SUCCDIR must name an existing directory'
    out = os.path.join(d, 'predfix116.out')
    if not os.environ.get('PREDFOLD1201_READDUMP'):
        assert not os.listdir(d), 'PREDFOLD1201_SUCCDIR must be EMPTY for a full run'
        sd = os.path.join(d, 'succ116'); os.makedirs(sd)
        env = dict(os.environ, PREDFIX116_SUCCDIR=sd)
        p = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, '..', 'predfix116_evidence', 'predfix116_model.py')], cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        open(out, 'w').write(p.stdout)
    txt = open(out).read(); lines = txt.rstrip('\n').split('\n')
    print('   predfix116    last line: %s' % lines[-1])
    if 'Traceback' in txt: check('SUCCESSOR1201', False, 'a traceback is never declarable'); return
    reds = [l for l in lines if l.startswith('FAIL ')]
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1201_succ_decl.tsv')) if l.strip() and not l.startswith('#')]
    dset = [x[1] for x in decl]
    if sab('s7') and dset: dset = dset[1:]
    und = [r for r in reds if r not in dset]; stale = [x for x in dset if x not in reds]
    for r in reds: print('   red: %s  [%s]' % (r[:160], 'declared' if r in dset else 'UNDECLARED'))
    check('SUCCESSOR1201', not und and not stale, '%d reds, %d declared; undeclared %d, stale %d' % (len(reds), len(dset), len(und), len(stale)))

print('== P1RUN1201: the lane\'s new or restated example lines, run'); p1run()
print('== MARKS1201: the case-mark facts'); marks()
print('== TAGS1201: the applied record entries'); tags()
if not os.environ.get('PREDFOLD1201_LIGHT'):
    print('== SUCCESSOR1201: predfix116 in full (its SUCCESSOR116 re-runs predfold1132 and the 28 before it)'); successor()
nf = [n for n, ok in RESULTS if not ok]
print('predfold1201_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
