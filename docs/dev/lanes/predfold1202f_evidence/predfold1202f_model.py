#!/usr/bin/env python3
r"""predfold1202f_model.py -- lane predfold1202f's evidence, the NEW CHAIN HEAD (successor of predfold1202e_model.py).

Cut 7b0d86152 (lane/pred-rev28). Premise (verified at the cut): pred_doc_lint "failed 0"; predfold1202e_model
"9 checks, 1 failed (SUCC1202E)". The respell is commit 44d442f31 (respell.py --apply, nothing else).

Checks (one sabotage plant per check, PREDFOLD1202F_SABOTAGE=sN; most plants on the documents' text in memory):
  SUCC1202F     predfold1202e_model.py re-run: every FAIL line declared, by its own text, in predfold1202f_succ_decl.tsv
                (with its reason); none declared but not seen; its last line as declared.     plant s1: an undeclared FAIL
  CENSUS1202F   every `...` (exactly three dots) of the six predicate files, before (the cut) and after, classified
                by THIS file's own rules (not respell.py's): in a code span and operator-shaped (an operand on both
                sides, rx text and strings masked) -> must be one of KEEP below; in a code span otherwise -> an elision or
                the mark named; outside a code span -> his words (inside a "..." quote) or prose. No unlisted operator.
                Writes census.out.                                    plant s2 (document): a printed `..` put back to `...`
  NOGOBACK1202F the no-go-back piece's printed lines PARSED from core.md: each program parenthetical compared with the
                program declared run (PROGRAMS), translated to PCRE (`::` -> `(*SKIP)`, `(h ?: <5)` under domain (b)
                -> `(?(<h>)(?<=[0-4]x)|)`, `"c"` -> `c`) and run through libpcre2 (../rxmodel_evidence/pcre2h.py),
                every printed WHOLE / SEARCHED / FIND-ALL answer compared.  plant s3 (document): `x`@4 made `x`@2
  CITES1202F    both RULING entries (no-go-back; sequence-mark) cited with his words verbatim in the details entry of
                EVERY tag the record gives them, and at core/patterns/no-go-back.  plant s4 (document): one citation dropped
  ATOMIC1202F   rulings file R-1: every `(?>A)B` in the six files sits on a line marking it the manager's equation,
                corrected; no base line equates `::` with atomic.   plant s5 (document): the correction mark dropped
  R1_1202F      `...` an error naming `..`: no operator-shaped `...` left in a base file's code (KEEP excepted, none
                there); the sequence piece, the errors index and the syntax summary each say so.  plant s6: a summary row reverted
  R2_1202F      three or more colons reserved: no run of 3+ colons in program text of a base file (rx/strings masked);
                the no-go-back piece and the errors index state the reservation.  plant s7 (document): `:::` written in
  R3_1202F      `::` binds like `..`: every base-file code span holding `::` in program text listed; each a printed
                program of the no-go-back piece (parsed at level 4: `A :: B` with B one operand; its PCRE equals the
                one NOGOBACK runs) or a span naming the mark; the precedence row puts `::` at level 4.  plant s8 (document):
                `::` placed in another piece's program
  R4_1202F      "no-go-back never changes a WHOLE answer": run over a pool (P x Q x subjects); the reading is NOT SUPPORTED
                iff some WHOLE answer differs; the check PASSES when the documents record the run's verdict (the details
                reading's mark, the piece's WHOLE bullet and witness line) and his example's WHOLE is unchanged.
                plant s9: the pool's verdict inverted
  R5_1202F      the respell moves no answer: every line the respell commit changed equals its old text with `...` ->
                `..` / `…` only, and every answer line of the base files now, `...` -> `..` normalised, was an answer
                line at the cut, except the three new no-go-back lines.  plant s10 (document): an answer altered
  HELD1202F     the NOT RULED slugs (brief) counted in the base files at the cut and now: unchanged.  plant s11: one written in
  LINT1202F     pred_doc_lint ends "failed 0".                        plant s12: the verdict line replaced
Verdict: the last line `predfold1202f_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import itertools, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT, RESPELL = '7b0d86152', '44d442f31'
SAB = set(os.environ.get('PREDFOLD1202F_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(rev, p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (rev, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
NAMES = ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')
NOW = {n: R(DP + n + '.md') for n in NAMES}
OLD = {n: G(CUT, DP + n + '.md') for n in NAMES}
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TN = "2026-12-02 OWNER RULING — no-go-back: yes (PCRE's (*SKIP) at the written point); spelling lean `::`, with `..` for the sequence"
TS = '2026-12-02 OWNER RULING — sequence-mark: `..` the sequence, `::` no-go-back, no spacing rule'
NGB = 'core/patterns/no-go-back'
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
def recblock(title):
    i = REC.index('### ' + title); j = REC.find('\n### ', i + 1); return REC[i:j if j > 0 else len(REC)]
def his(title): return re.search(r'His words, verbatim: "(.*?)"\.?\s*Class:', norm(recblock(title))).group(1)

# ---------- code spans and program text (this file's own scanner) ----------
def code_spans(text):
    """(line number, span text) of inline code spans outside fences; a span may wrap onto the next line."""
    out, fence, buf, start = [], False, None, 0
    for i, ln in enumerate(text.split('\n'), 1):
        if ln.lstrip().startswith(('```', '~~~')): fence = not fence; buf = None; continue
        if fence: continue
        if buf is not None and (not ln.strip() or ln.lstrip().startswith(('- ', '#'))): buf = None
        parts = ln.split('`')
        for k, seg in enumerate(parts):
            if k == 0:
                if buf is not None: buf += '\n' + seg
                continue
            if buf is None: buf, start = '', i
            else: out.append((start, buf)); buf = None
            if buf is not None: buf += seg
        # an even-indexed tail after an odd count stays open
    return out
def program_text(span):
    """span with rx literal text and string text blanked (holes `${…}` in rx are program text again)."""
    out, st, i = [], ['P'], 0
    while i < len(span):
        c, m = span[i], st[-1]
        if m == 'P':
            if c == '/': st.append('R'); out.append(' ')
            elif c == '"': st.append('S'); out.append(' ')
            elif c == '}' and len(st) > 1: st.pop(); out.append(' ')
            else: out.append(c)
            i += 1; continue
        if c == '\\': out.append('  '); i += 2; continue
        if m == 'R' and span.startswith('${', i): st.append('P'); out.append('  '); i += 2; continue
        if (m == 'R' and c == '/') or (m == 'S' and c == '"'): st.pop()
        out.append(' '); i += 1
    return ''.join(out)[:len(span)]
OPSHAPE = re.compile(r'[\w)\]"/?+*}]\s*(?<!\.)\.\.\.(?!\.)\s*[\w(\["/!^~$@<{]')
KEEP = {  # operator-shaped `...` left on purpose: (file, span) -> reason
    ('core_details', '[a = digit? ] ... (math.add(a,5)?: <4)'): 'his program, quoted as he wrote it before sequence-mark',
    ('core_details', 'year...month'): "the sequence piece's bullet until this fold, quoted verbatim in its history",
    ('core_details', 'year ... month'): "the sequence piece's bullet until this fold, quoted verbatim in its history",
}

# ---------- SUCC1202F ----------
def succ():
    m = os.path.join(LANES, 'predfold1202e_evidence', 'predfold1202e_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    out = p.stdout.rstrip('\n').split('\n')
    fails = [l for l in out if l.startswith('FAIL ')]
    if sab('s1'): fails.append('FAIL PLANTED: an undeclared FAIL line')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202f_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    want = {d[1]: d[2] for d in decl if d[0] == 'FAIL'}
    last = [d[1] for d in decl if d[0] == 'LAST']
    und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
    noreason = [w for w, r in want.items() if not r.strip()]
    print('   predfold1202e_model.py rc %d; last line: %s' % (p.returncode, out[-1]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:200])
    for s in stale: print('   NOT SEEN: %s' % s[:200])
    ok = not und and not stale and not noreason and last == [out[-1]] and (p.returncode != 0) == bool(fails)
    check('SUCC1202F', ok, '%d FAIL lines, all declared by their text (last: %s)' % (len(fails), out[-1]) if ok else '%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1]))

# ---------- CENSUS1202F ----------
def census_one(name, text):
    rows, cls = [], {'operator-kept': 0, 'operator-UNLISTED': 0, 'code-elision-or-named': 0, 'his-words': 0, 'prose': 0}
    spans = code_spans(text)
    inspan = 0
    for ln, sp in spans:
        prog = program_text(sp)
        for mm in re.finditer(r'(?<!\.)\.\.\.(?!\.)', sp):
            inspan += 1
            a = mm.start()
            if prog[a:a + 3] != '...':
                rows.append((name, ln, 'code-rx-or-string', sp)); cls['code-elision-or-named'] += 1; continue
            if any(OPSHAPE.match(prog, j) and j < a < OPSHAPE.match(prog, j).end() for j in range(max(0, a - 30), a)):
                if (name, sp) in KEEP: cls['operator-kept'] += 1; rows.append((name, ln, 'operator-kept: ' + KEEP[(name, sp)], sp))
                else: cls['operator-UNLISTED'] += 1; rows.append((name, ln, 'operator-UNLISTED', sp))
            else:
                cls['code-elision-or-named'] += 1; rows.append((name, ln, 'code-elision-or-named', sp))
    # outside code spans: strip spans line by line (wrapped spans approximated by the backtick split)
    for i, ln in enumerate(text.split('\n'), 1):
        bare = re.sub(r'`[^`]*`', '', ln)
        if bare.count('`') % 2: bare = bare.split('`')[0]
        for mm in re.finditer(r'(?<!\.)\.\.\.(?!\.)', bare):
            q = bare[:mm.start()].count('"') % 2 == 1
            c = 'his-words' if (q or 'His words' in ln or 'his words' in ln or re.search(r'^- 20\d\d-\d\d-\d\d.*"', ln)) else 'prose'
            cls[c] += 1; rows.append((name, i, c, bare[max(0, mm.start() - 40):mm.end() + 20].strip()))
    total = len(re.findall(r'(?<!\.)\.\.\.(?!\.)', text))
    dd = len(re.findall(r'(?<!\.)\.\.(?!\.)', text)); el = text.count('…')
    return rows, cls, total, dd, el
def census():
    now = dict(NOW)
    if sab('s2'): now['core'] = now['core'].replace('(`wb .. digits .. wb`', '(`wb ... digits .. wb`', 1)
    bad, lines = [], ['# predfold1202f census: `...` (exactly three dots), `..` (exactly two), `…` per file, at the cut and now;',
                      '# every remaining `...` with its class (CENSUS1202F rules, predfold1202f_model.py)']
    for n in NAMES:
        _, c0, t0, d0, e0 = census_one(n, OLD[n])
        rows, c1, t1, d1, e1 = census_one(n, now[n])
        lines.append('%s.md: `...` %d -> %d; `..` %d -> %d; `…` %d -> %d; now: %s' % (n, t0, t1, d0, d1, e0, e1, ', '.join('%s %d' % kv for kv in c1.items())))
        print('   ' + lines[-1])
        if c1['operator-UNLISTED']: bad.append('%s: %d unlisted operator `...`' % (n, c1['operator-UNLISTED']))
        lines += ['  %s.md:%d\t%s\t%s' % (a, b, c, d.replace('\n', ' ')[:140]) for a, b, c, d in rows]
    if not sab('s2'):
        open(os.path.join(HERE, 'census.out'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    check('CENSUS1202F', not bad, 'no unlisted operator `...` in the six files; every remaining one classified (census.out)' if not bad else str(bad))

# ---------- NOGOBACK1202F ----------
COND = r'(?(<h>)(?<=[0-4]x)|)'
PROGRAMS = {  # printed program -> the PCRE run
    r'/(?:(?<=a)(?<h>\d))?x/ :: (h ?: <5)': r'(?:(?<=a)(?<h>\d))?x(*SKIP)' + COND,
    r'/(?:(?<=a)(?<h>\d))?x/ & (h ?: <5)': r'(?:(?<=a)(?<h>\d))?x' + COND,
    r'/a|ab/ :: "c"': r'(?:a|ab)(*SKIP)c',
}
def translate(prog):
    """`A OP B`, one level-4 or `&` operator, A an rx literal, B a condition or a string: the PCRE it means."""
    m = re.fullmatch(r'/(.*)/ (::|&|\.\.) (.*)', prog)
    if not m: return None
    a, op, b = m.groups()
    rb = COND if b == '(h ?: <5)' else (re.escape(b[1:-1]) if re.fullmatch(r'"[^"]*"', b) else None)
    if rb is None: return None
    return '(?:%s)%s%s' % (a, '(*SKIP)' if op == '::' else '', rb) if '|' in a else '%s%s%s' % (a, '(*SKIP)' if op == '::' else '', rb)
def answers(pcre, line):
    rx = P.Pcre(pcre); out = []
    w = re.search(r'WHOLE (.*?) / SEARCHED', line).group(1)
    for s, v in re.findall(r'`([^`]*)` (HOLDS|FAILS)', w):
        out.append(('WHOLE', s, v, 'HOLDS' if rx.whole(s) else 'FAILS'))
    m = re.search(r'SEARCHED `([^`]*)` (FAILS|`([^`]*)`@(\d+))', line)
    r = rx.search(m.group(1)); got = 'FAILS' if r is None else '`%s`@%d' % (m.group(1)[r[0]:r[1]], r[0])
    out.append(('SEARCHED', m.group(1), m.group(2), got))
    m = re.search(r'FIND-ALL `([^`]*)` \[(.*?)\] \(`', line)
    got = ', '.join('`%s`@%d' % (m.group(1)[i:j], i) for i, j, _ in rx.findall(m.group(1)))
    out.append(('FIND-ALL', m.group(1), m.group(2), got))
    return out
def ngb_lines(core):
    return [l for l in piece(core, NGB).split('\n') if 'WHOLE ' in l and 'SEARCHED' in l and 'FIND-ALL' in l]
def nogoback():
    core = NOW['core']
    if sab('s3'): core = core.replace('SEARCHED `a7x x` `x`@4', 'SEARCHED `a7x x` `x`@2', 1)
    bad, n = [], 0
    ls = ngb_lines(core)
    if len(ls) != 3: bad.append('%d answer lines, 3 expected' % len(ls))
    for l in ls:
        prog = re.search(r'\(`([^`]*)`\)\s*$', l).group(1)
        if prog not in PROGRAMS: bad.append('program not declared: ' + prog); continue
        if translate(prog) != PROGRAMS[prog]: bad.append('translation %r != run %r' % (translate(prog), PROGRAMS[prog]))
        for mode, s, want, got in answers(PROGRAMS[prog], l):
            n += 1
            if want != got: bad.append('%s %s on %r: printed %s, libpcre2 %s' % (prog, mode, s, want, got))
    check('NOGOBACK1202F', not bad, '3 printed lines, %d answers re-run through libpcre2 %s, programs equal to the run' % (n, P.version()) if not bad else str(bad))

# ---------- CITES1202F ----------
def cites():
    det = {'core': NOW['core_details'], 'lib': NOW['library_details'], 'parked': NOW['parked_details']}
    if sab('s4'): det['core'] = det['core'].replace('(record: "%s")' % TS, '(record: "x")', 1)
    bad, n = [], 0
    for t in (TN, TS):
        words = his(t)
        tags = re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split() + [NGB]
        for tag in tags:
            e = entry(det[tag.split('/')[0]], tag)
            item = [l for l in field(e or '', 'rulings').split('\n') if '(record: "%s")' % t in l]
            if not item: bad.append('not at %s: %s' % (tag, t[:45])); continue
            if '"%s"' % words not in item[0]: bad.append('words not verbatim at %s' % tag); continue
            n += 1
    check('CITES1202F', not bad, '2 RULING entries cited with his words verbatim at all %d tags (their record tags + %s)' % (n, NGB) if not bad else str(bad))

# ---------- ATOMIC1202F ----------
def atomic():
    docs = dict(NOW)
    if sab('s5'): docs['parked_details'] = docs['parked_details'].replace(" [the manager's equation, corrected 2026-12-02: `::` is never atomic, core/patterns/no-go-back]", '', 1)
    bad, n = [], 0
    for nm, t in docs.items():
        for i, l in enumerate(t.split('\n'), 1):
            if '(?>A)B' in l:
                n += 1
                if "manager's equation" not in l or 'corrected 2026-12-02' not in l: bad.append('%s.md:%d' % (nm, i))
    for nm in ('core', 'library', 'parked'):
        for l in docs[nm].split('\n'):
            if '::' in l and re.search(r'`::`[^.;]*\b(is|means) (an )?atomic\b', l): bad.append('base equates :: with atomic: ' + l[:80])
    check('ATOMIC1202F', not bad, "%d `(?>A)B` lines, each marked the manager's equation, corrected; no base line equates `::` with atomic" % n if not bad else str(bad))

# ---------- R1..R3 ----------
def base_progs(text):
    for ln, sp in code_spans(text): yield ln, sp, program_text(sp)
def r1():
    core = NOW['core']
    if sab('s6'): core = core.replace("`..` the sequence (`...` a\n  compile error; no spacing rule)", "`...` the sequence (`..` a\n  compile error)", 1)
    bad = []
    for nm in ('core', 'library', 'parked'):
        t = core if nm == 'core' else NOW[nm]
        for ln, sp, pg in base_progs(t):
            if OPSHAPE.search(pg) and (nm, sp) not in KEEP: bad.append('%s.md:%d %s' % (nm, ln, sp[:60]))
    seq = norm(piece(core, 'core/patterns/sequence')); err = norm(piece(core, 'core/diagnostics/errors'))
    summ = norm(piece(core, 'core/spellings/syntax-summary'))
    if 'Three or more dots (`...`) are a compile error naming `..`' not in seq: bad.append('sequence piece')
    if 'three or more dots, `...` (it names `..`)' not in err: bad.append('errors index')
    if '`..` the sequence (`...` a compile error; no spacing rule)' not in summ: bad.append('syntax summary')
    check('R1_1202F', not bad, 'SUPPORTED as a rule: no operator `...` in a base file; stated in the sequence piece, the errors index, the summary' if not bad else str(bad))
def r2():
    core = NOW['core']
    if sab('s7'): core = core.replace('(`/a|ab/ :: "c"`)', '(`/a|ab/ ::: "c"`)', 1)
    bad = []
    for nm in ('core', 'library', 'parked'):
        t = core if nm == 'core' else NOW[nm]
        for ln, sp, pg in base_progs(t):
            if ':::' in pg: bad.append('%s.md:%d %s' % (nm, ln, sp[:60]))
    if 'A run of three or more colons is reserved, a compile error, for a stronger verb' not in norm(piece(core, NGB)): bad.append('piece')
    if 'three or more colons (reserved for a stronger verb)' not in norm(piece(core, 'core/diagnostics/errors')): bad.append('errors index')
    check('R2_1202F', not bad, 'SUPPORTED as consistent: no 3+ colon run in program text; stated in the piece and the errors index' if not bad else str(bad))
NAMED_OK = {'::', 'A :: B', 'A :: B .. C', 'A :: B & C', '(A :: B) & C'}
def r3():
    core = NOW['core']
    if sab('s8'): core = core.replace('(`wb .. digits .. wb`', '(`wb :: digits .. wb`', 1)
    bad, progs, named = [], 0, 0
    ngb = piece(core, NGB)
    printed = {re.search(r'\(`([^`]*)`\)\s*$', l).group(1) for l in ngb_lines(core)}
    for nm in ('core', 'library', 'parked'):
        t = core if nm == 'core' else NOW[nm]
        for ln, sp, pg in base_progs(t):
            if '::' not in pg: continue
            if sp in NAMED_OK: named += 1; continue
            if sp in printed and sp in PROGRAMS:
                # level 4: `A :: B` with B ONE operand (no `&`, `|`, `..` beside it at the top level)
                if translate(sp) == PROGRAMS[sp]: progs += 1; continue
            bad.append('%s.md:%d %s' % (nm, ln, sp[:60]))
    row = [l for l in piece(core, 'core/operators/precedence').split('\n') if l.startswith('| 4 |')]
    if not row or '`::`' not in row[0]: bad.append('precedence level 4 lacks `::`')
    check('R3_1202F', not bad, 'SUPPORTED: %d printed programs hold `::`, each read at level 4 as run; %d spans name the mark; no other program holds it' % (progs, named) if not bad else str(bad))

# ---------- R4_1202F ----------
PS = ['a', 'ab', 'a|ab', 'ab|a', 'a*', 'a*?', '(?:a|b)+', 'b?', 'a(?=b)|ab']
QS = ['c', 'b', '', 'bc', '(?=c)', 'c?', '(?:b|c)']
def r4():
    diff, total, wit = 0, 0, None
    subs = [''.join(s) for k in range(5) for s in itertools.product('abc', repeat=k)]
    for p, q in itertools.product(PS, QS):
        a, b = P.Pcre('(?:%s)(?:%s)' % (p, q)), P.Pcre('(?:%s)(*SKIP)(?:%s)' % (p, q))
        for s in subs:
            total += 1
            if a.whole(s) != b.whole(s):
                diff += 1
                if wit is None: wit = (p, q, s)
    his_a, his_b = P.Pcre(PROGRAMS[r'/(?:(?<=a)(?<h>\d))?x/ & (h ?: <5)']), P.Pcre(PROGRAMS[r'/(?:(?<=a)(?<h>\d))?x/ :: (h ?: <5)'])
    his_diff = sum(his_a.whole(''.join(s)) != his_b.whole(''.join(s)) for k in range(5) for s in itertools.product('0123456789xa ', repeat=k) if k < 4)
    w = P.Pcre('(?:a|ab)c').whole('abc') and not P.Pcre('(?:a|ab)(*SKIP)c').whole('abc')
    verdict = 'NOT SUPPORTED' if diff else 'SUPPORTED'
    if sab('s9'): verdict = 'SUPPORTED' if diff else 'NOT SUPPORTED'
    rd = field(entry(NOW['core_details'], NGB), 'readings')
    item = [l for l in rd.split('\n') if 'no-go-back never changes a WHOLE answer' in l]
    pc = norm(piece(NOW['core'], NGB))
    bad = []
    if not item or ('— %s' % verdict) not in item[0]: bad.append('details reading not marked %s' % verdict)
    if verdict == 'NOT SUPPORTED' and 'It changes a WHOLE answer too' not in pc: bad.append('piece lacks the WHOLE bullet')
    if not w: bad.append('witness `/a|ab/ :: "c"` on `abc` does not differ')
    if his_diff: bad.append('his example WHOLE differs on %d subjects' % his_diff)
    print('   pool: %d P x %d Q x %d subjects = %d WHOLE answers, %d differ (first: P=%r Q=%r on %r); his example: 0 of the pool to length 3 differ' % (len(PS), len(QS), len(subs), total, diff, *(wit or ('', '', ''))))
    check('R4_1202F', not bad, 'the reading %s by the run (%d of %d WHOLE answers differ); the documents record it; his example unchanged' % (verdict, diff, total) if not bad else str(bad))

# ---------- R5_1202F ----------
def answer_lines(t): return [l for l in t.split('\n') if 'WHOLE ' in l and ('SEARCHED' in l or 'modes:' in l)] + [l for l in t.split('\n') if ': modes:' in l and 'WHOLE ' not in l]
def r5():
    bad, changed = [], 0
    for n in NAMES:
        a = G(CUT, DP + n + '.md').split('\n'); b = G(RESPELL, DP + n + '.md').split('\n')
        if len(a) != len(b): bad.append('%s: line count moved' % n); continue
        for x, y in zip(a, b):
            if x == y: continue
            changed += 1
            if re.sub(r'\.{2,3}|\u2026', '', x) != re.sub(r'\.{2,3}|\u2026', '', y) or len(re.findall(r'(?<!\.)\.\.\.(?!\.)', y)) >= len(re.findall(r'(?<!\.)\.\.\.(?!\.)', x)):
                bad.append('%s: a line moved beyond the mark: %s' % (n, y[:80]))
    core = NOW['core']
    if sab('s10'): core = core.replace('FIND-ALL `12 x34 56` [`12`@0, `56`@7]', 'FIND-ALL `12 x34 56` [`12`@0]', 1)
    new3 = set(ngb_lines(core))
    for n in ('core', 'library', 'parked'):
        old = {l.replace('...', '..') for l in answer_lines(OLD[n])}
        now = answer_lines(core if n == 'core' else NOW[n])
        extra = [l for l in now if l.replace('...', '..') not in old and l not in new3 and not l.startswith('- It changes a WHOLE')]
        if extra: bad.append('%s: %d answer lines not at the cut: %s' % (n, len(extra), extra[0][:80]))
    check('R5_1202F', not bad, 'SUPPORTED: %d lines changed by the respell commit, each by the mark only; every base answer line now was one at the cut (`...` -> `..`) but the three new ones' % changed if not bad else str(bad))

# ---------- HELD1202F ----------
HELD = ('bare-label-pattern', 'pcrec-first-level', 'namespace-construction', 'tuple-parts', 'zero-bound-alone', 'restriction-limit-spelling', 'explicit default is written inside a computed value', '(*COMMIT)', '(*PRUNE)')
def held():
    base = {n: NOW[n] for n in ('core', 'library', 'parked')}
    if sab('s11'): base['core'] = base['core'] + '\nbare-label-pattern\n'
    moved = []
    for h in HELD:
        a = sum(OLD[n].count(h) for n in base); b = sum(t.count(h) for t in base.values())
        if h in ('(*COMMIT)', '(*PRUNE)'):
            if not all(re.search(r'parked|refused', t[m.start():m.start() + 160]) for t in base.values() for m in re.finditer(re.escape(h), t)): moved.append(h + ' not parked')
        elif a != b: moved.append((h, a, b))
    check('HELD1202F', not moved, 'NOT RULED phrases unchanged in the base files; `(*COMMIT)`, `(*PRUNE)` only parked or refused' if not moved else str(moved))

# ---------- LINT1202F ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s12'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT1202F', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC1202F', succ), ('CENSUS1202F', census), ('NOGOBACK1202F', nogoback), ('CITES1202F', cites), ('ATOMIC1202F', atomic),
                ('R1_1202F', r1), ('R2_1202F', r2), ('R3_1202F', r3), ('R4_1202F', r4), ('R5_1202F', r5), ('HELD1202F', held), ('LINT1202F', lint)):
    print('== ' + name); f()
failed = [n for n, ok in RESULTS if not ok]
print('predfold1202f_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
