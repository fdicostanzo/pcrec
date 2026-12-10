#!/usr/bin/env python3
"""predfold1202c_model.py -- lane predfold1202c's evidence, the NEW CHAIN HEAD (successor of predfix142_model.py).

Checks (one sabotage plant per check, PREDFOLD1202C_SABOTAGE=sN):
  SUCC1202C    predfix142_model.py re-run: its output equals its committed .out, or every differing line is DECLARED,
               by its own text, in predfold1202c_succ_decl.tsv (reason given; none `traceback` / `not as declared`;
               none declared but not seen).                              plant s1: an undeclared differing line
  DOMAIN1202C  absent-domain (a), the manager's direct fold re-greened: the ruled domain sentence present in
               core/conditions/form/optional-entry, the reading's sentence gone; the record entry present with his words
               verbatim; a rulings item citing it, with the extractor's words, at EACH tag of the entry; predfix142's
               extractor adds 0 items. Manager reading (R1): the domain of `(?<a>\\d\\d)?` computed through libpcre2 is
               the texts `00`..`99`, the number-domain sentences stand, and the printed "Two digits" line (`05x`
               FAILS) is reproduced unchanged.                           plant s2: the optional-general item dropped
  MODULE1202C  math, assert, json into `pcrec` (the 2026-12-02 MANAGER entry's SETTLED item): every `module:` line of
               theirs says `pcrec.X`; no base file reaches them by `import("X")`; the home stated in library.md's
               header and core/modules/default-set; each moved piece's details history cites the entry; the committed
               census.tsv equals a re-run. Manager reading (R2): every printed answer line of core.md, library.md and
               parked.md is the same at the launch commit and now (moving them changes no answer).
                                                                         plant s3: `module: math` restored
  GENFORM1202C the GENFORM-7 parked piece: the general-form sentence, the three facts, and every UNLOCK and TRIGGER of
               the review's GENFORM-7 section (read from the review file) in parked/ideas/absent-set; not a rule in
               core.md; its details entry cites the review and the optional-general ruling. Run: ONE D-entry (present:
               in S; absent: some member of D in S) reproduces seven printed lines through libpcre2 with D = {v} (two
               defaults), D = the domain (`?:`, its `!`, the never-holding set) and D = {} (the plain entry, its `!`).
                                                                         plant s4: `?:` taken as D = {}
  BLOCKS1202C  the carried building-blocks table (./blocks/, carried by blocks_fold1202c.py) passes its checker,
               the new parked piece covered.                             plant s5: the new noblock row dropped
Verdict: the last line `predfold1202c_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import difflib, importlib.util, io, itertools, os, re, shutil, subprocess, sys, tempfile, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
BASEREV = '68a42968c'          # the launch commit: the manager's direct fold of absent-domain
SAB = set(os.environ.get('PREDFOLD1202C_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (BASEREV, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
CORE, LIB, PARK, CD, LD, PD = (R(DP + f) for f in ('core.md', 'library.md', 'parked.md', 'core_details.md', 'library_details.md', 'parked_details.md'))
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
REVIEW = 'docs/dev/reviews/2026-12-02-r142-predfold1202b.md'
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

# ---------- the libpcre2 kit (predfix142's): labels through a per-pass marker `p` ----------
def labels(ctx, names):
    p = ctx.span('p'); out = {}
    for n in names:
        sp = ctx.span(n)
        out[n] = ctx.get(n) if sp is not None and p is not None and sp[0] >= p[0] else None
    return out
def cond(pat, names, test):
    return P.Pcre('(?<p>)' + pat + '(?C"e")', {'e': lambda c: test(labels(c, names))})
def domain(pat, name, alpha, n):
    """the DOMAIN as ruled (absent-domain (a)): the values `name` holds on every path of `pat` that reaches the end,
    over every subject of length <= n on `alpha`; the end callout records and FAILS, so libpcre2 tries every path."""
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
MODES = re.compile(r'WHOLE (.*?) / SEARCHED `([^`]*)` .*? / FIND-ALL `([^`]*)` ')
def inputs(line):
    """the SUBJECTS of a printed line (its answers are recomputed, never read)."""
    m = MODES.search(line); assert m, line[:60]
    return re.findall(r'`([^`]*)` (?:HOLDS|FAILS)', m.group(1)), m.group(2), m.group(3)
def modes(rx, whole, srch, fa):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
    r = rx.search(srch); b = 'SEARCHED `%s` ' % srch + ('FAILS' if r is None else '`%s`@%d' % (srch[r[0]:r[1]], r[0]))
    c = 'FIND-ALL `%s` [' % fa + ', '.join('`%s`@%d' % (fa[i:j], i) for i, j, _ in rx.findall(fa)) + ']'
    return ' / '.join((a, b, c))
def printed_line(tag, prefix, prog):
    ls = [l for l in piece(CORE, tag).split('\n') if l.startswith(prefix) and ('(`' + prog) in l]
    return ls[0] if len(ls) == 1 else None

# ---------- SUCC1202C ----------
NONDECL = re.compile(r'traceback|not as declared', re.I)
def succ():
    m = os.path.join(LANES, 'predfix142_evidence', 'predfix142_model.py')
    p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    got = p.stdout.split('\n')
    if sab('s1'): got.insert(3, 'FAIL PLANTED: an undeclared differing line')
    want = open(os.path.join(LANES, 'predfix142_evidence', 'predfix142_model.out'), encoding='utf-8').read().split('\n')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202c_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    declared = {d[2] for d in decl if d[0] == 'DECLARED'}
    bad = [d[2][:80] for d in decl if d[0] == 'DECLARED' and NONDECL.search(d[3])]
    diff = [l[1:] for l in difflib.unified_diff(want, got, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
    und = [l for l in diff if l not in declared]
    stale = [d for d in declared if d not in diff]
    print('   declarations: %d DECLARED' % len(declared))
    print('   predfix142_model.py rc %d; last line: %s; differing lines %d (undeclared %d, declared but not seen %d)' % (p.returncode, got[-2] if len(got) > 1 else '', len(diff), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:120])
    for s in stale: print('   NOT SEEN: %s' % s[:120])
    reds = got[-2].split('(')[-1].rstrip(')') if '(' in got[-2] else 'none'
    check('SUCC1202C', not und and not bad and not stale and (p.returncode != 0) == ('failed 0' not in got[-2]),
          'byte-identical' if not diff else '%d differing, %d undeclared, %d declared but not seen (its reds: %s)' % (len(diff), len(und), len(stale), reds))

# ---------- DOMAIN1202C ----------
DOM = '2026-12-02 OWNER RULING — absent-domain: (a), the values the label really takes in the pattern'
WORDS = 'absent domain: set (a). this is part of the functionality we need to build. applying a lookaround over a pattern to get the final pattern. ultimately, thats what the intersection operation is.'
def load(path, name):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def domain_check():
    bad = []
    cd = CD
    if sab('s2'): cd = cd.replace('(record: "%s"); the domain of' % DOM, '(record: "x"); the domain of', 1)
    oe = norm(piece(CORE, 'core/conditions/form/optional-entry'))
    if norm('Ruled (absent-domain): the DOMAIN is the values the label holds in some match of the pattern, conditions excluded, not its group read alone') not in oe:
        bad.append('the ruled sentence missing')
    if "the manager's reading, put to him as absent-domain" in norm(CORE): bad.append('the reading\'s sentence left in core.md')
    blk = rec_entry(DOM)
    if blk is None or WORDS not in norm(blk): bad.append('the record entry or his words missing')
    tags = re.search(r'^tags:(.*)$', blk, re.M).group(1).split() if blk else []
    for tag in tags:
        seg = entry(cd, tag)
        if seg is None or '(record: "%s")' % DOM not in field(seg, 'rulings'): bad.append('not cited at ' + tag); continue
        item = [l for l in field(seg, 'rulings').split('\n') if '(record: "%s")' % DOM in l][0]
        if '"%s"' % WORDS not in item: bad.append('words differ at ' + tag)
    print('   record entry tags: %s; cited at %d' % (' '.join(tags), len(tags) - len([b for b in bad if b.startswith('not cited')])))
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        ext = load(os.path.join(LANES, 'predfix142_evidence', 'add_rulings.py'), 'ext142')
        words = {t: w for t, w, _ in ext.entries()}
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf): ext.main()
    finally:
        os.chdir(cwd)
    last = buf.getvalue().strip().split('\n')[-1]
    print('   predfix142 extractor: %s' % last)
    if words.get(DOM) != WORDS: bad.append('the extractor reads other words')
    if not last.startswith('add_rulings: 0 items') and not sab('s2'): bad.append('extractor: ' + last)
    # R1: the absent `\d\d` number
    dd = domain(r'(?<a>\d\d)?x', 'a', '0123456789x', 3)
    nums = [v for v in dd if canon(v)]
    print('   `(?<a>\\d\\d)?` domain: %d texts %s..%s; numbers among them: %d (%s..%s)' % (len(dd), dd[0], dd[-1], len(nums), nums[0], nums[-1]))
    if dd != ['%02d' % i for i in range(100)] or nums != [str(i) for i in range(10, 100)]: bad.append('R1 domain')
    def t(L):
        if L['a'] is not None: return num(L['a']) is not None and num(L['a']) + 5 < 16
        return any(num(v) is not None and num(v) + 5 < 16 for v in dd)
    pre, prog = 'Two digits: ', '/(?<a>\\d\\d)?x/ & (math.add($a, 5) ?: <16)'
    line = printed_line('core/conditions/form/optional-edges', pre, prog)
    got = modes(cond(r'(?<a>\d\d)?x', 'a', t), *inputs(line)) if line else None
    print('   %s%s' % (pre, got))
    if line is None or not line.startswith(pre + got + ' (`' + prog): bad.append('R1: the Two digits line')
    nd = norm(piece(CORE, 'core/values/number-domain'))
    for s in ('a read such as `0099` is not a number', 'Canonical: no leading zeros (`0` itself is one)', 'A member outside the domain is removed at compile time and yields nothing at match time'):
        if s not in nd: bad.append('number-domain sentence missing: ' + s[:30])
    check('DOMAIN1202C', not bad, 'ruled sentence in, record entry cited at its %d tags, extractor adds 0; R1: `05x` FAILS as printed' % len(tags) if not bad else str(bad))

# ---------- MODULE1202C ----------
MGR = "2026-12-02 MANAGER — predfold1202b merged; consequences of optional-general told; the lane's questions settled"
def answer_lines(t): return [l for l in t.split('\n') if ('WHOLE ' in l or l.startswith('modes:') or ': modes:' in l) and not l.startswith('modes: n/a')]
def module_check():
    bad = []
    lib = LIB.replace('module: pcrec.math\n', 'module: math\n') if sab('s3') else LIB
    mods = re.findall(r'^module: (.*)$', lib, re.M)
    mine = [m for m in mods if re.search(r'\b(math|assert|json)\b', m)]
    print('   module lines naming them: %s' % ', '.join(mine))
    if sorted(mine) != ['pcrec.assert', 'pcrec.assert', 'pcrec.json', 'pcrec.math']: bad.append('module lines ' + str(mine))
    for f, t in (('core', CORE), ('library', lib), ('parked', PARK)):
        if re.search(r'import\("(math|assert|json)"\)', t): bad.append('import call in ' + f)
    if norm('`pcrec.math`, `pcrec.assert`, `pcrec.json` as `rx` (settled by the manager from default-imports (a))') not in norm(lib): bad.append('library header')
    if norm('`math`, `assert` and `json` live there the same way (`pcrec.math.add`, `math.add` under the line; settled by the manager from default-imports (a))') not in norm(piece(CORE, 'core/modules/default-set')): bad.append('default-set bullet')
    for tag in ('lib/math/arithmetic', 'lib/assert/assert', 'lib/assert/each', 'lib/json/members'):
        h = field(entry(LD, tag), 'history')
        if 'lane predfold1202c' not in h or MGR not in h: bad.append('history at ' + tag)
    if 'lane predfold1202c' not in field(entry(CD, 'core/modules/default-set'), 'history'): bad.append('history at default-set')
    c = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'census.py'), BASEREV, 'WORKTREE'], cwd=ROOT, capture_output=True, text=True)
    committed = open(os.path.join(HERE, 'census.tsv'), encoding='utf-8').read()
    if c.stdout != committed: bad.append('census.tsv differs from a re-run')
    # R2: no printed answer moved
    moved = 0
    for f in ('core.md', 'library.md', 'parked.md'):
        a, b = answer_lines(G(DP + f)), answer_lines(R(DP + f))
        d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and l[:3] not in ('+++', '---')]
        moved += len(d); print('   %s: %d answer lines at %s, %d now, %d differing' % (f, len(a), BASEREV, len(b), len(d)))
    if moved: bad.append('R2: %d answer lines moved' % moved)
    check('MODULE1202C', not bad, 'math/assert/json in `pcrec`; census re-run equal; R2: 0 answer lines moved' if not bad else str(bad))

# ---------- GENFORM1202C ----------
D10 = [str(i) for i in range(10)]
def dentry(S, D, negate=False):
    """ONE form: present, the value in S; absent, some member of D in S (an empty D: never)."""
    def t(L):
        r = S(L['h']) if L['h'] is not None else any(S(v) for v in D)
        return (not r) if negate else r
    return t
def genform():
    bad = []
    pk = piece(PARK, 'parked/ideas/absent-set'); n = norm(pk)
    if norm('an absent part stands for a set D: a default is D = {v}, `?:` is D = the label\'s domain (now ruled: absent-domain (a)), with neither D is empty') not in n:
        bad.append('the general form sentence')
    for s in ('the default-outside-S sentence', '`?:`-never-holds', 'the `!` qualifications'):
        if s not in n: bad.append('fact: ' + s)
    rv = R(REVIEW); sec = rv[rv.index('### General form + unlocks (GENFORM-7)'):]; sec = sec[:sec.index('\n## ')]
    items = re.findall(r'^- (UNLOCK: .*?)(?=^- |\Z)', sec, re.M | re.S)
    found = 0
    for it in items:
        u = norm(it).rstrip('.')
        if u in n: found += 1
        else: bad.append('unlock: ' + u[:40])
    print('   review GENFORM-7 unlocks: %d, in the piece: %d' % (len(items), found))
    if len(items) != 3: bad.append('the review lists %d unlocks' % len(items))
    if 'stands for a set D' in CORE: bad.append('folded into core.md as a rule')
    de = entry(PD, 'parked/ideas/absent-set')
    if de is None or REVIEW not in de or '2026-12-01 OWNER RULING — optional-general' not in field(de, 'rulings'): bad.append('details source')
    # the run: one D-entry, seven printed lines
    dom = domain(r'(?<h>\d)?x', 'h', '0123456789x', 2)
    lt5 = lambda v: num(v) is not None and num(v) < 5
    qd = [] if sab('s4') else dom
    rows = [('core/conditions/form/optional-entry', 'The entry `?:`: ', '/(?<h>\\d)?x/ & (h ?: <5)', dentry(lt5, qd)),
            ('core/conditions/form/optional-entry', 'The plain entry: ', '/(?<h>\\d)?x/ & (h: <5)', dentry(lt5, [])),
            ('core/conditions/form/optional-entry', 'The default inside the set: ', '/(?<h>\\d)?x/ & (h = "0": <5)', dentry(lt5, ['0'])),
            ('core/conditions/form/optional-entry', 'Under `!`: ', '/(?<h>\\d)?x/ & !(h ?: <5)', dentry(lt5, qd, True)),
            ('core/conditions/form/optional-entry', 'No value of the group in the set: ', '/(?<h>\\d)?x/ & (h ?: "x")', dentry(lambda v: v == 'x', qd)),
            ('core/conditions/form/optional-entry', 'Its not, the plain entry: ', '/(?<h>\\d)?x/ & !(h: <5)', dentry(lt5, [], True)),
            ('core/conditions/defaults', 'WHOLE', '/(?<h>\\d)?x/ & (h = "x": ~<5)', dentry(lambda v: not lt5(v), ['x']))]
    print('   the domain of h in `(?<h>\\d)?x`: %s' % ''.join(dom))
    for tag, pre, prog, t in rows:
        line = printed_line(tag, pre, prog)
        if line is None: bad.append('no line: ' + prog); continue
        got = modes(cond(r'(?<h>\d)?x', 'h', t), *inputs(line))
        want = (pre if pre != 'WHOLE' else '') + got + ' (`' + prog
        ok = line.startswith(want); print('   %s %s%s' % ('same' if ok else 'DIFFERS', pre if pre != 'WHOLE' else '(defaults) ', got))
        if not ok: bad.append('differs: ' + prog)
    check('GENFORM1202C', not bad, 'the parked piece: form, 3 facts, %d unlocks with triggers; 7 printed lines from one D-entry' % found if not bad else str(bad))

# ---------- BLOCKS1202C ----------
def blocks():
    B = os.path.join(HERE, 'blocks')
    if sab('s5'):
        d = tempfile.mkdtemp(prefix='blocks1202c-', dir=TMP)
        for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copy(os.path.join(B, f), d)
        L = open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read().split('\n')
        open(os.path.join(d, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join(l for l in L if not l.startswith('noblock\tparked/ideas/absent-set\t')))
        B = d
    p = subprocess.run([sys.executable, '-I', '-B', os.path.join(B, 'blocks_check.py'), '--root', ROOT], cwd=ROOT, capture_output=True, text=True)
    print('   ' + p.stdout.rstrip('\n').split('\n')[-1])
    check('BLOCKS1202C', p.returncode == 0, 'blocks_check exit %d' % p.returncode)

print('== SUCC1202C: predfix142_model.py re-run'); succ()
print('== DOMAIN1202C: absent-domain (a) re-greened; R1 (`\\d\\d`)'); domain_check()
print('== MODULE1202C: math, assert, json into `pcrec`; R2 (no answer moves)'); module_check()
print('== GENFORM1202C: the GENFORM-7 parked piece; one D-entry'); genform()
print('== BLOCKS1202C: the carried building-blocks table'); blocks()
nf = [n for n, ok in RESULTS if not ok]
print('predfold1202c_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
