#!/usr/bin/env python3
"""predfix148_model.py -- lane predfix148's evidence, the NEW CHAIN HEAD (successor of predfold1202d_model.py).

Cut 6f02b5ebe (lane/pred-rev28). Premise (verified at the cut): pred_doc_lint "failed 0"; predfold1202d_model
"8 checks, 0 failed". Review r148's ruled dispositions and the manager's three form calls, applied.

Checks (one sabotage plant per check, PREDFIX148_SABOTAGE=sN):
  SUCC148     predfold1202d_model.py re-run: every FAIL line it prints is DECLARED, by its own text, in
              predfix148_succ_decl.tsv (with its reason); none declared but not seen; its last line as declared.
                                                                        plant s1: an undeclared FAIL line
  FIX148      each r148 finding's fix present (and the stale text gone): GENFORM-1, -2 (DOC), -6, RULING-1..7,
              EXAMPLES-3; pred_doc_lint ends "failed 0".                plant s2: GENFORM-1's old identity restored
  FORM148     the manager's three form calls: (a) the hole edge warning "where the compiler can decide it"; (b)
              `options.on("eval")` in the eval piece and the errors row, "never by default" kept; (c) the five
              lowered-form causes gone, their source-terms text present.  plant s3: (a) unqualified again
  DOMAIN148   R1 / EXAMPLES-1 = GENFORM-4: the printed lines "A second `&` operand" and "A `~` operand" reproduced
              through libpcre2 with the domain over the FINAL pattern; each equals the plain spelling
              `/(?:(?<h>[5-9]))?x/` in all three modes; the left-operand-alone reading differs (WHOLE `x` HOLDS).
              R2 census: printed `?:` lines whose condition sits in a binding used elsewhere: 0.
                                                                        plant s4: the domain read from the left operand
  COND148     EXAMPLES-2: the printed line "A narrowing written as a condition" reproduced (domain `0`-`9`, the
              conditions excluded); the regex narrowing never holds; with `(h: >4)` the answers agree.
                                                                        plant s5: the condition narrows the domain
  IDENT148    GENFORM-1: on the narrowed pattern `(h = "0": <5)` holds on WHOLE `x` where `(h ?: <5)` never does;
              `(h = "5": <5)` answers as `?:` there.                    plant s6: the `"0"` identity taken as `?:`
  TWODEPTH148 GENFORM-8: the printed line "A label at two depths" reproduced (the loop's values only at the read);
              every group's values would hold on WHOLE `3`; the model-limit line in this directory's CLAUDE.md.
                                                                        plant s7: the union domain
  PARKED148   GENFORM-7: `!(h ?: <5)` equals the every-form on the domains `0`-`9`, `5`-`9`, none (three modes);
              GENFORM-2: `!((a, b) ?: ("5", "3"))` and `((a, b): ~("5", "3"))` part on WHOLE `4,` and `,9`; the
              parked piece carries both forms with UNLOCK and TRIGGER.  plant s8: `!` mapped to `some`
  ANSWERS148  answer lines of core.md, library.md, parked.md at 6f02b5ebe and now: 0 moved or removed; exactly the
              four new lines added.                                      plant s9: one old answer line altered
  CITES148    every record entry from "2026-12-02 OWNER RULING — absent-domain" to the record's end, MANAGER
              entries included, named in the details entry of EACH of its tags; RULING-5's eval MANAGER entry and
              the r148 MANAGER entry as rulings items.                   plant s10: one citation dropped
  REVIEW148   the filed review: the draft's text, a "Dispositions RULED" section quoting the dispositions (equal to
              the scratch file where it still exists), every finding id dispositioned, the critic files beside it,
              an INDEX line.                                              plant s11: the INDEX line dropped
  BLOCKS148   the carried building-blocks table (./blocks/) passes its checker; `label-domain` between the product
              and defaults-optional.                                     plant s12: the label-domain row dropped
Verdict: the last line `predfix148_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import difflib, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
import runs148 as K  # noqa: E402
BASEREV = '6f02b5ebe'
SAB = set(os.environ.get('PREDFIX148_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASEREV, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
CORE, LIB, PARK, CD, LD, PD = (R(DP + f) for f in ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md'))
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TMP = os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x'))
REVIEW = 'docs/dev/reviews/2026-12-02-r148-predfold1202c'
MGR148 = '2026-12-02 MANAGER — review r148 (absent-domain fold + predfold1202c): dispositions ruled; domain-context asked'
MGREVAL = "2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`"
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
def line(t, title):
    ls = [l for l in t.split('\n') if l.startswith(title + ': ')]
    return ls[0] if len(ls) == 1 else None

# ---------- SUCC148 ----------
def succ():
    m = os.path.join(LANES, 'predfold1202d_evidence', 'predfold1202d_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    out = p.stdout.rstrip('\n').split('\n')
    fails = [l for l in out if l.startswith('FAIL ')]
    if sab('s1'): fails.append('FAIL PLANTED: an undeclared FAIL line')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix148_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    want = {d[1]: d[2] for d in decl if d[0] == 'FAIL'}
    last = [d[1] for d in decl if d[0] == 'LAST']
    und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
    noreason = [w for w, r in want.items() if not r.strip()]
    print('   predfold1202d_model.py rc %d; last line: %s' % (p.returncode, out[-1]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:150])
    for s in stale: print('   NOT SEEN: %s' % s[:150])
    ok = not und and not stale and not noreason and last == [out[-1]] and (p.returncode != 0) == bool(fails)
    reds = out[-1].split('(')[-1].rstrip(')') if '(' in out[-1] else 'none'
    check('SUCC148', ok, '%d FAIL lines, all declared by their text (its reds: %s)' % (len(fails), reds) if ok else '%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1]))

# ---------- FIX148 ----------
def fixes():
    bad = []
    core = CORE
    if sab('s2'): core = core.replace('for one label `(h ?: S)` is `(h = v: S)` for any v of the', 'for one label `(h ?: <5)` is `(h = "0": <5)` for any v of the', 1)
    oe, og, ed = piece(core, 'core/conditions/form/optional-entry'), piece(core, 'core/conditions/form/optional-general'), piece(core, 'core/conditions/form/optional-edges')
    want = [  # (id, text, the phrase that must be present)
        ('GENFORM-1 entry', oe, '`(h ?: S)` answers as `(h = v: S)`, v any value of h\'s domain in S'),
        ('GENFORM-1 general', og, 'for one label `(h ?: S)` is `(h = v: S)` for any v of the domain in S'),
        ('RULING-1', oe, 'the manager\'s reading: a label of several groups, the values it holds at the read; a label no match can set has none'),
        ('RULING-6 entry', oe, '[core/conditions/form/optional-entry]   ruled 2026-12-02'),
        ('RULING-6 general', og, '[core/conditions/form/optional-general]   ruled 2026-12-02'),
        ('RULING-7', oe, 'h is absent and some value of its domain (the values it holds in the pattern) is in S'),
        ('GENFORM-2 DOC', ed, 'a constant per presence pattern: with every part absent a truth value, otherwise a set the present parts are tested against'),
        ('GENFORM-2 scope', PARK, 'Its scope is ONE label'),
        ('GENFORM-6 four', PARK, '`pcrec.test.never`, `pcrec.test.always`, `pcrec.match.never` (a `label:` set alternative meeting no value) and `pcrec.default.unused`'),
        ('GENFORM-6 remedy', PARK, 'that refusal\'s remedy, how an explicit default is written inside a computed value, is not yet stated'),
        ('RULING-4 and', PARK, 'and with neither D is empty (the critics\' statement)'),
        ('RULING-4 home', PARK, 'Its proposed home: one statement in core/conditions/defaults'),
        ('RULING-4 quote', PARK, '"A default outside the test\'s set reads exactly as no default at every polarity"'),
        ('RULING-4 marks', PARK, 'some member of D is in S (a reading)'),
        ('RULING-2', LIB, '`pcrec.eval` the same (lib/builtin/eval, settled by the manager from the same ruling)'),
        ('RULING-3', CD, 'folded by lane predfold1202c (the pieces now `module: pcrec.math`, `pcrec.assert`, `pcrec.json`)'),
        ('RULING-6 history', CD, 'status date 2026-12-01 -> 2026-12-02'),
        ('EXAMPLES-3', piece(LIB, 'lib/assert/each'), 'Effects are calls; there is no `@` form.'),
    ]
    for i, t, ph in want:
        if norm(ph) not in norm(t): bad.append('missing ' + i)
    gone = [('GENFORM-1 entry', oe, '`(h ?: <5)` answers as `(h = "0": <5)`;'), ('GENFORM-1 general', og, '`(h ?: <5)` is `(h = "0": <5)`'),
            ('GENFORM-6', PARK, 'GENFORM-6 refusal'), ('GENFORM-6', PARK, 'the four warnings. TRIGGER'),
            ('RULING-2', LIB, '`eval` its own module'), ('RULING-3', CD, 'until that fold'),
            ('RULING-7', oe, 'some value its group could match is in S'), ('EXAMPLES-3', LIB, '@each('),
            ('GENFORM-2', ed, 'The absent case is a constant of the program')]
    for i, t, ph in gone:
        if norm(ph) in norm(t): bad.append('stale ' + i)
    lint = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'pred_doc_lint.py'), '--root', ROOT], capture_output=True, text=True, timeout=300)
    last = lint.stdout.strip().split('\n')[-1]; print('   ' + last)
    if not last.endswith('failed 0'): bad.append('lint: ' + last)
    print('   fixes present %d of %d; stale phrases left %d of %d' % (len(want) - len([b for b in bad if b.startswith('missing')]), len(want), len([b for b in bad if b.startswith('stale')]), len(gone)))
    check('FIX148', not bad, '%d fix phrases present, %d stale phrases gone, lint failed 0' % (len(want), len(gone)) if not bad else str(bad))

# ---------- FORM148 ----------
LOWERED = ['every copy of a product removed', 'a letter made by `&` whose `fixed` mark changes an answer',
           'a searched final pattern that can report an empty find', 'Every copy removed: that literal never']
def forms():
    bad = []
    hp = piece(CORE, 'core/holes/pattern')
    if sab('s3'): hp = hp.replace(' where the compiler can decide it', '', 1)
    if norm('never hold beside its neighbour draws the can-never-match warning where the compiler can decide it') not in norm(hp): bad.append('(a)')
    ev = piece(LIB, 'lib/builtin/eval')
    for ph in ('The name comes with `{*} := pcrec`; USING it needs `options.on("eval")`, as the `vm` switch does', 'never by default', 'until then a compile error naming the option'):
        if norm(ph) not in norm(ev): bad.append('(b) eval: ' + ph[:30])
    if '`options.on("eval")` likewise until its unit' not in piece(CORE, 'core/diagnostics/errors'): bad.append('(b) errors row')
    w, cnt = piece(CORE, 'core/diagnostics/warnings'), piece(CORE, 'core/holes/count')
    for ph in LOWERED:
        if norm(ph) in norm(w + cnt): bad.append('(c) lowered left: ' + ph[:30])
    for t, ph in ((w, 'a literal whose count holes\' every combination of values is illegal (it names the holes and values)'),
                  (w, 'an `&` side whose own case flag keeps a letter of the result `fixed`, where that changes an answer'),
                  (w, 'a searched program that can report an empty find; it names the written parts that can match empty'),
                  (w, 'named where it is written (in a macro body: there, and the call that placed it)'),
                  (cnt, 'with the can-never-match warning naming its count holes and their values')):
        if norm(ph) not in norm(t): bad.append('(c) source text missing: ' + ph[:30])
    check('FORM148', not bad, '(a) qualified; (b) `options.on("eval")` in the piece and the errors row; (c) 5 causes in source terms, 0 lowered left' if not bad else str(bad))

# ---------- runs ----------
W3, S1, F1 = ['x', '3x', '7x'], '7x x', '7x 3x x'
def printed(title, t=None):
    l = line(t or piece(CORE, 'core/conditions/form/optional-general'), title)
    return None if l is None else l[len(title) + 2:].split(' (`')[0]
def domain_check():
    bad = []
    left = K.D09 if sab('s4') else K.D_and
    got_and = K.modes(K.prog(r'(?<h>\d)?x', ops=[r'(?:[5-9])?x'], test=K.opt(K.LT5, left)), W3, S1, F1)
    got_not = K.modes(K.prog(r'(?<h>\d)?x', negops=[r'[0-4]x'], test=K.opt(K.LT5, K.D_not)), W3, S1, F1)
    plain = K.modes(K.prog(r'(?:(?<h>[5-9]))?x', test=K.opt(K.LT5, K.domain(r'(?:(?<h>[5-9]))?x'))), W3, S1, F1)
    alt = K.modes(K.prog(r'(?<h>\d)?x', ops=[r'(?:[5-9])?x'], test=K.opt(K.LT5, K.D09)), W3, S1, F1)
    print('   domains: final pattern with `&` %s, with `~` %s; left operand alone %s' % (K.D_and, K.D_not, K.D09))
    print('   `&` line: %s' % got_and); print('   left operand alone: %s' % alt)
    if printed('A second `&` operand') != got_and: bad.append('`&` line')
    if printed('A `~` operand') != got_not: bad.append('`~` line')
    if got_and != plain or got_not != plain: bad.append('not the plain spelling')
    if alt == got_and or not alt.startswith('WHOLE `x` HOLDS'): bad.append('the alternative does not differ')
    if printed('The same labels, spelled plainly', piece(CORE, 'core/conditions/form/optional-entry')) != plain: bad.append('plain line')
    n = [l for l in (CORE + LIB + PARK).split('\n') if 'WHOLE' in l and re.search(r'[a-z)] \?: ', l) and ':= ' in l]
    print('   R2 census: printed `?:` lines with a binding (`:=`): %d' % len(n))
    if n: bad.append('R2: a printed `?:` line in a binding')
    check('DOMAIN148', not bad, 'R1: `&` and `~` lines reproduced, = the plain spelling; the left-operand reading differs on `x`; R2: 0 printed lines contradict' if not bad else str(bad))
def cond_check():
    bad = []
    dom = K.domain(r'(?<h>\d)?x') if not sab('s5') else [v for v in K.D09 if K.GT4(v)]
    got = K.modes(K.prog(r'(?<h>\d)?x', test=lambda L: K.opt(K.GT4, dom)(L) and K.opt(K.LT5, dom)(L)), W3, S1, F1)
    print('   condition line: %s' % got)
    if printed('A narrowing written as a condition') != got: bad.append('the printed line')
    if not got.startswith('WHOLE `x` HOLDS'): bad.append('the condition narrowed the domain')
    if K.LINES['ALT: plain condition (h: >4)'] != K.LINES['ALT: regex (?<h>[5-9])x']: bad.append('(h: >4) answers differ')
    check('COND148', not bad, 'printed line reproduced (domain 0-9); `(h: >4)` and the regex spelling answer alike' if not bad else str(bad))
def ident_check():
    bad = []
    zero = K.LINES['GENFORM-1 = "0" narrowed'] if not sab('s6') else K.LINES['GENFORM-1 ?: narrowed']
    print('   narrowed `?:`: %s' % K.LINES['GENFORM-1 ?: narrowed']); print('   `= "0"`: %s' % zero)
    if zero == K.LINES['GENFORM-1 ?: narrowed'] or not zero.startswith('WHOLE `x` HOLDS'): bad.append('"0" identity not parted')
    if K.LINES['GENFORM-1 = "5" narrowed'] != K.LINES['GENFORM-1 ?: narrowed']: bad.append('v in the domain')
    if printed('A group narrowed by its context', piece(CORE, 'core/conditions/form/optional-entry')) != K.LINES['GENFORM-1 ?: narrowed']: bad.append('the printed line')
    check('IDENT148', not bad, '`(h = "0": <5)` parts from `?:` on WHOLE `x`; v = `5` (in the domain) answers as `?:`' if not bad else str(bad))
def two_check():
    bad = []
    dom = K.D_union if sab('s7') else K.D_two
    got = K.modes(K.prog(K.TWO, test=K.opt(K.LT5, dom)), ['3', '3,7'], '3,7 4', '3 3,7')
    print('   domain at the read %s, every group %s; line: %s' % (K.D_two, K.D_union, got))
    if printed('A label at two depths') != got: bad.append('the printed line')
    if not K.LINES['ALT: two depths, every group'].startswith('WHOLE `3` HOLDS'): bad.append('the alternative')
    if 'cannot compile a duplicate name' not in norm(open(os.path.join(HERE, 'CLAUDE.md'), encoding='utf-8').read()): bad.append('model-limit line')
    check('TWODEPTH148', not bad, 'printed line reproduced (domain at the read 5-9); every group would hold on `3`; model limit stated' if not bad else str(bad))
def parked_check():
    bad = []
    for nm, pat in (('0-9', r'(?<h>\d)?x'), ('5-9', K.NARROW), ('{}', r'(?:(?<h>\d)(?!))?x')):
        d = K.domain(pat)
        q = any if sab('s8') else all
        ev = K.modes(K.prog(pat, test=lambda L, d=d: (not K.LT5(L['h'])) if L['h'] is not None else q(not K.LT5(v) for v in d)), ['x', '3x', '7x'], S1, F1)
        ng = K.LINES['GENFORM-7 D %s !(h ?: <5)' % nm]
        print('   D %-3s !(h ?: <5) = every-form: %s' % (nm, ng == ev))
        if ng != ev: bad.append('dual on ' + nm)
    a, b = K.LINES['GENFORM-2 !((a, b) ?: ("5", "3"))'], K.LINES['GENFORM-2 ((a, b): ~("5", "3"))']
    print('   !((a, b) ?: ("5","3")): %s' % a.split(' / ')[0]); print('   ((a, b): ~("5","3")):  %s' % b.split(' / ')[0])
    if not ('`4,` HOLDS' in a and '`,9` HOLDS' in a and '`4,` FAILS' in b and '`,9` FAILS' in b): bad.append('projection parts')
    pc = norm(piece(PARK, 'parked/ideas/absent-set'))
    for ph in ('`!` maps (some, D, S) to (every, D, ~S)', 'UNLOCK: default-set\'s every-value form as (every, D)', 'TRIGGER: default-set\'s own, or the first `!` over a joint or a computed value',
               'per presence pattern that is a set over the present parts', 'UNLOCK: the read-in-set refusal', 'TRIGGER: the first program that meets that refusal'):
        if norm(ph) not in pc: bad.append('piece: ' + ph[:30])
    check('PARKED148', not bad, 'the `!` dual on 3 domains; the projection parts on `4,` and `,9`; both forms parked with unlock and trigger' if not bad else str(bad))

# ---------- ANSWERS148 ----------
def answer_lines(t): return [l for l in t.split('\n') if ('WHOLE ' in l or l.startswith('modes:') or ': modes:' in l) and not l.startswith('modes: n/a')]
NEW = ('A second `&` operand: ', 'A `~` operand: ', 'A narrowing written as a condition: ', 'A label at two depths: ')
def answers():
    bad = []; added = []
    for f in ('core.md', 'library.md', 'parked.md'):
        a, b = answer_lines(G(DP + f)), answer_lines(R(DP + f))
        if sab('s9') and f == 'core.md': b = [b[0] + ' x'] + b[1:]
        d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        print('   %s: %d answer lines at %s, %d now, %d differing' % (f, len(a), BASEREV, len(b), len(d)))
        for l in d:
            if l.startswith('+') and l[1:].startswith(NEW): added.append(l)
            else: bad.append(l[:60])
    if len(added) != 4: bad.append('added %d' % len(added))
    check('ANSWERS148', not bad, '0 answer lines moved or removed; 4 added (the r148 lines)' if not bad else str(bad))

# ---------- CITES148 ----------
START = '### 2026-12-02 OWNER RULING — absent-domain'
def cites():
    bad = []; n = 0
    det = {'core': CD, 'lib': LD, 'parked': PD}
    if sab('s10'): det['core'] = det['core'].replace('(record: "%s")' % MGR148, '(record: "x")')
    rng = REC[REC.index(START):]
    blocks = re.split(r'\n(?=### )', rng)
    for b in blocks:
        t = b.split('\n', 1)[0][4:].strip(); tags = re.search(r'^tags: (.*)$', b, re.M).group(1).split()
        for tag in tags:
            e = entry(det[tag.split('/')[0]], tag)
            if e is None or t not in e: bad.append('not at %s: %s' % (tag, t[:50]))
            else: n += 1
    items = [(det['core'], 'core/conditions/form/optional-entry', MGR148), (det['core'], 'core/conditions/form/optional-general', MGR148),
             (det['core'], 'core/modules/default-set', MGREVAL), (det['lib'], 'lib/builtin/eval', MGREVAL)]
    for d, tag, t in items:
        if '(class: MANAGER, no owner words)' not in field(entry(d, tag), 'rulings') or '(record: "%s")' % t not in field(entry(d, tag), 'rulings'): bad.append('rulings item: %s' % tag)
    print('   record entries in the range: %d; tag citations found: %d; MANAGER rulings items: %d' % (len(blocks), n, len(items)))
    check('CITES148', not bad, '%d entries cited at all %d tags; 4 MANAGER rulings items' % (len(blocks), n) if not bad else str(bad))

# ---------- REVIEW148 ----------
IDS = ['RULING-%d' % i for i in range(1, 8)] + ['EXAMPLES-%d' % i for i in range(1, 4)] + ['GENFORM-%d' % i for i in range(1, 9)] + ['COORD-1']
def review():
    bad = []
    rv = R(REVIEW + '.md')
    if '## Dispositions RULED' not in rv: bad.append('no Dispositions RULED')
    sec = rv[rv.find('## Dispositions RULED'):]
    quoted = '\n'.join(l[2:] for l in sec.split('\n') if l.startswith('> '))
    src = os.path.join(TMP, 'scratch', 'pred', 'r148_dispositions.md')
    if os.path.exists(src):
        if quoted.strip() != open(src, encoding='utf-8').read().strip(): bad.append('quote differs from the dispositions file')
        print('   dispositions quoted whole: equal to the scratch file')
    else: print('   dispositions scratch file gone; quote checked for ids only')
    miss = [i for i in IDS if not re.search(re.escape(i) + r'(?!\d)', quoted)]
    if miss: bad.append('ids not dispositioned: %s' % miss)
    for f in ('COMMON.md', 'ruling.md', 'examples.md', 'genform.md'):
        if not os.path.exists(os.path.join(ROOT, REVIEW, f)): bad.append('missing ' + f)
    idx = R('docs/dev/reviews/INDEX.md')
    if sab('s11'): idx = idx.replace('→ 2026-12-02-r148-predfold1202c.md', '')
    if '→ 2026-12-02-r148-predfold1202c.md' not in idx: bad.append('INDEX line')
    print('   finding ids: %d, dispositioned in the quote: %d' % (len(IDS), len(IDS) - len(miss)))
    check('REVIEW148', not bad, 'filed with its Dispositions RULED quote, %d ids, 4 critic files, INDEX line' % len(IDS) if not bad else str(bad))

# ---------- BLOCKS148 ----------
def blocks():
    B = os.path.join(HERE, 'blocks')
    t = open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read()
    if sab('s12'):
        d = tempfile.mkdtemp(prefix='blocks148-', dir=TMP)
        for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copy(os.path.join(B, f), d)
        t = '\n'.join(l for l in t.split('\n') if not l.startswith('block\tlabel-domain\t'))
        open(os.path.join(d, 'blocks.tsv'), 'w', encoding='utf-8').write(t); B = d
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'blocks_check.py'), '--root', ROOT], cwd=ROOT, capture_output=True, text=True)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    rows = {l.split('\t')[1]: l.split('\t') for l in t.split('\n') if l.count('\t') > 4}
    ok = p.returncode == 0 and 'label-domain' in rows and 'label-domain' in rows['defaults-optional'][4].split() and 'checker-product' in rows['label-domain'][4].split()
    if ok: shutil.rmtree(B) if B.startswith(TMP) else None
    check('BLOCKS148', ok, 'blocks_check exit %d; label-domain between the product and defaults-optional' % p.returncode)

print('== SUCC148: predfold1202d_model.py re-run'); succ()
print('== FIX148: each r148 finding\'s fix'); fixes()
print('== FORM148: the manager\'s three form calls'); forms()
print('== DOMAIN148: R1 (the FINAL pattern) and R2 (binding-fixed)'); domain_check()
print('== COND148: a condition does not narrow the domain'); cond_check()
print('== IDENT148: the `(h = v: S)` identity'); ident_check()
print('== TWODEPTH148: a label at two depths'); two_check()
print('== PARKED148: the quantifier and the projection'); parked_check()
print('== ANSWERS148: no answer line moved'); answers()
print('== CITES148: the record entries cited'); cites()
print('== REVIEW148: the filed review'); review()
print('== BLOCKS148: the carried building-blocks table'); blocks()
nf = [n for n, ok in RESULTS if not ok]
print('predfix148_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
