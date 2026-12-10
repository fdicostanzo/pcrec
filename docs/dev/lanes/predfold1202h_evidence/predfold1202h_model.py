#!/usr/bin/env python3
r"""predfold1202h_model.py -- lane predfold1202h's evidence, the NEW CHAIN HEAD (successor of predfix150_model.py).

Cut c66447a16 (lane/pred-rev28). Premise (verified by the manager and the lane at the cut): pred_doc_lint "failed 0";
predfix150_model "16 checks, 0 failed". The fold: rx-skip-scope (a); bare-label-pattern; bare-label-clash; the
manager's readings on "bare labels are effectively subroutine calls" ((1) checked, (3) folded, (2) superseded); the
own-name recursion ruling (under construction); namespace-construction; review r150 RULING-9. Edits: fold.py,
details_fold.py (each run once, in order). The record range is PINNED: from TS (rx-skip-scope) through END = TN
(namespace-construction), never the record's tail.

Checks (one plant per check, PREDFOLD1202H_SABOTAGE=sN; document plants alter the documents' text in memory):
  SUCC1202H     predfix150_model.py re-run; every FAIL line and its last line declared by their own text in
                predfold1202h_succ_decl.tsv with a reason, none declared but unseen; the tracked tree unchanged by
                the run.                                                plant s1: an undeclared FAIL line
  RXSKIP1202H   rx-skip-scope (a): the two lines "Rx text" of core/patterns/literals PARSED (program, L, answers,
                the unconfined control) and re-run through libpcre2 under no-auto-possess+no-start-optimize AND
                default options, with `(?!)` and with the record's `(*FAIL)` (equal); programs compared with the
                declared PCRE texts; the ruled bullets, the warning row with his asked wording, no "rx-skip-scope
                open" left.                                plant s2 (document): the operand line's FIND-ALL altered
  BARE1202H     bare-label-pattern + clash: the lines "A bare label" and "The same text" translated by this file's
                parser (python3 -I re), compared with their declared PCRE texts and re-run; the rule stated at
                lib/builtin/pattern, values/reads, label-reference, conditions/form, statements, syntax-summary
                exception 2 (its old label-only-is-a-binding text gone), the clash at pattern, default-set, the
                errors index.                              plant s3 (document): `12,12` HOLDS -> FAILS
  CAPCOPY1202H  the manager's reading (3): the libpcre2 witness `(?<x>(?<d>\d)+),(?&x)` WHOLE `12,345` rc 3, d `2`;
                the line "Labels inside a placed copy" re-run with its labels; the reading stated.
                                                           plant s4 (document): d = `2` -> d = `5`
  REC1202H      own-name recursion: the line "Own name, the meaning to come" translated and re-run (libpcre2,
                both option sets); marked under construction at pattern, flow, the errors index; never "illegal"
                as the meaning.                            plant s5 (document): SEARCHED `aaabbb`@1 -> @2
  READINGS1202H the manager's readings: (1) "not self-contained" stated; (3) stated as the manager's reading;
                (2) NOT folded (no base text makes own-name recursion a compile error).
                                                           plant s6 (document): (2) written into the pattern piece
  NAMESPACE1202H namespace-construction: the ruled bullets at export, import, map; parked/ideas/namespace-in-file
                with the trigger verbatim, his lean quoted, (b) and (c) spelled as asked, cited at the entry.
                                                           plant s7 (document): the trigger altered
  NAMEGRID1202H the bare-name grid, {label only, binding only, both, own name inside its label} x {pattern position,
                condition left of `:`, value side}: each cell its deciding sentence (present in the documents) and a
                run, "compile error" or "under construction"; an undecided cell PRINTED, and the undecided set equals
                the declared one.                          plant s8 (document): syntax-summary's exception removed
  RULING9_1202H review r150 RULING-9: "the label's domain" at first use in domain-context's sentence.
                                                           plant s9 (document): the words removed
  CITES1202H    the record range from TS through END = TN is exactly [TS, TB, TC, TM, TR, TN]; each cited at every
                tag its `tags:` line names, his words verbatim; the MANAGER entry cited with its class; the slugs.
                                                           plant s10 (document): one citation dropped
  HELD1202H     NOT RULED phrases (tuple-parts, zero-bound-alone, restriction-limit-spelling, the explicit-default
                spelling) counted in the base files at the cut and now: unchanged; `(*COMMIT)`, `(*PRUNE)`, `(*THEN)`
                only parked or refused.                    plant s11: one slug written in
  LINT1202H     pred_doc_lint ends "failed 0".             plant s12: the verdict line replaced
Verdict: the last line `predfold1202h_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT = 'c66447a16'
SAB = set(os.environ.get('PREDFOLD1202H_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(rev, p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (rev, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
NAMES = ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')
BASE = ('core', 'library', 'parked')
NOW = {n: R(DP + n + '.md') for n in NAMES}
OLD = {n: G(CUT, DP + n + '.md') for n in NAMES}
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
TS = "2026-12-02 OWNER RULING — rx-skip-scope: (a) (a `(*SKIP)` in rx text is PCRE's inside its literal, confined at the literal's edge, with a warning)"
TB = "2026-12-02 OWNER RULING — bare-label-pattern: adopt (bare `x` is x's pattern; `$x` the exact text)"
TC = "2026-12-02 OWNER RULING — bare-label-clash: agree (compile error)"
TM = '2026-12-02 MANAGER — "bare labels are effectively subroutine calls": yes, with three edges (readings)'
TR = "2026-12-02 OWNER RULING — a label's own name inside its definition is recursive (under construction)"
TN = "2026-12-02 OWNER RULING — namespace-construction: (a) now (a file per namespace, re-exported); (b) probably later"
END = TN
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
def line(pc, name):
    ls = [l for l in pc.split('\n') if l.startswith(name + ':')]; assert len(ls) == 1, (name, len(ls)); return ls[0]

# ---------- answers: formatting and parsing ----------
def fa_fmt(spans, s): return '[' + ', '.join('`%s`@%d' % (s[i:j], i) for i, j in spans) + ']'
def se_fmt(sp, s): return 'FAILS' if sp is None else '`%s`@%d' % (s[sp[0]:sp[1]], sp[0])
class PyRx:                                    # python3 re in the three modes, the predicate engines' FIND-ALL
    def __init__(self, p): self.rx = re.compile(p)
    def whole(self, s): return self.rx.fullmatch(s) is not None
    def search(self, s):
        m = self.rx.search(s); return (m.start(), m.end()) if m else None
    def findall(self, s):
        out, pos = [], 0
        while pos <= len(s):
            m = self.rx.search(s, pos)
            if not m: break
            out.append((m.start(), m.end())); pos = m.end() if m.end() > m.start() else m.end() + 1
        return out
class PcRx:
    def __init__(self, p): self.rx = P.Pcre(p)
    def whole(self, s): return self.rx.whole(s)
    def search(self, s):
        r = self.rx.search(s); return (r[0], r[1]) if r else None
    def findall(self, s): return [(a, b) for a, b, _ in self.rx.findall(s)]
def claims(l):
    """the printed answers of one line: [(mode, subject, printed)]"""
    out = []
    w = re.search(r'WHOLE (.*?) / SEARCHED', l).group(1)
    for s, v in re.findall(r'`([^`]*)` (HOLDS|FAILS)', w): out.append(('WHOLE', s, v))
    m = re.search(r'SEARCHED `([^`]*)` (`[^`]*`@\d+|FAILS)', l); out.append(('SEARCHED', m.group(1), m.group(2)))
    m = re.search(r'FIND-ALL `([^`]*)` (\[[^\]]*\])', l); out.append(('FIND-ALL', m.group(1), m.group(2)))
    return out
def answer(rx, mode, s):
    return ('HOLDS' if rx.whole(s) else 'FAILS') if mode == 'WHOLE' else se_fmt(rx.search(s), s) if mode == 'SEARCHED' else fa_fmt(rx.findall(s), s)
def run_claims(rx, l, bad, where):
    n = 0
    for mode, s, v in claims(l):
        got = answer(rx, mode, s); n += 1
        if got != v: bad.append('%s %s `%s`: printed %s, run %s' % (where, mode, s, v, got))
    return n
def with_opts(f):
    """run f() under the two option sets; returns {name: result}"""
    keep = P.BASE_OPTS; out = {}
    try:
        for o, on in ((keep, 'no-auto-possess+no-start-optimize'), (0, 'default')):
            P.BASE_OPTS = o; out[on] = f()
    finally:
        P.BASE_OPTS = keep
    return out

# ---------- this file's translator for the printed bare-label programs ----------
def translate(prog, flavor):
    """`[x = /rx/] .. "," .. x` / `.. $x` / `/(?<x>…)/ .. x` / `[x = "a" .. x? .. "b"]` -> PCRE (flavor 'pcre') or
    python re (flavor 'py'). A bare part label in pattern position -> `(?:<its pattern>)`, the placed copy written
    out (it holds no group here, so copy and call agree); a bare name of a group in rx text, or a bare name inside
    its own label (recursion) -> `(?&x)`, the subroutine call (pcre only); `$x` -> `\\k<x>` / `(?P=x)`."""
    labels = {}
    def atom(t):
        t = t.strip()
        m = re.fullmatch(r'\[(\w+) = (.*)\]', t)
        if m:
            nm, body = m.groups(); labels.setdefault(nm, None)
            inner = seq(body); labels[nm] = inner
            return ('(?P<%s>%s)' if flavor == 'py' else '(?<%s>%s)') % (nm, inner)
        m = re.fullmatch(r'/(.*)/', t)
        if m:
            rx = m.group(1)
            for g in re.findall(r'\(\?<(\w+)>', rx): labels[g] = None
            return rx.replace('(?<', '(?P<') if flavor == 'py' else rx
        m = re.fullmatch(r'"(.*)"', t)
        if m: return re.escape(m.group(1))
        m = re.fullmatch(r'\$(\w+)', t)
        if m: return '(?P=%s)' % m.group(1) if flavor == 'py' else r'\k<%s>' % m.group(1)
        m = re.fullmatch(r'(\w+)(\?)?', t)
        if m and m.group(1) in labels:
            nm, q = m.groups(); q = q or ''
            if labels[nm] is not None: return '(?:%s)%s' % (labels[nm], q)          # a part label: the copy written out
            if flavor == 'pcre': return '(?&%s)%s' % (nm, q)                          # a group in rx text, or its own name: the call
            raise ValueError('python re has no subroutine call')
        raise ValueError('untranslatable atom %r' % t)
    def seq(s):
        parts, depth, cur, i = [], 0, '', 0
        while i < len(s):
            c = s[i]
            if c == '/' :
                j = i + 1
                while s[j] != '/': j += 2 if s[j] == '\\' else 1
                cur += s[i:j + 1]; i = j + 1; continue
            if c == '"':
                j = s.index('"', i + 1); cur += s[i:j + 1]; i = j + 1; continue
            if c == '[': depth += 1
            if c == ']': depth -= 1
            if depth == 0 and s.startswith('..', i): parts.append(cur); cur = ''; i += 2; continue
            cur += c; i += 1
        parts.append(cur)
        return ''.join(atom(p) for p in parts)
    return seq(prog)
def prog_of(l):
    m = re.search(r'\(`(.*?)` is `(.*?)`', l); return m.groups()

# ---------- SUCC1202H ----------
def tracked_state():
    return subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True).stdout
def succ():
    g = os.path.join(LANES, 'predfix150_evidence', 'predfix150_model.py')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202h_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    before = tracked_state()
    p = subprocess.run([sys.executable, '-I', '-B', g], cwd=ROOT, capture_output=True, text=True, timeout=900)
    after = tracked_state()
    out = (p.stdout + p.stderr).rstrip('\n').split('\n')
    fails = [l for l in out if l.startswith('FAIL ')]
    if sab('s1'): fails.append('FAIL PLANTED: an undeclared FAIL line')
    want = {d[1]: d[2] for d in decl if d[0] == 'FAIL'}
    last = [d[1] for d in decl if d[0] == 'LAST']
    und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
    noreason = [w for w, r in want.items() if not r.strip()]
    print('   predfix150_model: rc %d; last line: %s' % (p.returncode, out[-1][:200]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:300])
    for s in stale: print('   NOT SEEN: %s' % s[:300])
    bad = []
    if und or stale or noreason or last != [out[-1]] or p.returncode == 0: bad.append('%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1][:120]))
    if before != after: bad.append('the run changed tracked files: %s' % after)
    check('SUCC1202H', not bad, 'predfix150_model: %d FAIL lines, each declared by its text with a reason; last "%s"; tracked tree unchanged by the run' % (len(fails), out[-1]) if not bad else str(bad))

# ---------- RXSKIP1202H ----------
def rxskip():
    core = NOW['core']
    if sab('s2'): core = core.replace('[`say`@0, `hello`@5, `world`@11, `now`@18] (`L | "zz"`', '[`say`@0, `now`@18] (`L | "zz"`', 1)
    lit = piece(core, 'core/patterns/literals'); bad = []; n = 0
    a = line(lit, 'Rx text, the literal alone'); b = line(lit, 'Rx text, an operand')
    La = re.search(r'\(`L`, L := `/(.*?)/`', a).group(1); Lb = re.search(r'\(`L \| "zz"`, L := `/(.*?)/`', b).group(1)
    if La != Lb or La != r'"[^"]*"(*SKIP)(?!)|\w+': bad.append('L differs: %r %r' % (La, Lb))
    DECL = {'alone': La, 'operand': r'(?:(?&g1)|zz)(?(DEFINE)(?<g1>%s))' % La, 'unconfined': r'(?:%s|zz)' % La}
    def runs():
        res = {}
        for fail in ('(?!)', '(*FAIL)'):
            Lf = La.replace('(?!)', fail)
            rx = {k: PcRx(v.replace(La, Lf)) for k, v in DECL.items()}
            res[fail] = {k: tuple(answer(r, m, s) for m, s, _ in claims(a)) for k, r in rx.items()}
        return res
    res = with_opts(runs)
    first = next(iter(res.values()))
    if any(v != first for v in res.values()): bad.append('option sets differ')
    if first['(?!)'] != first['(*FAIL)']: bad.append('(?!) and (*FAIL) differ: %s' % first)
    got = first['(?!)']
    for (m, s, v), x in zip(claims(a), got['alone']):
        n += 1
        if v != x: bad.append('alone %s: printed %s, run %s' % (m, v, x))
    for (m, s, v), x in zip(claims(b), got['operand']):
        n += 1
        if v != x: bad.append('operand %s: printed %s, run %s' % (m, v, x))
    u = got['unconfined']; ctl = 'unconfined, rx-skip-scope\'s option (b), spliced globally: WHOLE `hello` %s, SEARCHED `"hi" x` %s, FIND-ALL %s' % u
    if ctl not in b: bad.append('control not as run: %s' % ctl)
    n += 3
    pc = norm(core)
    for s in ('Ruled (rx-skip-scope): it is PCRE\'s own inside its literal and confined at the literal\'s edge',
              'warning "the skip in this literal stops at its edge" (`pcrec.skip.literal`, core/diagnostics/warnings)',
              'Ruled (rx-skip-scope): a bare `(*SKIP)` in rx text has the same meaning (core/patterns/literals): PCRE\'s own inside its literal',
              '| `pcrec.skip.literal` | a literal holding a bare `(*SKIP)` placed inside a larger program: "the skip in this literal stops at its edge" | rx-skip-scope'):
        if s not in pc: bad.append('missing: ' + s[:60])
    for nm in BASE:
        if 'rx-skip-scope open' in (core if nm == 'core' else NOW[nm]): bad.append('"rx-skip-scope open" left in ' + nm)
    check('RXSKIP1202H', not bad, '%d answers re-run (libpcre2 %s, both option sets, `(?!)` and `(*FAIL)` equal): alone %s, an operand %s, unconfined control %s; the ruled bullets and the warning row present, no open mark' % (n, P.version(), got['alone'][-1], got['operand'][-1], u[-1]) if not bad else str(bad))

# ---------- BARE1202H ----------
def bare():
    lib = NOW['library']
    if sab('s3'): lib = lib.replace('A bare label: WHOLE `12,345` HOLDS, `12,12` HOLDS', 'A bare label: WHOLE `12,345` HOLDS, `12,12` FAILS', 1)
    pc = piece(lib, 'lib/builtin/pattern'); bad = []; n = 0; shown = []
    for nm in ('A bare label', 'The same text'):
        l = line(pc, nm); prog, decl = prog_of(l)
        if translate(prog, 'pcre') != decl: bad.append('%s: translated %s, declared %s' % (nm, translate(prog, 'pcre'), decl))
        rx = PyRx(translate(prog, 'py')); n += run_claims(rx, l, bad, nm)
        shown.append('%s `%s` FIND-ALL %s' % (nm, prog, answer(rx, 'FIND-ALL', '1,2 3,3 45,6')))
    texts = {
        'library': ('Ruled (bare-label-pattern): in pattern position a bare name that is a label of the definition, with no binding of that name in scope, is `pattern(x)`; the same text is `$x`',
                    'Ruled (bare-label-clash): a bare name that is both a label of the definition and a binding in scope is a compile error naming `pattern(x)` or a rename',
                    'a bare label in pattern position means it'),
        'core': ('In pattern position `$x` is the label\'s text and a bare label `x` its pattern (ruled, bare-label-pattern',
                 'Such a bare name in pattern position places the label\'s pattern, `pattern(x)`',
                 'in pattern position a bare label is its pattern (lib/builtin/pattern)',
                 'in pattern position a bare label with no binding of its name is `pattern(x)`, and with one the compile error',
                 'and a BINDING elsewhere, except in pattern position a label of the definition with no binding of its name: `pattern(x)`',
                 'In pattern position a bare name that is a label of the definition and a binding in scope, one this line brings included, is the compile error naming `pattern(x)` or a rename',
                 'a bare name in pattern position both a label of the definition and a binding in scope (it names `pattern(x)` or a rename; ruled, bare-label-clash)')}
    for f, ss in texts.items():
        t = norm(lib if f == 'library' else NOW[f])
        for s in ss:
            if s not in t: bad.append('%s lacks: %s' % (f, s[:70]))
    if 'a BINDING elsewhere (core/conditions/form,' in NOW['core']: bad.append('syntax-summary exception 2 still makes a label-only name a binding')
    check('BARE1202H', not bad, '%d answers re-run (python3 -I re), programs equal to their declared PCRE texts: %s; the rule and the clash stated at 9 sites' % (n, '; '.join(shown)) if not bad else str(bad))

# ---------- CAPCOPY1202H ----------
def capcopy():
    lib = NOW['library']
    if sab('s4'): lib = lib.replace('Labels inside a placed copy: WHOLE `12,345` HOLDS (d = `2`)', 'Labels inside a placed copy: WHOLE `12,345` HOLDS (d = `5`)', 1)
    pc = piece(lib, 'lib/builtin/pattern'); bad = []
    l = line(pc, 'Labels inside a placed copy'); prog, decl = prog_of(l)
    if translate(prog, 'pcre') != decl: bad.append('translated %s, declared %s' % (translate(prog, 'pcre'), decl))
    def runs():
        rx = P.Pcre(decl); sb = b'12,345'
        rc = P.L.pcre2_match_8(rx.code, sb, len(sb), 0, P.PCRE2_ANCHORED | P.PCRE2_ENDANCHORED, rx.md, None)
        w = rx.match('12,345', 0, P.PCRE2_ANCHORED | P.PCRE2_ENDANCHORED)
        s = rx.search('x12,345')
        return rc, w[2]['d'] if w else None, (s[0], s[1], s[2]['d']) if s else None, [(a, b) for a, b, _ in rx.findall('12,345 7,8')]
    res = with_opts(runs); first = next(iter(res.values()))
    if any(v != first for v in res.values()): bad.append('option sets differ')
    rc, wd, sr, fa = first
    if rc != 3 or wd != '2': bad.append('witness: rc %s, d %s (the record: rc 3, d `2`)' % (rc, wd))
    want = 'WHOLE `12,345` %s (d = `%s`) / SEARCHED `x12,345` `%s`@%d (d = `%s`) / FIND-ALL `12,345 7,8` %s' % (
        'HOLDS' if wd is not None else 'FAILS', wd, 'x12,345'[sr[0]:sr[1]], sr[0], sr[2], fa_fmt(fa, '12,345 7,8'))
    if want not in l: bad.append('the line differs from the run: %s' % want)
    if 'The placed copy sets no labels, as PCRE discards a call\'s captures: label the placement to read anything (the manager\'s reading' not in norm(pc): bad.append('the reading not stated')
    check('CAPCOPY1202H', not bad, 'libpcre2 `%s` on `12,345` WHOLE: rc %d, d = `%s` (the call\'s `5` not set), both option sets; the line re-run: %s' % (decl, rc, wd, want) if not bad else str(bad))

# ---------- REC1202H ----------
def rec():
    lib = NOW['library']
    if sab('s5'): lib = lib.replace('SEARCHED `xaaabbb` `aaabbb`@1', 'SEARCHED `xaaabbb` `aaabbb`@2', 1)
    pc = piece(lib, 'lib/builtin/pattern'); bad = []
    l = line(pc, 'Own name, the meaning to come (under construction)'); prog, decl = prog_of(l)
    if translate(prog, 'pcre') != decl or decl != '(?<x>a(?&x)?b)': bad.append('translated %s, declared %s' % (translate(prog, 'pcre'), decl))
    res = with_opts(lambda: tuple(answer(PcRx(decl), m, s) for m, s, _ in claims(l)))
    first = next(iter(res.values()))
    if any(v != first for v in res.values()): bad.append('option sets differ')
    for (m, s, v), x in zip(claims(l), first):
        if v != x: bad.append('%s `%s`: printed %s, run %s' % (m, s, v, x))
    for where, t, s in (('pattern', norm(pc), 'Ruled, UNDER CONSTRUCTION (own-name recursion): inside `[x = …x…]` the inner bare `x` is x itself, recursively'),
                        ('pattern', norm(pc), 'for now the diagnostic "recursion: under construction", never "illegal"'),
                        ('pattern', norm(pc), 'The clash rule applies unchanged: a binding x in scope as well is the compile error'),
                        ('flow', norm(piece(NOW['core'], 'core/labels/flow')), 'A label\'s own name inside its definition (ruled, under construction): in `[x = …x…]` the inner bare `x` is x itself, recursively'),
                        ('errors', norm(piece(NOW['core'], 'core/diagnostics/errors')), 'a label\'s own name inside its definition, `[x = …x…]`, is one: "recursion: under construction"')):
        if s not in t: bad.append('%s lacks: %s' % (where, s[:60]))
    check('REC1202H', not bad, '`%s` is `%s`, re-run (libpcre2, both option sets): %s; marked under construction at pattern, flow, the errors index' % (prog, decl, ' / '.join(first)) if not bad else str(bad))

# ---------- READINGS1202H ----------
def readings():
    lib = NOW['library']
    if sab('s6'): lib = lib.replace('- It stands out of the first build', '- `pattern(x)` inside x\'s own group is a compile error for now.\n- It stands out of the first build', 1)
    pc = norm(piece(lib, 'lib/builtin/pattern')); bad = []
    if 'a group that refers outside itself (a backreference, a call) is the error "not self-contained"' not in pc: bad.append('(1) not stated')
    if 'The placed copy sets no labels' not in pc or "(the manager's reading; the line \"Labels inside a placed copy\")" not in pc: bad.append('(3) not stated as the manager\'s reading')
    for t in [norm(piece(lib, 'lib/builtin/pattern'))] + [norm(NOW['core'])]:
        if re.search(r"(own group|recursion|\[x = …x…\])[^.]{0,80}compile error for now", t): bad.append('(2) folded')
    e = entry(NOW['library_details'], 'lib/builtin/pattern') or ''
    for s in ('reading (2)', 'NOT FOLDED', 'reading (1)', 'STATED already', 'SUPPORTED as run: libpcre2 `(?<x>(?<d>\\d)+),(?&x)`'):
        if s not in e: bad.append('details lack ' + s)
    check('READINGS1202H', not bad, '(1) stated ("not self-contained"), (3) stated as the manager\'s reading and run (CAPCOPY1202H), (2) superseded by the own-name ruling and not folded; each reported in the details entry' if not bad else str(bad))

# ---------- NAMESPACE1202H ----------
def namespace():
    parked = NOW['parked']
    if sab('s7'): parked = parked.replace('Trigger: the first library that wants a sub-namespace in one file.', 'Trigger: a library asking for it.', 1)
    bad = []
    for f, tag, s in (('library', 'lib/builtin/export', 'Ruled (namespace-construction (a)): a sub-namespace is a file of its own, imported and re-exported, `rx := sys.import("rx"); sys.export("rx")`; an exported binding whose value is a module stays a module and paths read through it (`lib.rx.digit`; the manager\'s reading, now the ruled mechanism)'),
                      ('library', 'lib/builtin/import', 'stays a module: `lib.rx.digit` reads through it (ruled, namespace-construction'),
                      ('core', 'core/modules/map', 'A member whose value is a module stays a module, so a path reads through it (`lib.rx.digit`)'),
                      ('parked', 'parked/ideas/namespace-in-file', 'Trigger: the first library that wants a sub-namespace in one file.'),
                      ('parked', 'parked/ideas/namespace-in-file', '(b) an inline namespace literal, `rx := { digit := /\\d/; repeat(x, min) := … }`'),
                      ('parked', 'parked/ideas/namespace-in-file', 'His lean, for when the trigger fires: "probably (b) later"'),
                      ('parked', 'parked/ideas/namespace-in-file', '(c) export into a namespace: `sys.export("digit", into := "rx")`')):
        t = parked if f == 'parked' else NOW[f]
        if s not in norm(piece(t, tag)): bad.append('%s lacks: %s' % (tag, s[:60]))
    if 'probably (b) later' not in recblock(TN) or 'the first library that wants\na sub-namespace in one file' not in recblock(TN) and 'the first library that wants a sub-namespace in one file' not in norm(recblock(TN)): bad.append('the record text moved')
    if '(record: "%s")' % TN not in field(entry(NOW['parked_details'], 'parked/ideas/namespace-in-file') or '', 'rulings'): bad.append('the parked entry does not cite the record')
    check('NAMESPACE1202H', not bad, '(a) stated at export, import, map; the parked piece with the record\'s trigger verbatim, his lean, (b) and (c) as asked, cited; no match answer involved (modes: n/a)' if not bad else str(bad))

# ---------- NAMEGRID1202H ----------
def cond_run(label_pat, cond):
    """WHOLE/SEARCHED/FIND-ALL of `/label_pat/ & cond` by python re: a match whose labels satisfy cond(m) (every path
    tried: the condition is checked at each candidate end by enumerating ends shortest-last)"""
    rx = re.compile(label_pat)
    def at(s, i, whole):
        for j in range(len(s), i - 1, -1):
            if whole and j != len(s): continue
            m = rx.fullmatch(s, i, j)
            if m and cond(m): return (i, j)
        return None
    w = lambda s: at(s, 0, True) is not None
    def search(s):
        for i in range(len(s) + 1):
            r = at(s, i, False)
            if r: return r
    def fa(s):
        out, pos = [], 0
        while pos <= len(s):
            r = None
            for i in range(pos, len(s) + 1):
                r = at(s, i, False)
                if r: break
            if not r: break
            out.append(r); pos = r[1] if r[1] > r[0] else r[1] + 1
        return out
    return w, search, fa
GRID_UNDECIDED = {('label only', 'value side'), ('own name', 'condition left of `:`'), ('own name', 'value side')}
def namegrid():
    core, lib = NOW['core'], NOW['library']
    if sab('s8'): core = core.replace(', except in pattern position a\n     label of the definition with no binding of its name: `pattern(x)` (ruled, lib/builtin/pattern)', '', 1)
    C, L = norm(core), norm(lib)
    bare = piece(lib, 'lib/builtin/pattern')
    def py3(p, s1, s2, s3):
        rx = PyRx(p); return 'WHOLE `%s` %s / SEARCHED `%s` %s / FIND-ALL `%s` %s' % (s1, answer(rx, 'WHOLE', s1), s2, answer(rx, 'SEARCHED', s2), s3, answer(rx, 'FIND-ALL', s3))
    def crun(p, cond, s1, s2, s3):
        w, se, fa = cond_run(p, cond)
        return 'WHOLE `%s` %s / SEARCHED `%s` %s / FIND-ALL `%s` %s' % (s1, 'HOLDS' if w(s1) else 'FAILS', s2, se_fmt(se(s2), s2), s3, fa_fmt(fa(s3), s3))
    lt5 = lambda m: m.group('h') is not None and int(m.group('h')) < 5
    rows = [
        ('label only', 'pattern position', L, 'Ruled (bare-label-pattern): in pattern position a bare name that is a label of the definition, with no binding of that name in scope, is `pattern(x)`',
         '`[x = /\\d+/] .. "," .. x`: ' + py3(r'(?P<x>\d+),(?:\d+)', '12,12', 'a 12,345 7,7', '1,2 3,3 45,6')),
        ('binding only', 'pattern position', C, 'A bare name is a LABEL in a label slot (left of `:` or `?:`, left of the labelling `=`, in an export list, a symbol or reference argument its callee\'s head declares) and a BINDING elsewhere',
         '`A .. "," .. A`, A := `/\\d+/`: ' + py3(r'(?:\d+),(?:\d+)', '12,345', 'a 12,345 7,7', '1,2 3,3 45,6')),
        ('both', 'pattern position', L, 'Ruled (bare-label-clash): a bare name that is both a label of the definition and a binding in scope is a compile error naming `pattern(x)` or a rename',
         'compile error (`[x = /\\d+/] .. "," .. x` with x := `/\\w/` in scope)'),
        ('own name', 'pattern position', L, 'Ruled, UNDER CONSTRUCTION (own-name recursion): inside `[x = …x…]` the inner bare `x` is x itself, recursively',
         'under construction (`[x = "a" .. x? .. "b"]`, the meaning to come: ' + ' / '.join(answer(PcRx('(?<x>a(?&x)?b)'), m, s) for m, s in (('WHOLE', 'aabb'), ('SEARCHED', 'xaaabbb'), ('FIND-ALL', 'ab aabb aab'))) + ')'),
        ('label only', 'condition left of `:`', C, 'Left of `:` a bare name, a `$`-marked group number (`$1`, `$0`) or a label path is a label',
         '`/(?<h>\\d)x/ & (h: <5)`: ' + crun(r'(?P<h>\d)x', lt5, '3x', 'a7x 3x', '3x 7x 4x')),
        ('binding only', 'condition left of `:`', C, 'A label not written in the text of the definition that references it is referenced with its source: `chars.ch`, not `ch`; a bare name is a label the definition itself writes',
         'compile error (`/\\dx/ & (A: "1")`, A := `/\\d/`: `A` is no label the definition writes; the errors-index row "a label not written in the referencing definition, read bare"; this lane\'s application)'),
        ('both', 'condition left of `:`', C, 'a binding that hides a label draws a warning (`pcrec.label.hidden`), and `$x` still reaches the label',
         'the label, with `pcrec.label.hidden` (`/(?<h>\\d)x/ & (h: <5)`, h := `/z/` in scope): ' + crun(r'(?P<h>\d)x', lt5, '3x', 'a7x 3x', '3x 7x 4x')),
        ('own name', 'condition left of `:`', C, None, 'UNDECIDED: `[x = /\\d/ & (x: <5)]`, a condition naming the label being set inside its own setting (no sentence decides it)'),
        ('label only', 'value side', C, None, 'UNDECIDED: `/(?<h>\\d)(?<s>\\d)/ & (h: s)`, s only a label: on the value side a bare name is a binding (core/conditions/form) and s is none; the free-name error or `pattern(s)` (bare-label-pattern speaks of pattern position) not decided'),
        ('binding only', 'value side', C, 'on the value side a bare name is a binding and a label is read `$x`',
         '`/(?<h>\\d)x/ & (h: S)`, S := `/[0-4]/`: ' + crun(r'(?P<h>\d)x', lambda m: re.fullmatch(r'[0-4]', m.group('h')) is not None, '3x', 'a7x 3x', '3x 7x 4x')),
        ('both', 'value side', C, 'on the value side a bare name is a binding and a label is read `$x`',
         'the binding, with `pcrec.label.hidden` (`/(?<h>\\d)(?<s>\\d)x/ & (h: s)`, s := `/[0-4]/`): ' + crun(r'(?P<h>\d)(?P<s>\d)x', lambda m: re.fullmatch(r'[0-4]', m.group('h')) is not None, '39x', 'a71x 39x', '39x 71x 44x')
         + ' (the label reading, h equal to s\'s text, would give ' + crun(r'(?P<h>\d)(?P<s>\d)x', lambda m: m.group('h') == m.group('s'), '39x', 'a71x 39x', '39x 71x 44x') + ')'),
        ('own name', 'value side', C, None, 'UNDECIDED: `[x = /\\d/ & (h: x)]`, the label being set named as a set inside its own setting (no sentence decides it)'),
    ]
    bad, und = [], set()
    for kind, pos, t, sent, outcome in rows:
        if sent is None:
            und.add((kind, pos)); print('   %-12s x %-22s | %s' % (kind, pos, outcome)); continue
        ok = norm(sent) in t
        if not ok: bad.append('%s x %s: deciding sentence missing: %s' % (kind, pos, sent[:60]))
        if kind == 'label only' and pos == 'pattern position' and 'and a BINDING elsewhere, except in pattern position a label of the definition with no binding of its name: `pattern(x)`' not in C:
            bad.append('label only x pattern position: syntax-summary exception 2 still says a BINDING elsewhere, no exception'); ok = False
        print('   %-12s x %-22s | %s | %s' % (kind, pos, ('"' + sent[:70] + '…"') if ok else 'SENTENCE MISSING', outcome[:330]))
    if und != GRID_UNDECIDED: bad.append('undecided cells %s, declared %s' % (sorted(und), sorted(GRID_UNDECIDED)))
    check('NAMEGRID1202H', not bad, '12 cells: 9 decided (each its sentence present; 6 runs, 1 compile error by ruling, 1 by this lane\'s application of label-reference, 1 under construction), 3 UNDECIDED printed (own name left of `:`, label only and own name on the value side)' if not bad else str(bad))

# ---------- RULING9_1202H ----------
def ruling9():
    core = NOW['core']
    if sab('s9'): core = core.replace("Ruled (domain-context): the label's domain is taken over", 'Ruled (domain-context):', 1)
    pc = norm(piece(core, 'core/conditions/form/optional-general'))
    ok = "Ruled (domain-context): the label's domain is taken over a match with any surrounding text, never the stretch alone" in pc
    check('RULING9_1202H', ok, '"the label\'s domain" at first use in domain-context\'s sentence (review r150 RULING-9, DOC)' if ok else 'the words are missing')

# ---------- CITES1202H ----------
def rec_range():
    heads = re.findall(r'^### (.*)$', REC, re.M); i, j = heads.index(TS), heads.index(END); return heads[i:j + 1]
def words(t):
    b = recblock(t); k = b.index('His words, verbatim: "') + len('His words, verbatim: "')
    return b[k:re.compile(r'"\.?\s+Class:').search(b, k).start()].replace('\n', ' ')
def cites():
    det = {'core': NOW['core_details'], 'lib': NOW['library_details'], 'parked': NOW['parked_details']}
    if sab('s10'): det['core'] = det['core'].replace('(record: "%s")' % TS, '(record: "x")', 1)
    bad, n = [], 0
    rng = rec_range()
    if rng != [TS, TB, TC, TM, TR, TN]: bad.append('range is %s' % rng)
    for t in rng:
        for tag in re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split():
            e = entry(det[tag.split('/')[0]], tag)
            item = [l for l in field(e or '', 'rulings').split('\n') if '(record: "%s")' % t in l]
            if not item: bad.append('not at %s: %s' % (tag, t[:50])); continue
            if t == TM:
                if not item[0].startswith('- 2026-12-02 (class: MANAGER, no owner words) (record:'): bad.append('the MANAGER entry not marked at %s' % tag); continue
            elif not item[0].startswith('- 2026-12-02 "%s" (record:' % words(t)): bad.append('his words not verbatim at %s: %s' % (tag, t[:40])); continue
            n += 1
    for tag, s in (('core/patterns/no-go-back', 'rx-skip-scope'), ('lib/builtin/pattern', 'bare-label-pattern'), ('lib/builtin/pattern', 'bare-label-clash'), ('lib/builtin/export', 'namespace-construction')):
        if not re.search(r'^slugs: .*\b%s\b' % s, entry(det[tag.split('/')[0]], tag), re.M): bad.append('slug %s missing at %s' % (s, tag))
    check('CITES1202H', not bad, '%d record entries in range (%s .. %s, END pinned at namespace-construction) cited at all %d tags, his words verbatim; the 4 slugs placed' % (len(rng), rng[0][:40], rng[-1][:40], n) if not bad else str(bad))

# ---------- HELD1202H ----------
HELD = ('tuple-parts', 'zero-bound-alone', 'restriction-limit-spelling', 'explicit default is written inside a computed value')
def held():
    base = {n: NOW[n] for n in BASE}
    if sab('s11'): base['core'] = base['core'] + '\ntuple-parts\n'
    moved = []
    for h in HELD:
        a = sum(OLD[n].count(h) for n in base); b = sum(t.count(h) for t in base.values())
        if a != b: moved.append((h, a, b))
    for v in ('(*COMMIT)', '(*PRUNE)', '(*THEN)'):
        for t in base.values():
            for m in re.finditer(re.escape(v), t):
                if not re.search(r'parked|refused', t[m.start():m.start() + 160]): moved.append(v + ' not parked: ' + t[m.start():m.start() + 60])
    check('HELD1202H', not moved, 'NOT RULED phrases unchanged in the base files; `(*COMMIT)`, `(*PRUNE)`, `(*THEN)` only parked or refused' if not moved else str(moved[:4]))

# ---------- LINT1202H ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s12'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT1202H', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC1202H', succ), ('RXSKIP1202H', rxskip), ('BARE1202H', bare), ('CAPCOPY1202H', capcopy), ('REC1202H', rec),
                ('READINGS1202H', readings), ('NAMESPACE1202H', namespace), ('NAMEGRID1202H', namegrid), ('RULING9_1202H', ruling9),
                ('CITES1202H', cites), ('HELD1202H', held), ('LINT1202H', lint)):
    print('== ' + name)
    try:
        f()
    except Exception as e:  # a crash is a FAIL of that check, never a silent pass
        check(name, False, 'crashed: %s: %s' % (type(e).__name__, e))
failed = [n for n, ok in RESULTS if not ok]
print('predfold1202h_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
