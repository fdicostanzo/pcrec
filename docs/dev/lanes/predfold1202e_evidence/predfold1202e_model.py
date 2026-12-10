#!/usr/bin/env python3
r"""predfold1202e_model.py -- lane predfold1202e's evidence, the NEW CHAIN HEAD (successor of predfix149_model.py).

Cut dc2a49d03 (lane/pred-rev28). Premise (verified at the cut): pred_doc_lint "failed 0"; predfix149_model
"11 checks, 2 failed (SUCC149, CITES149)", CITES149 listing exactly the three record entries after it (MANAGER
predfix149 merged; OWNER DISCUSSION domain-context / no-go-back; OWNER RULING domain-context (b)).

The domain under domain-context (b): the values h holds at the end of the pattern in a match with ANY surrounding
text: libpcre2 (../predfix148_evidence/runs148.py's callout model, the end callout always rejecting) SEARCHED over every
subject of the pool (every string to length 4 on `0-9`, `x`, `a`, space), so every start and every path is tried and a
lookbehind sees the text before the start. The (a) domain (the stretch alone) is runs148's WHOLE-only domain.

Checks (one sabotage plant per check, PREDFOLD1202E_SABOTAGE=sN):
  SUCC1202E     predfix149_model.py re-run: every FAIL line declared, by its own text, in predfold1202e_succ_decl.tsv
                (with its reason); none declared but not seen; its last line as declared.   plant s1: an undeclared FAIL
  RULED1202E    the ruled clause in optional-general's domain bullet and the pointer in optional-entry's; his words
                verbatim in both details entries' rulings.          plant s2 (document): the clause's "any surrounding text" dropped
  PROGRAM1202E  each printed line below PARSED from core.md, its program compared with the one run (declared in RAN),
                run under the (b) domain and its answers compared; the (a) domain gives the record's (a) answers and
                differs (the ruling decides something).             plant s3 (document): the printed `(?<=a)` made `(?<=b)`
  READING1202E  the manager's reading: on `/\b(?:(?<=a)(?<h>\d))?x\b/` the (b) domain is empty (and the (a) one), the
                entry never holds in any mode, the line carries `pcrec.test.never` and is marked the manager's reading;
                the base bullet marks it so too.                     plant s4 (document): "The manager's reading" dropped
  HISTORY1202E  parked/ideas/atomic's details history: his words verbatim, the no-go-back run table re-run (four
                spellings x three modes) and equal to the printed table; nothing ruled there.  plant s5 (document): one
                table value altered
  CITES1202E    every record entry from "2026-12-02 MANAGER — predfix149 merged" through "...OWNER RULING — domain-context" (R-1) named in the
                details entry of EACH of its tags, with its class (MANAGER / DISCUSSION / the RULING's words); the MANAGER
                correction's `export("rx")` at both tags.            plant s6 (document): one citation dropped
  ANSWERS1202E  answer lines of core.md, library.md, parked.md at the cut and now: every earlier line unchanged; exactly
                the two new lines added.                             plant s7 (document): one earlier answer altered
  HELD1202E     the NOT RULED slugs counted in the base files at the cut and now: unchanged; no-go-back nowhere in a base
                file; the atomic piece's meaning lines unchanged.    plant s8 (document): a held slug written in
  LINT1202E     pred_doc_lint ends "failed 0".                       plant s9: a lint verdict line replaced
Verdict: the last line `predfold1202e_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import difflib, itertools, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'predfix148_evidence'))
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import runs148 as K  # noqa: E402
import pcre2h as P  # noqa: E402
CUT = 'dc2a49d03'
SAB = set(os.environ.get('PREDFOLD1202E_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (CUT, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
CORE, LIB, PARK, CD, LD, PD = (R(DP + f) for f in ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md'))
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
OG, OE = 'core/conditions/form/optional-general', 'core/conditions/form/optional-entry'
MT = '2026-12-02 MANAGER — predfix149 merged; a reading of mine corrected'
DT = '2026-12-02 OWNER DISCUSSION — domain-context: a "don\'t go back" operator (the parked verb idea returns)'
RT = '2026-12-02 OWNER RULING — domain-context: (b), the domain over any surrounding text'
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
HIS_RULING = '"domain-context: b. yes its right, but its tricky."'
HIS_DISC = re.search(r'His words, verbatim: (".*?\(h \?: <5\)")\. Class:', norm(recblock(DT))).group(1)

# ---------- the (b) domain: any surrounding text ----------
POOL = '0123456789xa '
def domain_b(pat, name='h', n=4):
    seen = set()
    def t(L):
        if L[name] is not None: seen.add(L[name])
        return False
    rx = K.prog(pat, test=t, names=(name,))
    for k in range(n + 1):
        for s in itertools.product(POOL, repeat=k): rx.search(''.join(s))
    return sorted(seen)
def domain_a(pat): return K.domain(pat, alpha=POOL, n=4)

# ---------- SUCC1202E ----------
def succ():
    m = os.path.join(LANES, 'predfix149_evidence', 'predfix149_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    out = p.stdout.rstrip('\n').split('\n')
    fails = [l for l in out if l.startswith('FAIL ')]
    if sab('s1'): fails.append('FAIL PLANTED: an undeclared FAIL line')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202e_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    want = {d[1]: d[2] for d in decl if d[0] == 'FAIL'}
    last = [d[1] for d in decl if d[0] == 'LAST']
    und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
    noreason = [w for w, r in want.items() if not r.strip()]
    print('   predfix149_model.py rc %d; last line: %s' % (p.returncode, out[-1]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:200])
    for s in stale: print('   NOT SEEN: %s' % s[:200])
    ok = not und and not stale and not noreason and last == [out[-1]] and (p.returncode != 0) == bool(fails)
    reds = out[-1].split('(')[-1].rstrip(')') if '(' in out[-1] else 'none'
    check('SUCC1202E', ok, '%d FAIL lines, all declared by their text (its reds: %s)' % (len(fails), reds) if ok else '%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1]))

# ---------- RULED1202E ----------
CLAUSE = ('Ruled (domain-context): a match with any surrounding text, never the stretch alone, so a lookaround reaching outside '
          'the stretch may see text there; one domain for every mode, decided once at compile time (the line "A lookbehind outside the stretch").')
POINTER = 'not its group read alone (which pattern, with what text around: core/conditions/form/optional-general)'
def ruled():
    core = CORE
    if sab('s2'): core = core.replace('Ruled (domain-context): a match with any surrounding text,', 'Ruled (domain-context): a match,', 1)
    bad = []
    if norm(CLAUSE) not in norm(piece(core, OG)): bad.append('clause at optional-general')
    if norm(POINTER) not in norm(piece(core, OE)): bad.append('pointer at optional-entry')
    for tag in (OG, OE):
        r = field(entry(CD, tag), 'rulings')
        if not any(HIS_RULING in l and RT in l and '(a), the stretch alone, rejected' in l for l in r.split('\n')): bad.append('his words at ' + tag)
    if '- (a) the domain over the stretch alone' not in field(entry(CD, OG), 'rejected'): bad.append('(a) under rejected')
    check('RULED1202E', not bad, 'the clause in the domain bullet, the pointer in optional-entry, his words at both tags, (a) rejected' if not bad else str(bad))

# ---------- PROGRAM1202E ----------
RAN = {  # each printed line's program as this model runs it, spelled as printed
    'A lookbehind outside the stretch': r'/(?:(?<=a)(?<h>\d))?x/ & (h ?: <5)',
    'No text lets the label be set': r'/\b(?:(?<=a)(?<h>\d))?x\b/ & (h ?: <5)',
}
RECORD_B = 'WHOLE `x` HOLDS / SEARCHED `a7x x` `x`@2 / FIND-ALL `a3x a7x x` [`3x`@1, `x`@6, `x`@8]'
RECORD_A = 'WHOLE `x` FAILS / SEARCHED `a7x x` FAILS / FIND-ALL `a3x a7x x` [`3x`@1]'
ENT = re.compile(r'^\(h \?: <(\d+)\)$')
def run_line(line, dom_fn=domain_b):
    ans = line.split(' (`')[0]
    prog = re.search(r' \(`([^`]*)`', line).group(1)
    toks = prog.split(' & ')
    assert len(toks) == 2 and toks[0].startswith('/') and toks[0].endswith('/'), prog
    pat = toks[0][1:-1]; m = ENT.match(toks[1]); assert m, toks[1]
    d = dom_fn(pat)
    rx = K.prog(pat, test=K.opt(K.num(int.__lt__, int(m.group(1))), d))
    whole = re.findall(r'`([^`]*)` (?:HOLDS|FAILS)', ans.split(' / SEARCHED')[0])
    srch = re.search(r'SEARCHED `([^`]*)`', ans).group(1); fa = re.search(r'FIND-ALL `([^`]*)`', ans).group(1)
    return prog, pat, d, ans, K.modes(rx, whole, srch, fa)
def lines_of(core, tag):
    return {t: [l for l in piece(core, tag).split('\n') if l.startswith(t + ': ')] for t in RAN}
def programs():
    core = CORE
    if sab('s3'): core = core.replace('(`/(?:(?<=a)(?<h>\\d))?x/ & (h ?: <5)`', '(`/(?:(?<=b)(?<h>\\d))?x/ & (h ?: <5)`', 1)
    bad = []
    ls = lines_of(core, OG)
    t = 'A lookbehind outside the stretch'
    if len(ls[t]) != 1: bad.append('no line ' + t)
    else:
        prog, pat, d, ans, got = run_line(ls[t][0][len(t) + 2:])
        same_p, same_a = prog == RAN[t], got == ans
        print('   %-34s program %s; (b) domain %s; answers %s' % (t, 'as run' if same_p else 'DIFFERS from the run (%s)' % prog, ''.join(d), 'reproduced' if same_a else 'DIFFER: ' + got))
        if not same_p: bad.append('program: ' + t)
        if not same_a: bad.append('answers: ' + t)
        # the record's own three modes, (b) and (a)
        rec_b = K.modes(K.prog(pat, test=K.opt(K.LT5, d)), ['x'], 'a7x x', 'a3x a7x x')
        da = domain_a(pat)
        rec_a = K.modes(K.prog(pat, test=K.opt(K.LT5, da)), ['x'], 'a7x x', 'a3x a7x x')
        print('   the record\'s modes: (b) %s' % rec_b); print('   ALT (a) the stretch alone, domain %s: %s' % (da or '{}', rec_a))
        if rec_b != RECORD_B: bad.append('record (b) answers not reproduced')
        if rec_a != RECORD_A: bad.append('record (a) answers not reproduced')
        if rec_a == rec_b: bad.append('(a) and (b) do not part')
    check('PROGRAM1202E', not bad, 'the printed program equals the one run; (b) answers reproduced (the record\'s: %s); (a) parts from it' % RECORD_B if not bad else str(bad))

# ---------- READING1202E ----------
def reading():
    core = CORE
    if sab('s4'): core = core.replace('The manager\'s reading: where no surrounding text', 'Where no surrounding text', 1)
    bad = []
    og = piece(core, OG)
    if norm('The manager\'s reading: where no surrounding text lets a match set the label, the domain is empty and the entry never holds (the line "No text lets the label be set").') not in norm(og): bad.append('base bullet not marked the manager\'s reading')
    t = 'No text lets the label be set'
    ls = [l for l in og.split('\n') if l.startswith(t + ': ')]
    if len(ls) != 1: bad.append('no line')
    else:
        line = ls[0][len(t) + 2:]
        prog, pat, d, ans, got = run_line(line)
        da = domain_a(pat)
        print('   %s: program %s; (b) domain %s, (a) domain %s; answers %s' % (t, 'as run' if prog == RAN[t] else 'DIFFERS', d or '{}', da or '{}', 'reproduced' if got == ans else 'DIFFER: ' + got))
        if prog != RAN[t]: bad.append('program')
        if got != ans: bad.append('answers')
        if d or da: bad.append('domain not empty')
        if 'HOLDS' in ans or '`@' in ans: bad.append('the entry holds somewhere')
        if 'pcrec.test.never' not in line or 'the manager\'s reading' not in line: bad.append('line marks')
        # the entry never holds over the whole pool either (every subject, searched)
        rx = K.prog(pat, test=K.opt(K.LT5, d))
        hits = [s for k in range(5) for s in (''.join(x) for x in itertools.product(POOL, repeat=k)) if rx.search(s) is not None]
        print('   over the pool (%d subjects searched): the entry holds on %d' % (sum(len(POOL) ** k for k in range(5)), len(hits)))
        if hits: bad.append('holds on %r' % hits[:3])
    check('READING1202E', not bad, 'the domain empty under (b) as under (a); never holds over the pool; the line and bullet marked the manager\'s reading, `pcrec.test.never`' if not bad else str(bad))

# ---------- HISTORY1202E ----------
T = '(?(<h>)(?<=[0-4]x)|)'
NGB = (('as written', r'(?:(?<=a)(?<h>\d))?x' + T), ('possessive `?+`', r'(?:(?<=a)(?<h>\d))?+x' + T),
       ('`(*SKIP)` after `x`', r'(?:(?<=a)(?<h>\d))?x(*SKIP)' + T), ('`(*COMMIT)` after `x`', r'(?:(?<=a)(?<h>\d))?x(*COMMIT)' + T))
def ngb_row(pat):
    rx = P.Pcre(pat); s = rx.search('a7x x'); f = rx.findall('a3x a7x x')
    return 'WHOLE `x` %s / SEARCHED %s / FIND-ALL [%s]' % ('HOLDS' if rx.whole('x') else 'FAILS', 'FAILS' if s is None else '`%s`@%d' % ('a7x x'[s[0]:s[1]], s[0]),
                                                         ', '.join('`%s`@%d' % ('a3x a7x x'[i:j], i) for i, j, _ in f))
def history():
    pd = PD
    if sab('s5'): pd = pd.replace('  - `(*SKIP)` after `x`: WHOLE `x` HOLDS / SEARCHED `x`@4', '  - `(*SKIP)` after `x`: WHOLE `x` HOLDS / SEARCHED `x`@2', 1)
    e = entry(pd, 'parked/ideas/atomic'); h = field(e, 'history'); bad = []
    k = h.find('(lane predfold1202e; record "%s")' % DT)
    if k < 0: bad.append('no history item'); seg = ''
    else: seg = h[k:]
    if HIS_DISC not in seg: bad.append('his words not verbatim')
    if 'THE IDEA HAS RETURNED, a question to come (no-go-back; nothing ruled, no meaning changed)' not in seg: bad.append('returned/question line')
    for nm, pat in NGB:
        got = ngb_row(pat)
        m = re.search(r'^  - ' + re.escape(nm) + r': (WHOLE .*?\])', seg, re.M)
        printed = m.group(1) if m else None
        print('   %-22s run: %s%s' % (nm, got, '' if printed == got else '  PRINTED: %s' % printed))
        if printed != got: bad.append('table row: ' + nm)
    if '(class: DISCUSSION)' not in field(e, 'rulings'): bad.append('rulings item class')
    check('HISTORY1202E', not bad, 'his words verbatim; the four-row no-go-back table re-run and equal to the printed one; DISCUSSION, nothing ruled' if not bad else str(bad))

# ---------- CITES1202E ----------
START = '### ' + MT
def cites():
    bad = []; n = 0
    det = {'core': CD, 'lib': LD, 'parked': PD}
    if sab('s6'): det['core'] = det['core'].replace('(record: "%s")' % MT, '(record: "x")', 1)
    blocks = re.split(r'\n(?=### )', REC[REC.index(START):])
    blocks = blocks[:next(i for i, b in enumerate(blocks) if b.startswith('### ' + RT)) + 1]  # R-1: the range ENDS at the domain-context ruling
    for b in blocks:
        t = b.split('\n', 1)[0][4:].strip(); tags = re.search(r'^tags: (.*)$', b, re.M).group(1).split()
        for tag in tags:
            e = entry(det[tag.split('/')[0]], tag)
            r = field(e or '', 'rulings')
            item = [l for l in r.split('\n') if '(record: "%s")' % t in l]
            if not item: bad.append('not at %s: %s' % (tag, t[:40])); continue
            n += 1
            if t == MT and not ('(class: MANAGER, no owner words)' in item[0] and '`export("rx")`' in item[0] and 'WITHDRAWN as written' in item[0]): bad.append('MANAGER correction at ' + tag)
            if t == DT and not ('(class: DISCUSSION)' in item[0] and HIS_DISC in item[0]): bad.append('DISCUSSION at ' + tag)
            if t == RT and HIS_RULING not in item[0]: bad.append('RULING words at ' + tag)
    if 'WITHDRAWN as written by the manager (record "%s")' % MT not in field(entry(LD, 'lib/builtin/export'), 'readings'): bad.append('export reading not marked')
    print('   record entries in the range: %d; tag citations found: %d' % (len(blocks), n))
    check('CITES1202E', not bad, '%d entries cited at all %d tags with their classes; the correction at lib/builtin/export\'s reading' % (len(blocks), n) if not bad else str(bad))

# ---------- ANSWERS1202E ----------
def answer_lines(t): return [l for l in t.split('\n') if ('WHOLE ' in l or l.startswith('modes:') or ': modes:' in l) and not l.startswith('modes: n/a')]
def answers():
    bad = []; added = []
    for f in ('core.md', 'library.md', 'parked.md'):
        a, b = answer_lines(G(DP + f)), answer_lines(R(DP + f))
        if sab('s7') and f == 'core.md': i = next(k for k, l in enumerate(b) if ' HOLDS' in l.split(' (`')[0]); b = b[:i] + [b[i].replace(' HOLDS', ' FAILS', 1)] + b[i + 1:]
        d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        if any(l.startswith('-') for l in d): bad.append('%s: an earlier answer line moved' % f)
        added += [l[1:] for l in d if l.startswith('+')]
        print('   %s: %d answer lines at %s, %d now, %d diff lines' % (f, len(a), CUT, len(b), len(d)))
    if sorted(l.split(':')[0] for l in added) != sorted(RAN): bad.append('added: %s' % [l[:40] for l in added])
    check('ANSWERS1202E', not bad, 'every earlier answer line unchanged; exactly the two new lines added' if not bad else str(bad))

# ---------- HELD1202E ----------
HELD = ['no-go-back', 'bare-label-pattern', 'pcrec-first-level', 'namespace-construction', 'sequence-mark', 'tuple-parts',
        'zero-bound-alone', 'restriction-limit-spelling', 'explicit default is written inside a computed value', ':::']
def held():
    bad = []
    now = CORE + LIB + PARK
    if sab('s8'): now += '\nno-go-back'
    was = G(DP + 'core.md') + G(DP + 'library.md') + G(DP + 'parked.md')
    moved = [(h, was.count(h), now.count(h)) for h in HELD if was.count(h) != now.count(h)]
    print('   held phrases in the base files at %s -> now: %s' % (CUT, ', '.join('%s %d' % (h, now.count(h)) for h in HELD)))
    if moved: bad.append('moved: %s' % moved)
    # the atomic pieces: only the one added line in the parked piece; core/patterns/atomic untouched
    pa_was, pa_now = piece(G(DP + 'parked.md'), 'parked/ideas/atomic').split('\n'), piece(PARK, 'parked/ideas/atomic').split('\n')
    extra = [l for l in pa_now if l not in pa_was]
    if [l for l in pa_was if l not in pa_now] or len(extra) != 1 or not extra[0].startswith('It has returned with domain-context'): bad.append('parked/ideas/atomic moved: %s' % extra)
    if piece(G(DP + 'core.md'), 'core/patterns/atomic') != piece(CORE, 'core/patterns/atomic'): bad.append('core/patterns/atomic moved')
    check('HELD1202E', not bad, '%d NOT RULED phrases unchanged in the base files; the atomic pieces keep their meaning (one pointer line added to the parked one)' % len(HELD) if not bad else str(bad))

# ---------- LINT1202E ----------
def lint():
    p = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'scripts', 'pred_doc_lint.py'), '--root', ROOT], capture_output=True, text=True, timeout=300)
    last = p.stdout.strip().split('\n')[-1]
    if sab('s9'): last = 'pred_doc_lint: checks passed 1, failed 1'
    print('   ' + last)
    check('LINT1202E', last.endswith('failed 0'), last)

print('== SUCC1202E: predfix149_model.py re-run'); succ()
print('== RULED1202E: domain-context (b) folded'); ruled()
print('== PROGRAM1202E: the printed line run under (b)'); programs()
print('== READING1202E: the manager\'s reading, an empty domain'); reading()
print('== HISTORY1202E: the no-go-back discussion in parked/ideas/atomic'); history()
print('== CITES1202E: the record entries cited'); cites()
print('== ANSWERS1202E: no earlier answer moved'); answers()
print('== HELD1202E: the unruled items held'); held()
print('== LINT1202E: pred_doc_lint'); lint()
nf = [n for n, ok in RESULTS if not ok]
print('predfold1202e_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
