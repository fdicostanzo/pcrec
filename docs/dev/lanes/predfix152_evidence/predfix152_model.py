#!/usr/bin/env python3
r"""predfix152_model.py -- lane predfix152's evidence, the NEW CHAIN HEAD (successor of predfold1203_model.py).

Cut 2d53b18cd (lane/pred-rev28): review r152's ruled dispositions A1-A7 and the owner's ruling one-kind-per-name folded
by fold.py (run once). Premise (verified at the cut): pred_doc_lint "failed 0"; predfold1203_model "9 checks, 0 failed";
predfix151_model "20 checks, 4 failed", its reds declared by predfold1203_succ_decl.tsv. The record range is PINNED:
from MGR (the r152 MANAGER entry) through END = OKPN (one-kind-per-name: yes), the record's tail at the cut.

Checks (one plant or more per check, PREDFIX152_SABOTAGE=<id>; document plants alter the documents' text in memory):
  SUCC152      predfold1203_model.py re-run (it re-runs the chain below it); every FAIL line and its last line
               declared by their own text in predfix152_succ_decl.tsv with a reason, none declared but unseen; the
               tracked tree unchanged by the run.                       plant s1: an undeclared FAIL line
  CITES152     the record range MGR..END is exactly [MGR, OKPN]; OKPN cited in `rulings:` at every tag its `tags:` line
               names, his words verbatim (equal to the words pinned here); MGR cited in `history:` at every tag its
               `tags:` line names; the slug one-kind-per-name placed once.  plant s2 (document): one citation dropped
  RETIRE152    the FOLD CENSUS of the retired diagnostics, by their OLD trigger words and prose synonyms (review r152
               lesson 1), over all six files: no base file carries `pcrec.label.hidden`, "hide-label", "hides a label",
               "wins, with the", "a name both is the placement", "both the clash compile error", "Ruled
               (bare-label-clash)", "the clash keeps only"; `bare-label-clash` in a base file only in a sentence saying
               it has no case left; in a details file every `readings:` item carrying one of the words is marked (a
               bracketed verdict); the warnings table has no such row.  plant s3 (document): the warning row re-added
  BASE152      the restated base sentences present in their pieces; "A name may be shadowed" (naming-pass (5), NOT
               ruled by one-kind-per-name) unchanged against the cut.  plant s4 (document): the shadow sentence altered
  READINGS152  each manager reading's verdict stated in its details entry (A1, A4 (a)-(c), A6's three cells, the
               retirements, the observation NOT applied).          plant s5 (document): a verdict dropped
  NAMEGRID152  the name grid: label SPELLING (`[x = …]`, `(?<x>…)`, `(?<:x>…)`, `(?P<x>…)`, `(?'x'…)`) x the NAME
               STATE (no binding; a program binding declared before; declared after; a `{*}` spread name; a hole's
               own binding; the binding being defined itself) x READ KIND (pattern position, left of `:`, value side,
               the hole `${x}`, `$x`), plus the rows: a symbol `->l`, an unmarked parameter, the own name, a caller's
               label against a callee's parameter. Every cell names its deciding sentence, looked up in ITS PIECE
               (never the whole file), or is printed UNDECIDED. Legal cells are RUN by two INDEPENDENT arms: arm A,
               python3 -I re from the `[x = …]` program text (the part label); arm B, libpcre2 on each rx-text
               spelling passed VERBATIM (no rewriting between spellings), the label-only group run NON-CAPTURING (its
               span recorded by callouts), conditions by a callout; each arm equal to the expectation (the printed
               line, or for left of `:` the hand-derived answers pinned here).  plant s6: a spelling-difference plant
                                                                    (arm B's `(?P<x>…)` body altered)
  HOLE152      the lines "A bare label in a hole" and "Its text in a hole" re-run (arm A; libpcre2 by their printed
               PCRE spelling, both option sets).                    plant s7 (document): `12,12` HOLDS -> FAILS
  SWEEP152     every label setting in the base files' printed programs and prose named like a first-level name, a
               binding of the same line or an UNMARKED parameter of the same line (only a symbol's `->l` is the body's
               own label), and every binding made inside a hole where the same line sets a label of its name: a
               printed line only if it IS the error (`modes: a compile error`), prose only in a sentence about the
               error; a binding naming its own group printed only as UNDECIDED.
                                                                    plants s8 (M1: an unmarked parameter's label on
                                                                    a printed line with answers), s9 (M3: a printed
                                                                    line with answers carrying the words)
  LINT152      pred_doc_lint ends "failed 0".                       plant s10: the verdict line replaced
Verdict: the last line `predfix152_model: N checks, F failed`; exit non-zero iff F > 0.
Run: timeout 900 python3 -I -B <this file>   (any cwd)
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT = '2d53b18cd'
SAB = set(os.environ.get('PREDFIX152_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(rev, p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (rev, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
NAMES = ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')
BASE = ('core', 'library', 'parked')
DETS = ('core_details', 'library_details', 'parked_details')
NOW = {n: R(DP + n + '.md') for n in NAMES}
OLD = {n: G(CUT, DP + n + '.md') for n in NAMES}
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
MGR = '2026-12-03 MANAGER — review r152 (predfold1203): dispositions ruled; one-kind-per-name to ask'
OKPN = '2026-12-03 OWNER RULING — one-kind-per-name: yes (a binding may not be made where a label of its name is set; in any scope a name has one kind)'
END = OKPN
WORDS = {OKPN: "one-kind-per-name: yes. I can't think of a legitimate need for shadowing names"}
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
def items(fld):  # the `- ` items of a field, continuation lines joined
    out = []
    for l in fld.split('\n')[1:]:
        if l.startswith('- '): out.append(l)
        elif out and l.strip(): out[-1] += ' ' + l.strip()
    return out
def recblock(title):
    i = REC.index('### ' + title + '\n'); j = REC.find('\n### ', i + 1); return REC[i:j if j > 0 else len(REC)]
def his_words(title):
    b = recblock(title); k = b.index('His words, verbatim:') + len('His words, verbatim:')
    k = b.index('"', k) + 1; return b[k:re.compile(r'"\.?\s+Class:').search(b, k).start()].replace('\n', ' ')
def line(pc, name):
    ls = [l for l in pc.split('\n') if l.startswith(name + ':')]; assert len(ls) == 1, (name, len(ls)); return ls[0]
DET = {'core': 'core_details', 'lib': 'library_details', 'parked': 'parked_details'}
BASEOF = {'core': 'core', 'lib': 'library', 'parked': 'parked'}
def det_of(tag, now): return now[DET[tag.split('/')[0]]]
def base_of(tag, now): return now[BASEOF[tag.split('/')[0]]]

# ---------- answers: the predicate engines' modes ----------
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
class CondRx:   # arm A: python re, every end tried (longest first), the condition per candidate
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
class PcRx:     # arm B: libpcre2 on rx text passed verbatim; callouts for a label-only group's span and the condition
    def __init__(self, p, callouts=None, names=()):
        self.rx = P.Pcre(p, callouts)
        for nm in names:   # names spelled (?P<x>…) / (?'x'…), which pcre2h's own name scan does not read
            g = P.L.pcre2_substring_number_from_name_8(self.rx.code, nm.encode()); assert g > 0, nm; self.rx.names[nm] = g
    def whole(self, s): return self.rx.whole(s)
    def search(self, s):
        r = self.rx.search(s); return (r[0], r[1]) if r else None
    def findall(self, s): return [(a, b) for a, b, _ in self.rx.findall(s)]
def answer(rx, mode, s):
    return ('HOLDS' if rx.whole(s) else 'FAILS') if mode == 'WHOLE' else se_fmt(rx.search(s), s) if mode == 'SEARCHED' else fa_fmt(rx.findall(s), s)
def run_claims(rx, cl): return [answer(rx, m, s) for m, s, _ in cl]
def callout_opts(f):   # callouts see every attempt only without auto-possessify and start optimization (pcre2callout(3))
    return {'no-auto-possess+no-start-optimize': f()}
def with_opts(f):
    keep = P.BASE_OPTS; out = {}
    try:
        for o, on in ((keep, 'no-auto-possess+no-start-optimize'), (0, 'default')):
            P.BASE_OPTS = o; out[on] = f()
    finally:
        P.BASE_OPTS = keep
    return out

# ---------- arm A's translator: a program's text -> python regex + condition (the `[x = …]` spelling only) ----------
def tr_rx(rx, lab, binds):
    for m in re.finditer(r'\(\?<(\w+)>', rx): pass
    rx2 = re.sub(r'\(\?<(\w+)>', r'(?P<\1>', rx)
    rx2 = re.sub(r'\$\{\$(\w+)\}', r'(?P=\1)', rx2)
    return re.sub(r'\$\{(\w+)\}', lambda m: '(?:%s)' % (lab[m.group(1)] if m.group(1) in lab else binds[m.group(1)]), rx2)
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
        mm = re.fullmatch(r'\$(\w+)', it)
        if mm: out.append('(?P=%s)' % mm.group(1)); continue
        assert re.fullmatch(r'\w+', it), it
        out.append('(?:%s)' % (lab[it] if it in lab else binds[it]))
    return CondRx(''.join(out), cond_of(cl, cv, lambda n: lab.get(n, binds.get(n))))
def cond_of(cl, cv, pat_of):
    if not cl: return lambda m: True
    if re.fullmatch(r'<\d+', cv): n = int(cv[1:]); return lambda m: m.group(cl) is not None and int(m.group(cl)) < n
    if re.fullmatch(r'\d+', cv): n = int(cv); return lambda m: m.group(cl) is not None and int(m.group(cl)) == n
    p = pat_of(cv); return lambda m: m.group(cl) is not None and re.fullmatch(p, m.group(cl)) is not None

# ---------- SUCC152 ----------
def tracked_state():
    return subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True).stdout
def succ():
    g = os.path.join(LANES, 'predfold1203_evidence', 'predfold1203_model.py')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix152_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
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
    print('   predfold1203_model: rc %d; last line: %s' % (p.returncode, out[-1][:200]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:300])
    for s in stale: print('   NOT SEEN: %s' % s[:300])
    bad = []
    if und or stale or noreason or last != [out[-1]] or p.returncode == 0: bad.append('%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1][:120]))
    if before != after: bad.append('the run changed tracked files: %s' % after)
    check('SUCC152', not bad, 'predfold1203_model: %d FAIL lines, each declared by its text with a reason; last "%s"; tracked tree unchanged by the run' % (len(fails), out[-1]) if not bad else str(bad))

# ---------- CITES152 ----------
def cites():
    now = dict(NOW)
    if sab('s2'): now['library_details'] = now['library_details'].replace('(record: "%s")' % OKPN, '(record: "x")', 1)
    bad, n, ntags, nh = [], 0, 0, 0
    heads = re.findall(r'^### (.*)$', REC, re.M); i, j = heads.index(MGR), heads.index(END); rng, tail = heads[i:j + 1], heads[-1]
    if rng != [MGR, OKPN]: bad.append('range is %s' % rng)
    if norm(his_words(OKPN)) != norm(WORDS[OKPN]): bad.append('the record\'s words differ from the pinned')
    for t in rng:
        tags = re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split()
        for tag in tags:
            ntags += 1; e = entry(det_of(tag, now), tag) or ''
            if t == OKPN:
                it = [x for x in items(field(e, 'rulings')) if '(record: "%s")' % t in x]
                if not it: bad.append('OKPN not in rulings at %s' % tag); continue
                if not it[0].startswith('- 2026-12-03 "%s"' % WORDS[t]): bad.append('his words not verbatim at %s' % tag); continue
                n += 1
            else:
                if '"%s"' % t not in field(e, 'history'): bad.append('MGR not in history at %s' % tag); continue
                nh += 1
    sl = [tg for d in DETS for tg, sl_ in re.findall(r'^## (\S+) — .*\nslugs: (.*)$', now[d], re.M) if 'one-kind-per-name' in sl_.split()]
    if len(sl) != 1: bad.append('slug one-kind-per-name placed %d times' % len(sl))
    check('CITES152', not bad, 'range [MGR, OKPN] (END pinned; the record\'s tail at this run: %s); OKPN in rulings at %d of its tags, his words verbatim; MGR in history at %d of its tags; %d tags in all; slug one-kind-per-name at %s' % ('END' if tail == END else 'a LATER entry', n, nh, ntags, sl[0] if sl else '?') if not bad else str(bad))

# ---------- RETIRE152 ----------
OLDWORDS = ('pcrec.label.hidden', 'hide-label', 'hides a label', 'wins, with the', 'a name both is the placement',
            'both the clash compile error', 'Ruled (bare-label-clash)', 'the clash keeps only', 'hiding a label')
def retire():
    now = dict(NOW)
    if sab('s3'): now['core'] = now['core'].replace('| `pcrec.match.never` |', '| `pcrec.label.hidden` | a hole\'s own binding | name resolution |\n| `pcrec.match.never` |', 1)
    bad, nbase, ndet, nmark = [], 0, 0, 0
    for f in BASE:
        for w in OLDWORDS:
            k = now[f].count(w); nbase += k
            if k: bad.append('%s still carries "%s" (%d)' % (f, w, k))
        for s in re.split(r'(?<=[.;])\s', norm(now[f])):
            if 'bare-label-clash' in s and 'no case left' not in s: bad.append('%s: bare-label-clash outside a no-case sentence: %s' % (f, s[:90]))
    for d in DETS:
        for seg in re.split(r'\n(?=## )', now[d]):
            for it in items(field(seg, 'readings')):
                if any(w in it for w in OLDWORDS):
                    ndet += 1
                    if re.search(r'NOT SUPPORTED|NO CASE|RETIRED|WITHDRAWN|SUPERSEDED|REVERSED|MOOT|no case left|no trigger left|the case it kept', it): nmark += 1
                    else: bad.append('%s %s: an unmarked readings item: %s' % (d, seg.split(' — ')[0][3:], it[:110]))
    wp = piece(now['core'], 'core/diagnostics/warnings')
    if re.search(r'^\| `pcrec\.label\.', wp, re.M) and re.search(r'^\| `pcrec\.label\.hidden`', wp, re.M): bad.append('the warnings table has the row')
    check('RETIRE152', not bad, 'the old trigger words (%s) in the base files: %d; details readings items carrying them: %d, each marked (%d)' % ('; '.join(OLDWORDS), nbase, ndet, nmark) if not bad else str(bad[:6]))

# ---------- BASE152 ----------
NEWBASE = (('core/labels/paths/binding-prefix', "A part label set to the binding's own name is a compile error (ruled, label-rhs-binding and one-label-rule"),
           ('core/labels/paths/argument-default', 'Ruled (one-kind-per-name): in any scope a name has one kind, so a binding made where a label of its name is set is a compile error too'),
           ('core/labels/paths/argument-default', "A symbol `->l` is the label its body sets, not a binding at that setting; an unmarked parameter set as a label is label-needs-mark's error"),
           ('core/operators/statements', 'In any scope a name has one kind (ruled, one-kind-per-name)'),
           ('core/operators/statements', "A program's bindings are its namespace: each is in scope over the whole program, before its own line as after"),
           ('core/operators/statements', "a hole's own binding is in scope inside its hole only (the manager's readings)"),
           ('core/conditions/form', 'His rows for a name both a label and a binding have no case: in any scope a name has one kind (ruled, one-kind-per-name)'),
           ('core/diagnostics/errors', 'a name given two kinds in one scope (ruled, one-kind-per-name; bare-label-clash has no case left)'),
           ('core/diagnostics/errors', 'or a binding made where a label of its name is set (it names the label and asks to rename the binding: the manager\'s reading)'),
           ('core/diagnostics/errors', 'for a named group its message is not stated'),
           ('core/holes/pattern', 'A bare label (no binding of the name) in the hole is its pattern'),
           ('core/holes/value', 'A bare label `${x}` (no binding of the name) is its pattern'),
           ('core/operators/bindings/label-needs-mark', "It is one-label-rule's row for a parameter (a binding in the body's scope) set as a label, its message the mark's"),
           ('core/operators/bindings/label-variables', 'A symbol is the label its body sets, not a binding there'),
           ('core/modules/binding-list', 'One kind per name applies to each bound name'),
           ('core/modules/all-symbols', 'a label set to that name (`[range = …]`, `(?<range>…)`) becomes a compile error'),
           ('core/modules/default-set', 'so a bare name is never both a label and a binding in scope (ruled, one-kind-per-name'),
           ('lib/builtin/pattern', 'Ruled (one-label-rule, one-kind-per-name): in any scope a name has one kind.'),
           ('lib/builtin/pattern', "the label-only group `(?<:A>…)` alike, the manager's reading"),
           ('lib/builtin/pattern', "and the option hole's own compile error (core/holes/value/other-positions) (the manager's reading)"),
           ('lib/builtin/pattern', 'a binding naming its own group (`year := /(?<year>\\d{4})/`, binding-names-own-group, a question for the owner)'),
           ('lib/builtin/pattern', 'a label\'s own name in a hole inside its setting (`[x = "a" .. /${x}/? .. "b"]`)'),
           ('lib/search/occurrences', 'so under `{*} := pcrec` it is the one-label-rule compile error'),
           ('parked/ideas/label-hygiene', 'no hiding is left (the manager\'s reading)'),
           ('parked/ideas/spread-names-yield', '(`[range = …]`, `(?<range>…)`: one-label-rule)'))
SHADOW = 'A name may be shadowed: an inner binding or parameter of any name, a provided one included, hides the outer one inside its scope'
def basecheck():
    now = dict(NOW)
    if sab('s4'): now['core'] = now['core'].replace('A name may be shadowed:', 'A name may not be shadowed:', 1)
    bad = []
    for tag, s in NEWBASE:
        if norm(s) not in norm(piece(base_of(tag, now), tag)): bad.append('%s lacks: %s' % (tag, s[:60]))
    a, b = piece(OLD['core'], 'core/operators/bindings'), piece(now['core'], 'core/operators/bindings')
    if norm(SHADOW) not in norm(b) or a != b: bad.append('core/operators/bindings moved (the shadow rule is NOT ruled by one-kind-per-name)')
    check('BASE152', not bad, '%d restated sentences present in their pieces; core/operators/bindings ("A name may be shadowed") byte-equal to the cut' % len(NEWBASE) if not bad else str(bad))

# ---------- READINGS152 ----------
VERDICTS = (('core/labels/paths/argument-default', '[RESTATED by review r152 A1'),
            ('core/labels/paths/argument-default', '[WITHDRAWN by review r152 A4 (a): "No question for the owner: the rule keeps a case."'),
            ('core/labels/paths/argument-default', '(2) bare-label-clash has no case left — SUPPORTED by the grid'),
            ('core/labels/paths/argument-default', '(3) `pcrec.label.hidden` has no trigger left — SUPPORTED'),
            ('core/labels/paths/argument-default', '(review r152 A4 (c))'),
            ('core/labels/paths/argument-default', '— MOOT: the warning has no row'),
            ('core/labels/paths/argument-default', '- UNDECIDED (review r152 A6) a binding naming the label it sets'),
            ('core/labels/paths/argument-default', '- (review r152 A6) a path through a hole\'s own binding'),
            ('core/operators/statements', '(review r152 A4 (b), the manager\'s reading)'),
            ('core/operators/bindings', 'NOT APPLIED: the sentence "A name may be shadowed" (naming-pass item (5)) stays as written'),
            ('core/operators/bindings/label-needs-mark', '(review r152 A1, the manager\'s reading, to tell)'),
            ('core/operators/bindings/label-variables', '(review r152 A1, the manager\'s reading, to tell)'),
            ('core/labels/paths/binding-prefix', '[NOT SUPPORTED after label-rhs-binding / one-label-rule (review r152 A2)'),
            ('lib/builtin/pattern', '— RETIRED as a rule: no case left'),
            ('lib/builtin/pattern', '- UNDECIDED (review r152 A6) a label\'s own name in a hole inside its own setting'),
            ('lib/search/occurrences', '[NOT SUPPORTED after clash-spread-names and one-label-rule (review r152 A3)'))
SHARE = 'the asked word was "share": its other direction, a binding made where a label of its name is set, is ruled by one-kind-per-name'
def readings():
    now = dict(NOW)
    if sab('s5'): now['library_details'] = now['library_details'].replace('— RETIRED as a rule: no case left', '— no case left', 1)
    bad = []
    for tag, v in VERDICTS:
        rd = norm(field(entry(det_of(tag, now), tag), 'readings'))
        if norm(v) not in rd: bad.append('verdict missing at %s: %s' % (tag, v[:50]))
    k = sum(now[d].count(SHARE) for d in DETS)
    if k != 4: bad.append('the share/set qualifier on %d RULED summaries, want 4' % k)
    k = now['core_details'].count('pattern (a bare label: no binding of the name, as asked)') + now['library_details'].count('pattern (a bare label: no binding of the name, as asked)')
    if k != 3: bad.append('the bare-name-in-hole qualifier on %d summaries, want 3' % k)
    check('READINGS152', not bad, '%d verdicts stated in their entries; the "share" qualifier on the 4 one-label-rule RULED summaries; the asked qualifier on the 3 bare-name-in-hole summaries' % len(VERDICTS) if not bad else str(bad))

# ---------- NAMEGRID152 ----------
SPELLS = ('[x = …]', '(?<x>…)', '(?<:x>…)', '(?P<x>…)', "(?'x'…)")
def setting(sp, body):  # the program text that sets label x with pattern body, by spelling
    return {'[x = …]': '[x = /%s/]', '(?<x>…)': '/(?<x>%s)/', '(?<:x>…)': '/(?<:x>%s)/', '(?P<x>…)': '/(?P<x>%s)/', "(?'x'…)": "/(?'x'%s)/"}[sp] % body
KINDS = ('pattern position', 'left of `:`', 'value side', 'hole `${x}`', '`$x`')
LEFT_EXPECT = [('WHOLE', '3x', 'HOLDS'), ('WHOLE', '7x', 'FAILS'), ('SEARCHED', 'a7x 3x', '`3x`@4'), ('FIND-ALL', '3x 7x 4x', '[`3x`@0, `4x`@6]')]  # hand-derived: x is the digit, <5
def armB(sp, kind):
    """libpcre2 on the rx-text spelling passed verbatim; the bare label's pattern placed as `(?:…)` (pattern(x)),
    `$x` as PCRE's back-reference; the label-only group non-capturing, its span by callouts; a condition by a callout"""
    span = {}
    body = {'pattern position': r'\d+', 'hole `${x}`': r'\d+', '`$x`': r'\d+', 'left of `:`': r'\d', 'value side': '[5-9]'}[kind]
    if sab('s6') and sp == '(?P<x>…)': body = r'\d'
    if sp == '(?<:x>…)':
        grp = '(?:(?C"o")%s(?C"c"))' % body
        cb = {'o': lambda c: span.__setitem__('o', c.pos) or True, 'c': lambda c: span.__setitem__('c', c.pos) or True}
        get = lambda c: c.subject[span['o']:span['c']] if 'o' in span and 'c' in span else None
        names = ()
    else:
        grp = {'(?<x>…)': '(?<x>%s)', '(?P<x>…)': '(?P<x>%s)', "(?'x'…)": "(?'x'%s)"}[sp] % body
        cb, get, names = {}, lambda c: c.get('x'), ('x',)
    if kind in ('pattern position', 'hole `${x}`'): return PcRx('%s,(?:%s)' % (grp, body), cb, names)
    if kind == '`$x`':
        if sp == '(?<:x>…)': return None   # a label-only group has no capture to back-reference: not run in arm B
        return PcRx('%s,\\k<x>' % grp, cb, names)
    if kind == 'left of `:`':
        cb['t'] = lambda c: (lambda v: v is not None and int(v) < 5)(get(c)); return PcRx('%sx(?C"t")' % grp, cb, names)
    cb['t'] = lambda c: (lambda h, v: h is not None and v is not None and re.fullmatch('[5-9]', h) is not None)(c.get('h'), get(c))
    return PcRx('(?<h>\\d)%s(?C"t")' % grp, cb, names + ('h',) if names else ('h',))
def namegrid():
    now = dict(NOW); C = now['core']; L = now['library']
    pat = piece(L, 'lib/builtin/pattern'); form = piece(C, 'core/conditions/form')
    printed = {'pattern position': line(pat, 'A bare label'), 'hole `${x}`': line(pat, 'A bare label in a hole'), '`$x`': line(pat, 'The same text'),
               'value side': line(form, "A label's pattern on the value side")}
    bad, cells, nrun, nerr, nund = [], [], 0, 0, 0
    def S(tag, s):  # a deciding sentence, looked up in ITS piece only
        txt = piece(base_of(tag, now), tag)
        if norm(s) not in norm(txt): bad.append('deciding sentence missing in %s: %s' % (tag, s[:60])); return 'MISSING'
        return '%s: "%s…"' % (tag, s[:50])
    def cell(row, state, kind, dec, out): cells.append((row, state, kind, dec, out))
    # ---- 1. a label, no binding of its name: RUN by two independent arms
    LO = {'pattern position': ('lib/builtin/pattern', "in pattern position a bare name that is a label written in the definition (a part label or a named group; the manager's reading of the ruled words), with no binding of that name in scope, is `pattern(x)`"),
          'left of `:`': ('core/conditions/form', 'Ruled (bare-name-conditions), his table: left of `:` a bare label is the PLACEMENT, the group where it is set, its text tested'),
          'value side': ('core/conditions/form', 'On the value side a bare name only a label is its PATTERN'),
          'hole `${x}`': ('lib/builtin/pattern', 'Ruled (bare-name-in-hole): inside a pattern-position hole a bare label (no binding of the name) is its pattern too'),
          '`$x`': ('lib/builtin/pattern', 'the same text is `$x` (core/values/reads)')}
    for kind in KINDS:
        cl = claims(printed[kind]) if kind in printed else LEFT_EXPECT
        want = [v for _, _, v in cl]
        progA = {'pattern position': '[x = /\\d+/] .. "," .. x', 'hole `${x}`': '[x = /\\d+/] .. "," .. /${x}/', '`$x`': '[x = /\\d+/] .. "," .. $x',
                 'left of `:`': '[x = /\\d/] .. "x" & (x: <5)', 'value side': '/(?<h>\\d)/ .. [x = /[5-9]/] & (h: x)'}[kind]
        a = run_claims(translate(progA), cl); nrun += 1
        if a != want: bad.append('arm A %s: %s, expected %s' % (kind, a, want))
        dec = S(*LO[kind])
        cell('[x = …]', 'no binding', kind, dec, '`%s` arm A: %s%s' % (progA, ' / '.join('%s `%s` %s' % (m, s, g) for (m, s, _), g in zip(cl, a)), ' (= the printed line)' if kind in printed else ' (= the hand-derived answers)'))
        for sp in SPELLS[1:]:
            rx = armB(sp, kind)
            if rx is None:
                cell(sp, 'no binding', kind, dec, 'RUN by arm A only: a label-only group has no capture, so PCRE has no back-reference to it (a reading: `$x` reads its text, core/labels/label-only-group)'); continue
            b = (callout_opts if '(?C' in rx.rx.pattern else with_opts)(lambda: run_claims(rx, cl)); nrun += 1
            for o, v in b.items():
                if v != want: bad.append('arm B %s x %s (%s): %s, expected %s' % (sp, kind, o, v, want))
            cell(sp, 'no binding', kind, dec, 'arm B libpcre2 `%s`: %s' % (rx.rx.pattern, ' / '.join(list(b.values())[-1])))
    # ---- 2. a label and a binding of its name in one scope: a compile error, whatever the read
    ERR = {'binding declared before': ('core/operators/statements', 'a label set to the name of a binding in scope is a compile error however it is set'),
           'binding declared after': ('core/operators/statements', "each is in scope over the whole program, before its own line as after"),
           '`{*}` spread name': ('core/modules/default-set', 'a name spread in by `{*}` is a binding in scope like any other, so setting a label of its name is the label-rhs-binding compile error'),
           "a hole's own binding": ('core/operators/statements', 'and so is a binding made where a label of its name is set')}
    for state, (tag, s) in ERR.items():
        dec = S(tag, s)
        for sp in SPELLS:
            for kind in KINDS:
                nerr += 1
                cell(sp, state, kind, dec, 'compile error (%s)' % ('at the binding: one-kind-per-name' if 'hole' in state else 'at the setting: one-label-rule'))
    for sp in SPELLS[2:3]:
        S('lib/builtin/pattern', "the label-only group `(?<:A>…)` alike, the manager's reading")
    # ---- 3. the binding being defined itself: UNDECIDED (binding-names-own-group), printed
    dec = S('lib/builtin/pattern', 'a binding naming its own group (`year := /(?<year>\\d{4})/`, binding-names-own-group, a question for the owner)')
    for sp in SPELLS:
        for kind in KINDS:
            nund += 1; cell(sp, 'the binding being defined', kind, dec, 'UNDECIDED: `year := /(?<year>\\d{4})/`, `x := [x = /\\d/] .. "," .. x` — whether a binding is in scope inside its own definition is not stated')
    # ---- 4. the symbol `->l`: legal, the body's own label; RUN (two printed lines)
    lv = piece(C, 'core/operators/bindings/label-variables'); dec = S('core/operators/bindings/label-variables', 'A symbol is the label its body sets, not a binding there')
    hx = line(lv, 'His example'); cl = claims(hx); want = [v for _, _, v in cl]
    a = run_claims(translate('[x = /\\d+/] & (x: 5)'), cl); nrun += 1
    sp_ = {}
    b = callout_opts(lambda: run_claims(PcRx('(?:(?C"o")\\d+(?C"c"))(?C"t")', {'o': lambda c: sp_.__setitem__('o', c.pos) or True, 'c': lambda c: sp_.__setitem__('c', c.pos) or True,
                                                                          't': lambda c: int(c.subject[sp_['o']:sp_['c']]) == 5}), cl)); nrun += 1
    if a != want or any(v != want for v in b.values()): bad.append('symbol, his example: A %s B %s printed %s' % (a, b, want))
    cell('`->l` (`(?<:${l}>…)`)', 'symbol', 'left of `:`', dec, '`A(->x) & (x: 5)`, A(->l) := `/(?<:${l}>\\d+)/`: arm A %s; arm B non-capturing %s (= the printed line "His example")' % (' / '.join(a), ' / '.join(list(b.values())[-1])))
    rb = line(lv, 'Read by its body and by the caller'); cl = claims(rb); want = [v for _, _, v in cl]
    tr = translate('[x = /\\d/] & (x: <5)'); a2 = run_claims(CondRx(tr.pat, lambda m: int(m.group('x')) < 5 and int(m.group('x')) == 3), cl); nrun += 1
    if a2 != want: bad.append('symbol, read by its body: %s printed %s' % (a2, want))
    cell('`->l` (`[a = …]`)', 'symbol', 'left of `:`', dec, '`S(->x) & (x: 3)`, S(->a) := `[a = /\\d/] & (a: < 5)`: arm A %s (= the printed line)' % ' / '.join(a2))
    # ---- 5. an unmarked parameter set as a label: label-needs-mark's error, one-label-rule's row
    dec = S('core/operators/bindings/label-needs-mark', "It is one-label-rule's row for a parameter (a binding in the body's scope) set as a label, its message the mark's")
    for sp in ('`[l = …]`', '`(?<:${l}>…)`', '`(?<${l}>…)`'):
        nerr += 1; cell(sp, 'unmarked parameter', 'at the definition', dec, 'compile error at the definition, the message naming the mark')
    # ---- 6. a caller's label against a callee's parameter of its name (A4 (c)): legal, RUN
    wl = line(piece(L, 'lib/control/when'), "The caller's own label"); cl = claims(wl); want = [v for _, _, v in cl]
    a = run_claims(translate('[a = /(?<h>\\d)/] & (h: <5)'), cl); nrun += 1
    b = callout_opts(lambda: run_claims(PcRx('(?<a>(?<h>\\d))(?C"t")', {'t': lambda c: int(c.get('h')) < 5}), cl)); nrun += 1
    if a != want or any(v != want for v in b.values()): bad.append('caller label vs callee parameter: A %s B %s printed %s' % (a, b, want))
    cell('[a = …] at the call', "the callee's parameter `a`", 'left of `:`', S('core/operators/statements', "a hole's own binding is in scope inside its hole only"),
         '`W([a = A], (a.h: <5))`: arm A %s; arm B %s (= the printed line; the parameter is in scope in W\'s body only)' % (' / '.join(a), ' / '.join(list(b.values())[-1])))
    # ---- 7. the own name
    dec = S('lib/builtin/pattern', 'Ruled, UNDER CONSTRUCTION (own-name recursion): inside `[x = …x…]` the inner bare `x` is x itself, recursively')
    cell('[x = …]', 'own name', 'pattern position', dec, 'under construction (`[x = "a" .. x? .. "b"]`)')
    cell('[x = …]', 'own name', 'value side', S('core/conditions/form', "the label's own name recursion (under construction)"), 'under construction')
    own = translate('[x = /\\d/] & (x: <5)'); o = run_claims(own, LEFT_EXPECT[:1] + [('SEARCHED', '7 3', ''), ('FIND-ALL', '3 7 4', '')]); nrun += 1
    if o != ['FAILS', '`3`@2', '[`3`@0, `4`@4]']: bad.append('own name left of `:`: %s' % o)
    cell('[x = …]', 'own name', 'left of `:`', S('core/conditions/form', "a label's own name inside `[x = …]` is its own placement"), '`[x = /\\d/ & (x: <5)]` as `[x = /\\d/] & (x: <5)`: WHOLE `3x` %s / SEARCHED `7 3` %s / FIND-ALL `3 7 4` %s' % tuple(o))
    nund += 1; cell('[x = …]', 'own name', 'hole `${x}`', S('lib/builtin/pattern', 'a label\'s own name in a hole inside its setting (`[x = "a" .. /${x}/? .. "b"]`)'), 'UNDECIDED (printed in the base)')
    nund += 1; cell('[x = …]', 'own name', '`$x`', 'no sentence', 'UNDECIDED: `[x = /\\d/ .. $x]`, a read of the label inside its own setting, not stated (printed here)')
    for r in cells: print('   %-22s %-26s x %-16s | %s | %s' % (r[0], r[1], r[2], r[3][:90], r[4][:300]))
    check('NAMEGRID152', not bad, '%d cells (5 spellings x 6 name states x 5 read kinds, + symbol, unmarked parameter, caller-vs-callee, own name); %d runs by two independent arms (arm A python3 -I re on the part label; arm B libpcre2 on each rx-text spelling verbatim, the label-only group non-capturing; both option sets where no callout runs, the no-auto-possess set where one does), each equal to the printed line or the pinned hand-derived answers; %d compile-error cells, each its deciding sentence in its piece; %d UNDECIDED cells printed' % (len(cells), nrun, nerr, nund) if not bad else str(bad[:6]))

# ---------- HOLE152 ----------
HOLE_LINES = (('A bare label in a hole', '[x = /\\d+/] .. "," .. /${x}/', '(?<x>\\d+),(?:\\d+)'),
              ('Its text in a hole', '[x = /\\d+/] .. "," .. /${$x}/', '(?<x>\\d+),\\k<x>'))
def hole():
    lib = NOW['library']
    if sab('s7'): lib = lib.replace('A bare label in a hole: WHOLE `12,345` HOLDS, `12,12` HOLDS', 'A bare label in a hole: WHOLE `12,345` HOLDS, `12,12` FAILS', 1)
    pc = piece(lib, 'lib/builtin/pattern'); bad, outs = [], []
    for name, prog, pcre in HOLE_LINES:
        l = line(pc, name); cl = claims(l); want = [v for _, _, v in cl]
        if prog_of(l) != prog or '`%s` is `%s`' % (prog, pcre) not in l: bad.append('%s: program or PCRE spelling moved' % name)
        got = run_claims(translate(prog), cl)
        if got != want: bad.append('%s: arm A %s, printed %s' % (name, got, want))
        for o, v in with_opts(lambda: run_claims(PcRx(pcre), cl)).items():
            if v != want: bad.append('%s: libpcre2 (%s) %s' % (name, o, v))
        outs.append('`%s`: %s' % (prog, ' / '.join(got)))
    for o in outs: print('   ' + o)
    check('HOLE152', not bad, 'the two lines re-run (arm A python3 -I re; libpcre2 %s on the printed PCRE spelling, both option sets), equal to the printed answers' % P.version() if not bad else str(bad))

# ---------- SWEEP152 ----------
SETRE = r"\[\s*(\w+)\s*=(?!=)|\(\?<:?(\w+)>|\(\?P<(\w+)>|\(\?'(\w+)'|(?<![\w(])->(\w+)"
def first_level(core):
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
def heads(u):  # symbols anywhere; unmarked parameters with the body text of their head
    sy, bodies = set(), []
    for m in re.finditer(r'\w+\(([^()]*)\) := `([^`]*)`', u):
        un = set()
        for p in [x.strip() for x in m.group(1).split(',')]:
            mm = re.match(r'(->|<-)?(\w+)(:)?', p)
            if not mm: continue
            (sy.add(mm.group(2)) if (mm.group(1) or mm.group(3)) else un.add(mm.group(2)))
        bodies.append((m.start(2), m.end(2), un))
    for m in re.finditer(r'\w+\(([^()]*)\) :=', u):
        for p in [x.strip() for x in m.group(1).split(',')]:
            mm = re.match(r'(->|<-)?(\w+)(:)?', p)
            if mm and (mm.group(1) or mm.group(3)): sy.add(mm.group(2))
    return sy, bodies
def units(txt):  # (first line number, text, printed): a printed line alone; a bullet joined with its continuation lines
    out, tag = [], ''
    for i, l in enumerate(txt.split('\n'), 1):
        m = re.match(r'^### .*\[(\S+)\]', l)
        if m: tag = m.group(1)
        if l.startswith('  ') and out and not out[-1][3]: out[-1][2] += ' ' + l.strip(); continue
        printed = (' WHOLE ' in l or ': modes: ' in l) and not l.startswith('- ')
        out.append([i, tag, l, printed])
    return out
def sentences(u): return re.split(r'(?<=[.;])\s+(?=[-A-Z(`])', u)
ABOUT = ('compile error', 'one-label-rule', 'one-kind-per-name', 'label-needs-mark', 'is the error')
def sweep():
    base = {n: NOW[n] for n in BASE}
    if sab('s8'): base['core'] = base['core'].replace('\n### ', '\nPlanted M1: WHOLE `3xx` HOLDS / SEARCHED `7xx 3xx` `3xx`@4 / FIND-ALL `3xx` [`3xx`@0] (`R(x, A) & (x.h: <5)`, A := `/(?<h>\\d)/`, R(l, v) := `/${[l = v]}xx/`)\n\n### ', 1)
    if sab('s9'): base['core'] = base['core'].replace('\n### ', '\nPlanted M3: WHOLE `3 items` HOLDS / SEARCHED `12 items` `2 items`@1 / FIND-ALL `3 items` [`3 items`@0] (`/(?<count>\\d+) items/ & (count: <5)`; not a compile error)\n\n### ', 1)
    FIRST = first_level(base['core'])
    bad, hits, nset, nhole, und = [], [], 0, 0, []
    for f, txt in base.items():
        for i, tag, u, printed in units(txt):
            iserr = printed and ': modes: a compile error' in u
            sy, bodies = heads(u)
            binds = set(re.findall(r'(\w+)(?:\([^)]*\))? :=', u)) - sy - {p for _, _, un in bodies for p in un}
            for mm in re.finditer(SETRE, u):
                nset += 1
                nm = [g for g in mm.groups() if g][0]
                if nm in sy: continue   # a symbol: the label its body sets (or one passed on), never a binding there
                inbody = any(s <= mm.start() < e and nm in un for s, e, un in bodies)
                why = 'a first-level name' if nm in FIRST else 'a binding of the line' if nm in binds else 'an unmarked parameter, in its body' if inbody else None
                if not why: continue
                s = [x for x in sentences(u) if mm.group(0) in x]; s = s[0] if s else u
                own = re.search(r'\b%s := /\(\?<%s>' % (nm, nm), u) is not None
                if printed: ok = iserr or ('UNDECIDED' in u and own)
                else: ok = any(w in s for w in ABOUT) or ('binding-names-own-group' in s and own)
                kind = 'UNDECIDED (binding-names-own-group)' if own else 'about the error' if ok else 'NOT about the error'
                if own: und.append((f, tag, nm))
                hits.append((f, tag, nm, why, 'printed' if printed else 'prose', kind))
                if not ok: bad.append('%s %s line %d sets `%s` (%s, %s): %s' % (f, tag, i, nm, why, 'printed' if printed else 'prose', u[max(0, mm.start() - 50):mm.end() + 50]))
            # the mirror: a binding made inside a hole where the same unit sets a label of its name
            labs = {[g for g in mm.groups() if g][0] for mm in re.finditer(SETRE, u)}
            for hb in re.finditer(r'\$\{\s*(\w+) :=', u):
                if hb.group(1) in labs:
                    nhole += 1
                    s = [x for x in sentences(u) if hb.group(0) in x]; s = s[0] if s else u
                    ok = iserr if printed else any(w in s for w in ABOUT)
                    hits.append((f, tag, hb.group(1), "a hole's binding beside its label", 'printed' if printed else 'prose', 'about the error' if ok else 'NOT about the error'))
                    if not ok: bad.append('%s %s line %d binds `%s` in a hole beside its label: %s' % (f, tag, i, hb.group(1), u[max(0, hb.start() - 50):hb.end() + 60]))
    for h in hits: print('   %-8s %-40s `%s` %-34s %-7s %s' % h)
    pr = [h for h in hits if h[4] == 'printed']
    check('SWEEP152', not bad, '%d label settings scanned in %s units (regex %s; a unit is a printed line or a bullet with its continuation lines); %d first-level names read from default-set; %d hits (labels named like a first-level name, a binding of the unit or an unmarked parameter inside its own head\'s body; %d hole bindings beside a label of their name): %d printed, each a `modes: a compile error` line; the rest prose about the error, %d the UNDECIDED binding-names-own-group cell; only a symbol exempt; no printed program with answers gives a name two kinds' % (nset, 'the base files\'', SETRE, len(FIRST), len(hits), nhole, len(pr), len(und)) if not bad else str(bad[:5]))

# ---------- LINT152 ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s10'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT152', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC152', succ), ('CITES152', cites), ('RETIRE152', retire), ('BASE152', basecheck), ('READINGS152', readings),
                ('NAMEGRID152', namegrid), ('HOLE152', hole), ('SWEEP152', sweep), ('LINT152', lint)):
    print('== ' + name)
    try:
        f()
    except Exception as e:  # a crash is a FAIL of that check, never a silent pass
        check(name, False, 'crashed: %s: %s' % (type(e).__name__, e))
failed = [n for n, ok in RESULTS if not ok]
print('predfix152_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
