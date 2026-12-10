#!/usr/bin/env python3
"""predfold1202_model.py -- lane predfold1202's evidence, the NEW CHAIN HEAD (successor of predfix141_model.py).

Checks (each has one sabotage plant, PREDFOLD1202_SABOTAGE=sN):
  SUCC1202     predfix141_model.py re-run: its output equals its committed .out byte for byte, or every differing line
               is DECLARED in predfold1202_succ_decl.tsv; no declared line holds `traceback`/`UNDECLARED`/`NOT AS
               DECLARED`. At this tip CENSUS141 is red by tuple-brackets and declared; CENSUS1202 carries it.
                                                                           plant s1: an undeclared differing line
  BRACES1202   libpcre2 10.46, the LABEL read through a PER-PASS MARKER group (a label is set iff its capture starts at
               or after the marker of the pass), never the carried capture: tuple-brackets' example with `(9, 30)` and
               `[9, 30]` (both must give the record's answers, printed in core_details), and the manager's braces
               answer: `(h: {9, 10})` holds on `9:05`, `((h, m): {(9, 30), (10, 15)})` does not.
                                                                           plant s2: braces read as a tuple
  ALT63        python3 -I `re`, ASCII: `(\\w)\\1` equals the 63-way alternation of doubled `\\w` characters on every
               2-character printable subject; SEARCHED `aa bb cd ee` and FIND-ALL equal.   plant s3: `_` left out
  NAMEGRID1202 spellings x read kind, each cell decided by a sentence standing in core.md: `(9, 30)`, `[9, 30]`,
               `{9, 30}`, `{(9, 30), (10, 15)}`, `[A, B]` where one pattern is expected, the default `(h = "x": S)`.
                                                                           plant s4: a deciding sentence removed
  DEFEQ1202    default-equals folded: the summary's "(default-equals, asked)" and the value-left reading gone, the
               defaults bullet standing.                                   plant s5: the asked item restored
  TUPLE1202    tuple-brackets folded: "aside, asked" and "`[A, B]` is a compile error naming" gone; the positional
               candidate `(a, b) := lo` present, marked NOT a ruling, its piece still `open tuple-parts`.
                                                                           plant s6: the candidate stated as ruled
  VERDICT1202  the OBSERVATION stated where features are classed as VM-needing: core all-dfa, the family table's
               column, library restrictions, building_blocks.md section 8 item 2 and the three vm-engine dependents
               (table and blocks.tsv).                                     plant s7: one dependent row unmarked
  VMSWITCH1202 vm-switch-in-set-one folded: no LEAN/his lean on the VM default in restrictions and import; no "asked,
               vm-switch-in-set-one" in building_blocks.md; vm-engine's reason CONFIRMED.   plant s8: a LEAN restored
  IMPORTS1202  default-imports folded: members and default-set `ruled`; `pcrec` the one predeclared name; the
               suggestion `{*} := pcrec` or `pcrec.NAME`.                  plant s9: members back to open
  CITES1202    each of the five entries cited by a `rulings:` item on every piece its `tags:` line names (default-
               equals and the OBSERVATION by hand: their titles do not say RULING).      plant s10: one item dropped
  BLOCKS1202   blocks/blocks_check.py exits 0.                             plant s11: a covering row dropped
  CENSUS1202   census/census141.py (a verbatim copy of predfix141's) exits 0 with its reasons file carried: the one
               `[A, B]` row (the dropped constructor's refusal) replaced by two, the pair of patterns and its arity
               error (tuple-brackets); every remaining old spelling classed.   plant s12: a reasons row dropped
Verdict: the last line `predfold1202_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
SAB = set(os.environ.get('PREDFOLD1202_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def norm(t): return ' '.join(t.split())
CORE, LIB, CD, LD = (R('docs/design/predicates/' + f) for f in ('core.md', 'library.md', 'core_details.md', 'library_details.md'))
BB = R('docs/dev/pred/building_blocks.md'); REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TMP = os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x'))
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))
def piece(text, tag):
    m = re.search(r'^### .*\[' + re.escape(tag) + r'\].*$', text, re.M); assert m, tag
    e = text.find('\n### ', m.end()); e2 = text.find('\n## ', m.end())
    ends = [x for x in (e, e2) if x >= 0]; return text[m.start():min(ends) if ends else len(text)]

# ---------- SUCC1202 ----------
NONDECL = re.compile(r'traceback|undeclared|not as declared', re.I)
def succ():
    m = os.path.join(LANES, 'predfix141_evidence', 'predfix141_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    got = p.stdout.split('\n')
    if sab('s1'): got.insert(3, 'FAIL PLANTED: an undeclared differing line')
    want = open(os.path.join(LANES, 'predfix141_evidence', 'predfix141_model.out'), encoding='utf-8').read().split('\n')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    declared = {d[2] for d in decl if d[0] == 'DECLARED'}
    bad = [d[2][:80] for d in decl if d[0] == 'DECLARED' and (NONDECL.search(d[2]) or NONDECL.search(d[3]))]
    import difflib
    diff = [l[1:] for l in difflib.unified_diff(want, got, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    und = [l for l in diff if l not in declared]
    for d in decl: print('   %-8s %s: %s' % (d[0], d[1], d[2][:100]))
    print('   predfix141_model.py rc %d; last line: %s; differing lines %d (undeclared %d)' % (p.returncode, got[-2] if len(got) > 1 else '', len(diff), len(und)))
    for u in und: print('   UNDECLARED: %s' % u[:120])
    check('SUCC1202', not und and not bad, 'byte-identical to its committed .out' if not diff else '%d differing, %d undeclared' % (len(diff), len(und)))

# ---------- the literal reader: brackets, comma, braces (tuple-brackets (a)) ----------
def split_top(s):
    out, d, cur = [], 0, ''
    for ch in s:
        if ch in '([{': d += 1
        if ch in ')]}': d -= 1
        if ch == ',' and d == 0: out.append(cur.strip()); cur = ''
        else: cur += ch
    out.append(cur.strip()); return out
def value(s):
    """('tuple', parts) | ('array', entries) | ('atom', text): the comma makes the tuple in ( ) or [ ]; in { } it separates entries."""
    s = s.strip()
    if s[0] in '([' and s[-1] in ')]':
        parts = split_top(s[1:-1])
        return ('tuple', [value(x) for x in parts]) if len(parts) > 1 else value(parts[0])
    if s[0] == '{' and s[-1] == '}':
        if sab('s2'): return ('tuple', [value(x) for x in split_top(s[1:-1])])     # plant s2: braces read as a tuple
        return ('array', [value(x) for x in split_top(s[1:-1])])
    return ('atom', s)
def arity(v): return len(v[1]) if v[0] == 'tuple' else 1
def as_set(v):
    """a set of rows (tuples of atom texts) of one arity, or raise the arity error."""
    if v[0] == 'array':
        rows = [r for e in v[1] for r in as_set(e)]
        if len({len(r) for r in rows}) > 1: raise ValueError('arity')
        return rows
    if v[0] == 'tuple': return [tuple(x[1] for x in v[1])]
    return [(v[1],)]
def ge_tuple(xs, lo): return [int(a) for a in xs] >= [int(b) for b in lo]   # dictionary order, components as numbers

# ---------- BRACES1202 ----------
def run_cond(test):
    """the program /(?<h>\\d+):(?<m>\\d+)/ & <test>, the label read through the pass marker p."""
    def entry(ctx):
        h, m, p = ctx.span('h'), ctx.span('m'), ctx.span('p')
        lab = {}
        for n, sp in (('h', h), ('m', m)):
            lab[n] = ctx.get(n) if (sp is not None and p is not None and sp[0] >= p[0]) else None
        return test(lab)
    return P.Pcre(r'(?<p>)(?<h>\d+):(?<m>\d+)(?C"e")', {'e': entry})
def modes(rx, whole, srch, fa):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
    r = rx.search(srch); b = 'SEARCHED `%s` ' % srch + ('FAILS' if r is None else '`%s`@%d' % (srch[r[0]:r[1]], r[0]))
    c = 'FIND-ALL `%s` [' % fa + ', '.join('`%s`@%d' % (fa[i:j], i) for i, j, _ in rx.findall(fa)) + ']'
    return a, b, c
def braces():
    bad = []
    for lit in ('(9, 30)', '[9, 30]'):
        v = value(lit)
        if v[0] != 'tuple' or arity(v) != 2: bad.append('%s is not a 2-tuple' % lit); continue
        lo = as_set(v)[0]
        rx = run_cond(lambda L, lo=lo: L['h'] is not None and L['m'] is not None and ge_tuple((L['h'], L['m']), lo))
        a, b, c = modes(rx, ['10:15', '9:30', '9:05', '8:45'], '8:45 9:05 10:15', '9:30 8:45 10:15')
        want = ('WHOLE `10:15` HOLDS, `9:30` HOLDS, `9:05` FAILS, `8:45` FAILS', 'SEARCHED `8:45 9:05 10:15` `10:15`@10', 'FIND-ALL `9:30 8:45 10:15` [`9:30`@0, `10:15`@10]')
        printed = '`10:15`, `9:30` HOLD, `9:05`, `8:45` FAIL / SEARCHED `8:45 9:05 10:15` `10:15`@10 / FIND-ALL `9:30 8:45 10:15` [`9:30`@0, `10:15`@10]'
        print('   libpcre2 %s `((h, m): >= %s)`: %s / %s / %s' % (P.version().split()[0], lit, a, b, c))
        if (a, b, c) != want: bad.append('%s answers %s' % (lit, (a, b, c)))
        if printed not in CD: bad.append('the details reading line is not printed')
    for lit, labels, expect in (('{9, 10}', ('h',), True), ('{(9, 30), (10, 15)}', ('h', 'm'), False)):
        try:
            S = as_set(value(lit))
            if any(len(r) != len(labels) for r in S): raise ValueError('arity')
            rx = run_cond(lambda L, S=S, labels=labels: all(L[n] is not None for n in labels) and tuple(L[n] for n in labels) in S)
            got = rx.whole('9:05')
        except ValueError as e:
            got = 'arity error'
        print('   `(%s: %s)` on `9:05`: %s (the manager\'s answer: %s)' % (', '.join(labels) if len(labels) > 1 else labels[0], lit, got, 'holds' if expect else 'does not hold'))
        if got is not expect: bad.append('%s on 9:05: %s' % (lit, got))
    check('BRACES1202', not bad, 'the record\'s answers for `(9, 30)` and `[9, 30]`; the braces answer SUPPORTED' if not bad else str(bad))

# ---------- ALT63 ----------
def alt63():
    import itertools, string
    members = [c for c in map(chr, range(128)) if re.fullmatch(r'\w', c, re.A)]
    if sab('s3'): members = [c for c in members if c != '_']
    alt = re.compile('|'.join(re.escape(c * 2) for c in members), re.A); br = re.compile(r'(\w)\1', re.A)
    pr = [c for c in string.printable if c.isprintable()]
    differ = sum(1 for a, b in itertools.product(pr, pr) if bool(br.fullmatch(a + b)) != bool(alt.fullmatch(a + b)))
    s = 'aa bb cd ee'
    se = [(x.search(s).span()) for x in (br, alt)]; fa = [[m.span() for m in x.finditer(s)] for x in (br, alt)]
    print('   members %d; 2-character printable subjects %d, differ %d; SEARCHED %s / %s; FIND-ALL %s / %s' % (len(members), len(pr) ** 2, differ, se[0], se[1], fa[0], fa[1]))
    ok = len(members) == 63 and differ == 0 and se[0] == se[1] == (0, 2) and fa[0] == fa[1] == [(0, 2), (3, 5), (9, 11)]
    check('ALT63', ok, '`(\\w)\\1` is the 63-way alternation (ASCII): SUPPORTED' if ok else 'NOT SUPPORTED')

# ---------- NAMEGRID1202 ----------
SENT = {
 'comma': 'The comma makes the tuple, in either grouping bracket: `[9, 30]` is `(9, 30)`.',
 'braces': 'Inside braces the comma separates array entries: `{9, 10}` is an array of two arity-1 entries, `{(9, 30), (10, 15)}` an array of tuples (a set of rows of arity 2).',
 'arity': 'only an arity-1 set has text',
 'pair': '`[A, B]`, as `(A, B)`, is a pair of patterns',
 'default': 'A default is spelled with the labelling `=`: in `(h = "x": ~<5)` h is the label and `"x"` its stand-in text, the operator\'s own use, not an exception.',
}
def namegrid():
    core = norm(CORE)
    if sab('s4'): core = core.replace(norm(SENT['braces']), '')
    grid = [('(9, 30)', ['comma'], lambda: '%s of arity %d' % (value('(9, 30)')[0], arity(value('(9, 30)')))),
            ('[9, 30]', ['comma'], lambda: '%s of arity %d' % (value('[9, 30]')[0], arity(value('[9, 30]')))),
            ('{9, 30}', ['braces'], lambda: '%s of %d rows, arity %d' % (value('{9, 30}')[0], len(as_set(value('{9, 30}'))), len(as_set(value('{9, 30}'))[0]))),
            ('{(9, 30), (10, 15)}', ['braces'], lambda: '%s of %d rows, arity %d' % ('array', len(as_set(value('{(9, 30), (10, 15)}'))), len(as_set(value('{(9, 30), (10, 15)}'))[0]))),
            ('[A, B] as one pattern', ['pair', 'arity'], lambda: 'arity %d: the arity error naming `{A, B}`' % arity(value('[A, B]'))),
            ('(h = "x": S)', ['default'], lambda: 'h the label; "x" its stand-in (the labelling `=`)')]
    und = []
    for sp, need, f in grid:
        miss = [n for n in need if norm(SENT[n]) not in core]
        print('   %-22s %-45s %s' % (sp, f(), ('UNDECIDED ' + str(miss)) if miss else 'by ' + ','.join(need)))
        if miss: und.append((sp, miss))
    check('NAMEGRID1202', not und, '%d spellings; undecided %s' % (len(grid), und or 'none'))

# ---------- the fold checks ----------
def fold(name, present, absent, plant=None):
    texts = {'core': norm(CORE), 'lib': norm(LIB), 'bb': norm(BB), 'cd': norm(CD), 'ld': norm(LD),
             'tsv': open(os.path.join(HERE, 'blocks', 'blocks.tsv'), encoding='utf-8').read()}
    if plant: texts[plant[0]] = texts[plant[0]] + ' ' + plant[1]
    if plant and len(plant) > 2: texts[plant[0]] = texts[plant[0]].replace(plant[2], '')
    miss = [(f, s[:60]) for f, s in present if norm(s) not in texts[f] and s not in texts[f]]
    left = [(f, s[:60]) for f, s in absent if norm(s) in texts[f]]
    check(name, not miss and not left, 'present %d/%d, stale left %d%s' % (len(present) - len(miss), len(present), len(left), (': missing %s; stale %s' % (miss, left)) if (miss or left) else ''))
def folds():
    fold('DEFEQ1202', [('core', SENT['default']), ('core', 'a default (`h = v`) is a label form, the labelling `=`'),
                       ('core', 'a condition\'s default `(h = "x": S)` is the labelling `=`')],
         [('core', 'default-equals, asked'), ('core', 'stays a label form (a reading')],
         ('core', '(default-equals, asked)') if sab('s5') else None)
    pos = norm(piece(CORE, 'core/modules/positional'))
    t6 = [('core', 'A CANDIDATE spelling for (B1), the manager\'s suggestion told to him, NOT a ruling: since the comma makes the tuple, taking one apart would naturally be `(a, b) := lo`')]
    if sab('s6'): pos = pos.replace('NOT a ruling', 'ruled')
    ok_open = '[core/modules/positional]   open tuple-parts' in piece(CORE, 'core/modules/positional') and 'NOT a ruling' in pos
    print('   the positional piece is still open, the candidate marked not a ruling: %s' % ok_open)
    fold('TUPLE1202', t6 + [('core', 'a comma inside either makes a tuple')] if ok_open else [('core', '\x00 the candidate is not marked')],
         [('core', 'a tuple `(9, 30)` aside, asked'), ('core', '`[A, B]` is a compile error naming')])
    deps = [l.split('\t') for l in open(os.path.join(HERE, 'blocks', 'blocks.tsv'), encoding='utf-8') if l.startswith('block\t')]
    unmarked = [d[1] for d in deps if 'vm-engine' in d[4].split() and 'may need the VM' not in d[6]]
    print('   vm-engine dependents in blocks.tsv: %s; unmarked %s' % ([d[1] for d in deps if 'vm-engine' in d[4].split()], unmarked or 'none'))
    fold('VERDICT1202', [('tsv', '\x00 unmarked dependent ' + u) for u in unmarked] + [('core', 'Needing the VM is the compiler\'s verdict on the written program in its mode, never a feature list'),
                         ('core', 'reads "the build decides; may need it"'), ('core', 'the copy language `(\\w+)\\1` can never be a DFA'),
                         ('core', 'whether a written program needs the VM is the compile verdict on that program'),
                         ('lib', 'Needing the VM is that verdict on the written program in its mode, never a feature list'),
                         ('bb', 'Which written programs need the VM is the compiler\'s verdict on each program in its mode, never a feature list'),
                         ('bb', '| match-time-read | `$y` as a one-string rx known at match time (may need the VM: the build decides) |'),
                         ('bb', '| atomic-with-conditions | a condition inside an atomic part (may need the VM: the build decides) |')]
                        + [('tsv', 'may need the VM: the build decides on the written program')] * 1,
         [], ('bb', '', '(may need the VM: the build decides) | condition-placement, vm-engine') if sab('s7') else None)
    rest = norm(piece(LIB, 'lib/builtin/options/restrictions')); imp = norm(piece(LIB, 'lib/builtin/import'))
    fold('VMSWITCH1202', [('lib', 'The default, VM not allowed, is ruled, as is the specifiability.'),
                          ('lib', 'whose "on" is a compile error saying it requires the VM unit until that unit lands'),
                          ('lib', '(automaton code only by default, ruled;'),
                          ('bb', 'CONFIRMED by vm-switch-in-set-one, RULED 2026-12-01: the `vm` switch is in set 1'),
                          ('tsv', "(the manager's reading (1), CONFIRMED by vm-switch-in-set-one, RULED 2026-12-01)"),
                          ('ld', 'the default (no VM) — RULED by vm-switch-in-set-one')],
         [('bb', 'asked, vm-switch-in-set-one'), ('lib', 'The default (no VM) is his LEAN'), ('lib', 'a pure fixed DFA, his lean'),
          ('lib', 'automaton code only by default, his lean'), ('ld', '- the default (no VM) — a LEAN, not ruled')],
         ('lib', 'The default (no VM) is his LEAN') if sab('s8') else None)
    print('   restrictions piece: "lean" %d times (the restriction-targets and size-policy quotes and the size lean only); import piece "his lean" on the level: %s' % (rest.lower().count('lean'), 'by default, his lean' in imp))
    mem = piece(CORE, 'core/modules/default-set/members')
    if sab('s9'): mem = mem.replace('ruled 2026-12-01', 'open default-imports 2026-12-01', 1)
    ok_mem = '[core/modules/default-set/members]   ruled' in mem and '[core/modules/default-set]   ruled' in CORE
    fold('IMPORTS1202', ([('core', 'nothing is bare except `pcrec` itself'), ('core', '`pcrec` is the one predeclared name and nothing else is bare'),
                          ('core', 'The standard names live in the module `pcrec`, the one predeclared name'),
                          ('core', 'Every example in these documents assumes `{*} := pcrec` first'),
                          ('core', 'suggesting `{*} := pcrec` or `pcrec.NAME`')] if ok_mem else [('core', '\x00 members not ruled')]),
         [('core', 'Which provided names, if any, are reached bare without the `{*} := pcrec` line is a question for the owner')])

# ---------- CITES1202 ----------
def cites():
    want = {}
    for title in ('2026-12-01 OWNER — default-equals: `=`, "because h is a label"; the manager\'s `:=` call WITHDRAWN',
                  '2026-12-01 OWNER RULING — tuple-brackets: (a) the comma makes the tuple, in either grouping bracket',
                  '2026-12-01 OWNER — OBSERVATION on vm-switch-in-set-one: "needs the VM" is not a feature list (`/(\\w)\\1/` is `aa|bb|...`)',
                  '2026-12-01 OWNER RULING — vm-switch-in-set-one: agree with lean ((a): the switch is in set 1, "on" refuses until the VM unit; default "VM not allowed" CONFIRMED)',
                  '2026-12-01 OWNER RULING — default-imports: (a) nothing is bare except `pcrec`'):
        blk = REC[REC.index('### ' + title + '\n'):]; blk = blk[:blk.find('\n### ', 5)]
        want[title] = re.search(r'^tags:(.*)$', blk, re.M).group(1).split()
    det = {'core': CD, 'lib': LD}
    if sab('s10'): det['core'] = re.sub(r'\n- 2026-12-01 "i would think it was = because h is a label" \(record[^\n]*', '', det['core'], count=1)
    miss = []
    for title, tags in want.items():
        for tag in tags:
            t = det[tag.split('/')[0]]; m = re.search(r'^## ' + re.escape(tag) + ' — ', t, re.M)
            if not m: miss.append((tag, 'no entry')); continue
            e = t.find('\n## ', m.end()); seg = t[m.start():e if e > 0 else len(t)]
            rul = seg[seg.index('\nrulings:'):seg.index('\nrejected:')]
            if '(record: "%s")' % title not in rul: miss.append((tag, title[:50]))
    print('   %d entries, %d tagged pieces' % (len(want), sum(len(v) for v in want.values())))
    check('CITES1202', not miss, 'every tagged piece cites its entry' if not miss else str(miss))

def census():
    env = dict(os.environ); env.pop('CENSUS141_PLANT', None)
    if sab('s12'): env['CENSUS141_PLANT'] = 'row'
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'census', 'census141.py')], cwd=ROOT, capture_output=True, text=True, env=env)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    check('CENSUS1202', p.returncode == 0, 'census141.py (verbatim copy) with its reasons carried through tuple-brackets: exit %d' % p.returncode)

def blocks():
    B = os.path.join(HERE, 'blocks')
    if sab('s11'):
        d = tempfile.mkdtemp(prefix='blocks1202-', dir=TMP)
        for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copy(os.path.join(B, f), d)
        L = open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read().split('\n')
        open(os.path.join(d, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join(l for l in L if not l.startswith('noblock\tlib/math\t')))
        B = d
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'blocks_check.py'), '--root', ROOT], cwd=ROOT, capture_output=True, text=True)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    check('BLOCKS1202', p.returncode == 0, 'blocks_check exit %d' % p.returncode)

print('== SUCC1202: predfix141_model.py re-run'); succ()
print('== BRACES1202: tuple-brackets and the braces answer, libpcre2, the label through a per-pass marker'); braces()
print('== ALT63: `(\\w)\\1` against the 63-way alternation'); alt63()
print('== NAMEGRID1202: spelling x read kind'); namegrid()
print('== the folds'); folds()
print('== CITES1202: the five entries cited'); cites()
print('== CENSUS1202: the old-spelling census, its reasons carried'); census()
print('== BLOCKS1202: the building-blocks checker'); blocks()
nf = [n for n, ok in RESULTS if not ok]
print('predfold1202_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
