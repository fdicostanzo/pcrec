#!/usr/bin/env python3
"""predfold1202b_model.py -- lane predfold1202b's evidence, the NEW CHAIN HEAD (successor of predfold1202_model.py).

Checks (each has one sabotage plant, PREDFOLD1202B_SABOTAGE=sN):
  SUCC1202B     predfold1202_model.py re-run: its output equals its committed .out byte for byte, or every differing
                line is DECLARED in predfold1202b_succ_decl.tsv; no declared line holds `traceback`/`not as declared`
                in its reason.                                              plant s1: an undeclared differing line
  OPTIONAL1202B libpcre2 10.46 with callouts, the LABEL read through a PER-PASS MARKER group (set iff its capture
                starts at or after the marker), never the carried capture; optional-general (a): absent parts range
                over their group's values (the digits), the entry holds when some assignment passes. Every `?:` run
                line printed in core.md's three optional pieces is reproduced byte for byte from the model; the pair
                and the `< 8` answers equal a pure-regex form; (c) "any part absent holds" differs on `,9` and `4,`;
                his example holds nowhere.                                  plant s2: (c) in place of (a)
  INLOOP1202B   number-in-loop: `/(?:(\\d)?;)*/ & ($1: <5)` through a per-pass marker gives the printed line; the
                carried capture gives WHOLE `3;;` HOLDS (the rejected (b)).   plant s3: the carried capture read
  EXPORT1202B   a model of `export(sel)` over a file's names (a selector matched whole; `_` names removed after
                selection; no name selected a compile error), each grid row decided by a sentence standing in
                core.md/library.md.                                          plant s4: `_` removal switched off
  NAMEGRID1202B name resolution x import line, each cell decided by a standing sentence: `pcrec.rx.digit`, `rx.digit`
                with and without `{*} := pcrec`, `digit`, the nested list and its `range` clash, `everything`.
                                                                             plant s5: a deciding sentence removed
  FOLDS1202B    present/absent sentences: the five pieces now `ruled`, `module: pcrec.rx` (no `module: rx`), the
                syntax-summary note, building_blocks.md/blocks.tsv no longer listing the closed slugs as open.
                                                                             plant s6: a closed slug restored
  CITES1202B    each of the five record entries cited by a `rulings:` item on every piece its `tags:` line names
                (a section tag `lib/rx`: its pieces).                        plant s7: one item dropped
  BLOCKS1202B   blocks/blocks_check.py (verbatim copy of predfold1202's) exits 0 on the carried blocks.tsv.
                                                                             plant s8: a covering row dropped
Verdict: the last line `predfold1202b_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import itertools, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
SAB = set(os.environ.get('PREDFOLD1202B_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def norm(t): return ' '.join(t.split())
CORE, LIB, CD, LD = (R('docs/design/predicates/' + f) for f in ('core.md', 'library.md', 'core_details.md', 'library_details.md'))
BB = R('docs/dev/pred/building_blocks.md'); REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TSV = open(os.path.join(HERE, 'blocks', 'blocks.tsv'), encoding='utf-8').read()
TMP = os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x'))
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))
def piece(text, tag):
    m = re.search(r'^### .*\[' + re.escape(tag) + r'\].*$', text, re.M); assert m, tag
    e = text.find('\n### ', m.end()); e2 = text.find('\n## ', m.end())
    ends = [x for x in (e, e2) if x >= 0]; return text[m.start():min(ends) if ends else len(text)]

# ---------- SUCC1202B ----------
NONDECL = re.compile(r'traceback|not as declared', re.I)
def succ():
    m = os.path.join(LANES, 'predfold1202_evidence', 'predfold1202_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    got = p.stdout.split('\n')
    if sab('s1'): got.insert(3, 'FAIL PLANTED: an undeclared differing line')
    want = open(os.path.join(LANES, 'predfold1202_evidence', 'predfold1202_model.out'), encoding='utf-8').read().split('\n')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202b_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    declared = {d[2] for d in decl if d[0] == 'DECLARED'}
    bad = [d[2][:80] for d in decl if d[0] == 'DECLARED' and NONDECL.search(d[3])]
    import difflib
    diff = [l[1:] for l in difflib.unified_diff(want, got, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    und = [l for l in diff if l not in declared]
    print('   declarations: %d LAUNCH, %d DECLARED' % (sum(d[0] == 'LAUNCH' for d in decl), len(declared)))
    print('   predfold1202_model.py rc %d; last line: %s; differing lines %d (undeclared %d)' % (p.returncode, got[-2] if len(got) > 1 else '', len(diff), len(und)))
    for u in und: print('   UNDECLARED: %s' % u[:120])
    check('SUCC1202B', not und and not bad, 'byte-identical to its committed .out' if not diff else '%d differing, %d undeclared' % (len(diff), len(und)))

# ---------- the optional entry, libpcre2 ----------
D = [str(i) for i in range(10)]
def modes(rx, whole, srch, fa):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
    r = rx.search(srch); b = 'SEARCHED `%s` ' % srch + ('FAILS' if r is None else '`%s`@%d' % (srch[r[0]:r[1]], r[0]))
    c = 'FIND-ALL `%s` [' % fa + ', '.join('`%s`@%d' % (fa[i:j], i) for i, j, _ in rx.findall(fa)) + ']'
    return ' / '.join((a, b, c))
def cond(pat, names, test, carried=False):
    """pat with a pass marker `p` before it; the labels `names` read through the marker; the test at the end."""
    def e(ctx):
        p = ctx.span('p'); lab = {}
        for n in names:
            sp = ctx.span(n)
            ok = sp is not None and (carried or (p is not None and sp[0] >= p[0]))
            lab[n] = ctx.get(n) if ok else None
        return test(lab)
    return P.Pcre(pat + '(?C"e")', {'e': e})
def general(parts, pred, dom):
    """optional-general (a): absent parts may be any value their group could match (decided once: the product)."""
    if sab('s2'): return anyabsent(parts, pred)
    def t(L):
        ab = [n for n in parts if L[n] is None]
        for vals in itertools.product(*[dom[n] for n in ab]):
            M = dict(L); M.update(zip(ab, vals))
            if pred(M): return True
        return False
    return t
def anyabsent(parts, pred): return lambda L: any(L[n] is None for n in parts) or pred(L)
def num(v): return int(v) if v is not None and v.isdigit() else None
def add_lt(names, k, plus=0):
    def f(M):
        xs = [num(M[n]) for n in names]
        return all(x is not None for x in xs) and sum(xs) + plus < k
    return f
PAIR = r'(?<p>)(?<a>\d)?,(?<b>\d)?'; DOM = {'a': D, 'b': D}
eq53 = lambda M: (M['a'], M['b']) == ('5', '3')
ge53 = lambda M: (int(M['a']), int(M['b'])) >= (5, 3)
LINES = [  # (piece, printed line prefix, the program as printed, the model's run)
 ('optional-entry', 'The entry `?:`: ', '(`/(?<h>\\d)?x/ & (h ?: <5)`)',
  lambda: modes(cond(r'(?<p>)(?<h>\d)?x', 'h', general('h', lambda M: int(M['h']) < 5, {'h': D})), ['x', '3x', '7x'], '7x x', '7x 3x x')),
 ('optional-entry', 'The default inside the set: ', '(`/(?<h>\\d)?x/ & (h = "0": <5)`)',
  lambda: modes(cond(r'(?<p>)(?<h>\d)?x', 'h', lambda L: int(L['h'] if L['h'] is not None else '0') < 5), ['x', '3x', '7x'], '7x x', '7x 3x x')),
 ('optional-entry', 'No value of the group in the set: ', '(`/(?<h>\\d)?x/ & (h ?: "x")`, `pcrec.test.never`)',
  lambda: modes(cond(r'(?<p>)(?<h>\d)?x', 'h', general('h', lambda M: M['h'] == 'x', {'h': D})), ['x', '3x'], '3x x', '3x x')),
 ('optional-edges', 'The joint: ', '(`/(?<a>\\d)?,(?<b>\\d)?/ & ((a, b) ?: ("5", "3"))`)',
  lambda: modes(cond(PAIR, 'ab', general('ab', eq53, DOM)), ['5,3', ',3', '5,', ',', ',9', '5,9'], '5,9 ,9', '5,9 ,9 5,3')),
 ('optional-edges', 'The record of the same entries: ', '(`/(?<a>\\d)?,(?<b>\\d)?/ & (a ?: "5", b ?: "3")`)',
  lambda: modes(cond(PAIR, 'ab', lambda L: general('a', lambda M: M['a'] == '5', DOM)(L) and general('b', lambda M: M['b'] == '3', DOM)(L)), ['5,3', ',3', '5,', ',', ',9', '5,9'], '5,9 ,9', '5,9 ,9 5,3')),
 ('optional-edges', 'A joint left part against a bound: ', '(`/(?<a>\\d)?,(?<b>\\d)?/ & ((a, b) ?: >= (5, 3))`)',
  lambda: modes(cond(PAIR, 'ab', general('ab', ge53, DOM)), ['6,1', '5,3', '5,1', ',1', ',9', '5,', '2,', '4,', ','], '5,1 ,1 6,0', '5,1 5,4 ,1 2, 7,')),
 ('optional-edges', 'A computed value: ', '(`/(?<a>\\d)?,(?<b>\\d)?/ & (math.add($a, $b) ?: <3)`)',
  lambda: modes(cond(PAIR, 'ab', general('ab', add_lt('ab', 3), DOM)), ['1,1', '2,2', ',2', ',3', '4,', ','], '4, ,3 ,2', '4, ,3 ,2 1,1')),
 ('optional-edges', 'His example, never holding: ', '(`[a = rx.digit?] ... (math.add($a, 5) ?: <4)`',
  lambda: modes(cond(r'(?<p>)(?<a>\d?)', 'a', general('a', add_lt('a', 4, 5), {'a': D})), ['', '2', '3', '9'], '9 2', '9 2 3')),
 ('optional-edges', 'The absent label, against `< 8`: ', '(`[a = rx.digit]? ... "x" ... (math.add($a, 5) ?: <8)`',
  lambda: modes(cond(r'(?<p>)(?<a>\d)?x', 'a', general('a', add_lt('a', 8, 5), {'a': D})), ['x', '2x', '3x', '9x'], '3x x', '3x 2x x')),
]
def printed_line(tag, prefix, prog):
    body = piece(CORE, 'core/conditions/form/' + tag)
    ls = [l for l in body.split('\n') if l.startswith(prefix) and prog in l]
    return ls[0] if len(ls) == 1 else None
def optional():
    bad = []
    for tag, prefix, prog, run in LINES:
        got = run(); line = printed_line(tag, prefix, prog)
        print('   %-15s %s%s' % (tag, prefix, got))
        if line is None: bad.append('not printed once: ' + prefix); continue
        if prefix + got + ' ' + prog not in line: bad.append('differs: ' + prefix)
    # regex forms (no callout): the pair and the `< 8` contrast
    rf = [(modes(P.Pcre(r'(?<a>5)?,(?<b>3)?'), ['5,3', ',3', '5,', ',', ',9', '5,9'], '5,9 ,9', '5,9 ,9 5,3'), LINES[3][3]()),
          (modes(P.Pcre(r'(?<a>[0-2])?x'), ['x', '2x', '3x', '9x'], '3x x', '3x 2x x'), LINES[8][3]())]
    for a, b in rf:
        if a != b: bad.append('regex form differs: ' + a[:60])
    print('   regex forms `(?<a>5)?,(?<b>3)?` and `(?<a>[0-2])?x` agree: %s' % all(a == b for a, b in rf))
    c9 = cond(PAIR, 'ab', anyabsent('ab', eq53)).whole(',9'); a9 = cond(PAIR, 'ab', general('ab', eq53, DOM)).whole(',9')
    c4 = cond(PAIR, 'ab', anyabsent('ab', ge53)).whole('4,'); a4 = cond(PAIR, 'ab', general('ab', ge53, DOM)).whole('4,')
    print('   (c) against (a): `,9` %s/%s, `4,` against the bound %s/%s' % (c9, a9, c4, a4))
    if not (c9 and not a9 and c4 and not a4): bad.append('(c) does not part from (a) as recorded')
    # old reading of `(h ?: "x")`: absent held; now never (the answer change)
    old = modes(cond(r'(?<p>)(?<h>\d)?x', 'h', lambda L: L['h'] is None or L['h'] == 'x'), ['x', '3x'], '3x x', '3x x')
    print('   the answer change, `(h ?: "x")` under the old statement: %s' % old)
    check('OPTIONAL1202B', not bad, '%d printed lines reproduced; regex forms agree; (c) parts on `,9` and `4,`' % len(LINES) if not bad else str(bad))

# ---------- INLOOP1202B ----------
def inloop():
    line = '(`/(?:(\\d)?;)*/ & ($1: <5)`)'
    want = 'WHOLE `3;;` FAILS, `3;` HOLDS / SEARCHED `3;;` `3;`@0 / FIND-ALL `3;; 7;3;` [`3;`@0, `7;3;`@4]'
    t = lambda L: L['g1'] is not None and int(L['g1']) < 5
    got = modes(cond(r'(?:(?<p>)(?<g1>\d)?;)*', ['g1'], t, carried=sab('s3')), ['3;;', '3;'], '3;;', '3;; 7;3;')
    cap = cond(r'(?:(?<p>)(?<g1>\d)?;)*', ['g1'], t, carried=True).whole('3;;')
    body = piece(CORE, 'core/labels/numbers/in-loop')
    print('   label: %s; the carried capture on `3;;`: %s' % (got, 'HOLDS' if cap else 'FAILS'))
    ok = got == want and (want + ' ' + line) in body and cap and '[core/labels/numbers/in-loop]   ruled' in body
    check('INLOOP1202B', ok, 'the label (ruled) reproduced; the capture would hold on `3;;`' if ok else 'got ' + got)

# ---------- EXPORT1202B ----------
ESENT = {
 'explicit': 'A library file exports only what an explicit `pcrec.export(sel)` selects among its names, a `_` name never; a file with no export exports nothing.',
 'under': 'a name beginning with `_` is removed from any export AUTOMATICALLY, even when the selector matches it.',
 'none': 'one that matches no name is a compile error',
 'noexport': 'A file with no `export(…)` exports nothing, and importing from it is a compile error naming the file',
 'everything': '`pcrec.export(pcrec.everything)` exports every other name.',
 'jsonl': '`row := …` `field := …` `jsonl := …` then `export("jsonl")`: an importer reaches `jsonl` and no helper.',
}
EVERYTHING = r'(?s:.*)'
def export(names, sel):
    """None = no export call; else the selected names less `_` ones; 'ERROR' if the selector matches no name."""
    if sel is None: return []
    hit = [n for n in names if re.fullmatch(sel, n)]
    if not hit: return 'ERROR: selects no name'
    return hit if sab('s4') else [n for n in hit if not n.startswith('_')]
def export_grid():
    txt = norm(CORE) + ' ' + norm(LIB)
    dates = ['leap', 'weekday_of', '_month_days']; js = ['row', 'field', 'jsonl']
    grid = [('dates', 'export(everything)', dates, EVERYTHING, ['leap', 'weekday_of'], ['explicit', 'under', 'everything']),
            ('dates', 'export("leap" | "_month_days")', dates, 'leap|_month_days', ['leap'], ['under']),
            ('dates', 'export("leep")', dates, 'leep', 'ERROR: selects no name', ['none']),
            ('dates', 'no export', dates, None, [], ['noexport']),
            ('jsonl lib', 'export("jsonl")', js, 'jsonl', ['jsonl'], ['jsonl'])]
    und = []
    for f, sp, names, sel, want, need in grid:
        got = export(names, sel); miss = [n for n in need if norm(ESENT[n]) not in txt]
        print('   %-10s %-32s %-28s %s' % (f, sp, got, ('UNDECIDED ' + str(miss)) if miss else 'by ' + ','.join(need)))
        if miss or got != want: und.append((sp, got, miss))
    print('   %-10s %-32s %-28s %s' % ('dates', 'export("_month_days")', export(dates, '_month_days'), 'UNDECIDED (not stated: is an export that keeps nothing an error? a question left)'))
    check('EXPORT1202B', not und, '%d rows decided; the `_`-only selection left as a question' % len(grid) if not und else str(und))

# ---------- NAMEGRID1202B ----------
NSENT = {
 'predecl': 'No provided name is reached bare without the `{*} := pcrec` line: nothing is bare except `pcrec` itself.',
 'suggest': 'a compile error naming it and suggesting `{*} := pcrec` or `pcrec.NAME`',
 'tree': 'One module tree: the rx parts live inside `pcrec` (`pcrec.rx.digit`); `{*} := pcrec` gives `rx` bare (`rx.digit`), `{rx} := pcrec` only the rx parts, and `digit` bare needs `{*} := rx` after it',
 'nest': 'NESTING is pure sugar (ruled, low priority: fold now, build later): inside a binding list, `{…} := m` takes the member m apart the same way.',
 'clash': 'A name brought by two spreads (two `*`, a nested list\'s included: core/modules/binding-list) is a compile error naming both sources',
 'leave': '`{*, {*, _ := range} := rx} := pcrec` or a rename',
 'everything': '`pcrec.everything` is a provided filter that matches everything (ruled), the same set as `/(?s:.*)/` over names',
}
PCREC = {'rx': {'digit', 'range', 'letter'}, 'range': None, 'some': None, 'everything': None, 'export': None}
def spread(scope, mod, entries):
    """bind every member of mod (a dict) under its own name, less the explicitly written ones; nested lists recurse."""
    out, errs = {}, []
    written = {k for k, _ in entries}
    for k in mod:
        if k not in written: out.setdefault(k, []).append('*')
    for k, v in entries:
        if isinstance(v, list):
            sub, e = spread(scope, {m: None for m in mod[k]} if isinstance(mod[k], set) else mod[k], v); errs += e
            for n, src in sub.items(): out.setdefault(n, []).extend(k + '.' + s for s in src)
        elif v != '_': out.setdefault(v, []).append(k)
    for n, src in out.items():
        if len(src) > 1: errs.append('%s brought by %s' % (n, ' and '.join(src)))
    return out, errs
def resolve(name, line):
    """the resolution of a written name under one import line (None = no line)."""
    if line is None:
        bound = {'pcrec': ['predeclared']}; errs = []
    else:
        bound, errs = spread({}, PCREC, line); bound['pcrec'] = ['predeclared']
    if errs: return 'compile error: ' + '; '.join(errs)
    head = re.split(r'[.(]', name)[0]
    if head in bound: return 'resolves'
    return 'compile error naming `%s`, suggesting `{*} := pcrec` or `pcrec.%s`' % (head, head)
def namegrid():
    txt = norm(CORE) + ' ' + norm(LIB)
    if sab('s5'): txt = txt.replace(norm(NSENT['tree']), '')
    star = []; nested = [('rx', [])]; nested_fix = [('rx', [('range', '_')])]
    grid = [('pcrec.rx.digit', 'no line', None, 'resolves', ['predecl', 'tree']),
            ('rx.digit', 'no line', None, 'compile error naming `rx`, suggesting `{*} := pcrec` or `pcrec.rx`', ['predecl', 'suggest']),
            ('rx.digit', '{*} := pcrec', star, 'resolves', ['tree']),
            ('digit', '{*} := pcrec', star, 'compile error naming `digit`, suggesting `{*} := pcrec` or `pcrec.digit`', ['tree']),
            ('digit', '{*, {*} := rx} := pcrec', nested, 'compile error: range brought by * and rx.*', ['nest', 'clash']),
            ('digit', '{*, {*, _ := range} := rx} := pcrec', nested_fix, 'resolves', ['nest', 'leave']),
            ('export(everything)', '{*} := pcrec', star, 'resolves', ['everything'])]
    und = []
    for nm, ln, line, want, need in grid:
        got = resolve(nm, line); miss = [n for n in need if norm(NSENT[n]) not in txt]
        print('   %-20s %-36s %-60s %s' % (nm, ln, got, ('UNDECIDED ' + str(miss)) if miss else 'by ' + ','.join(need)))
        if miss or got != want: und.append((nm, ln, got, miss))
    names = ['leap', '_month_days', 'pcrec.test.never', 'compare.width.variable_width', '']
    allm = all(re.fullmatch(EVERYTHING, n) for n in names)
    print('   `everything` (`/(?s:.*)/`) matches every grid name %s: %s' % (names, allm))
    check('NAMEGRID1202B', not und and allm, '%d cells; undecided %s' % (len(grid), und or 'none'))

# ---------- FOLDS1202B ----------
def folds():
    texts = {'core': norm(CORE), 'lib': norm(LIB), 'bb': norm(BB), 'tsv': TSV}
    if sab('s6'): texts['tsv'] += ' partly; owner: number-in-loop'
    present = [('core', '[core/modules/export]   ruled 2026-12-01'), ('core', '[core/conditions/quantified/group]   ruled 2026-12-01'),
               ('core', '[core/labels/numbers/in-loop]   ruled 2026-12-01'), ('core', '[core/conditions/form/optional-edges]   ruled 2026-12-01'),
               ('core', '[core/conditions/form/optional-general]   ruled 2026-12-01'), ('lib', '[lib/builtin/export]   ruled 2026-12-01'),
               ('core', 'a condition\'s `(… ?: …)` resembles PCRE\'s non-capturing group `(?:…)`: harmless, predicate code is not rx text'),
               ('lib', 'module: pcrec.rx'), ('core', '`?:` is shorthand for a default inside the set: `(h ?: <5)` answers as `(h = "0": <5)`'),
               ('bb', 'RULED 2026-12-01 and so no longer open: condition-group')]
    absent = [('lib', 'module: rx '), ('core', 'open condition-group'), ('core', 'open number-in-loop'), ('core', 'open optional-entry-edges'),
              ('core', 'open optional-label-general'), ('lib', 'open export-choice'), ('core', 'compile error for now (`/(?<a>'),
              ('core', 'a file that exports nothing is a compile error'), ('bb', '| condition-placement | condition-group |'),
              ('tsv', 'owner: condition-group'), ('tsv', 'owner: optional-entry-edges'), ('tsv', 'owner: export-choice'), ('tsv', 'owner: number-in-loop')]
    miss = [(f, s[:50]) for f, s in present if norm(s) not in texts[f] and s not in texts[f]]
    left = [(f, s[:50]) for f, s in absent if s in texts[f] or (f != 'tsv' and norm(s) in texts[f])]
    nrx = len(re.findall(r'^module: pcrec\.rx$', LIB, re.M))
    print('   `module: pcrec.rx` lines: %d (the two lib/rx pieces)' % nrx)
    check('FOLDS1202B', not miss and not left and nrx == 2, 'present %d/%d, stale left %d%s' % (len(present) - len(miss), len(present), len(left), (': missing %s; stale %s' % (miss, left)) if (miss or left) else ''))

# ---------- CITES1202B ----------
TITLES = ('2026-12-01 OWNER RULING — export-choice: an explicit `pcrec.export(...)`; "everything" is a selector; `_` bindings always removed',
          '2026-12-01 OWNER — `pcrec.everything` is a filter matching everything, usable wherever wanted',
          '2026-12-01 OWNER RULING — condition-group and number-in-loop CLOSED by later rulings (yes)',
          '2026-12-01 OWNER RULING — optional-general: (a), refined: `?:` = absent parts may be any value their group could match, decided once at compile time',
          '2026-12-01 OWNER — "pcrec.rx ?" answered; nested-binding-list: agree, lower priority')
SECTION = {'lib/rx': ['lib/rx/classes', 'lib/rx/repeat']}
def cites():
    det = {'core': CD, 'lib': LD}
    if sab('s7'): det['core'] = det['core'].replace('(record: "%s")' % TITLES[2], '(record: "x")', 1)
    miss, n = [], 0
    for title in TITLES:
        blk = REC[REC.index('### ' + title + '\n'):]; blk = blk[:blk.find('\n### ', 5)]
        tags = [x for t in re.search(r'^tags:(.*)$', blk, re.M).group(1).split() for x in SECTION.get(t, [t])]
        for tag in tags:
            n += 1
            t = det[tag.split('/')[0]]; m = re.search(r'^## ' + re.escape(tag) + ' — ', t, re.M)
            if not m: miss.append((tag, 'no entry')); continue
            e = t.find('\n## ', m.end()); seg = t[m.start():e if e > 0 else len(t)]
            k = seg.find('\nrulings:'); k2 = min(x for x in (seg.find('\nrejected:'), seg.find('\nreadings:'), seg.find('\nhistory:'), len(seg)) if x > k)
            if '(record: "%s")' % title not in seg[k:k2]: miss.append((tag, title[:50]))
    print('   %d entries, %d tagged pieces' % (len(TITLES), n))
    check('CITES1202B', not miss, 'every tagged piece cites its entry' if not miss else str(miss))

def blocks():
    B = os.path.join(HERE, 'blocks')
    if sab('s8'):
        d = tempfile.mkdtemp(prefix='blocks1202b-', dir=TMP)
        for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copy(os.path.join(B, f), d)
        L = open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read().split('\n')
        open(os.path.join(d, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join(l for l in L if not l.startswith('noblock\tlib/math\t')))
        B = d
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'blocks_check.py'), '--root', ROOT], cwd=ROOT, capture_output=True, text=True)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    check('BLOCKS1202B', p.returncode == 0, 'blocks_check exit %d' % p.returncode)

print('== SUCC1202B: predfold1202_model.py re-run'); succ()
print('== OPTIONAL1202B: optional-general (a), libpcre2, the label through a per-pass marker'); optional()
print('== INLOOP1202B: number-in-loop, the label'); inloop()
print('== EXPORT1202B: export(sel) over a file\'s names'); export_grid()
print('== NAMEGRID1202B: a written name x the import line'); namegrid()
print('== FOLDS1202B: the folds'); folds()
print('== CITES1202B: the five entries cited'); cites()
print('== BLOCKS1202B: the building-blocks checker'); blocks()
nf = [n for n, ok in RESULTS if not ok]
print('predfold1202b_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
