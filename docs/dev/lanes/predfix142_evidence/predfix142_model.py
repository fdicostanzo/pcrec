#!/usr/bin/env python3
"""predfix142_model.py -- lane predfix142's evidence, the NEW CHAIN HEAD (successor of predfold1202b_model.py).

Review r142's fixes, each checked (one sabotage plant per check, PREDFIX142_SABOTAGE=sN):
  SUCC142     predfold1202b_model.py re-run: its output equals its committed .out, or every differing line is
              DECLARED in predfix142_succ_decl.tsv (reason given; none `traceback` / `not as declared`).
                                                                          plant s1: an undeclared differing line
  DOMAIN142   GENFORM-1, EXAMPLES-3: an absent part's DOMAIN computed from the pattern through libpcre2 (every path
              that reaches the end, conditions excluded, the label read through a per-pass marker): W1's pair both
              `5`..`9`, both printed lines reproduced, the group-alone reading parting them on `x`; a label no match
              can set has none; `\\d\\d` ranges over its texts and the number domain drops `00`..`09` (the line "Two
              digits"; the engine's isdigit() reading would hold on `05x`).  plant s2: the group read alone
  ONEWIT142   GENFORM-4 W6: "Two entries" / "One entry" reproduced; one value shared by both entries would fail `x`.
                                                                          plant s3: one value across entries
  ONEVAL142   GENFORM-8: "One label read twice" reproduced; a value per occurrence holds on `x`.
                                                                          plant s4: a value per occurrence
  ABILITY142  GENFORM-6, RULING-2 (c): "Over an unbounded group" reproduced (decided by an interval: a + 5 >= 5, run
              over the canonical numerals 0..999) and "An unbounded group, no arithmetic"; the ability sentence and the
              errors-table row present, the shape text gone.             plant s5: the shape rule (refuse `\\d+`)
  READSET142  GENFORM-3: `(h ?: <$a)`'s absent answer is FAILS on `0x` and HOLDS on `5x` (no constant serves); the
              documents print it a compile error (the line and the errors table).   plant s6: a frozen at `0`
  IDENT142    GENFORM-5: the record De Morgan `!(a: \\d, b: \\d)` vs `(a ?: ~\\d) | (b ?: ~\\d)` part on `,`; the
              stale "absent or outside" / "never rejects" / "can never pass" sentences gone, the qualified ones
              present.                                                    plant s7: the old `?:` (absent holds)
  INLOOP142   EXAMPLES-2: `/(?:(\\d)?;)*/ & ($1: <5)` through a per-pass marker gives the printed line with `4;`
              and `5;`; a bound of 4 or 6 now gives a different line; the carried capture holds on `3;;`.
                                                                          plant s8: the bound read as `<4`
  EXPORT142   RULING-2 (a): `export("_x")` (only `_` names) is the selector compile error, by a standing sentence;
              the five earlier rows unchanged.                            plant s9: `_`-only gives `[]`
  QUOTES142   RULING-1: the fixed extractor (add_rulings.py here) gives `1,2: yes.` for the condition-group entry;
              no details rulings item carries `" Class:` in its quote; every 2026-12-01 item quotes the extractor's
              words (whitespace aside).                                   plant s10: the old boundary
  FOLDS142    RULING-3, RULING-4 (a, c, d, e, f), EXAMPLES-4, GENFORM-4 (parked): present / absent sentences.
                                                                          plant s11: a stale sentence restored
  CITES142    the 2026-12-02 MANAGER entry cited by a rulings item at each of its four tagged pieces; the five
              2026-12-01 entries still at theirs.                         plant s12: one item dropped
  BLOCKS142   predfold1202b's blocks/blocks_check.py exits 0 (building_blocks.md did not move in this lane).
                                                                          plant s13: a covering row dropped
Verdict: the last line `predfix142_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import difflib, importlib.util, itertools, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
SAB = set(os.environ.get('PREDFIX142_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def norm(t): return ' '.join(t.split())
CORE, LIB, PARK, CD, LD = (R('docs/design/predicates/' + f) for f in ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md'))
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TMP = os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x'))
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))
def piece(text, tag):
    m = re.search(r'^### .*\[' + re.escape(tag) + r'\].*$', text, re.M); assert m, tag
    e = text.find('\n### ', m.end()); e2 = text.find('\n## ', m.end())
    ends = [x for x in (e, e2) if x >= 0]; return text[m.start():min(ends) if ends else len(text)]
def printed(tag, prefix, prog):
    ls = [l for l in piece(CORE, tag).split('\n') if l.startswith(prefix) and prog in l]
    return ls[0] if len(ls) == 1 else None

# ---------- the libpcre2 kit: labels through a per-pass marker `p` ----------
def modes(rx, whole, srch, fa):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
    r = rx.search(srch); b = 'SEARCHED `%s` ' % srch + ('FAILS' if r is None else '`%s`@%d' % (srch[r[0]:r[1]], r[0]))
    c = 'FIND-ALL `%s` [' % fa + ', '.join('`%s`@%d' % (fa[i:j], i) for i, j, _ in rx.findall(fa)) + ']'
    return ' / '.join((a, b, c))
def labels(ctx, names, carried=False):
    p = ctx.span('p'); out = {}
    for n in names:
        sp = ctx.span(n)
        out[n] = ctx.get(n) if sp is not None and (carried or (p is not None and sp[0] >= p[0])) else None
    return out
def cond(pat, names, test, carried=False):
    """`pat` holds its marker `(?<p>)` (prepended unless it already has one); `test` at the end, by callout."""
    if '(?<p>)' not in pat: pat = '(?<p>)' + pat
    return P.Pcre(pat + '(?C"e")', {'e': lambda c: test(labels(c, names, carried))})
def domain(pat, name, alpha, n):
    """the DOMAIN (the manager's reading): the values `name` holds on every path of `pat` that reaches the end, over
    every subject of length <= n on `alpha`; the end callout records and FAILS, so libpcre2 tries every path."""
    seen = set()
    def rec(c):
        v = labels(c, [name])[name]
        if v is not None: seen.add(v)
        return False
    rx = P.Pcre('(?<p>)' + pat + '(?C"e")', {'e': rec})
    for k in range(n + 1):
        for t in itertools.product(alpha, repeat=k): rx.whole(''.join(t))
    return sorted(seen)
def canon(v): return v is not None and v.isdigit() and (v == '0' or v[0] != '0')
def num(v): return int(v) if canon(v) else None          # the number domain (core/values/number-domain)
def opt(parts, pred, dom):
    """`?:`: the entry holds when some assignment of the absent parts' domains passes (one value per part)."""
    def t(L):
        ab = [n for n in parts if L[n] is None]
        for vals in itertools.product(*[dom[n] for n in ab]):
            M = dict(L); M.update(zip(ab, vals))
            if pred(M): return True
        return False
    return t
D = [str(i) for i in range(10)]
DG = '0123456789x'

# ---------- SUCC142 ----------
NONDECL = re.compile(r'traceback|not as declared', re.I)
def succ():
    m = os.path.join(LANES, 'predfold1202b_evidence', 'predfold1202b_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    got = p.stdout.split('\n')
    if sab('s1'): got.insert(3, 'FAIL PLANTED: an undeclared differing line')
    want = open(os.path.join(LANES, 'predfold1202b_evidence', 'predfold1202b_model.out'), encoding='utf-8').read().split('\n')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix142_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    declared = {d[2] for d in decl if d[0] == 'DECLARED'}
    bad = [d[2][:80] for d in decl if d[0] == 'DECLARED' and NONDECL.search(d[3])]
    diff = [l[1:] for l in difflib.unified_diff(want, got, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    und = [l for l in diff if l not in declared]
    stale = [d for d in declared if d not in diff]
    print('   declarations: %d DECLARED' % len(declared))
    print('   predfold1202b_model.py rc %d; last line: %s; differing lines %d (undeclared %d, declared but not seen %d)' % (p.returncode, got[-2] if len(got) > 1 else '', len(diff), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:120])
    check('SUCC142', not und and not bad and not stale, 'byte-identical' if not diff else '%d differing, all declared (its reds: %s)' % (len(diff), got[-2].split('(')[-1].rstrip(')') if '(' in got[-2] else 'none'))

# ---------- DOMAIN142 ----------
P1 = r'(?:(?<h>\d)(?<=[5-9]))?x'; P2 = r'(?:(?<h>[5-9]))?x'
def dom_of(pat, name='h', alpha=DG, n=2):
    return D if sab('s2') else domain(pat, name, alpha, n)    # s2: the group read alone (`\d`)
def lt(k, n='h'): return lambda M: num(M[n]) is not None and num(M[n]) < k
def domain_check():
    bad = []
    d1, d2 = dom_of(P1), dom_of(P2)
    print('   domains: P1 %s, P2 %s' % (''.join(d1), ''.join(d2)))
    if not (d1 == d2 == list('56789')): bad.append('W1 domains not 5..9')
    rows = [('A group narrowed by its context: ', '(`/(?:(?<h>\\d)(?<=[5-9]))?x/ & (h ?: <5)`', P1, d1),
            ('The same labels, spelled plainly: ', '(`/(?:(?<h>[5-9]))?x/ & (h ?: <5)`', P2, d2)]
    for pre, prog, pat, d in rows:
        got = modes(cond(pat, 'h', opt('h', lt(5), {'h': d})), ['x', '3x', '7x'], '7x x', '7x 3x x')
        line = printed('core/conditions/form/optional-entry', pre, prog); print('   %s%s' % (pre, got))
        if line is None or not line.startswith(pre + got + ' ' + prog): bad.append('differs: ' + pre)
    alone = modes(cond(P1, 'h', opt('h', lt(5), {'h': D})), ['x', '3x', '7x'], '7x x', '7x 3x x')
    print('   P1 with its group read alone (`\\d`): %s' % alone)
    if alone.startswith('WHOLE `x` FAILS'): bad.append('the group-alone reading does not part on `x`')
    # a label no match can set: no value
    d7 = dom_of(r'(?:(?<h>\d)(?<!\d))?x', 'h', '37x', 3)
    w7 = cond(r'(?:(?<h>\d)(?<!\d))?x', 'h', opt('h', lt(5), {'h': d7})).whole('x')
    print('   a label no match can set (`/(?:(?<h>\\d)(?<!\\d))?x/`): domain %s; `(h ?: <5)` on `x`: %s' % (d7, 'HOLDS' if w7 else 'FAILS'))
    if d7 or w7: bad.append('W7: the empty domain')
    # EXAMPLES-3: `\d\d` ranges over its texts; the number domain drops 00..09
    dd = dom_of(r'(?<a>\d\d)?x', 'a', '0123456789x', 3) if not sab('s2') else ['%02d' % i for i in range(100)]
    print('   `\\d\\d` domain: %d texts, %s..%s' % (len(dd), dd[0], dd[-1]))
    if dd != ['%02d' % i for i in range(100)]: bad.append('\\d\\d domain not 00..99')
    add5 = lambda k, f=num: (lambda M: f(M['a']) is not None and f(M['a']) + 5 < k)
    got = modes(cond(r'(?<a>\d\d)?x', 'a', opt('a', add5(16), {'a': dd})), ['x', '10x', '05x', '11x'], '05x x', '05x 11x 10x x')
    pre, prog = 'Two digits: ', '(`/(?<a>\\d\\d)?x/ & (math.add($a, 5) ?: <16)`'
    line = printed('core/conditions/form/optional-edges', pre, prog); print('   %s%s' % (pre, got))
    if line is None or not line.startswith(pre + got + ' ' + prog): bad.append('differs: ' + pre)
    isd = lambda v: int(v) if v is not None and v.isdigit() else None
    eng = cond(r'(?<a>\d\d)?x', 'a', opt('a', add5(16, isd), {'a': dd})).whole('05x')
    print('   the isdigit() reading on `05x`: %s (the number domain: FAILS)' % ('HOLDS' if eng else 'FAILS'))
    if not eng: bad.append('the number-domain clause decides nothing')
    sent = norm(CORE)
    for s in ('The DOMAIN (the manager\'s reading, put to him as absent-domain): the values the label holds in some match of the pattern, conditions excluded',
              'An absent part ranges over the TEXTS its group can set'):
        if s not in sent: bad.append('sentence missing: ' + s[:40])
    check('DOMAIN142', not bad, 'domains computed; W1 pair alike (5..9), alone parts on `x`; `\\d\\d` texts, `05` no number' if not bad else str(bad))

# ---------- ONEWIT142 ----------
def onewit():
    gt7 = lambda M: num(M['h']) is not None and num(M['h']) > 7
    if sab('s3'):    # one value shared by the two entries
        two = lambda L: opt('h', lambda M: lt(5)(M) and gt7(M), {'h': D})(L)
    else:
        two = lambda L: opt('h', lt(5), {'h': D})(L) and opt('h', gt7, {'h': D})(L)
    one = opt('h', lambda M: lt(5)(M) and gt7(M), {'h': D})
    bad = []
    for pre, prog, t in (('Two entries: ', '(`/(?<h>\\d)?x/ & (h ?: <5) & (h ?: >7)`)', two), ('One entry: ', '(`/(?<h>\\d)?x/ & (h ?: <5 & >7)`', one)):
        got = modes(cond(r'(?<h>\d)?x', 'h', t), ['x', '3x', '8x'], '3x x', '3x x 8x')
        line = printed('core/conditions/form/optional-entry', pre, prog); print('   %s%s' % (pre, got))
        if line is None or not line.startswith(pre + got + ' ' + prog): bad.append('differs: ' + pre)
    check('ONEWIT142', not bad, 'each entry its own witness: two entries hold on `x`, one entry never' if not bad else str(bad))

# ---------- ONEVAL142 ----------
def oneval():
    if sab('s4'):
        t = lambda L: (L['a'] is None and any(str(int(u) + int(v)) == '3' for u in D for v in D)) or (L['a'] is not None and str(2 * int(L['a'])) == '3')
    else:
        t = opt('a', lambda M: num(M['a']) is not None and str(2 * num(M['a'])) == '3', {'a': D})
    pre, prog = 'One label read twice: ', '(`/(?<a>\\d)?x/ & (math.add($a, $a) ?: 3)`'
    got = modes(cond(r'(?<a>\d)?x', 'a', t), ['x', '1x', '2x'], '1x x', '1x x 2x')
    per = cond(r'(?<a>\d)?x', 'a', lambda L: L['a'] is None and any(str(int(u) + int(v)) == '3' for u in D for v in D)).whole('x')
    line = printed('core/conditions/form/optional-edges', pre, prog)
    print('   %s%s; a value per occurrence on `x`: %s' % (pre, got, 'HOLDS' if per else 'FAILS'))
    ok = line is not None and line.startswith(pre + got + ' ' + prog) and per and 'One absent label stands for ONE value across its occurrences in an entry' in norm(CORE)
    check('ONEVAL142', ok, 'one value: never; per occurrence would hold on `x`' if ok else 'got ' + got)

# ---------- ABILITY142 ----------
def ability():
    bad = []
    DP = [str(i) for i in range(1000)]           # canonical numerals 0..999: the interval [0, inf) sampled
    shape_refuses = sab('s5')                    # the old rule: an unbounded group under arithmetic is refused
    if shape_refuses:
        got = 'modes: a compile error'
    else:
        lo = min(num(v) for v in DP) + 5         # a + 5 is monotone: its least value over the domain
        print('   interval: a + 5 >= %d; `<8` met: %s' % (lo, lo < 8))
        got = modes(cond(r'(?<a>\d+)?x', 'a', opt('a', lambda M: num(M['a']) is not None and num(M['a']) + 5 < 8, {'a': DP})),
                    ['x', '2x', '3x', '02x', '12x'], '3x x', '3x 2x x')
    pre, prog = 'Over an unbounded group: ', '(`/(?<a>\\d+)?x/ & (math.add($a, 5) ?: <8)`'
    line = printed('core/conditions/form/optional-edges', pre, prog); print('   %s%s' % (pre, got))
    if line is None or not line.startswith(pre + got + ' ' + prog): bad.append('differs: ' + pre)
    got2 = modes(cond(r'(?<a>\d+)?x', 'a', opt('a', lambda M: num(M['a']) is not None and num(M['a']) < 8, {'a': DP})),
                 ['x', '7x', '12x', '07x'], '9x x', '9x 7x x')
    pre2, prog2 = 'An unbounded group, no arithmetic: ', '(`/(?<a>\\d+)?x/ & (a ?: <8)`)'
    line2 = printed('core/conditions/form/optional-edges', pre2, prog2); print('   %s%s' % (pre2, got2))
    if line2 is None or not line2.startswith(pre2 + got2 + ' ' + prog2): bad.append('differs: ' + pre2)
    c = norm(CORE)
    for s in ('Where the compiler cannot decide the absent case within the budget (no number stated), the entry is a compile error asking for an explicit default',
              'by ABILITY, not by the group\'s shape, as count\'s budget rule',
              '`?:` whose absent case the compiler cannot decide within the budget (it asks for an explicit default)'):
        if s not in c: bad.append('missing: ' + s[:40])
    for s in ('over an unbounded group under arithmetic, a compile error', 'unbounded under arithmetic (it asks for an explicit default)'):
        if s in c: bad.append('stale: ' + s[:40])
    check('ABILITY142', not bad, '`\\d+` decided by an interval; the rule by ability; the shape text gone' if not bad else str(bad))

# ---------- READSET142 ----------
def readset():
    def t(L):
        a = 0 if sab('s6') else num(L['a'])
        if L['h'] is not None: return num(L['h']) < num(L['a'])
        return any(int(v) < a for v in D)
    rx = cond(r'(?<a>\d)(?<h>\d)?x', 'ah', t)
    w = {s: rx.whole(s) for s in ('0x', '5x')}
    print('   `/(?<a>\\d)(?<h>\\d)?x/ & (h ?: <$a)`, h absent: `0x` %s, `5x` %s' % tuple('HOLDS' if w[s] else 'FAILS' for s in ('0x', '5x')))
    print('   %s' % modes(rx, ['0x', '5x', '53x', '57x'], '0x 5x', '0x 5x 57x 53x'))
    line = printed('core/conditions/form/optional-edges', 'A read in the set: modes: a compile error', '(h ?: <$a)')
    ok = (not w['0x']) and w['5x'] and line is not None and 'a `$` read in a `?:` set (for now)' in CORE
    check('READSET142', ok, 'the absent answer depends on the match (FAILS `0x`, HOLDS `5x`): printed a compile error' if ok else 'no witness or not printed')

# ---------- IDENT142 ----------
def ident():
    dig = lambda v: v is not None and len(v) == 1 and v.isdigit()
    def notin(n): return (lambda L: L[n] is None or not dig(L[n])) if sab('s7') else opt(n, lambda M: not dig(M[n]), {n: D})
    left = cond(r'(?<a>\d)?,(?<b>\d)?', 'ab', lambda L: not (dig(L['a']) and dig(L['b'])))
    right = cond(r'(?<a>\d)?,(?<b>\d)?', 'ab', lambda L: notin('a')(L) or notin('b')(L))
    W = [',', '5,', ',3', '5,3']
    l, r = modes(left, W, '5,3 ,', '5,3 , 5,'), modes(right, W, '5,3 ,', '5,3 , 5,')
    print('   `!(a: /\\d/, b: /\\d/)`: %s\n   `(a ?: ~/\\d/) | (b ?: ~/\\d/)`: %s' % (l, r))
    bad = [] if l != r else ['the record De Morgan holds: no witness']
    c, cd, lb = norm(CORE), norm(CD), norm(LIB)
    gone = [(c, '- A test on a label no match can set draws a warning, not an error: it is a test that can never pass'),
            (c, 'Absent or outside: WHOLE'), (cd, '`(h ?: ~S)` absent or outside; `!(h: S)` = `(h ?: ~S)` — SUPPORTED'),
            (cd, '`?:` never rejects and an "if present"'), (lb, 'with `?:` it never rejects (the line "If present").'),
            (c, '| a test that can never pass (a test on a label no match can set included); one that can never fail')]
    here = [(c, 'its outcome is fixed, `pcrec.test.never` where it can never pass'), (c, 'Outside, or absent with a group value outside: WHOLE'),
            (cd, 'NOT SUPPORTED in general (docs/dev/lanes/predfix142_evidence/predfix142_model.py IDENT142'),
            (lb, 'except on a label no match can set, which has no value'), (c, '| a test whose outcome is fixed:')]
    bad += ['stale: ' + s[:40] for t, s in gone if s in t] + ['missing: ' + s[:40] for t, s in here if s not in t]
    check('IDENT142', not bad, 'the record De Morgan parts on `,`; stale lines gone, qualified ones present' if not bad else str(bad))

# ---------- INLOOP142 ----------
def inloop():
    prog = '(`/(?:(\\d)?;)*/ & ($1: <5)`)'
    pat = r'(?:(?<p>)(?<g1>\d)?;)*'
    def run(k, carried=False):
        t = lambda L: L['g1'] is not None and int(L['g1']) < k
        return modes(cond(pat, ['g1'], t, carried), ['3;;', '3;', '4;', '5;'], '3;;', '3;; 7;3;')
    got = run(4 if sab('s8') else 5)
    line = [l for l in piece(CORE, 'core/labels/numbers/in-loop').split('\n') if l.endswith(prog)]
    bites = run(4) != run(5) != run(6)
    cap = run(5, carried=True).startswith('WHOLE `3;;` HOLDS')
    print('   label: %s\n   a bound of 4 or 6 gives another line: %s; the carried capture holds on `3;;`: %s' % (got, bites, cap))
    ok = len(line) == 1 and line[0] == got + ' ' + prog and bites and cap
    check('INLOOP142', ok, 'the printed line with `4;` and `5;`; the bound is now witnessed' if ok else 'got ' + got)

# ---------- EXPORT142 ----------
ESENT = {'under': 'a name beginning with `_` is removed from any export AUTOMATICALLY, even when the selector matches it.',
         'none': 'one that matches no name is a compile error',
         'noexport': 'A file with no `export(…)` exports nothing, and importing from it is a compile error naming the file',
         'everything': '`pcrec.export(pcrec.everything)` exports every other name.',
         'jsonl': '`row := …` `field := …` `jsonl := …` then `export("jsonl")`: an importer reaches `jsonl` and no helper.',
         'underonly': 'and so is one that selects no exportable name (`export("_x")`: only `_` names; settled by the manager from the ruled rules)'}
def export(names, sel):
    if sel is None: return []
    hit = [n for n in names if re.fullmatch(sel, n)]
    if not hit: return 'ERROR: selects no name'
    kept = [n for n in hit if not n.startswith('_')]
    if not kept and not sab('s9'): return 'ERROR: selects no exportable name'
    return kept
def export_grid():
    txt = norm(CORE) + ' ' + norm(LIB)
    dates = ['leap', 'weekday_of', '_month_days']; js = ['row', 'field', 'jsonl']
    grid = [('dates', 'export(everything)', dates, r'(?s:.*)', ['leap', 'weekday_of'], ['under', 'everything']),
            ('dates', 'export("leap" | "_month_days")', dates, 'leap|_month_days', ['leap'], ['under']),
            ('dates', 'export("leep")', dates, 'leep', 'ERROR: selects no name', ['none']),
            ('dates', 'no export', dates, None, [], ['noexport']),
            ('jsonl lib', 'export("jsonl")', js, 'jsonl', ['jsonl'], ['jsonl']),
            ('dates', 'export("_month_days")', dates, '_month_days', 'ERROR: selects no exportable name', ['underonly'])]
    und = []
    for f, sp, names, sel, want, need in grid:
        got = export(names, sel); miss = [n for n in need if norm(ESENT[n]) not in txt]
        print('   %-10s %-32s %-36s %s' % (f, sp, got, ('UNDECIDED ' + str(miss)) if miss else 'by ' + ','.join(need)))
        if miss or got != want: und.append((sp, got, miss))
    stale = 'whether that is an error (it selected nothing exportable) is NOT STATED' in LD
    check('EXPORT142', not und and not stale, '%d rows decided, the `_`-only row ERROR' % len(grid) if not (und or stale) else str(und) + (' stale NOT STATED' if stale else ''))

# ---------- QUOTES142 ----------
def load(path, name):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def quotes():
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        ext = load(os.path.join(LANES, 'predfix141_evidence', 'add_rulings.py') if sab('s10') else os.path.join(HERE, 'add_rulings.py'), 'ext')
        words = {t: w for t, w, _ in ext.entries()}
    finally:
        os.chdir(cwd)
    cg = '2026-12-01 OWNER RULING — condition-group and number-in-loop CLOSED by later rulings (yes)'
    bad = [] if words.get(cg) == '1,2: yes.' else ['the condition-group words: %r' % words.get(cg, '')[:40]]
    n = 0
    for f, t in (('core_details', CD), ('library_details', LD), ('parked_details', R('docs/design/predicates/parked_details.md'))):
        for m in re.finditer(r'^- 2026-12-01 "(.*)" \(record: "(.*)"\)', t, re.M):
            q, title = m.group(1), m.group(2)
            if '" Class:' in q: bad.append('%s: Class inside a quote (%s)' % (f, title[:40]))
            if title in words:
                n += 1
                if re.sub(r'\s', '', q) != re.sub(r'\s', '', words[title]): bad.append('%s: quote differs from the extractor (%s)' % (f, title[:40]))
    print('   extractor entries %d; 2026-12-01 items checked %d' % (len(words), n))
    check('QUOTES142', not bad, 'the quote boundary at the closing quote; every item agrees' if not bad else str(bad[:4]))

# ---------- FOLDS142 ----------
def folds():
    T = {'core': norm(CORE), 'lib': norm(LIB), 'park': norm(PARK), 'cd': norm(CD), 'ld': norm(LD)}
    if sab('s11'): T['core'] += ' - In separate bindings the override entries handle a shared name.'
    present = [('core', 'The selector is a pattern matched whole over the file\'s names (the manager\'s reading, lib/builtin/export)'),
               ('core', 'that it is exported alone by `export("jsonl")`, the documents\' worked example, is the manager\'s reading'),
               ('lib', 'selects (matched whole: the manager\'s reading)'),
               ('lib', 'exported alone, the worked example (the manager\'s reading)'),
               ('cd', '- (b) `h+`, `h*`, `(a?, b)` are compile errors — SUPPORTED'),
               ('cd', 'put to the owner 2026-12-01 and ruled (a)'),
               ('core', '"Every member" is every member `.` reaches: on an imported file, what its `export(…)` selects'),
               ('core', 'Separate bindings bring a shared name twice, the two-spreads compile error'),
               ('lib', 'a `module: ?` name is reached through `pcrec` like every provided name'),
               ('lib', 'marked: as written it is no legal entry'),
               ('park', 'what is left of this idea is the author\'s own set written out'),
               ('park', 'carries the mark\'s existential again, per entry over the label\'s domain'),
               ('cd', 'TOLD to him 2026-12-02')]
    absent = [('core', '- Ruled: the choice is an explicit call, `pcrec.export(sel)` (`export(sel)` under `{*} := pcrec`); the selector is a pattern'),
              ('core', 'The expected library shape, his:'), ('lib', 'His expected library shape, the worked example:'),
              ('cd', '`(a?, b)` are compile errors for now'), ('cd', 'never put to the owner (`grep -c condition-group`'),
              ('core', 'is every public member'), ('core', 'In separate bindings the override entries handle a shared name.'),
              ('lib', 'how a `module: ?` name is reached is open'), ('park', 'is a different, one-row test'), ('cd', 'not put to him. His example')]
    miss = [s[:50] for f, s in present if norm(s) not in T[f]]; left = [s[:50] for f, s in absent if norm(s) in T[f]]
    check('FOLDS142', not miss and not left, 'present %d/%d, stale left %d' % (len(present) - len(miss), len(present), len(left)) + ((': missing %s; stale %s' % (miss, left)) if (miss or left) else ''))

# ---------- CITES142 ----------
TITLES = ('2026-12-01 OWNER RULING — export-choice: an explicit `pcrec.export(...)`; "everything" is a selector; `_` bindings always removed',
          '2026-12-01 OWNER — `pcrec.everything` is a filter matching everything, usable wherever wanted',
          '2026-12-01 OWNER RULING — condition-group and number-in-loop CLOSED by later rulings (yes)',
          '2026-12-01 OWNER RULING — optional-general: (a), refined: `?:` = absent parts may be any value their group could match, decided once at compile time',
          '2026-12-01 OWNER — "pcrec.rx ?" answered; nested-binding-list: agree, lower priority',
          '2026-12-02 MANAGER — predfold1202b merged; consequences of optional-general told; the lane\'s questions settled')
SECTION = {'lib/rx': ['lib/rx/classes', 'lib/rx/repeat']}
def cites():
    det = {'core': CD, 'lib': LD}
    if sab('s12'): det['core'] = det['core'].replace('(record: "%s")' % TITLES[5], '(record: "x")', 1)
    miss, n = [], 0
    for title in TITLES:
        blk = REC[REC.index('### ' + title + '\n'):]; e = blk.find('\n### ', 5); blk = blk[:e] if e > 0 else blk
        tags = [x for t in re.search(r'^tags:(.*)$', blk, re.M).group(1).split() for x in SECTION.get(t, [t])]
        for tag in tags:
            n += 1
            t = det[tag.split('/')[0]]; m = re.search(r'^## ' + re.escape(tag) + ' — ', t, re.M)
            if not m: miss.append((tag, 'no entry')); continue
            e = t.find('\n## ', m.end()); seg = t[m.start():e if e > 0 else len(t)]
            k = seg.find('\nrulings:'); k2 = min(x for x in (seg.find('\nrejected:'), seg.find('\nreadings:'), seg.find('\nhistory:'), len(seg)) if x > k)
            if '(record: "%s")' % title not in seg[k:k2]: miss.append((tag, title[:50]))
    print('   %d entries, %d tagged pieces' % (len(TITLES), n))
    check('CITES142', not miss, 'every tagged piece cites its entry, the 2026-12-02 MANAGER entry included' if not miss else str(miss))

def blocks():
    B = os.path.join(LANES, 'predfold1202b_evidence', 'blocks')
    if sab('s13'):
        d = tempfile.mkdtemp(prefix='blocks142-', dir=TMP)
        for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copy(os.path.join(B, f), d)
        L = open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read().split('\n')
        open(os.path.join(d, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join(l for l in L if not l.startswith('noblock\tlib/math\t')))
        B = d
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'blocks_check.py'), '--root', ROOT], cwd=ROOT, capture_output=True, text=True)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    check('BLOCKS142', p.returncode == 0, 'blocks_check exit %d' % p.returncode)

print('== SUCC142: predfold1202b_model.py re-run'); succ()
print('== DOMAIN142: the absent part\'s domain (GENFORM-1, EXAMPLES-3)'); domain_check()
print('== ONEWIT142: each entry its own witness (GENFORM-4)'); onewit()
print('== ONEVAL142: one value per absent label in an entry (GENFORM-8)'); oneval()
print('== ABILITY142: the compile error by ability (GENFORM-6, RULING-2 (c))'); ability()
print('== READSET142: a `$` read in a `?:` set (GENFORM-3)'); readset()
print('== IDENT142: the `!` identities and the fixed-outcome sentences (GENFORM-5)'); ident()
print('== INLOOP142: the in-loop witness (EXAMPLES-2)'); inloop()
print('== EXPORT142: export(sel), the `_`-only row (RULING-2 (a))'); export_grid()
print('== QUOTES142: the rulings quote boundary (RULING-1)'); quotes()
print('== FOLDS142: the doc fixes (RULING-3, RULING-4, EXAMPLES-4, GENFORM-4)'); folds()
print('== CITES142: the six entries cited'); cites()
print('== BLOCKS142: the building-blocks checker'); blocks()
nf = [n for n, ok in RESULTS if not ok]
print('predfix142_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
