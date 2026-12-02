#!/usr/bin/env python3
r"""predfix149_model.py -- lane predfix149's evidence, the NEW CHAIN HEAD (successor of predfix148_model.py).

Cut 531241dbe (lane/pred-rev28). Premise (verified at the cut): pred_doc_lint "failed 0"; predfix148_model
"12 checks, 1 failed (CITES148)", its FAIL line listing exactly the three record entries after it (OWNER PROPOSALS,
OWNER DISCUSSION, MANAGER r149). Review r149's ruled dispositions applied.

Checks (one sabotage plant per check, PREDFIX149_SABOTAGE=sN):
  SUCC149     predfix148_model.py re-run: every FAIL line it prints is DECLARED, by its own text, in
              predfix149_succ_decl.tsv (with its reason); none declared but not seen; its last line as declared.
                                                                        plant s1: an undeclared FAIL line
  FIX149      the two FIX-NOW items: RULING-1 (the identity qualified at core/conditions/defaults and in
              optional-general's reading; census: every non-history, non-printed line stating `(h ?: <5)` as
              `(h = "0": <5)` carries its qualifier) and GENFORM-4 ("the domain pattern" named apart; "final pattern"
              left in core/model/modes' sense only); pred_doc_lint ends "failed 0".  plant s2: the old defaults bullet
  DOC149      the DOC set present and its stale text gone: RULING-2, -4, -5, EXAMPLES-1, GENFORM-2, -3 (+10),
              -6, -9, EVAL-1 (i)-(iii).                                  plant s3: the warn.error sentence dropped
  PLAN149     GENFORM-7 / -8: the carried blocks table passes its checker; `label-domain` depends on
              `emptiness-equivalence`, its pieces cell filled, its meaning carries presence, its reason names the
              siblings; building_blocks.md's row says so; the parked unlock is (presence, domain) with
              `pcrec.label.unset`.                                        plant s4: the new dependency dropped
  PROGRAM149  EXAMPLES-2: each printed line listed below is PARSED from the document, its program run (libpcre2,
              ../predfix148_evidence/runs148.py's callout model) and its answers compared with the line's own; the
              parsed program equals the one the chain ran (declared below).  plant s5: a DOCUMENT edit, the
              `&` operand of "A second `&` operand" made `/(?:[4-9])?x/`
  IDENT149    RULING-1's sentence run: on `/(?<h>\d)?x/` `(h = "0": <5)` answers as `(h ?: <5)` in all three modes;
              on the narrowed pattern `(h = "5": <5)` does and `(h = "0": <5)` does not.  plant s6: "0" on the narrowed
  ANSWERS149  answer lines of core.md, library.md, parked.md at 531241dbe and now: every answer part (before the
              program) unchanged; exactly one line differs, "A second `&` operand" ("in the domain pattern").
                                                                        plant s7: one answer altered
  CITES149    every record entry from "2026-12-02 OWNER RULING — absent-domain" to the record's end named in the
              details entry of EACH of its tags; OWNER PROPOSALS / DISCUSSION as class items (not rulings); MANAGER
              r149 as a rulings item at its four tags.                    plant s8: one citation dropped
  REVIEW149   the filed review: the draft's text, a "Dispositions RULED" section quoting the dispositions (equal to
              the scratch file where it still exists), every finding id in By-id completeness, the critic files
              beside it, an INDEX line.                                   plant s9: the INDEX line dropped
  READING149  the manager's reading "`rx := import("rx")` then `export(rx)`" tested in lib/builtin/export's
              readings (SUPPORTED as `export("rx")`, NOT SUPPORTED as written) and written into no base file.
                                                                        plant s10: the reading in a base file
  HELD149     EVAL-1 (ii) and (iv) held: neither lib/builtin/options piece names `eval`; the NOT RULED questions'
              slugs and spellings counted in the base files at 531241dbe and now: unchanged.
                                                                        plant s11: a held slug written in
Verdict: the last line `predfix149_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import difflib, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'predfix148_evidence'))
import runs148 as K  # noqa: E402
BASEREV = '531241dbe'
SAB = set(os.environ.get('PREDFIX149_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASEREV, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
CORE, LIB, PARK, CD, LD, PD = (R(DP + f) for f in ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md'))
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TMP = os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x'))
REVIEW = 'docs/dev/reviews/2026-12-02-r149-predfold1202d'
MGR = '2026-12-02 MANAGER — review r149 (predfold1202d + predfix148): dispositions ruled'
PROP = '2026-12-02 OWNER PROPOSALS — namespaces as sets of bindings; a bare label as pattern(label); sub-namespaces under pcrec'
DISC = '2026-12-02 OWNER DISCUSSION — nested namespaces; a path as a pattern value'
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))
def piece(text, tag):
    m = re.search(r'^### .*\[' + re.escape(tag) + r'\].*$', text, re.M); assert m, tag
    e = text.find('\n### ', m.end()); e2 = text.find('\n## ', m.end())
    ends = [x for x in (e, e2) if x >= 0]; return text[m.start():min(ends) if ends else len(text)]
def entry(det, tag):
    m = re.search(r'^## ' + re.escape(tag) + ' — ', det, re.M)
    if not m: return None
    e = det.find('\n## ', m.end()); return det[m.start():e if e > 0 else len(det)]
def field(seg, name):
    k = seg.find('\n%s:' % name)
    if k < 0: return ''
    ks = [x for x in (seg.find('\n' + f + ':', k + 1) for f in ('rulings', 'rejected', 'readings', 'evidence', 'history')) if x > k]
    return seg[k:min(ks) if ks else len(seg)]
def phrases(want, gone):
    bad = []
    for i, t, ph in want:
        if norm(ph) not in norm(t): bad.append('missing ' + i)
    for i, t, ph in gone:
        if norm(ph) in norm(t): bad.append('stale ' + i)
    return bad

# ---------- SUCC149 ----------
def succ():
    m = os.path.join(LANES, 'predfix148_evidence', 'predfix148_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    out = p.stdout.rstrip('\n').split('\n')
    fails = [l for l in out if l.startswith('FAIL ')]
    if sab('s1'): fails.append('FAIL PLANTED: an undeclared FAIL line')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix149_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    want = {d[1]: d[2] for d in decl if d[0] == 'FAIL'}
    last = [d[1] for d in decl if d[0] == 'LAST']
    und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
    noreason = [w for w, r in want.items() if not r.strip()]
    print('   predfix148_model.py rc %d; last line: %s' % (p.returncode, out[-1]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:150])
    for s in stale: print('   NOT SEEN: %s' % s[:150])
    ok = not und and not stale and not noreason and last == [out[-1]] and (p.returncode != 0) == bool(fails)
    reds = out[-1].split('(')[-1].rstrip(')') if '(' in out[-1] else 'none'
    check('SUCC149', ok, '%d FAIL lines, all declared by their text (its reds: %s)' % (len(fails), reds) if ok else '%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1]))

# ---------- FIX149 ----------
OLD_DEF = '`?:` is shorthand for a default inside the set: `(h ?: <5)` answers as `(h = "0": <5)`, any value of h\'s domain in the set serving'
def fixes():
    core, cd = CORE, CD
    if sab('s2'):
        core = core.replace('`?:` is shorthand for a default inside the set: `(h ?: S)` answers as `(h = v: S)`', OLD_DEF + ' X', 1)
    df, og = piece(core, 'core/conditions/defaults'), piece(core, 'core/conditions/form/optional-general')
    bad = phrases(
        [('RULING-1 defaults', df, '`(h ?: S)` answers as `(h = v: S)`, v any value of h\'s domain in S (`"0"` for `<5` on `/(?<h>\\d)?x/`); with none it never holds'),
         ('RULING-1 reading', field(entry(cd, 'core/conditions/form/optional-general'), 'readings'), '`(h ?: <5)` = `(h = "0": <5)` on a pattern whose domain holds `0`'),
         ('GENFORM-4 term', og, 'The pattern is the DOMAIN PATTERN: the final pattern of the definition holding the condition (core/model/modes\' sense, conditions included) with its conditions removed, every `&` pattern operand, `~` and lookaround applied'),
         ('GENFORM-4 quote', og, '"applying a lookaround over a pattern to get the final pattern. ultimately, thats what the intersection operation is"'),
         ('GENFORM-4 line', og, 'h holds `5` to `9` in the domain pattern')],
        [('RULING-1 defaults', df, OLD_DEF), ('GENFORM-4', og, 'The pattern is the FINAL pattern of the definition'), ('GENFORM-4 line', og, 'in the final pattern;')])
    # census (RULING-1's sibling grep): statements of the identity outside history and printed lines
    stm = [(f, l) for f, t in (('core.md', core), ('library.md', LIB), ('parked.md', PARK), ('core_details.md', cd), ('library_details.md', LD), ('parked_details.md', PD))
           for l in t.split('\n') if '(h ?: <5)' in l and '(h = "0": <5)' in l and 'before:' not in l and 'WHOLE ' not in l]
    unq = [(f, l) for f, l in stm if 'domain holds `0`' not in l and 'on `/(?<h>\\d)?x/`' not in l]
    print('   identity statements outside history and printed lines: %d; unqualified: %d' % (len(stm), len(unq)))
    if unq: bad.append('unqualified identity: %s' % [f for f, _ in unq])
    # "final pattern" left only in core/model/modes' sense (the program's searched pattern, `return`) or quoting him
    fp = [l for l in core.split('\n') if 'final pattern' in l and 'DOMAIN PATTERN' not in l]
    print('   core.md lines naming "final pattern" besides the domain bullet: %d (modes, statements, his quote)' % len(fp))
    lint = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'pred_doc_lint.py'), '--root', ROOT], capture_output=True, text=True, timeout=300)
    last = lint.stdout.strip().split('\n')[-1]; print('   ' + last)
    if not last.endswith('failed 0'): bad.append('lint: ' + last)
    check('FIX149', not bad, 'RULING-1 at defaults and the reading (%d statements, 0 unqualified); GENFORM-4 "the domain pattern"; lint failed 0' % len(stm) if not bad else str(bad))

# ---------- DOC149 ----------
def docs():
    w = piece(CORE, 'core/diagnostics/warnings')
    if sab('s3'): w = w.replace('Under `warn.error` acceptance then depends on the compiler\'s reach', '', 1)
    er, og, oe = piece(CORE, 'core/diagnostics/errors'), piece(CORE, 'core/conditions/form/optional-general'), piece(CORE, 'core/conditions/form/optional-edges')
    pr, ev, ap = piece(CORE, 'core/principles/source-terms-diagnostics'), piece(LIB, 'lib/builtin/eval'), piece(PARK, 'parked/ideas/absent-set')
    st = entry(CD, 'core/principles/source-terms-diagnostics')
    bad = phrases(
        [('RULING-2 general', og, '`?:` says that absent parts may be any value of their domain'),
         ('RULING-2 edges', oe, 'their absent parts may be any value of their domains'),
         ('RULING-4', pr, 'The manager\'s reading: KEEPING the origin is main\'s to build, a requirement on its graph form; NAMING the origin in a message is this principle\'s.'),
         ('RULING-5 count', entry(CD, 'core/holes/count'), '- every combination illegal: that literal never matches'),
         ('RULING-5 warnings', entry(CD, 'core/diagnostics/warnings'), 'a literal whose count holes\' every combination is illegal'),
         ('EXAMPLES-1', og, 'each of the two lines answers as the plain spelling'),
         ('GENFORM-2 list', w, 'a hole of zero values or all members removed (pattern, count, class, range end)'),
         ('GENFORM-2 zero', piece(CORE, 'core/holes/zero-values/count'), 'zero values leave no combination'),
         ('GENFORM-2 count', piece(CORE, 'core/holes/count'), 'the copy of an illegal combination removed whole'),
         ('GENFORM-2 insert', piece(CORE, 'core/holes/insert'), 'no combination: the literal never matches (a reading)'),
         ('GENFORM-3 warnings', w, 'Every row\'s text follows core/principles/source-terms-diagnostics: it names the written parts that cause it'),
         ('GENFORM-3 test.never', w, 'it names the parts that fix the outcome, a narrowing part included'),
         ('GENFORM-3 errors', er, 'Every row\'s text follows core/principles/source-terms-diagnostics'),
         ('GENFORM-10 walk', field(st, 'readings'), 'pending: wording at build'),
         ('GENFORM-10 restated', field(st, 'readings'), 'restated (lane predfix149'),
         ('GENFORM-6', w, 'A warning on a compile-time fact fires where the compiler decides the fact; one it cannot decide is not given, so a stronger compiler adds firings and never changes an answer'),
         ('GENFORM-6 warn.error', w, 'Under `warn.error` acceptance then depends on the compiler\'s reach'),
         ('GENFORM-6 hole', piece(CORE, 'core/holes/pattern'), 'the general rule: core/diagnostics/warnings'),
         ('GENFORM-9 Q,D', ap, 'the first `!` identity a joint or a computed value needs'),
         ('GENFORM-9 math', ap, 'TRIGGER: the spellings pass stating how an explicit default is written inside a computed value'),
         ('EVAL-1 (i)', ev, 'usable only under the switch `options.on("eval")`'),
         ('EVAL-1 (iii)', ev, 'the compile error saying the unit is required, `vm`\'s text'),
         ('EVAL-1 (ii) row', er, '`options.on("eval")` until its unit lands, the same text (the manager\'s reading)')],
        [('RULING-2', og + oe, 'any value their groups could match, the absent'), ('RULING-2', og, 'may be any value their group could match, on'),
         ('RULING-4', pr, 'not a rule of this language'), ('RULING-5', CD, '- every copy removed: that literal never matches'),
         ('RULING-5', CD, 'a product with every copy removed'), ('GENFORM-2', CORE, 'zero values remove every copy'),
         ('GENFORM-10', st, 'lane predfold1202d\'s report, section WHAT MOVED, lists each'),
         ('GENFORM-9', ap, 'the first `!` over a joint or a computed value'), ('GENFORM-9', ap, 'the first refusal by ability a real program meets'),
         ('EVAL-1 (i)', ev, 'explicit module'), ('EVAL-1 (i) reading', field(entry(LD, 'lib/builtin/eval'), 'readings'), '("requires module \'eval\'" otherwise)'),
         ('EVAL-1 (iii)', ev + field(entry(LD, 'lib/builtin/eval'), 'readings'), 'compile error naming the option'), ('EVAL-1 row', er, '`options.on("eval")` likewise')])
    check('DOC149', not bad, 'RULING-2, -4, -5, EXAMPLES-1, GENFORM-2, -3, -6, -9, -10, EVAL-1 (i)-(iii): 23 phrases present, 13 stale gone' if not bad else str(bad))

# ---------- PLAN149 ----------
def plan():
    B = os.path.join(HERE, 'blocks')
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'blocks_check.py'), '--root', ROOT], cwd=ROOT, capture_output=True, text=True)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    rows = {l.split('\t')[1]: l.split('\t') for l in open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read().split('\n') if l.count('\t') > 4}
    ld = rows['label-domain']
    deps = ld[4].split()
    if sab('s4'): deps = [d for d in deps if d != 'emptiness-equivalence']
    bad = []
    if p.returncode != 0: bad.append('blocks_check')
    if 'emptiness-equivalence' not in deps: bad.append('GENFORM-7 dependency')
    if ld[3] in ('-', ''): bad.append('GENFORM-7 pieces cell')
    if 'PRESENCE' not in ld[2]: bad.append('GENFORM-8 presence')
    for s in ('`pcrec.label.unset`', '`pcrec.default.unused`', 'sequence join', '`assert`'):
        if s not in ld[6]: bad.append('sibling ' + s)
    bb = R('docs/dev/pred/building_blocks.md')
    if 'whether it can be absent where read, met with a set | checker-product, lookahead-obligation, label-tags-runtime, enumerate-finite, numeral-range-set, emptiness-equivalence | main |' not in bb: bad.append('building_blocks row')
    if 'CARRIED by lane predfix149' not in bb: bad.append('CARRIED paragraph')
    ap = norm(piece(PARK, 'parked/ideas/absent-set'))
    for ph in ('whose result per label is a pair (presence, domain)', 'the presence serves `pcrec.default.unused`', '`pcrec.label.unset` (a set never holds absence'):
        if norm(ph) not in ap: bad.append('parked: ' + ph[:30])
    print('   label-domain depends: %s; pieces: %s' % (' '.join(deps), ld[3]))
    check('PLAN149', not bad, 'blocks_check exit 0; label-domain -> emptiness-equivalence, pieces filled, presence carried, siblings named; parked unlock (presence, domain)' if not bad else str(bad))

# ---------- PROGRAM149 (EXAMPLES-2) ----------
OG, OE = 'core/conditions/form/optional-general', 'core/conditions/form/optional-entry'
RAN = {  # the program each line's run used in the chain (runs148.py / predfix148_model.py), spelled as printed
    (OG, 'A second `&` operand'): r'/(?<h>\d)?x/ & /(?:[5-9])?x/ & (h ?: <5)',
    (OG, 'A `~` operand'): r'/(?<h>\d)?x/ & ~/[0-4]x/ & (h ?: <5)',
    (OG, 'A narrowing written as a condition'): r'/(?<h>\d)?x/ & (h ?: >4) & (h ?: <5)',
    (OG, 'A label at two depths'): r'/(?<h>[0-4])(?:,(?<h>[5-9]))*/ & (h ?: <5)',
    (OE, 'A group narrowed by its context'): r'/(?:(?<h>\d)(?<=[5-9]))?x/ & (h ?: <5)',
    (OE, 'The same labels, spelled plainly'): r'/(?:(?<h>[5-9]))?x/ & (h ?: <5)',
    (OE, 'The entry `?:`'): r'/(?<h>\d)?x/ & (h ?: <5)',
    (OE, 'The plain entry'): r'/(?<h>\d)?x/ & (h: <5)',
    (OE, 'The default inside the set'): r'/(?<h>\d)?x/ & (h = "0": <5)',
    (OE, 'Two entries'): r'/(?<h>\d)?x/ & (h ?: <5) & (h ?: >7)',
}
ENT = re.compile(r'^\((\w+)( \?:|:| = "(\d)":) ([<>])(\d+)\)$')
def parse(prog):
    pat, ops, neg, ents = None, [], [], []
    for tok in prog.split(' & '):
        if tok.startswith('/') and tok.endswith('/'):
            if pat is None: pat = tok[1:-1]
            else: ops.append(tok[1:-1])
        elif tok.startswith('~/') and tok.endswith('/'): neg.append(tok[2:-1])
        else:
            m = ENT.match(tok); assert m, tok; ents.append(m.groups())
    return pat, ops, neg, ents
def run_line(line):
    ans = line.split(' (`')[0]
    prog = re.search(r' \(`([^`]*)`', line).group(1)
    pat, ops, neg, ents = parse(prog)
    if pat.count('(?<h>') == 2: pat = pat.replace('(?<h>', '(?<o>', 1)  # the model limit (runs148.py docstring)
    dom = K.domain(pat, ops, neg)
    tests = []
    for lab, op, dv, cmp_, n in ents:
        S = K.num(int.__lt__ if cmp_ == '<' else int.__gt__, int(n))
        if op == ' ?:': tests.append(K.opt(S, dom, lab))
        elif op == ':': tests.append(lambda L, S=S, lab=lab: S(L[lab]))
        else: tests.append(lambda L, S=S, lab=lab, dv=dv: S(L[lab] if L[lab] is not None else dv))
    rx = K.prog(pat, ops, neg, test=lambda L: all(t(L) for t in tests))
    whole = re.findall(r'`([^`]*)` (?:HOLDS|FAILS)', ans.split(' / SEARCHED')[0])
    srch = re.search(r'SEARCHED `([^`]*)`', ans).group(1); fa = re.search(r'FIND-ALL `([^`]*)`', ans).group(1)
    return prog, ans, K.modes(rx, whole, srch, fa)
def programs():
    core = CORE
    if sab('s5'): core = core.replace('`/(?<h>\\d)?x/ & /(?:[5-9])?x/ & (h ?: <5)`', '`/(?<h>\\d)?x/ & /(?:[4-9])?x/ & (h ?: <5)`', 1)
    bad = []
    for (tag, title), ran in RAN.items():
        ls = [l for l in piece(core, tag).split('\n') if l.startswith(title + ': ')]
        if len(ls) != 1: bad.append('no line ' + title); continue
        prog, ans, got = run_line(ls[0][len(title) + 2:])
        same_p, same_a = prog == ran, got == ans
        print('   %-36s program %s, answers %s' % (title, 'as run' if same_p else 'DIFFERS from the run (%s)' % prog, 'reproduced' if same_a else 'DIFFER: ' + got))
        if not same_p: bad.append('program: ' + title)
        if not same_a: bad.append('answers: ' + title)
    check('PROGRAM149', not bad, '%d printed lines: each program parsed from the document equals the one run, its answers reproduced' % len(RAN) if not bad else str(bad))

# ---------- IDENT149 ----------
def ident():
    P0 = r'(?<h>\d)?x'; d0 = K.domain(P0)
    W3, S1, F1 = ['x', '3x', '7x'], '7x x', '7x 3x x'
    opt = K.modes(K.prog(P0, test=K.opt(K.LT5, d0)), W3, S1, F1)
    z = K.modes(K.prog(P0, test=lambda L: K.LT5(L['h'] if L['h'] is not None else '0')), W3, S1, F1)
    nz = K.LINES['GENFORM-1 = "0" narrowed'] if not sab('s6') else K.LINES['GENFORM-1 ?: narrowed']
    bad = []
    if z != opt: bad.append('"0" on /(?<h>\\d)?x/')
    if K.LINES['GENFORM-1 = "5" narrowed'] != K.LINES['GENFORM-1 ?: narrowed']: bad.append('"5" on the narrowed')
    if nz == K.LINES['GENFORM-1 ?: narrowed']: bad.append('"0" on the narrowed does not part')
    print('   on /(?<h>\\d)?x/ (domain %s): `= "0"` %s `?:`' % (''.join(d0), '=' if z == opt else '!='))
    print('   narrowed: `= "5"` = `?:`: %s; `= "0"` parts: %s' % (K.LINES['GENFORM-1 = "5" narrowed'] == K.LINES['GENFORM-1 ?: narrowed'], nz != K.LINES['GENFORM-1 ?: narrowed']))
    check('IDENT149', not bad, '"0" serves where the domain holds it, a domain value serves on the narrowed pattern, "0" does not there' if not bad else str(bad))

# ---------- ANSWERS149 ----------
def answer_lines(t): return [l for l in t.split('\n') if ('WHOLE ' in l or l.startswith('modes:') or ': modes:' in l) and not l.startswith('modes: n/a')]
def answers():
    bad = []; moved = []
    for f in ('core.md', 'library.md', 'parked.md'):
        a, b = answer_lines(G(DP + f)), answer_lines(R(DP + f))
        if sab('s7') and f == 'core.md': i = next(k for k, l in enumerate(b) if ' HOLDS' in l.split(' (`')[0]); b = b[:i] + [b[i].replace(' HOLDS', ' FAILS', 1)] + b[i + 1:]
        if [l.split(' (`')[0] for l in a] != [l.split(' (`')[0] for l in b]: bad.append('%s: an answer part moved' % f)
        d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        moved += d
        print('   %s: %d answer lines at %s, %d now, %d diff lines' % (f, len(a), BASEREV, len(b), len(d)))
    if len(moved) != 2 or not all(l[1:].startswith('A second `&` operand: ') for l in moved) or 'in the domain pattern' not in moved[1]: bad.append('changed lines: %d' % len(moved))
    check('ANSWERS149', not bad, 'every answer part unchanged; one program parenthetical reworded ("in the domain pattern")' if not bad else str(bad))

# ---------- CITES149 ----------
START = '### 2026-12-02 OWNER RULING — absent-domain'
def cites():
    bad = []; n = 0
    det = {'core': CD, 'lib': LD, 'parked': PD}
    if sab('s8'): det['lib'] = det['lib'].replace('(record: "%s")' % DISC, '(record: "x")', 1)
    blocks = re.split(r'\n(?=### )', REC[REC.index(START):])
    for b in blocks:
        t = b.split('\n', 1)[0][4:].strip(); tags = re.search(r'^tags: (.*)$', b, re.M).group(1).split()
        for tag in tags:
            e = entry(det[tag.split('/')[0]], tag)
            if e is None or t not in e: bad.append('not at %s: %s' % (tag, t[:40]))
            else: n += 1
            if t == PROP and '(class: PROPOSALS, none a ruling)' not in field(e or '', 'rulings'): bad.append('class PROPOSALS at ' + tag)
            if t == DISC and '(class: DISCUSSION)' not in field(e or '', 'rulings'): bad.append('class DISCUSSION at ' + tag)
            if t == MGR and '(class: MANAGER, no owner words)' not in field(e or '', 'rulings'): bad.append('MANAGER item at ' + tag)
    print('   record entries in the range: %d; tag citations found: %d' % (len(blocks), n))
    check('CITES149', not bad, '%d entries cited at all %d tags; PROPOSALS/DISCUSSION as class items, MANAGER r149 as rulings items' % (len(blocks), n) if not bad else str(bad))

# ---------- REVIEW149 ----------
IDS = ['RULING-%d' % i for i in range(1, 6)] + ['EXAMPLES-%d' % i for i in range(1, 4)] + ['GENFORM-%d' % i for i in range(1, 11)] + ['EVAL-1']
def review():
    bad = []
    rv = R(REVIEW + '.md')
    draft = os.path.join(TMP, 'scratch', 'crit-predfold1202d', '2026-12-02-r149-predfold1202d.md')
    if os.path.exists(draft) and not rv.startswith(open(draft, encoding='utf-8').read()): bad.append('draft text differs')
    sec = rv[rv.find('## Dispositions RULED'):] if '## Dispositions RULED' in rv else ''
    if not sec: bad.append('no Dispositions RULED')
    quoted = '\n'.join(l[2:] if l.startswith('> ') else '' for l in sec.split('\n') if l.startswith('>'))
    src = os.path.join(TMP, 'scratch', 'pred', 'r149_dispositions.md')
    if os.path.exists(src):
        if quoted.strip() != open(src, encoding='utf-8').read().strip(): bad.append('quote differs from the dispositions file')
        print('   dispositions quoted whole: equal to the scratch file')
    else: print('   dispositions scratch file gone; quote checked for ids only')
    byid = rv[rv.find('## By-id completeness'):rv.find('## Lessons')]
    miss = [i for i in IDS if not re.search(re.escape(i) + r'(?!\d)', byid)]
    if miss: bad.append('ids not dispositioned: %s' % miss)
    for f in ('COMMON.md', 'ruling.md', 'examples.md', 'genform.md', 'coordinator_process.md'):
        if not os.path.exists(os.path.join(ROOT, REVIEW, f)): bad.append('missing ' + f)
    idx = R('docs/dev/reviews/INDEX.md')
    if sab('s9'): idx = idx.replace('→ 2026-12-02-r149-predfold1202d.md', '')
    if '→ 2026-12-02-r149-predfold1202d.md' not in idx: bad.append('INDEX line')
    print('   finding ids: %d, dispositioned in By-id completeness: %d' % (len(IDS), len(IDS) - len(miss)))
    check('REVIEW149', not bad, 'filed with its Dispositions RULED quote, %d ids, 5 critic/process files, INDEX line' % len(IDS) if not bad else str(bad))

# ---------- READING149 ----------
def reading():
    bad = []
    rd = field(entry(LD, 'lib/builtin/export'), 'readings')
    for ph in ('SUPPORTED in the spelling `export("rx")`', 'NOT SUPPORTED as written: a selector is a set of NAMES', DISC):
        if ph not in rd: bad.append('reading: ' + ph[:30])
    base = CORE + LIB + PARK
    if sab('s10'): base += '\n`rx := import("rx")` then `export(rx)`'
    for ph in (r'export\(rx\)', r'import\("rx"\)', r'\bre-export'):  # \b: `capture-export` is no re-export
        if re.search(ph, base): bad.append('in a base file: ' + ph)
    check('READING149', not bad, 'tested in lib/builtin/export\'s readings (SUPPORTED as `export("rx")`, NOT SUPPORTED as written); in no base file' if not bad else str(bad))

# ---------- HELD149 ----------
HELD = ['domain-context', 'bare-label-pattern', 'pcrec-first-level', 'namespace-construction', 'sequence-mark', 'tuple-parts',
        'zero-bound-alone', 'restriction-limit-spelling', '`sys`', 'pattern(label)', 'sub-namespace', 'as if pattern(']
def held():
    bad = []
    for tag in ('lib/builtin/options/names', 'lib/builtin/options/restrictions'):
        if 'eval' in piece(LIB, tag): bad.append('eval in ' + tag)
    now = CORE + LIB + PARK
    if sab('s11'): now += '\nbare-label-pattern'
    was = G(DP + 'core.md') + G(DP + 'library.md') + G(DP + 'parked.md')
    moved = [(h, was.count(h), now.count(h)) for h in HELD if was.count(h) != now.count(h)]
    print('   held phrases in the base files at %s -> now: %s' % (BASEREV, ', '.join('%s %d' % (h, now.count(h)) for h in HELD)))
    if moved: bad.append('moved: %s' % moved)
    check('HELD149', not bad, 'EVAL-1 (ii), (iv) held (no `eval` in the options pieces); %d NOT RULED phrases unchanged in the base files' % len(HELD) if not bad else str(bad))

print('== SUCC149: predfix148_model.py re-run'); succ()
print('== FIX149: the FIX-NOW items'); fixes()
print('== DOC149: the DOC set'); docs()
print('== PLAN149: GENFORM-7, GENFORM-8'); plan()
print('== PROGRAM149: EXAMPLES-2, the printed programs run from the document'); programs()
print('== IDENT149: the `(h = v: S)` identity, run'); ident()
print('== ANSWERS149: no answer moved'); answers()
print('== CITES149: the record entries cited'); cites()
print('== REVIEW149: the filed review'); review()
print('== READING149: the manager\'s reading tested'); reading()
print('== HELD149: the held and unruled items'); held()
nf = [n for n, ok in RESULTS if not ok]
print('predfix149_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
