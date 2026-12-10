#!/usr/bin/env python3
r"""predfold1203_model.py -- lane predfold1203's evidence, the NEW CHAIN HEAD (successor of predfix151_model.py).

Cut f6015320e (lane/pred-rev28): the predicate manager's three direct folds of 2026-12-03 (named-group-binding-name,
one-label-rule, bare-name-in-hole). Premise (verified at the cut): pred_doc_lint "failed 0"; predfix151_model "20
checks, 4 failed (F1_151, PLACEMENT151, HELD151, SPREAD151)". The work: the manager's readings of one-label-rule and
bare-name-in-hole tested and folded (fold.py, run once), the four 2026-12-03 record entries cited at every tag they
name, the sweep of printed programs. The record range is PINNED: from NGB (named-group-binding-name: no) through
END = BNH (bare-name-in-hole: agree), the record's tail at the cut.

Checks (one plant per check, PREDFOLD1203_SABOTAGE=sN; document plants alter the documents' text in memory):
  SUCC1203      predfix151_model.py re-run (it re-runs the chain below it, each model its predecessor's); every FAIL
                line and its last line declared by their own text in predfold1203_succ_decl.tsv with a reason, none
                declared but unseen; the tracked tree unchanged by the run.     plant s1: an undeclared FAIL line
  CITES1203     the record range NGB..END is exactly [NGB, DIS, OLR, BNH]; each cited at every tag its `tags:` line
                names, his words verbatim (equal to the words pinned here); the three slugs placed.
                                                                  plant s2 (document): one citation dropped
  READINGS1203  each manager reading's verdict stated in the details (one-label-rule (1)-(4), the sweep,
                bare-name-in-hole's other positions, the clash bullet's old reading); named-group-binding-name's
                readings withdrawn as moot; the base restatements present and the replaced wording gone; every
                sentence a verdict quotes found in the base files.  plant s3 (document): a quoted sentence altered
  NAMEGRID1203  the bare-name grid by SPELLING (`[x = …]`, `(?<x>…)`, `(?<:x>…)`) x the name's state (no binding;
                a binding in scope; a hole's own binding) x read kind (pattern position, left of `:`, value side,
                the hole `${x}`), plus a binding only and the own name: 44 cells, each its deciding sentence (present)
                and a run where one applies (python3 -I re, the regex built from the program text; the three
                spellings equal; equal to the printed line where one exists); an undecided cell PRINTED.
                                                                  plant s4 (document): one-label-rule's sentence dropped
  HOLE1203      the lines "A bare label in a hole" and "Its text in a hole" re-run from their program text (python3
                -I re) and their PCRE spelling (libpcre2, both option sets); equal to the record's run.
                                                                  plant s5 (document): `12,12` HOLDS -> FAILS
  SWEEP1203     every label setting (`[x =`, `(?<x>`, `(?<:x>`, `(?P<x>`, `(?'x'`, a sent `->x`) in the base files
                named like a first-level name (read from core/modules/default-set's own text) or a binding of the
                same line: in a printed program only on a line about the error, in prose only in a sentence about it.
                                                                  plant s6 (document): a printed `(?<count>…)` line
  HELD1203      NOT RULED stays unruled: the warning on a group named like a binding; the other hole positions (the
                manager's reading); binding-own-name to ask; predfix151's HELD phrases unchanged vs the cut.
                                                                  plant s7 (document): "the manager's reading" dropped
  PLACEMENT1203 the "placement" census of the six files against the cut, each move declared with its reason.
                                                                  plant s8 (document): a "placement" added
  LINT1203      pred_doc_lint ends "failed 0".                    plant s9: the verdict line replaced
Verdict: the last line `predfold1203_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT = 'f6015320e'
SAB = set(os.environ.get('PREDFOLD1203_SABOTAGE', '').split(',')) - {''}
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
NGB = '2026-12-03 OWNER RULING — named-group-binding-name: no (a named group in rx text is not covered by label-rhs-binding)'
DIS = '2026-12-03 OWNER DISCUSSION — named-group-binding-name: reservations (legality depends on the spelling of the label setting)'
OLR = "2026-12-03 OWNER RULING — one-label-rule: yes (a label may not share a binding's name in scope, however it is set; named-group-binding-name reversed)"
BNH = '2026-12-03 OWNER RULING — bare-name-in-hole: agree (a bare label in a pattern-position hole is its pattern)'
END = BNH
# his words, pinned from the brief (each must equal the record's "His words, verbatim:" text)
WORDS = {NGB: 'named-group-binding-name: no',
         DIS: 'named-group-binding-name: I admit I have reservations about this one. It means the behavior depends on how you spell the label setting',
         OLR: 'one-label-rule: yes.',
         BNH: 'bare-name-in-hole: agree. the label would be a pattern in the hole'}
CLASS = {DIS: 'DISCUSSION'}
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
FIELDS = ('slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history')
def field(seg, name):
    k = seg.find('\n%s:' % name)
    if k < 0: return ''
    ks = [x for x in (seg.find('\n' + f + ':', k + 1) for f in FIELDS) if x > k]
    return seg[k:min(ks) if ks else len(seg)]
def recblock(title):
    i = REC.index('### ' + title + '\n'); j = REC.find('\n### ', i + 1); return REC[i:j if j > 0 else len(REC)]
def his_words(title):
    b = recblock(title); k = b.index('His words, verbatim:') + len('His words, verbatim:')
    k = b.index('"', k) + 1; return b[k:re.compile(r'"\.?\s+Class:').search(b, k).start()].replace('\n', ' ')
def line(pc, name):
    ls = [l for l in pc.split('\n') if l.startswith(name + ':')]; assert len(ls) == 1, (name, len(ls)); return ls[0]
DET = {'core': 'core_details', 'lib': 'library_details', 'parked': 'parked_details'}
def det_of(tag, now): return now[DET[tag.split('/')[0]]]

# ---------- answers (the predicate engines' modes by python3 re, every end tried, the condition per candidate) ----------
def fa_fmt(spans, s): return '[' + ', '.join('`%s`@%d' % (s[i:j], i) for i, j in spans) + ']'
def se_fmt(sp, s): return 'FAILS' if sp is None else '`%s`@%d' % (s[sp[0]:sp[1]], sp[0])
def claims(l):
    out = []
    w = re.search(r'WHOLE (.*?) / SEARCHED', l).group(1)
    for s, v in re.findall(r'`([^`]*)` (HOLDS|FAILS)', w): out.append(('WHOLE', s, v))
    m = re.search(r'SEARCHED `([^`]*)` (`[^`]*`@\d+|FAILS)', l); out.append(('SEARCHED', m.group(1), m.group(2)))
    m = re.search(r'FIND-ALL `([^`]*)` (\[[^\]]*\])', l); out.append(('FIND-ALL', m.group(1), m.group(2)))
    return out
def prog_of(l):
    m = re.search(r'\(`(.*?)`[:;) ]', l); return m.group(1) if m else None
class CondRx:
    def __init__(self, pat, cond=lambda m: True): self.pat, self.rx, self.cond = pat, re.compile(pat), cond
    def at(self, s, i, whole):
        for j in range(len(s), i - 1, -1):
            if whole and j != len(s): continue
            m = self.rx.fullmatch(s, i, j)
            if m and self.cond(m): return (i, j)
        return None
    def whole(self, s): return self.at(s, 0, True) is not None
    def search(self, s):
        for i in range(len(s) + 1):
            r = self.at(s, i, False)
            if r: return r
    def findall(self, s):
        out, pos = [], 0
        while pos <= len(s):
            r = None
            for i in range(pos, len(s) + 1):
                r = self.at(s, i, False)
                if r: break
            if not r: break
            out.append(r); pos = r[1] if r[1] > r[0] else r[1] + 1
        return out
class PcRx:
    def __init__(self, p): self.rx = P.Pcre(p)
    def whole(self, s): return self.rx.whole(s)
    def search(self, s):
        r = self.rx.search(s); return (r[0], r[1]) if r else None
    def findall(self, s): return [(a, b) for a, b, _ in self.rx.findall(s)]
def answer(rx, mode, s):
    return ('HOLDS' if rx.whole(s) else 'FAILS') if mode == 'WHOLE' else se_fmt(rx.search(s), s) if mode == 'SEARCHED' else fa_fmt(rx.findall(s), s)
def run_line(rx, l):
    c = claims(l); return [answer(rx, m, s) for m, s, _ in c], [v for _, _, v in c]
def run_claims(rx, cl): return [answer(rx, m, s) for m, s, _ in cl]
def tri(rx, s1, s2, s3): return 'WHOLE `%s` %s / SEARCHED `%s` %s / FIND-ALL `%s` %s' % (s1, answer(rx, 'WHOLE', s1), s2, answer(rx, 'SEARCHED', s2), s3, answer(rx, 'FIND-ALL', s3))
def with_opts(f):
    keep = P.BASE_OPTS; out = {}
    try:
        for o, on in ((keep, 'no-auto-possess+no-start-optimize'), (0, 'default')):
            P.BASE_OPTS = o; out[on] = f()
    finally:
        P.BASE_OPTS = keep
    return out

# ---------- the translator: a printed program's text -> (python regex, condition) ----------
# The grammar the grid and the hole lines use, nothing more: items joined by ` .. `, an optional ` & (h: C)`.
# An item is `[x = /r/]`, `/r/`, `"lit"` or a bare name (a label: its pattern; a binding: its value). Inside rx text
# `(?<x>` and `(?<:x>` are a label's group, `${x}` the label's pattern, `${$x}` its text. C is `<n`, a bare name
# (its pattern) or `$x` (its text).
def group_body(rx, k):
    depth, i = 1, k
    while depth:
        c = rx[i]
        if c == '\\': i += 2; continue
        if c == '[':
            i += 1
            while rx[i] != ']': i += 2 if rx[i] == '\\' else 1
        elif c == '(': depth += 1
        elif c == ')': depth -= 1
        i += 1
    return rx[k:i - 1]
def tr_rx(rx, lab, binds):
    rx = re.sub(r'\(\?<:?(\w+)>', r'(?P<\1>', rx)
    for m in re.finditer(r'\(\?P<(\w+)>', rx): lab[m.group(1)] = group_body(rx, m.end())
    rx = re.sub(r'\$\{\$(\w+)\}', r'(?P=\1)', rx)
    return re.sub(r'\$\{(\w+)\}', lambda m: '(?:%s)' % (lab[m.group(1)] if m.group(1) in lab else binds[m.group(1)]), rx)
def translate(prog, binds=None):
    binds = binds or {}
    m = re.fullmatch(r'(.*?)(?: & \((\w+): (.*)\))?', prog)
    pat, cl, cv = m.groups(); lab, out = {}, []
    for it in pat.split(' .. '):
        mm = re.fullmatch(r'\[(\w+) = /(.*)/\]', it)
        if mm:
            body = tr_rx(mm.group(2), lab, binds); lab[mm.group(1)] = body; out.append('(?P<%s>%s)' % (mm.group(1), body)); continue
        mm = re.fullmatch(r'/(.*)/', it)
        if mm: out.append(tr_rx(mm.group(1), lab, binds)); continue
        mm = re.fullmatch(r'"(.*)"', it)
        if mm: out.append(re.escape(mm.group(1))); continue
        assert re.fullmatch(r'\w+', it), it
        out.append('(?:%s)' % (lab[it] if it in lab else binds[it]))
    cond = lambda m: True
    if cl:
        if re.fullmatch(r'<\d+', cv): n = int(cv[1:]); cond = lambda m: m.group(cl) is not None and int(m.group(cl)) < n
        elif cv.startswith('$'): cond = lambda m: m.group(cl) is not None and m.group(cl) == m.group(cv[1:])
        else:
            p = lab[cv] if cv in lab else binds[cv]; cond = lambda m: m.group(cl) is not None and re.fullmatch(p, m.group(cl)) is not None
    return CondRx(''.join(out), cond)

# ---------- SUCC1203 ----------
def tracked_state():
    return subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True).stdout
def succ():
    g = os.path.join(LANES, 'predfix151_evidence', 'predfix151_model.py')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1203_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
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
    print('   predfix151_model: rc %d; last line: %s' % (p.returncode, out[-1][:200]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:300])
    for s in stale: print('   NOT SEEN: %s' % s[:300])
    bad = []
    if und or stale or noreason or last != [out[-1]] or p.returncode == 0: bad.append('%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1][:120]))
    if before != after: bad.append('the run changed tracked files: %s' % after)
    check('SUCC1203', not bad, 'predfix151_model: %d FAIL lines, each declared by its text with a reason; last "%s"; tracked tree unchanged by the run' % (len(fails), out[-1]) if not bad else str(bad))

# ---------- CITES1203 ----------
def rec_range():
    heads = re.findall(r'^### (.*)$', REC, re.M); i, j = heads.index(NGB), heads.index(END); return heads[i:j + 1], heads[-1]
def cites():
    now = dict(NOW)
    if sab('s2'): now['core_details'] = now['core_details'].replace('(record: "%s")' % BNH, '(record: "x")', 1)
    bad, n, ntags = [], 0, 0
    rng, tail = rec_range()
    if rng != [NGB, DIS, OLR, BNH]: bad.append('range is %s' % rng)
    for t in rng:
        if norm(his_words(t)) != norm(WORDS[t]): bad.append('the record\'s words differ from the pinned: %s' % t[:40])
        tags = re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split()
        for tag in tags:
            ntags += 1
            e = entry(det_of(tag, now), tag)
            item = [l for l in field(e or '', 'rulings').split('\n') if '(record: "%s")' % t in l]
            if not item: bad.append('not at %s: %s' % (tag, t[:50])); continue
            it = item[0]
            if not it.startswith('- 2026-12-03 '): bad.append('the date at %s' % tag)
            if t in CLASS and '(class: %s)' % CLASS[t] not in it: bad.append('class missing at %s' % tag)
            if '"%s"' % WORDS[t] not in it: bad.append('his words not verbatim at %s: %s' % (tag, t[:40])); continue
            n += 1
    for tag, s in (('core/labels/paths/argument-default', 'named-group-binding-name'), ('core/labels/paths/argument-default', 'one-label-rule'), ('lib/builtin/pattern', 'bare-name-in-hole')):
        if not re.search(r'^slugs: .*\b%s\b' % s, entry(det_of(tag, now), tag), re.M): bad.append('slug %s missing at %s' % (s, tag))
    check('CITES1203', not bad, '%d record entries in range (%s .. %s; END pinned, the record\'s tail at this run: %s) cited at all %d of %d tags, his words verbatim (equal to the pinned words); 3 slugs placed' % (len(rng), rng[0][:45], rng[-1][:45], 'END' if tail == END else 'a later entry', n, ntags) if not bad else str(bad))

# ---------- READINGS1203 ----------
QUOTED = (  # every sentence a verdict quotes, and the base piece it is quoted from
    ('core', 'core/holes/count', 'A member that is not a count (text, a negative number) is a compile error'),
    ('core', 'core/holes/option', 'several values, no value, or a value outside the set are compile errors'),
    ('core', 'core/holes/class', 'hole values are text'),
    ('core', 'core/holes/value/other-positions', 'A read `$y` in a count position is under construction; in a class member or a range end its meaning is not stated; in an option position it is the option hole\'s compile error'),
    ('core', 'core/labels/label-only-group', 'It is to rx text what `[x = A]` is to the expression level: a label, no capture'),
    ('core', 'core/labels/label-only-group', 'it is a label under every label rule'),
    ('core', 'core/operators/bindings', 'an inner binding or parameter of any name, a provided one included, hides the outer one inside its scope'),
    ('core', 'core/modules/default-set', 'a name a later release adds can so break a `{*}` program'),
    ('core', 'core/operators/statements', '`${ d := /\\d/ ; d .. "-" .. d }`'),
    ('core', 'core/diagnostics/errors', 'write B(A): the placed binding is read as A'))
VERDICTS = (('core/labels/paths/argument-default', '(1) the error names the binding and offers a rename or naming the imports — UNTESTABLE'),
            ('core/labels/paths/argument-default', 'without the label being set in that binding\'s scope — SUPPORTED, and a case REMAINS'),
            ('core/labels/paths/argument-default', '(3) the label-only group `(?<:x>…)` is covered alike — SUPPORTED'),
            ('core/labels/paths/argument-default', '(4) a name a later release adds can break a `{*}` program through a named group too — SUPPORTED'),
            ('core/labels/paths/argument-default', 'The SWEEP: no printed program of core.md, library.md or parked.md sets a label'),
            ('core/labels/paths/argument-default', '[WITHDRAWN as moot: named-group-binding-name REVERSED by one-label-rule, 2026-12-03; never tested]'),
            ('lib/builtin/pattern', 'a bare label is a compile error naming `$x` — NOT SUPPORTED as worded, RESTATED'),
            ('lib/builtin/pattern', '— NOT SUPPORTED after one-label-rule'),
            ('lib/builtin/pattern', '`${x}` as `(?:\\d+)` — SUPPORTED as run'),
            ('lib/builtin/pattern', 'in a hole `${x}` UNDECIDED [RULED 2026-12-03 by bare-name-in-hole: its pattern]'),
            ('core/operators/statements', '`pcrec.label.hidden` fires only where a binding\'s scope does not reach the label\'s setting'),
            ('core/diagnostics/warnings', 'the row `pcrec.label.hidden`: its second case'))
NEWBASE = (('library', 'lib/builtin/pattern', 'a bare label is a compile error, a pattern being no value those positions take (the manager\'s reading); the message cannot offer `$x` there'),
           ('library', 'lib/builtin/pattern', 'A label SET to the name of a binding in scope, however set (`[A = A]`, `(?<A>…)`, `(?<:A>…)`), is a compile error before any clash (ruled, label-rhs-binding and one-label-rule'),
           ('library', 'lib/builtin/pattern', 'so the clash keeps only a binding whose scope does not reach the label\'s setting, a hole\'s own binding its one case today'),
           ('core', 'core/operators/statements', 'whose scope does not reach the label\'s setting, a hole\'s own binding its one case today'),
           ('core', 'core/diagnostics/warnings', 'set where the binding is in scope (a name a library adds under `{*} := sys.import(…)` included) it is the compile error instead, one-label-rule'),
           ('core', 'core/diagnostics/errors', 'a label set to the name of a binding in scope, however set (`B([A = A])`, a named group `(?<A>…)`; one-label-rule)'),
           ('core', 'core/labels/paths/argument-default', 'Ruled (one-label-rule): the rule holds however the label is set'),
           ('core', 'core/holes/pattern', 'A bare label in the hole is its pattern, `/${x}/` as `x` (ruled, bare-name-in-hole'),
           ('core', 'core/holes/value', 'A bare label `${x}` is its pattern, not its text (ruled, bare-name-in-hole'))
GONE = ('a bare label is a compile error naming `$x`', 'so the clash keeps only names entering scope from outside the definition',
        'and for binding names on a library adding one under', 'against a binding of the same name; a binding name a library adds under')
def readings():
    now = dict(NOW)
    if sab('s3'): now['core'] = now['core'].replace('hole values are text', 'hole values are literal text', 1)
    bad = []
    for f, tag, q in QUOTED:
        if norm(q) not in norm(piece(now[f], tag)): bad.append('quoted sentence not in %s: %s' % (tag, q[:50]))
    for tag, v in VERDICTS:
        rd = norm(field(entry(det_of(tag, now), tag), 'readings'))
        if norm(v) not in rd: bad.append('verdict missing at %s: %s' % (tag, v[:50]))
    if 'his "however the label is set" (the asked statement of one-label-rule)' not in now['core_details'] or 'however the label is set' not in recblock(OLR): bad.append('the asked statement')
    for f, tag, s in NEWBASE:
        if norm(s) not in norm(piece(now[f], tag)): bad.append('%s lacks: %s' % (tag, s[:50]))
    for s in GONE:
        for f in BASE:
            if norm(s) in norm(now[f]): bad.append('%s still says: %s' % (f, s[:50]))
    for tag in ('core/labels/paths/argument-default', 'lib/builtin/pattern'):
        ev = field(entry(det_of(tag, now), tag), 'evidence')
        if re.search(r'^- \((named-group|one-label-rule|bare-name-in-hole)', ev, re.M): bad.append('a readings item left under evidence: at ' + tag)
    check('READINGS1203', not bad, '%d verdicts stated (one-label-rule (1) UNTESTABLE, (2) SUPPORTED with a case remaining, (3) SUPPORTED, (4) SUPPORTED; the sweep; bare-name-in-hole\'s other positions NOT SUPPORTED as worded, restated; the clash bullet\'s old reading NOT SUPPORTED, restated; the hole run SUPPORTED; the F11 PLAN cell RULED; label.hidden at statements and warnings); named-group-binding-name\'s readings withdrawn as moot; %d base restatements present, %d replaced wordings gone; %d quoted sentences found in their pieces' % (len(VERDICTS), len(NEWBASE), len(GONE), len(QUOTED)) if not bad else str(bad))

# ---------- NAMEGRID1203 ----------
SPELL = (('[x = …]', lambda p: '[x = /%s/]' % p), ('(?<x>…)', lambda p: '/(?<x>%s)/' % p), ('(?<:x>…)', lambda p: '/(?<:x>%s)/' % p))
KINDS = ('pattern position', 'left of `:`', 'value side', 'hole `${x}`')
def namegrid():
    now = dict(NOW)
    OLRS = 'Ruled (one-label-rule): the rule holds however the label is set: a named group in rx text (`(?<count>…)` under `{*} := pcrec`) named like a binding in scope is the same compile error as `[count = …]`'
    if sab('s4'): now['core'] = now['core'].replace(OLRS, 'Ruled (one-label-rule): x', 1)
    C, L = norm(now['core']), norm(now['library'])
    form = piece(now['core'], 'core/conditions/form'); pat = piece(now['library'], 'lib/builtin/pattern')
    printed = {'pattern position': line(pat, 'A bare label'), 'hole `${x}`': line(pat, 'A bare label in a hole'), 'value side': line(form, "A label's pattern on the value side")}
    bad, cells, nrun, nerr, nundec, nreading = [], [], 0, 0, 0, 0
    def cell(spell, state, kind, src, sent, outcome):
        ok = sent is None or norm(sent) in src
        if not ok: bad.append('%s x %s x %s: deciding sentence missing: %s' % (spell, state, kind, sent[:60]))
        cells.append((spell, state, kind, 'UNDECIDED' if sent is None else ('"' + sent[:56] + '…"') if ok else 'SENTENCE MISSING', outcome))
    LO = ("in pattern position a bare name that is a label written in the definition (a part label or a named group; the manager's reading of the ruled words), with no binding of that name in scope, is `pattern(x)`",
          'Ruled (bare-name-conditions), his table: left of `:` a bare label is the PLACEMENT, the group where it is set, its text tested',
          'On the value side a bare name only a label is its PATTERN',
          'Ruled (bare-name-in-hole): inside a pattern-position hole a bare label is its pattern too, `/${x}/` as `x`')
    LOSRC = (L, C, C, L)
    # 1. a label, no binding of its name: three spellings, run; equal across spellings and to the printed line
    for k, kind in enumerate(KINDS):
        res = {}
        for sp, mk in SPELL:
            if kind == 'pattern position': prog = '%s .. "," .. x' % mk('\\d+'); cl = claims(printed[kind])
            elif kind == 'hole `${x}`': prog = '%s .. "," .. /${x}/' % mk('\\d+'); cl = claims(printed[kind])
            elif kind == 'left of `:`': prog = '%s .. "x" & (x: <5)' % mk('\\d'); cl = [('WHOLE', '3x', ''), ('WHOLE', '7x', ''), ('SEARCHED', 'a7x 3x', ''), ('FIND-ALL', '3x 7x 4x', '')]
            else: prog = '/(?<h>\\d)/ .. %s & (h: x)' % mk('[5-9]'); cl = claims(printed[kind])
            rx = translate(prog); got = run_claims(rx, cl); res[sp] = got; nrun += 1
            note = ''
            if kind in printed:
                want = [v for _, _, v in cl]
                if got != want: bad.append('%s x %s: run %s, printed %s' % (sp, kind, got, want))
                note = ' (= the printed line)'
            sent = LO[k] if not (sp == '(?<:x>…)') else LO[k]
            cell(sp, 'label, no binding', kind, LOSRC[k], sent, '`%s`: %s%s%s' % (prog, ' / '.join('%s `%s` %s' % (m, s, g) for (m, s, _), g in zip(cl, got)), note,
                 ' (the label-only group a named group in rx text: a reading, core/labels/label-only-group)' if sp == '(?<:x>…)' else ''))
        if len({tuple(v) for v in res.values()}) != 1: bad.append('%s: the spellings answer differently: %s' % (kind, res))
    # 2. a label and a binding of its name in scope where the label is set: the one-label-rule compile error
    OLRL = 'the label-only group `(?<:x>…)` alike, the manager\'s reading'
    MOVED = {('[x = …]', 'pattern position'): 'deciding sentence MOVED: at predfix151 bare-label-clash (NAMEGRID151 "both x pattern position"), the same compile error kind',
             ('(?<x>…)', 'left of `:`'): 'ANSWER MOVED: at predfix151 the placement (NAMEGRID151 "both x left of `:`", `/(?<h>\\d)x/ & (h: <5)`, h := `/z/`): ' + tri(translate('/(?<h>\\d)x/ & (h: <5)'), '3x', 'a7x 3x', '3x 7x 4x'),
             ('(?<x>…)', 'value side'): 'deciding sentence MOVED: at predfix151 the clash (NAMEGRID151 "both x value side"), the same compile error kind'}
    for kind in KINDS:
        for sp, mk in SPELL:
            prog = {'pattern position': '%s .. "," .. x', 'hole `${x}`': '%s .. "," .. /${x}/', 'left of `:`': '%s .. "x" & (x: <5)', 'value side': '/(?<h>\\d)/ .. %s & (h: x)'}[kind] % mk('\\d')
            sent = OLRS if sp != '(?<:x>…)' else OLRL
            nerr += 1
            cell(sp, 'label + binding in scope', kind, C, sent, 'compile error at the setting (`%s` with x := `/\\w/` in scope)%s' % (prog, ('; ' + MOVED[(sp, kind)]) if (sp, kind) in MOVED else ''))
    # 3. a label and a hole's own binding (its scope the hole, not the setting): the case the clash keeps
    HOLE = "so the clash keeps only a binding whose scope does not reach the label's setting, a hole's own binding its one case today"
    for kind in KINDS:
        for sp, mk in SPELL:
            if kind == 'pattern position':
                cell(sp, "label + a hole's own binding", kind, L, HOLE, "n/a outside the hole: the binding's scope is the hole (the cell `hole ${x}` is this read)")
            elif kind == 'hole `${x}`':
                nerr += 1; cell(sp, "label + a hole's own binding", kind, L, HOLE, 'the clash compile error (`%s .. "," .. /${ x := /\\w/ ; x }/`)' % mk('\\d+'))
            elif kind == 'left of `:`':
                nreading += 1; cell(sp, "label + a hole's own binding", kind, C, 'a name both is the placement', 'the placement, by the table\'s "both" row (`%s .. /${ x := /\\w/ ; (x: <5) }/`; a reading, not run: a condition in a hole beside its own binding)' % mk('\\d'))
            else:
                nerr += 1; cell(sp, "label + a hole's own binding", kind, C, 'both the clash compile error', 'the clash compile error (`/(?<h>\\d)/ .. %s .. /${ x := /\\w/ ; (h: x) }/`)' % mk('[5-9]'))
    # 4. a binding only (no label of the name)
    B = {'x': '\\d+'}
    r_pp = translate('x .. "," .. x', B); nrun += 1
    pp = run_claims(r_pp, claims(printed['pattern position']))
    cell('—', 'binding only', 'pattern position', C, 'A bare name is a LABEL in a label slot (left of `:` or `?:`, left of the labelling `=`, in an export list, a symbol or reference argument its callee\'s head declares) and a BINDING elsewhere',
         '`x .. "," .. x`, x := `/\\d+/`: ' + ' / '.join('%s `%s` %s' % (m, s, g) for (m, s, _), g in zip(claims(printed['pattern position']), pp)))
    cell('—', 'binding only', 'left of `:`', C, 'a name only a binding there is a compile error', 'compile error (`/\\dx/ & (x: "1")`, x := `/\\d/`)'); nerr += 1
    vs = translate('/(?<h>\\d)x/ & (h: x)', {'x': '[0-4]'}); nrun += 1
    cell('—', 'binding only', 'value side', C, 'a binding its value', '`/(?<h>\\d)x/ & (h: x)`, x := `/[0-4]/`: ' + tri(vs, '3x', 'a7x 3x', '3x 7x 4x'))
    hb = translate('x .. "," .. /${x}/', B); nrun += 1
    cell('—', 'binding only', 'hole `${x}`', C, 'In a pattern position a hole is the inserted pattern as a whole in a non-capturing group, `(?:X)`, matched in place',
         '`x .. "," .. /${x}/`, x := `/\\d+/`, as `(?:\\d+),(?:\\d+)`: ' + ' / '.join('%s `%s` %s' % (m, s, g) for (m, s, _), g in zip(claims(printed['pattern position']), run_claims(hb, claims(printed['pattern position'])))))
    if pp != run_claims(hb, claims(printed['pattern position'])): bad.append('binding only: the hole differs from pattern position')
    # 5. the own name
    rec = PcRx('(?<x>a(?&x)?b)')
    cell('—', 'own name', 'pattern position', L, 'Ruled, UNDER CONSTRUCTION (own-name recursion): inside `[x = …x…]` the inner bare `x` is x itself, recursively',
         'under construction (`[x = "a" .. x? .. "b"]`, the meaning to come, PCRE `(?<x>a(?&x)?b)`: ' + ' / '.join(answer(rec, m, s) for m, s in (('WHOLE', 'aabb'), ('SEARCHED', 'xaaabbb'), ('FIND-ALL', 'ab aabb aab'))) + ')')
    own = translate('[x = /\\d/] & (x: <5)'); nrun += 1
    cell('—', 'own name', 'left of `:`', C, "a label's own name inside `[x = …]` is its own placement, as the condition written outside",
         '`[x = /\\d/ & (x: <5)]` as `[x = /\\d/] & (x: <5)`: ' + tri(own, '3', '7 3', '3 7 4'))
    cell('—', 'own name', 'value side', C, "the label's own name recursion (under construction)", 'under construction (`[x = /\\d/ & (h: x)]`)')
    nundec += 1
    cell('—', 'own name', 'hole `${x}`', C, None, 'UNDECIDED: `[x = "a" .. /${x}/? .. "b"]` — no sentence joins bare-name-in-hole and own-name recursion; by the letter of both, recursion (under construction); printed, not decided here')
    for sp, st, kind, s, o in cells: print('   %-9s %-28s x %-16s | %s | %s' % (sp, st, kind, s, o[:420]))
    check('NAMEGRID1203', not bad, '%d cells (3 spellings x 3 states x 4 read kinds, a binding only x 4, the own name x 4), each its deciding sentence present or printed UNDECIDED (%d); %d runs (the three spellings equal in every read kind; equal to the printed lines "A bare label", "A bare label in a hole", "A label\'s pattern on the value side"), %d compile errors, %d readings not run; 1 ANSWER MOVED (`(?<x>…)` + binding x left of `:`, the placement at predfix151, now the one-label-rule error), 2 deciding sentences moved' % (len(cells), nundec, nrun, nerr, nreading) if not bad else str(bad))

# ---------- HOLE1203 ----------
HOLE_LINES = (('A bare label in a hole', '[x = /\\d+/] .. "," .. /${x}/', '(?<x>\\d+),(?:\\d+)',
               "WHOLE `12,345` HOLDS, `12,12` HOLDS / SEARCHED `a 12,345 7,7` `12,345`@2 / FIND-ALL `1,2 3,3 45,6` [`1,2`@0, `3,3`@4, `45,6`@8]"),
              ('Its text in a hole', '[x = /\\d+/] .. "," .. /${$x}/', '(?<x>\\d+),\\k<x>',
               "WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `7,7`@9 / FIND-ALL [`3,3`@4]"))
def hole():
    lib = NOW['library']
    if sab('s5'): lib = lib.replace('A bare label in a hole: WHOLE `12,345` HOLDS, `12,12` HOLDS', 'A bare label in a hole: WHOLE `12,345` HOLDS, `12,12` FAILS', 1)
    pc = piece(lib, 'lib/builtin/pattern'); bad, outs = [], []
    rb = norm(recblock(BNH))
    for name, prog, pcre, rectxt in HOLE_LINES:
        l = line(pc, name)
        if prog_of(l) != prog: bad.append('%s: program %r' % (name, prog_of(l)))
        if '`%s` is `%s`' % (prog, pcre) not in l: bad.append('%s: the PCRE spelling' % name)
        rx = translate(prog); got, want = run_line(rx, l)
        if got != want: bad.append('%s: run %s, printed %s' % (name, got, want))
        pr = with_opts(lambda: run_line(PcRx(pcre), l)[0])
        for o, v in pr.items():
            if v != want: bad.append('%s: libpcre2 (%s) %s' % (name, o, v))
        if norm(rectxt) not in rb: bad.append('%s: the record\'s run text not found' % name)
        for g in got:   # every answer of the run appears in the record's text of that line
            if g not in ('HOLDS', 'FAILS') and g not in rectxt: bad.append('%s: %s not in the record' % (name, g))
        wh = [(s, g) for (m, s, _), g in zip(claims(l), got) if m == 'WHOLE']
        for s, g in wh:
            if '`%s` %s' % (s, g) not in rectxt: bad.append('%s: WHOLE `%s` %s not in the record' % (name, s, g))
        outs.append('`%s` (regex %s): %s' % (prog, rx.pat, ' / '.join(got)))
    for o in outs: print('   ' + o)
    check('HOLE1203', not bad, 'the two lines re-run from their program text (python3 -I re) and their PCRE spelling (libpcre2 %s, both option sets), equal to the printed answers and to the record\'s run' % P.version() if not bad else str(bad))

# ---------- SWEEP1203 ----------
SETRE = r"\[\s*(\w+)\s*=(?!=)|\(\?<:?(\w+)>|\(\?P<(\w+)>|\(\?'(\w+)'|(?<![\w(])->(\w+)"
def first_level(core):
    """the names `{*} := pcrec` brings, read from core/modules/default-set's own text: the table's "first level" and
    "as today" rows, the family names, the manager's list of names the table did not place, and `pcrec` itself"""
    pc = piece(core, 'core/modules/default-set'); names = {'pcrec'}
    for l in pc.split('\n'):
        if l.startswith('| first level |') or l.startswith('| as today |'):
            for g in re.findall(r'`([^`]*)`', l.split('|')[2]): names.update(g.split())
        m = re.match(r'\| family `(\w+)` \|', l)
        if m: names.add(m.group(1))
        if l.startswith('| `sys` |'): names.add('sys')
    m = re.search(r'by the criterion:\s+(.*?)\s+at the first level', pc, re.S)
    names.update(re.findall(r'`(\w+)`', m.group(1)))
    return names
def heads_of(l):  # the parameters a head on this line declares (`B(x) :=`, `A(->l) :=`): theirs, not a label set
    return {n for h in re.findall(r'\w+\(([^()]*)\) :=', l) for n in re.findall(r'(?:->)?(\w+)', h)}
def sweep():
    base = {n: NOW[n] for n in BASE}
    if sab('s6'): base['core'] = base['core'].replace('\n### ', '\nPlanted: WHOLE `3 items` HOLDS / SEARCHED `12 items` `2 items`@1 / FIND-ALL `3 items` [`3 items`@0] (`/(?<count>\\d+) items/ & (count: <5)`)\n\n### ', 1)
    FIRST = first_level(base['core'])
    bad, hits, nset = [], [], 0
    for f, txt in base.items():
        tag, infence = '', False
        for i, l in enumerate(txt.split('\n'), 1):
            m = re.match(r'^### .*\[(\S+)\]', l)
            if m: tag = m.group(1)
            printed = (' WHOLE ' in l or ': modes: ' in l) and not l.startswith('- ')
            binds = set(re.findall(r'(\w+)(?:\([^)]*\))? :=', l)) - heads_of(l)
            for mm in re.finditer(SETRE, l):
                nset += 1
                nm = [g for g in mm.groups() if g][0]
                if mm.group(5) and (nm in heads_of(l) or re.search(r'\w+ := ->%s' % nm, l)): continue   # a head's parameter or a symbol passed on, not a new label
                if nm in FIRST or nm in binds:
                    sent = re.split(r'(?<=[.;])\s', l)
                    s = [x for x in sent if mm.group(0) in x]; s = s[0] if s else l
                    about = 'compile error' in s or 'compile error' in l and printed
                    quoted = 'his example: `[ hits = occurences' in l and not about
                    hits.append((f, tag, nm, 'printed' if printed else 'prose', 'his words quoted' if quoted else 'about the error' if about else 'NOT about the error'))
                    if not about and not quoted: bad.append('%s %s line %d sets `%s` (%s): %s' % (f, tag, i, nm, 'printed' if printed else 'prose', l[max(0, mm.start() - 40):mm.end() + 40]))
    for h in hits: print('   %-8s %-40s `%s` %-7s %s' % h)
    pr = [h for h in hits if h[3] == 'printed']; q = [h for h in hits if h[4] == 'his words quoted']
    check('SWEEP1203', not bad, '%d label settings scanned in the base files (regex %s); %d first-level names read from default-set; %d named like one or a binding of the same line: %d printed, each a line that IS the compile error (%s), %d prose, each in a sentence about the error, and %d his quoted words; no printed program with answers sets such a label, so no answer moves' % (nset, SETRE, len(FIRST), len(hits), len(pr), ', '.join('%s `%s`' % (h[1], h[2]) for h in pr), len(hits) - len(pr) - len(q), len(q)) if not bad else str(bad))

# ---------- HELD1203 ----------
HELD = ('tuple-parts', 'zero-bound-alone', 'restriction-limit-spelling', 'explicit default is written inside a computed value')
def held():
    base = {n: NOW[n] for n in BASE}
    if sab('s7'): base['library'] = base['library'].replace("a pattern being no value those positions take (the manager's reading)", 'a pattern being no value those positions take', 1)
    bad = []
    for h in HELD:
        a = sum(OLD[n].count(h) for n in BASE); b = sum(t.count(h) for t in base.values())
        if a != b: bad.append((h, a, b))
    B = ' '.join(norm(t) for t in base.values())
    if 'NOT ruled: a warning, off by default, on a group named like a binding' not in norm(recblock(NGB)): bad.append('the record moved')
    for s in ('group named like a binding', 'groups named like a binding', 'group named like one'):
        if s in B: bad.append('a sentence on the unruled warning: ' + s)
    hb = [x for x in re.split(r'(?<=\.)\s', norm(piece(base['library'], 'lib/builtin/pattern'))) if 'other hole positions' in x]
    if len(hb) != 1 or "(the manager's reading)" not in hb[0]: bad.append('the other hole positions not marked the manager\'s reading')
    if 'Ruled (bare-name-in-hole): inside a pattern-position hole a bare label is its pattern too' not in B: bad.append('bare-name-in-hole not stated as ruled')
    if re.search(r'(?i)ruled[^.;]{0,3}\(?binding-own-name', B): bad.append('binding-own-name written as ruled')
    if 'binding-own-name, to ask when recursion\'s meaning is built' not in B: bad.append('binding-own-name not marked to ask')
    if re.search(r'(?i)ruled[^.;]{0,30}label-only group', B) and "(the label-only group `(?<:x>…)` alike, the manager's reading)" not in B: bad.append('the label-only group written as ruled')
    check('HELD1203', not bad, 'NOT RULED kept: no sentence on a warning for a group named like a binding; the other hole positions the manager\'s reading; the label-only group under one-label-rule the manager\'s reading; binding-own-name to ask; predfix151\'s HELD phrases (%s) unchanged vs the cut' % ', '.join(HELD) if not bad else str(bad[:4]))

# ---------- PLACEMENT1203 ----------
def census(texts):
    out = {}
    for f, t in texts.items():
        tag = '(head)'
        for l in t.split('\n'):
            m = re.match(r'^##+ (?:.*\[((?:core|lib|parked)/[^\]]+)\]|((?:core|lib|parked)/\S+) — )', l)
            if m: tag = m.group(1) or m.group(2)
            n = len(re.findall(r'(?i)placement', l))
            if n: out[(f, tag)] = out.get((f, tag), 0) + n
    return out
PLMOVES = {('core_details', 'core/conditions/form'): (+2, 'the draft reading on the table\'s "both" rows: "left of `:` the placement", "run as the placement" (his sense, the labelled group)')}
def placement():
    now = dict(NOW)
    if sab('s8'): now['library'] = now['library'].replace('a hole\'s own binding its one case today', 'a hole\'s own binding its one placement today', 1)
    a, b = census({n: OLD[n] for n in NAMES}), census(now)
    bad, moves = [], {}
    for k in set(a) | set(b):
        d = b.get(k, 0) - a.get(k, 0)
        if d: moves[k] = d
    for k, d in sorted(moves.items()):
        want = PLMOVES.get(k)
        print('   %-16s %-40s %+d  %s' % (k[0], k[1], d, want[1] if want and want[0] == d else 'UNDECLARED'))
        if not want or want[0] != d: bad.append('%s %s moved %+d undeclared' % (k[0], k[1], d))
    for k in PLMOVES:
        if k not in moves: bad.append('declared but not seen: %s %s' % k)
    check('PLACEMENT1203', not bad, 'the six files: %d occurrences in %d (file, piece) cells; %d cell(s) moved against the cut, each declared (his sense)' % (sum(b.values()), len(b), len(moves)) if not bad else str(bad))

# ---------- LINT1203 ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s9'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT1203', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC1203', succ), ('CITES1203', cites), ('READINGS1203', readings), ('NAMEGRID1203', namegrid), ('HOLE1203', hole),
                ('SWEEP1203', sweep), ('HELD1203', held), ('PLACEMENT1203', placement), ('LINT1203', lint)):
    print('== ' + name)
    try:
        f()
    except Exception as e:  # a crash is a FAIL of that check, never a silent pass
        check(name, False, 'crashed: %s: %s' % (type(e).__name__, e))
failed = [n for n, ok in RESULTS if not ok]
print('predfold1203_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
