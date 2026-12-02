#!/usr/bin/env python3
"""predfold1202d_model.py -- lane predfold1202d's evidence, the NEW CHAIN HEAD (successor of predfold1202c_model.py).

Launch tree 195549592 (lane/pred-rev28). Premise as re-worded by the manager's R-1: at launch the reds were exactly
pred_doc_lint L5 (tag core/principles/source-terms-diagnostics names no piece), SUCC1202C and DOMAIN1202C.

Checks (one sabotage plant per check, PREDFOLD1202D_SABOTAGE=sN):
  SUCC1202D      predfold1202c_model.py re-run: its output equals its committed .out, or every differing line is
                 DECLARED, by its own text, in predfold1202d_succ_decl.tsv (reason given; none `traceback` / `not as
                 declared`; none declared but not seen).                     plant s1: an undeclared differing line
  PRINCIPLE1202D source-terms-diagnostics: the principle piece (ruled, the ruling's date), his words, every part of the
                 asked statement QUOTED as the record has it (read from the record), point 1 named main's; linked by
                 `see:` from core/diagnostics/errors and core/diagnostics/warnings; its details entry carries his
                 concern verbatim (read from the record by the extractor's quote rule) and names P-79, which
                 docs/dev/pred/to_main.md holds; pred_doc_lint ends "failed 0" (its L5 cleared). The diagnostic
                 pieces' lowered-form phrases the report lists are each present in core.md.
                                                                             plant s2: the warnings link dropped
  EVAL1202D      `eval` into `pcrec`: `module: pcrec.eval`; the library header and the piece name `pcrec.eval`, no
                 "`eval` its own module"; core/modules/default-set and core/operators/statements name it; the details
                 history cites the MANAGER entry; the committed census.tsv equals a re-run. Manager reading (R2): every
                 printed answer line of core.md, library.md, parked.md is the same at 195549592 and now, but for the
                 one line item 3 adds.                                       plant s3: `module: eval` restored
  EVERY1202D     every's item form with `?:` (r142 GENFORM-7's last bullet): the item form through libpcre2 against
                 `every` by its definition (a hand path enumerator, every1202d.py), every string to length 6 on
                 `7`, `1`, `,`, `x`, four loop shapes: S = "7" and <5 0 differing; S = "x" (the domain meets it
                 nowhere): differing, the item never holding and `every` holding on `,`. The printed line is
                 reproduced through libpcre2, equals the reference, and has the answers of the line "Every setting".
                                                                             plant s4: the absent case taken as D = {}
  HISTORY1202D   history lines only: core/holes/count's details names the M-6 ruling (zero-count-accept: width;
                 zero-count-lookbehind closed); core/patterns/sequence's names the sequence mark reopened (OPEN, no
                 decision; `...` in force; slug sequence-mark); both base pieces byte-identical to 195549592.
                                                                             plant s5: the count history line dropped
  CITES1202D     every RULING entry from "2026-12-02 MANAGER — predfold1202c merged" to the record's end cited at EACH
                 of its tags with the widened extractor's words; the widened extractor (./add_rulings.py) adds 0 and
                 finds 0 without words; it reads the same words as predfix142's for every entry that one reads,
                 except source-terms-diagnostics (that one's quote boundary kept `. Class: …`); the launch "no words:
                 2" is ONE entry (M-6) counted twice (predfix142's entries() then main()).
                                                                             plant s6: one citation dropped
  JOIN1202D      Manager reading R1 (lookarounds at a sequence join): the record's runs reproduced (python3 re on the
                 spliced text; the concern's `&` through libpcre2, the right side checked on the left's stretch);
                 the record's never-matching joins match nothing over every string to length 6 on `a`, `b`, `c`, `x`,
                 and so does the regular over-approximation of a backreference side (a non-regular side that can
                 still be decided); core.md's `pcrec.match.never` row says "known at compile time" (consistent) and
                 core/holes/pattern's edge line is unqualified (the tension reported).
                                                                             plant s7: one record answer altered
  BLOCKS1202D    the carried building-blocks table (./blocks/, carried by blocks_fold1202d.py) passes its checker,
                 the new principle piece covered.                            plant s8: the piece dropped from both blocks
Verdict: the last line `predfold1202d_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import difflib, importlib.util, itertools, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
import every1202d as EV  # noqa: E402
BASEREV = '195549592'
SAB = set(os.environ.get('PREDFOLD1202D_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASEREV, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
CORE, LIB, PARK, CD, LD = (R(DP + f) for f in ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md'))
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TMP = os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x'))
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
def rec_entry(title):
    i = REC.find('### ' + title + '\n')
    if i < 0: return None
    b = REC[i:]; e = b.find('\n### ', 5); return b[:e] if e > 0 else b
def load(path, name):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s)
    cwd = os.getcwd(); os.chdir(ROOT)
    try: s.loader.exec_module(m)
    finally: os.chdir(cwd)
    return m
def in_root(f, *a):
    cwd = os.getcwd(); os.chdir(ROOT)
    try: return f(*a)
    finally: os.chdir(cwd)

RULE = '2026-12-02 OWNER RULING — source-terms-diagnostics: agree'
CONC = '2026-12-02 OWNER — diagnostics must speak the source (concern); asked as source-terms-diagnostics'
M6 = "2026-12-02 OWNER RULING (on main's side, via M-6) — zero-count-accept: width; zero-count-lookbehind CLOSED by it"
MARK = "2026-12-02 OWNER — \"It's fine\" (the join observation); the sequence mark reopened (OPEN, no decision)"
JOIN = '2026-12-02 OWNER — lookarounds at a sequence join (observation); answered from the record'
MGR = "2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`"
PT = 'core/principles/source-terms-diagnostics'

# ---------- SUCC1202D ----------
NONDECL = re.compile(r'traceback|not as declared', re.I)
def succ():
    m = os.path.join(LANES, 'predfold1202c_evidence', 'predfold1202c_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    got = p.stdout.split('\n')
    if sab('s1'): got.insert(3, 'FAIL PLANTED: an undeclared differing line')
    want = open(os.path.join(LANES, 'predfold1202c_evidence', 'predfold1202c_model.out'), encoding='utf-8').read().split('\n')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202d_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    declared = {d[2] for d in decl if d[0] == 'DECLARED'}
    bad = [d[2][:80] for d in decl if d[0] == 'DECLARED' and NONDECL.search(d[3])]
    diff = [l[1:] for l in difflib.unified_diff(want, got, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    und = [l for l in diff if l not in declared]
    stale = [d for d in declared if d not in diff]
    print('   declarations: %d DECLARED' % len(declared))
    print('   predfold1202c_model.py rc %d; last line: %s; differing lines %d (undeclared %d, declared but not seen %d)' % (p.returncode, got[-2] if len(got) > 1 else '', len(diff), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:120])
    for s in stale: print('   NOT SEEN: %s' % s[:120])
    reds = got[-2].split('(')[-1].rstrip(')') if '(' in got[-2] else 'none'
    check('SUCC1202D', not und and not bad and not stale and (p.returncode != 0) == ('failed 0' not in got[-2]),
          'byte-identical' if not diff else '%d differing, %d undeclared, %d declared but not seen (its reds: %s)' % (len(diff), len(und), len(stale), reds))

# ---------- PRINCIPLE1202D ----------
# the diagnostic pieces whose stated trigger or message speaks the lowered form (the report's list; each phrase must
# be present where named, so the list cannot go stale silently)
LOWERED = [('core/diagnostics/warnings', 'every copy of a product removed'),
           ('core/diagnostics/warnings', 'a letter made by `&` whose `fixed` mark changes an answer'),
           ('core/diagnostics/warnings', 'a searched final pattern that can report an empty find'),
           ('core/diagnostics/warnings', 'an explicit anchor that provably sits at the edge of a filter role\'s stretch'),
           ('core/holes/count', 'Every copy removed: that literal never\n  matches, with the can-never-match warning'),
           ('core/holes/values', None)]
def principle():
    bad = []
    pc = piece(CORE, PT); n = norm(pc)
    if not re.match(r'### .*\[%s\]   ruled 2026-12-02\n' % re.escape(PT), pc): bad.append('heading/status')
    blk = norm(rec_entry(RULE))
    asked = blk[blk.index('adopt as a principle that ') + len('adopt as a principle that '):blk.index('; points 2 and 3 a direction')]
    parts = [asked.split(': (1) ')[0]]
    one, rest = asked.split(': (1) ')[1].split('; sent to main as ', 1)
    parts += [one, 'sent to main as ' + rest.split('; (2) ')[0]]
    two, three = rest.split('; (2) ')[1].split('; (3) ')
    sk = two.index(' (the asked sketch: ')
    parts += [two[:sk], two[sk + len(' (the asked sketch: '):-1], three]
    parts.append('the message wording settled at build')
    for q in parts:
        if norm(q) not in n: bad.append('not quoted: ' + q[:40])
    print('   asked statement parts quoted from the record: %d of %d' % (len(parts) - len([b for b in bad if b.startswith('not quoted')]), len(parts)))
    if '"source-terms-diagnostics: agree"' not in pc: bad.append('his words')
    if norm("a requirement on main's graph form, main's to build, not a rule of this language") not in n: bad.append("point 1 not named main's")
    core = CORE.replace('severity-table core/principles/source-terms-diagnostics\n', 'severity-table\n') if sab('s2') else CORE
    for t in ('core/diagnostics/errors', 'core/diagnostics/warnings'):
        sees = ' '.join(l[4:] for l in piece(core, t).split('\n') if l.startswith('see:')).split()
        if PT not in sees: bad.append('no see: link at ' + t)
    de = entry(CD, PT)
    ext = load(os.path.join(HERE, 'add_rulings.py'), 'ext1202d')
    cb = rec_entry(CONC); words = ext.quote(re.split(ext.OPENER, cb)[-1])
    if de is None or '"%s" (record: "%s")' % (words, CONC) not in field(de, 'rulings'): bad.append('concern words in details')
    if de is None or 'P-79' not in de: bad.append('P-79 not named')
    if '## P-79 ' not in R('docs/dev/pred/to_main.md') and 'P-79' not in R('docs/dev/pred/to_main.md'): bad.append('P-79 not in to_main.md')
    print('   concern words read from the record: %d characters, cited verbatim: %s' % (len(words), 'concern words in details' not in bad))
    for tag, phrase in LOWERED:
        if phrase is None: continue
        if phrase not in piece(CORE, tag): bad.append('listed phrase gone: ' + phrase[:30])
    print('   lowered-form phrases listed in the report: %d, present: %d' % (len([x for x in LOWERED if x[1]]), len([x for x in LOWERED if x[1] and x[1] in piece(CORE, x[0])])))
    lint = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'pred_doc_lint.py'), '--root', ROOT], capture_output=True, text=True, timeout=300)
    last = lint.stdout.strip().split('\n')[-1]; print('   ' + last)
    if not last.endswith('failed 0'): bad.append('lint: ' + last)
    check('PRINCIPLE1202D', not bad, 'piece, %d quoted parts, both links, concern verbatim, P-79 named; lint failed 0' % len(parts) if not bad else str(bad))

# ---------- EVAL1202D ----------
def answer_lines(t): return [l for l in t.split('\n') if ('WHOLE ' in l or l.startswith('modes:') or ': modes:' in l) and not l.startswith('modes: n/a')]
EVERYLINE = 'The item form, `?:`: '
def eval_check():
    bad = []
    lib = LIB.replace('module: pcrec.eval\n', 'module: eval\n') if sab('s3') else LIB
    mods = [m for m in re.findall(r'^module: (.*)$', lib, re.M) if re.search(r'\beval\b', m)]
    print('   module lines naming eval: %s' % ', '.join(mods))
    if mods != ['pcrec.eval']: bad.append('module lines ' + str(mods))
    if '`eval` its own module' in lib: bad.append('header still says its own module')
    if norm('`pcrec.eval` the same (lib/builtin/eval, settled by the manager from the same ruling)') not in norm(lib): bad.append('library header')
    if 'only the explicit module `pcrec.eval` would provide' not in piece(lib, 'lib/builtin/eval'): bad.append('eval statement')
    if norm('So does `eval` (`pcrec.eval`, settled by the manager the same way)') not in norm(piece(CORE, 'core/modules/default-set')): bad.append('default-set')
    if '`pcrec.json`, `pcrec.eval` likewise' not in norm(piece(CORE, 'core/operators/statements')): bad.append('statements')
    if MGR not in field(entry(LD, 'lib/builtin/eval'), 'history'): bad.append('eval history')
    if MGR not in field(entry(CD, 'core/modules/default-set'), 'history'): bad.append('default-set history')
    c = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'census.py'), BASEREV, 'WORKTREE'], cwd=ROOT, capture_output=True, text=True)
    if c.stdout != open(os.path.join(HERE, 'census.tsv'), encoding='utf-8').read(): bad.append('census.tsv differs from a re-run')
    moved = []
    for f in ('core.md', 'library.md', 'parked.md'):
        a, b = answer_lines(G(DP + f)), answer_lines(R(DP + f))
        d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        print('   %s: %d answer lines at %s, %d now, %d differing' % (f, len(a), BASEREV, len(b), len(d)))
        moved += [l for l in d if not l.startswith('+' + EVERYLINE)]
    if moved: bad.append('R2: %d answer lines moved' % len(moved))
    check('EVAL1202D', not bad, '`pcrec.eval`; census re-run equal; R2: 0 answer lines moved (1 added, item 3)' if not bad else str(bad))

# ---------- EVERY1202D ----------
def every_check():
    bad = []
    pool = EV.pool(6)
    for name, S in EV.SETS:
        for shape in EV.SHAPES:
            rx = EV.item_rx(shape, S, [] if sab('s4') else EV.DOMAIN)
            diff = [s for s in pool if EV.run(rx, s) != EV.every_ref(s, shape, S)]
            s0 = ',' + shape[2]
            print('   S = %-3s shape %-18s pool %d: %d differing; on `%s`: item form %s, every %s' % (name, '(?:(\\d)%s,)%s%s' % ('?' if shape[0] else '', '+' if shape[1] else '*', shape[2]), len(pool), len(diff),
                  s0, 'HOLDS' if EV.run(rx, s0)[0] else 'FAILS', 'HOLDS' if EV.every_ref(s0, shape, S)[0] else 'FAILS'))
            if name != '"x"' and diff: bad.append('differs: S=%s %s' % (name, shape))
            if name == '"x"' and shape[0]:
                s0 = ',' + shape[2]   # one pass that sets nothing: the item fails there, `every` holds
                if not diff or EV.run(rx, s0)[0] or not EV.every_ref(s0, shape, S)[0]: bad.append('the "x" limit not as stated: %s' % (shape,))
    pc = piece(LIB, 'lib/counting/every')
    line = [l for l in pc.split('\n') if l.startswith(EVERYLINE)]
    rx = EV.item_rx(EV.SHAPES[0], EV.SETS[0][1], [] if sab('s4') else EV.DOMAIN)
    got = EV.modes_line(rx, *EV.SUBJ); ref = EV.ref_line(EV.SHAPES[0], EV.SETS[0][1], *EV.SUBJ)
    prog = '(`/(?:(?<d>\\d)?${(d ?: "7")},)+/`)'
    es = [l for l in pc.split('\n') if l.startswith('Every setting: ')]
    print('   printed: %s' % (line[0][:110] if line else None))
    print('   libpcre2: %s' % got)
    if len(line) != 1 or line[0] != EVERYLINE + got + ' ' + prog: bad.append('the printed line')
    if got != ref: bad.append('libpcre2 differs from every by definition on the printed subjects')
    if len(es) != 1 or not es[0].startswith('Every setting: ' + ref + ' ('): bad.append('not the answers of "Every setting"')
    if norm('With `?:` the item form answers as `every` wherever d\'s domain meets S') not in norm(pc): bad.append('the bullet')
    check('EVERY1202D', not bad, 'item form `?:` = every where the domain meets S (2 sets x 4 shapes x %d strings, 0 differing); printed line reproduced' % len(pool) if not bad else str(bad))

# ---------- HISTORY1202D ----------
def history():
    bad = []
    cd = CD
    if sab('s5'): cd = cd.replace('(lane predfold1202d; record "%s"): history only' % M6, '(lane predfold1202d; record "x"): history only', 1)
    h = field(entry(cd, 'core/holes/count'), 'history')
    if '(lane predfold1202d; record "%s"): history only, no sentence moves' % M6 not in h or 'zero-count-lookbehind is closed by it' not in h: bad.append('count history')
    h = field(entry(cd, 'core/patterns/sequence'), 'history')
    for s in (MARK, 'the sequence mark reopened (OPEN, no decision)', '`...` stays in force until he decides', 'sequence-mark', JOIN):
        if s not in h: bad.append('sequence history: ' + s[:30])
    for f, t in (('core.md', 'core/holes/count'), ('core.md', 'core/patterns/sequence')):
        if piece(G(DP + f), t) != piece(CORE, t): bad.append('base piece moved: ' + t)
    print('   base pieces core/holes/count, core/patterns/sequence identical to %s: %s' % (BASEREV, not any(b.startswith('base') for b in bad)))
    check('HISTORY1202D', not bad, 'two history lines; no base sentence moved' if not bad else str(bad))

# ---------- CITES1202D ----------
START = '### 2026-12-02 MANAGER — predfold1202c merged'
def cites():
    bad = []
    new = load(os.path.join(HERE, 'add_rulings.py'), 'new1202d'); old = load(os.path.join(LANES, 'predfix142_evidence', 'add_rulings.py'), 'old142')
    nw = {t: (w, tags) for t, w, tags in in_root(lambda: list(new.entries()))}
    ow = {t: w for t, w, _ in in_root(lambda: list(old.entries()))}
    nodbl = len(old.NOWORDS)
    in_root(lambda: list(old.entries())); twice = len(old.NOWORDS)
    print('   predfix142 extractor: no-words after one entries() %d, after a second %d (the launch "2": %s)' % (nodbl, twice, ', '.join(t[:60] for t in old.NOWORDS[:1])))
    changed = sorted(t for t in ow if ow[t] != nw[t][0])
    print('   entries read with words: predfix142 %d, widened %d; words differ on: %s' % (len(ow), len(nw), changed))
    if changed != [RULE]: bad.append('word change beyond source-terms: %s' % changed)
    if nw[RULE][0] != 'source-terms-diagnostics: agree' or not ow[RULE].startswith('"source-terms-diagnostics: agree". Class:'): bad.append('the source-terms diagnosis')
    rng = REC[REC.index(START):]
    titles = [b.split('\n', 1)[0][4:].strip() for b in re.split(r'\n(?=### )', rng) if 'RULING' in b.split('\n', 1)[0]]
    det = {'core': CD, 'lib': LD, 'parked': R(DP + 'parked_details.md')}
    if sab('s6'): det['core'] = det['core'].replace('(record: "%s")' % RULE, '(record: "x")', 1)
    n = 0
    for t in titles:
        w, tags = nw[t]
        for tag in tags:
            seg = entry(det[tag.split('/')[0]], tag)
            item = '- %s "%s" (record: "%s")' % (t[:10], w, t)
            if seg is None or item not in field(seg, 'rulings'): bad.append('not cited at %s: %s' % (tag, t[:40]))
            else: n += 1
    print('   RULING entries in the range: %d; tag citations found: %d' % (len(titles), n))
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = in_root(new.main)
    last = buf.getvalue().strip().split('\n')[-1]; print('   widened extractor: ' + last)
    if not last.startswith('add_rulings: 0 items') or not last.endswith('no words: 0') or rc: bad.append('widened: ' + last)
    check('CITES1202D', not bad, '%d RULING entries cited at all %d tags; widened extractor adds 0, 0 without words' % (len(titles), n) if not bad else str(bad))

# ---------- JOIN1202D ----------
def py_modes(pat, whole, srch, fa):
    rx = re.compile(pat); m = rx.search(srch)
    return ([bool(rx.fullmatch(w)) for w in whole], None if m is None else (m.group(), m.start()), [(m.group(), m.start()) for m in rx.finditer(fa)])
def join_check():
    bad = []
    r1 = py_modes(r'(?:a(?=b))(?:c)', ['ac'], 'xac abc', 'ac abc ac')
    r2 = py_modes(r'(?:\d+)(?:(?<=5)x)', ['15x'], '16x 25x', '15x 16x 5x')
    want1, want2 = ([False], None, []), ([True], ('25x', 4), [('15x', 0), ('5x', 8)])
    if sab('s7'): want2 = ([True], ('16x', 0), [('15x', 0), ('5x', 8)])
    print('   A := /a(?=b)/, B := /c/: %s; A := /\\d+/, B := /(?<=5)x/: %s' % (r1, r2))
    if r1 != want1 or r2 != want2: bad.append('the record join runs')
    hits = lambda c: P.Pcre('(?<p>)(?:a(?=b))(?C"y")' + c, {'y': lambda x: re.fullmatch('[a-z]+', x.subject[x.span('p')[0]:x.pos]) is not None})
    seq, alone = hits('(?:c)'), hits('')
    cc = [s for s in ('ac', 'abc', 'xac abc', 'ac abc ac') if seq.search(s) is not None]
    al = [(a, b) for a, b, _ in alone.findall('ab ac')]
    print('   the concern\'s A := /a(?=b)/ & /[a-z]+/: A ... /c/ matches on %s; A alone on `ab ac`: %s' % (cc, al))
    if cc or al != [(0, 1)]: bad.append('the concern run')
    pool = [''.join(t) for k in range(7) for t in itertools.product('abcx', repeat=k)]
    for pat in (r'(?:a(?=b))(?:c)', r'(?:(\w+)\1(?=b))(?:c)', r'(?:\w+\w+(?=b))(?:c)'):
        n = sum(1 for s in pool if re.search(pat, s))
        print('   %-26s matches somewhere in %d of %d strings' % (pat, n, len(pool)))
        if n: bad.append('not empty: ' + pat)
    w = piece(CORE, 'core/diagnostics/warnings'); hp = piece(CORE, 'core/holes/pattern')
    if 'ONE warning for every piece known at compile time never to match' not in w: bad.append('match.never row moved')
    if 'never hold beside its neighbour draws the can-never-match warning.' not in hp: bad.append('holes/pattern line moved')
    check('JOIN1202D', not bad, 'R1 consistent with `pcrec.match.never` ("known at compile time"); core/holes/pattern\'s edge line unqualified (reported)' if not bad else str(bad))

# ---------- BLOCKS1202D ----------
def blocks():
    B = os.path.join(HERE, 'blocks')
    if sab('s8'):
        d = tempfile.mkdtemp(prefix='blocks1202d-', dir=TMP)
        for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copy(os.path.join(B, f), d)
        t = open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read().replace(' ' + PT, '')
        open(os.path.join(d, 'blocks.tsv'), 'w', encoding='utf-8').write(t); B = d
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'blocks_check.py'), '--root', ROOT], cwd=ROOT, capture_output=True, text=True)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    check('BLOCKS1202D', p.returncode == 0, 'blocks_check exit %d' % p.returncode)

print('== SUCC1202D: predfold1202c_model.py re-run'); succ()
print('== PRINCIPLE1202D: source-terms-diagnostics'); principle()
print('== EVAL1202D: `eval` into `pcrec`; R2 (no answer moves)'); eval_check()
print('== EVERY1202D: every\'s item form with `?:`'); every_check()
print('== HISTORY1202D: history lines only'); history()
print('== CITES1202D: the RULING entries cited; the widened extractor'); cites()
print('== JOIN1202D: R1 (can-never-match at a sequence join)'); join_check()
print('== BLOCKS1202D: the carried building-blocks table'); blocks()
nf = [n for n, ok in RESULTS if not ok]
print('predfold1202d_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
