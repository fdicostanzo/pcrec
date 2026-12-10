#!/usr/bin/env python3
r"""predfix151_model.py -- lane predfix151's evidence, the NEW CHAIN HEAD (successor of predfold1202h_model.py).

Cut 36aeb4c3a (lane/pred-rev28). Premise (verified at the cut): pred_doc_lint "failed 0"; predfold1202h_model
"12 checks, 0 failed". The work: review r151's ruled dispositions (F1-F12), the "placement" vocabulary, the filed
review, and the rulings-file items R-1 (bare-name-conditions RULED), R-2 (`?:` on `$h`), R-3 (optional-on-always-set
RULED), R-5/R-6 (clash-spread-names RULED; renames), R-7 (strict-spelling RULED), R-4 (label-rhs-binding RULED;
folded last). Edits: fold.py, details_fold.py, rulings_fold.py .. rulings_fold5.py (each run once, in order). The
record range is PINNED: from TD (bare-name-conditions DISCUSSION) through END = RT (strict-spelling RULING), never
the record's tail.

Checks (one plant per check, PREDFIX151_SABOTAGE=sN; document plants alter the documents' text in memory):
  SUCC151       predfold1202h_model.py re-run; every FAIL line and its last line declared by their own text in
                predfix151_succ_decl.tsv with a reason, none declared but unseen; the tracked tree unchanged.
                                                           plant s1: an undeclared FAIL line
  F1_151        F1 then R-4 (label-rhs-binding RULED): of the nine written-out `[A = A]` lines at the cut, one is now
                the compile error, three dropped (each equal to an existing shorthand line), four respelled `B(A)`
                with the cut's answers (re-run), one held and then (R-8) renamed; the shorthand lines
                re-run; R-8: the held one renamed `[a = A]`, `X.a.h`, re-run; the statements; no pending mark.  plant s2 (document): a mark put back
  F2_151        F2: "a label of the definition" gone from the base files; "a label written in the definition (a part
                label or a named group" at the five sites.   plant s3 (document): one site reverted
  F3_151        F3, then R-5: default-set's clause marked ruled (clash-spread-names); all-symbols' sentence; the
                slug and the reading in the details.         plant s4 (document): the mark removed
  CALL151       F4: what a bare label shares with PCRE's call and where it differs, stated; PCRE's runs (libpcre2,
                both option sets) equal to the details' printed answers.   plant s5 (document): `ab` FAILS -> HOLDS
  F5_151        F5: the module-member reading marked "taken with (a)" at export, import, map and the four details
                rulings items; the old "now the ruled mechanism" gone.     plant s6 (document): one mark removed
  F6_151        F6: the two rule-stating details items marked RULED (bare-label-pattern; rx-skip-scope OPEN), the
                namespace-construction "queued" items marked; no unmarked one left. plant s7 (document): a mark removed
  F7_151        F7: flow's "never a name outside it, with x set only after"; warnings' history wording.
                                                           plant s8 (document): the old flow text back
  EDGES151      F8 readings and F9's three edges stated (pattern piece, errors index); PCRE's runs (both option sets):
                the lookbehind compile error, the left-recursion run-time error, a forward call holding; the details'
                messages equal to the run's.                 plant s9 (document): a message altered
  PLACED151     F10: reading (3) gone from the base files; placed-part's rule stated; the line "A label read beside
                the copy" re-run by this file's reading (the copy's labels behind its gate) and by PCRE's contrast
                `(?<x>(?<d>\d))(?&x)` (equal); the capture witness re-run as PCRE's contrast (rc 3, d `2`); the line
                "Labels inside a placed copy" re-run.         plant s10 (document): `37` HOLDS -> FAILS
  PLAN151       F9 PLAN binding-own-name, F11 site lines (bare-name-in-hole), F12 (a) noted, F12 (b)-(d) as parked
                pieces whose triggers equal the filed review's words.     plant s11 (document): a trigger altered
  PLACEMENT151  the "placement" census of the six files: every (file, piece) count against the cut, each move
                declared with its reason; the pattern-sense phrases absent.  plant s12 (document): "label the
                placement" written back into lib/builtin/pattern
  CITES151      the record range TD..END=RR is exactly [TD, TM, RB, RQ, RA, RR]; each cited at every tag its `tags:`
                line names, his words verbatim (the MANAGER entry by its class); the four new slugs placed.
                                                           plant s13 (document): one citation dropped
  NAMEGRID151   R-1: the bare-name grid, 12 cells, every one decided by a sentence present; runs where a run
                applies (python3 -I re, match ends enumerated); the moved cell (both x value side) printed; the
                lines "A label's pattern on the value side", "Its text on the value side" re-run, programs compared.
                                                           plant s14 (document): `88` HOLDS -> FAILS
  OPTDOLLAR151  R-2: the three lines at value-left re-run, the absent case derived (h's domain `\d` meets `<5`);
                equal to the record's table.                plant s15 (document): `($h ?: <5)` `x` HOLDS -> FAILS
  ALWAYS151     R-3: the line "On a label always set" re-run in both forms (equal), d always set in every match;
                the warnings row and its three sites.        plant s16 (document): the warnings row reverted
  REVIEW151     the filed review: the draft body, "Dispositions RULED" quoting r151_dispositions.md whole, the critic
                files, the INDEX line.                       plant s17 (document): the F10 quote line dropped
  HELD151       NOT RULED phrases unchanged vs the cut; no pending mark for a ruled ask; never ruled:
                bare-name-in-hole, binding-own-name to ask later); `(*COMMIT)`, `(*PRUNE)`,
                `(*THEN)` only parked or refused.             plant s18 (document): "Ruled (bare-name-in-hole" written in
  SPREAD151     R-5 clash-spread-names, R-7 strict-spelling stated; R-6: no printed program or example sets a label named
                like a spread name unless the line is about the error; the renamed lines equal the cut's renamed.
                                                           plant s20 (document): `[hits =` written back
  LINT151       pred_doc_lint ends "failed 0".             plant s19: the verdict line replaced
Verdict: the last line `predfix151_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT = '36aeb4c3a'
SAB = set(os.environ.get('PREDFIX151_SABOTAGE', '').split(',')) - {''}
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
REVIEW = 'docs/dev/reviews/2026-12-02-r151-predfold1202h'
SCR = '/var/tmp/pcrec-pcrec/scratch'
TD = '2026-12-02 OWNER DISCUSSION — bare-name-conditions: his word "placement" (the group as labelled where it is set)'
TM = '2026-12-02 MANAGER — review r151 (predfold1202h): dispositions ruled; reading (3) withdrawn; label-rhs-binding and clash-spread-names to ask'
RB = '2026-12-02 OWNER RULING — bare-name-conditions: agree with the table'
RQ = '2026-12-02 MANAGER — `(x: …)` vs `($x: …)`: a told statement WITHDRAWN (`?:` is legal on `$h`)'
RA = '2026-12-02 OWNER QUESTION (aside) — `?:` on a label that is always set'
RR = '2026-12-02 OWNER RULING — optional-on-always-set: yes'
LRB = '2026-12-02 OWNER RULING — label-rhs-binding: a label may not be SET to the name of a binding in scope'
RS = '2026-12-02 OWNER RULING — clash-spread-names: keep it regular (spread names are bindings); strictness by options'
RT = '2026-12-02 OWNER RULING — strict-spelling: yes (strict = warnings made errors)'
END = RT
NOT_FOLDED = {}
WORDS = {TD: ['bare name-conditions. please provide a table of label contexts. when is it what using your leans. my read: a bare label is a placement now only in a condition left of :.',
              'your understanding of "placement" is different than mine. placement to me is the group as labeled in the place it is set. your table reads it as the pattern'],
         RB: ['bare name conditions: agree with your table. please provide an example that illustrates the difference between (x: ...) and ($x: ...)'],
         RQ: ['or is it now allowed as its a pattern not a placement?'],
         RA: ["aside: is it currently an error (or warning) if: [d = digit] .. (d?: 4) as the ? isn't needed"],
         RR: ['optional on always set: yes'],
         RS: None, RT: ['strict-spelling: yes.'],
         TM: None}
def his_words(title):
    b = recblock(title); k = b.index('His words, verbatim:') + len('His words, verbatim:')
    k = b.index('"', k) + 1; return b[k:re.compile(r'"\.?\s+Class:').search(b, k).start()].replace('\n', ' ')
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
    i = REC.index('### ' + title + '\n'); j = REC.find('\n### ', i + 1); return REC[i:j if j > 0 else len(REC)]
def line(pc, name):
    ls = [l for l in pc.split('\n') if l.startswith(name + ':')]; assert len(ls) == 1, (name, len(ls)); return ls[0]
DET = {'core': 'core_details', 'lib': 'library_details', 'parked': 'parked_details'}
def det_of(tag, now=NOW): return now[DET[tag.split('/')[0]]]
def nohist(det):
    """a details file without its `history:` fields (history items quote the text they replaced)"""
    out, inh = [], False
    for l in det.split('\n'):
        if l.startswith('## ') or any(l.startswith(f + ':') for f in ('slugs', 'rulings', 'rejected', 'readings', 'evidence')): inh = False
        if l.startswith('history:'): inh = True
        if not inh: out.append(l)
    return '\n'.join(out)

# ---------- answers ----------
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
    m = re.search(r'\(`(.*?)`[:;)]', l); return m.group(1) if m else None
class CondRx:
    """`/label_pat/ & cond` by python3 re: a match whose labels satisfy cond(m), every end tried (longest first), the
    predicate engines' WHOLE / SEARCHED / FIND-ALL."""
    def __init__(self, pat, cond=lambda m: True): self.rx, self.cond, self.seen = re.compile(pat), cond, []
    def at(self, s, i, whole):
        for j in range(len(s), i - 1, -1):
            if whole and j != len(s): continue
            m = self.rx.fullmatch(s, i, j)
            if m:
                self.seen.append(m)
                if self.cond(m): return (i, j)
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
    def __init__(self, p, callouts=None): self.rx = P.Pcre(p, callouts)
    def whole(self, s): return self.rx.whole(s)
    def search(self, s):
        r = self.rx.search(s); return (r[0], r[1]) if r else None
    def findall(self, s): return [(a, b) for a, b, _ in self.rx.findall(s)]
def answer(rx, mode, s):
    return ('HOLDS' if rx.whole(s) else 'FAILS') if mode == 'WHOLE' else se_fmt(rx.search(s), s) if mode == 'SEARCHED' else fa_fmt(rx.findall(s), s)
def run_line(rx, l):
    """(the run's answers, the printed answers) of one line"""
    c = claims(l); return [answer(rx, m, s) for m, s, _ in c], [v for _, _, v in c]
def answers_str(rx, l): return ' / '.join('%s `%s` %s' % (m, s, answer(rx, m, s)) for m, s, _ in claims(l))
def with_opts(f):
    keep = P.BASE_OPTS; out = {}
    try:
        for o, on in ((keep, 'no-auto-possess+no-start-optimize'), (0, 'default')):
            P.BASE_OPTS = o; out[on] = f()
    finally:
        P.BASE_OPTS = keep
    return out

# ---------- SUCC151 ----------
def tracked_state():
    return subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True).stdout
def succ():
    g = os.path.join(LANES, 'predfold1202h_evidence', 'predfold1202h_model.py')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix151_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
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
    print('   predfold1202h_model: rc %d; last line: %s' % (p.returncode, out[-1][:200]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:300])
    for s in stale: print('   NOT SEEN: %s' % s[:300])
    bad = []
    if und or stale or noreason or last != [out[-1]] or p.returncode == 0: bad.append('%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1][:120]))
    if before != after: bad.append('the run changed tracked files: %s' % after)
    check('SUCC151', not bad, 'predfold1202h_model: %d FAIL lines, each declared by its text with a reason; last "%s"; tracked tree unchanged by the run' % (len(fails), out[-1]) if not bad else str(bad))

# ---------- F1_151 ----------
MARK = ' (contradicted pending label-rhs-binding)'
HOLDMARK = ' (a compile error under label-rhs-binding; no shorthand spelling keeps these answers: held for the manager)'
# the cut's nine written-out lines, by their names, and what R-4 made of each
F1FATE = (('core/labels/paths/argument-default', 'Written out', 'error', None),
          ('core/labels/paths/argument-default', 'Alone first, written out', 'dropped', 'Alone first'),
          ('core/labels/paths/argument-default', "From outside, written out, through the call's label", 'dropped', 'From outside'),
          ('core/labels/paths/argument-default', 'From outside, written out, the full path', 'respelled', "From outside, the body's path"),
          ('core/labels/paths/argument-default', 'From outside, written out, both names', 'respelled', 'From outside, both names'),
          ('core/labels/paths/shorthand-outside', "From outside, written out, through the call's label", 'dropped', 'From outside'),
          ('core/labels/paths/shorthand-outside', 'From outside, written out, the full path', 'respelled', "From outside, the body's path"),
          ('core/labels/paths/shorthand-outside', 'From outside, written out, both names', 'respelled', 'From outside, both names'),
          ('core/labels/paths/shorthand-outside', 'From a binding\n that uses the caller, written out', 'renamed', 'From a binding that uses the caller, labelled'))
def line0(pc, name):  # the line of that name, or None
    ls = [l for l in pc.split('\n') if l.startswith(name + ':')]; return ls[0] if len(ls) == 1 else None
def rest(l):  # a line after its name
    return l[l.index(':') + 1:]
def f1():
    core, lib = NOW['core'], NOW['library']
    if sab('s2'): core = core.replace("(`[pub = B(A)] & (pub.p.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`)", "(`[pub = B(A)] & (pub.p.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`)" + MARK, 1)
    bad, fate = [], {}
    lt5 = lambda g: (lambda m: int(m.group(g)) < 5)
    for tag, name, what, now_name in F1FATE:
        o = line0(piece(OLD['core'], tag), name)
        if name.startswith('From a binding\n'): o = [l for l in piece(OLD['core'], tag).split('\n') if l.startswith(' that uses the caller, written out')][0]
        if not o or o.endswith(MARK) or '[A = A]' not in o: bad.append('cut line %s/%s not a written-out line' % (tag[-16:], name[:30])); continue
        o = o + MARK  # the cut's line as this lane first marked it (F1); the comparisons below strip the mark
        pc = piece(core, tag)
        if MARK in pc: bad.append('%s: a pending mark left' % tag)
        n = line0(pc, now_name) if now_name else None
        if what == 'error':
            n = line0(pc, name)
            if not (n and ': modes: a compile error (`B([A = A]) & (A.d: <5)`' in n and '(label-rhs-binding): "write B(A): the placed binding is read as A"' in n): bad.append('the error line')
        elif what == 'dropped':
            if line0(pc, name): bad.append('%s: "%s" still printed' % (tag[-16:], name))
            elif not n or prog_of(n) != prog_of(o).replace('B([A = A])', 'B(A)'): bad.append('%s: "%s" has no shorthand twin' % (tag[-16:], name))
            elif (claims(n) if ' WHOLE ' in n else 'error') != (claims(o) if ' WHOLE ' in o else 'error') or (' WHOLE ' not in n and ': modes: a compile error' not in n): bad.append('%s: "%s": its twin answers otherwise' % (tag[-16:], name))
        elif what == 'respelled':
            want = rest(o[:-len(MARK)]).replace('B([A = A])', 'B(A)').replace("the caller's `A` adds no level", 'the shorthand adds no level')
            if not n or rest(n) != want: bad.append('%s: "%s" not the cut line respelled' % (tag[-16:], now_name))
        elif what == 'renamed':  # R-8: held under R-4, then its written label renamed `a`
            if not n or rest(n) != rest(o[:-len(MARK)]).replace('`X & (X.A.h: <5)`', '`X & (X.a.h: <5)`').replace('B([A = A])', 'B([a = A])'): bad.append('the renamed line')
        fate[what] = fate.get(what, 0) + 1
    # re-runs: the respelled path line and the shorthand lines R-4's reading (1) rests on
    runs = ((('core/labels/paths/argument-default', "From outside, the body's path"), CondRx(r'(?P<h>\d)xx', lt5('h'))),
            (('core/labels/paths/shorthand-outside', "From outside, the body's path"), CondRx(r'(?P<h>\d)xx', lt5('h'))),
            (('core/labels/paths/argument-default', "The caller's read through the shorthand"), CondRx(r'(?P<d>\d)xx', lt5('d'))),
            (('core/labels/paths/argument-default', 'Alone first'), CondRx(r'(?P<d0>\d)-(?P<d>\d)', lt5('d'))),
            (('core/labels/paths/shorthand-outside', 'From a binding that uses the caller, labelled'), CondRx(r'(?P<h>\d)xx!', lt5('h'))))
    nrun = 0
    for (tag, name), rx in runs:
        l = line0(piece(core, tag), name)
        if not l: bad.append('no line ' + name); continue
        got, want = run_line(rx, l)
        if got != want: bad.append('%s: run %s, printed %s' % (name, got, want))
        nrun += 1
    C, Lb = norm(core), norm(lib)
    for s in ('Ruled (label-rhs-binding): the shorthand reads through the PLACED BINDING under its own name, with no label set; the written-out `B([A = A])` is no longer its meaning and is a compile error',
              'the clash rule (bare-label-clash, lib/builtin/pattern) keeps only names that enter scope from outside the definition (the manager\'s reading)',
              'Own-name recursion is unchanged where no binding of the name exists (the manager\'s reading).',
              '| `[=A]`, the placed binding A under its own name, no label set |',
              'His `[=year]` is the placed binding `year` under its own name, no label set',
              'a label set to the name of a binding in scope, `B([A = A])` (it says "write B(A): the placed binding is read as A"; ruled, label-rhs-binding)',
              '`pub.p.h` for `[pub = B(A)]`'):
        if norm(s) not in C: bad.append('core lacks: ' + s[:60])
    if 'A label SET to the name of a binding in scope (`[A = A]`) is a compile error before any clash (ruled, label-rhs-binding' not in Lb: bad.append('lib/builtin/pattern\'s clash bullet')
    if 'A public export of an argument\'s labels needs a written label of a name that is not a binding; the shorthand stays protected (a reading, his rule label-rhs-binding applied).' not in C: bad.append('R-8\'s reading')
    left = [l for l in core.split('\n') if '[A = A]' in l and (' WHOLE ' in l or ': modes: ' in l) and not l.startswith('- ') and 'a compile error (`B([A = A])' not in l]
    if left: bad.append('%d printed lines still use `[A = A]` unexplained' % len(left))
    check('F1_151', not bad, 'R-4: the nine written-out lines of the cut: %s; %d lines re-run equal (the two respelled path lines, the shorthand and "Alone first", the R-8 renamed line); every statement of the four readings; no pending mark left' % (', '.join('%s %d' % kv for kv in sorted(fate.items())), nrun) if not bad else str(bad))

# ---------- F2_151 ----------
NEWPH = 'a label written in the definition (a part label or a named group'
def f2():
    core, lib = NOW['core'], NOW['library']
    if sab('s3'): lib = lib.replace(NEWPH, 'a label of the definition (', 1)
    bad = []
    for f, t in (('core', core), ('library', lib), ('parked', NOW['parked'])):
        n = norm(t).count('a label of the definition')
        if n: bad.append('%s: "a label of the definition" %d times' % (f, n))
    sites = (('library', 'lib/builtin/pattern', 2), ('core', 'core/modules/default-set', 1), ('core', 'core/diagnostics/errors', 1), ('core', 'core/spellings/syntax-summary', 1))
    for f, tag, k in sites:
        c = norm(piece(lib if f == 'library' else core, tag)).count(NEWPH)
        if c != k: bad.append('%s: the new phrase %d times, expected %d' % (tag, c, k))
    check('F2_151', not bad, '"a label of the definition" gone from the base files; "%s…)" at 5 sites (pattern x2, default-set, the errors row, syntax-summary exception 2)' % NEWPH if not bad else str(bad))

# ---------- F3_151 ----------
def f3():
    core = NOW['core']
    if sab('s4'): core = core.replace('one this line brings included (ruled, clash-spread-names)', 'one this line brings included', 1)
    bad = []
    if 'one this line brings included (ruled, clash-spread-names)' not in norm(piece(core, 'core/modules/default-set')): bad.append('default-set unmarked')
    if 'a label set to that name, or a bare name in pattern position, becomes a compile error (ruled, clash-spread-names: the accepted cost of `{*}`, core/modules/default-set)' not in norm(piece(core, 'core/modules/all-symbols')): bad.append('all-symbols sentence')
    e = entry(NOW['core_details'], 'core/modules/default-set')
    if not re.search(r'^slugs: .*\bclash-spread-names\b', e, re.M): bad.append('slug missing')
    if '(r151 F3) "one this line brings included"' not in field(e, 'readings') or 'then RULED the same day by clash-spread-names' not in field(e, 'readings'): bad.append('the reading missing')
    check('F3_151', not bad, 'default-set\'s clause first marked a reading pending clash-spread-names, then (R-5) ruled; all-symbols states the later-addition cost; slug and reading in the details' if not bad else str(bad))

# ---------- CALL151 ----------
def call():
    ld = NOW['library_details']
    if sab('s5'): ld = ld.replace("WHOLE `ab` FAILS, `ba` HOLDS, `aa` HOLDS", "WHOLE `ab` HOLDS, `ba` HOLDS, `aa` HOLDS", 1)
    bad = []
    pc = norm(piece(NOW['library'], 'lib/builtin/pattern'))
    for s in ("A bare label shares three things with PCRE's subroutine call `(?&x)`: it places the pattern, not the text; the flags in force where the group is written come along; a `::` inside it stays inside it",
              "Unlike PCRE's call, an explicit flag in force where it is used reaches it (the line \"No flag at the group\"), and two groups of one name give the union of their patterns, where PCRE's call takes the first group"):
        if s not in pc: bad.append('piece lacks: ' + s[:60])
    if "is PCRE's subroutine call `(?&x)` in effect" in pc: bad.append('the old sentence left')
    nf = line(piece(NOW['library'], 'lib/builtin/pattern'), 'No flag at the group')
    if '`(?<x>ab),(?i:ab)`' not in nf: bad.append('the line "No flag at the group" does not place `(?i:ab)`')
    def runs():
        a = P.Pcre(r'(?<x>ab),(?i)(?&x)').whole('ab,AB'); b = P.Pcre(r'(?<x>ab),(?i:ab)').whole('ab,AB')
        j = P.Pcre(r"(?J)(?:(?'x'a)|(?'x'b))(?&x)")
        return a, b, j.whole('ab'), j.whole('ba'), j.whole('aa')
    res = with_opts(runs); first = next(iter(res.values()))
    if any(v != first for v in res.values()): bad.append('option sets differ')
    H = lambda v: 'HOLDS' if v else 'FAILS'
    a, b, ab, ba, aa = first
    want1 = "`(?<x>ab),(?i)(?&x)` WHOLE `ab,AB` %s where pcrec places `(?<x>ab),(?i:ab)`, %s" % (H(a), H(b))
    want2 = "`(?J)(?:(?'x'a)|(?'x'b))(?&x)` WHOLE `ab` %s, `ba` %s, `aa` %s" % (H(ab), H(ba), H(aa))
    rd = field(entry(ld, 'lib/builtin/pattern'), 'readings')
    for w in (want1, want2):
        if w not in rd: bad.append('details differ from the run: ' + w)
    check('CALL151', not bad, 'the shares/differs sentence stated; libpcre2 %s, both option sets: %s; %s' % (P.version(), want1, want2) if not bad else str(bad))

# ---------- F5_151 ----------
TAKEN = '(the reading inside (a), taken with it; his words do not address it)'
def f5():
    lib = NOW['library']
    if sab('s6'): lib = lib.replace('(`lib.rx.digit`; the reading inside (a), taken with it)', '(`lib.rx.digit`)', 1)
    bad = []
    for tag, t, s in (('lib/builtin/export', lib, 'read through it (`lib.rx.digit`; the reading inside (a), taken with it)'),
                      ('lib/builtin/import', lib, 'reads through it (the reading inside namespace-construction (a), taken with it: lib/builtin/export)'),
                      ('core/modules/map', NOW['core'], 'so a path reads through it (`lib.rx.digit`; the reading inside namespace-construction (a), taken with it)')):
        if s not in norm(piece(t, tag)): bad.append('%s lacks the mark' % tag)
    for f in BASE:
        if 'now the ruled mechanism' in (lib if f == 'library' else NOW[f]): bad.append('"now the ruled mechanism" left in ' + f)
    n = sum(NOW[f].count('staying a module, read through by paths (`lib.rx.digit`) ' + TAKEN) for f in ('core_details', 'library_details', 'parked_details'))
    if n != 4: bad.append('%d details rulings items marked, expected 4' % n)
    if 'TAKEN WITH (a), a reading' not in field(entry(NOW['library_details'], 'lib/builtin/export'), 'readings'): bad.append('export reading not re-marked')
    check('F5_151', not bad, 'the module-member reading marked "the reading inside (a), taken with it" at export, import, map and 4 details rulings items; "now the ruled mechanism" gone' if not bad else str(bad))

# ---------- F6_151 ----------
def f6():
    cd, ld = NOW['core_details'], NOW['library_details']
    if sab('s7'): cd = cd.replace('rx-skip-scope OPEN [RULED 2026-12-02 by rx-skip-scope (a)', 'rx-skip-scope OPEN [', 1)
    bad = []
    if 'queued as bare-label-pattern (not asked) [RULED 2026-12-02 by bare-label-pattern' not in field(entry(cd, 'core/modules/names'), 'rulings'): bad.append('core/modules/names unmarked')
    if 'queued as bare-label-pattern (not asked) [RULED 2026-12-02 by bare-label-pattern' not in field(entry(ld, 'lib/builtin/pattern'), 'rulings'): bad.append('lib/builtin/pattern unmarked')
    if 'rx-skip-scope OPEN [RULED 2026-12-02 by rx-skip-scope (a)' not in field(entry(cd, 'core/patterns/no-go-back'), 'readings'): bad.append('no-go-back unmarked')
    unm = []
    for f, t in (('core_details', nohist(cd)), ('library_details', nohist(ld))):
        for slug in ('bare-label-pattern', 'namespace-construction'):
            for m in re.finditer(r'queued as %s \(not asked\)' % slug, t):
                if not t[m.end():m.end() + 8].startswith(' [RULED'): unm.append((f, slug))
        for m in re.finditer(r'rx-skip-scope OPEN', t):
            if not t[m.end():m.end() + 8].startswith(' [RULED'): unm.append((f, 'rx-skip-scope OPEN'))
    if unm: bad.append('unmarked: %s' % unm)
    noted = sum(t.count('queued as pcrec-first-level (not asked)') for t in (cd, ld))
    check('F6_151', not bad, 'the two rule-stating items marked RULED (bare-label-pattern at core/modules/names and lib/builtin/pattern; rx-skip-scope OPEN at no-go-back), the 3 namespace-construction "queued" items marked; none unmarked; NOTED, not touched: %d "queued as pcrec-first-level (not asked)" items' % noted if not bad else str(bad))

# ---------- F7_151 ----------
def f7():
    core = NOW['core']
    if sab('s8'): core = core.replace('never a name outside it, with x set only after', 'never a label outside set after', 1)
    bad = []
    fl = norm(piece(core, 'core/labels/flow'))
    if 'never a name outside it, with x set only after' not in fl: bad.append('flow lacks the new words')
    for f in BASE:
        if 'never a label outside set after' in norm(core if f == 'core' else NOW[f]): bad.append('the fused wording left in ' + f)
    if 'with his asked wording' in NOW['core_details']: bad.append('"with his asked wording" left')
    if "with the wording of option (a) as asked, the manager's" not in NOW['core_details']: bad.append('the warnings history not reworded')
    check('F7_151', not bad, 'flow: "never a name outside it, with x set only after"; the warnings history: the wording of option (a), the manager\'s' if not bad else str(bad))

# ---------- EDGES151 ----------
def edges():
    ld = NOW['library_details']
    if sab('s9'): ld = ld.replace('"nested recursion at the same subject position"', '"recursion too deep"', 1)
    bad = []
    pc = norm(piece(NOW['library'], 'lib/builtin/pattern'))
    for s in ('A bare label nested in a group that is itself placed (`[d = /\\d/] .. [r = d .. "-" .. d] .. r`) is resolved statically, its pattern written in, never a call',
              'a cycle of labels (`[x = "a" .. y?] .. [y = "b" .. x?]`) and a bare label used before its group are recursion, "recursion: under construction", never illegal (the manager\'s readings)',
              'inside a lookbehind PCRE refuses it at compile time (`(?<x>a(?<=(?&x))?b)`',
              'left recursion (`(?<x>(?&x)a|b)`) is PCRE\'s run-time error "nested recursion at the same subject position", for which the modes have no error channel',
              'a binding naming itself (`A := "a" .. A? .. "b"`) is not stated (binding-own-name, to ask when recursion\'s meaning is built)'):
        if s not in pc: bad.append('piece lacks: ' + s[:60])
    if 'and so are a cycle of labels and a bare label used before its group (the manager\'s readings)' not in norm(piece(NOW['core'], 'core/diagnostics/errors')): bad.append('the errors index lacks F8')
    def runs():
        try: P.Pcre(r'(?<x>a(?<=(?&x))?b)'); lb = 'compiled'
        except ValueError as e: lb = str(e).split(': ', 1)[1]
        try: P.Pcre(r'(?<x>(?&x)a|b)').whole('ba'); lr = 'ran'
        except RuntimeError as e: lr = str(e).split(': ', 1)[1]
        fw = P.Pcre(r'(?&x),(?<x>\d+)').whole('12,345')
        return lb, lr, fw
    res = with_opts(runs); first = next(iter(res.values()))
    if any(v != first for v in res.values()): bad.append('option sets differ')
    lb, lr, fw = first
    rd = field(entry(ld, 'lib/builtin/pattern'), 'readings')
    for w in ('`(?<x>a(?<=(?&x))?b)` a compile error, "%s"' % lb, '`(?<x>(?&x)a|b)` on `ba` the run-time error "%s"' % lr,
              '`(?&x),(?<x>\\d+)` WHOLE `12,345` %s' % ('HOLDS' if fw else 'FAILS')):
        if w not in rd: bad.append('details differ from the run: ' + w)
    check('EDGES151', not bad, 'F8 readings and F9 edges stated (pattern piece, errors index); libpcre2 both option sets: lookbehind "%s"; left recursion "%s"; forward call `(?&x),(?<x>\\d+)` WHOLE `12,345` %s' % (lb, lr, 'HOLDS' if fw else 'FAILS') if not bad else str(bad))

# ---------- PLACED151 ----------
PL_PROG = '[x = /(?<d>\\d)/] .. x & (d: <5)'
def placed():
    lib = NOW['library']
    if sab('s10'): lib = lib.replace('A label read beside the copy: WHOLE `37` HOLDS', 'A label read beside the copy: WHOLE `37` FAILS', 1)
    bad = []
    for f in BASE:
        t = lib if f == 'library' else NOW[f]
        for s in ('sets no labels', 'label the placement'):
            if s in norm(t): bad.append('%s still says "%s"' % (f, s))
    pc = piece(lib, 'lib/builtin/pattern')
    if 'The labels inside the placed copy come with it, behind its gate, nameless until labelled: a bare label is the one-step path, so core/labels/paths/placed-part applies' not in norm(pc): bad.append('placed-part not stated')
    l = line(pc, 'A label read beside the copy')
    if prog_of(l) != PL_PROG: bad.append('program %r, declared %r' % (prog_of(l), PL_PROG))
    lt5 = lambda m: m.group('d') is not None and int(m.group('d')) < 5
    mine = CondRx(r'(?P<x>(?P<d>\d))(?:\d)', lt5)              # the copy written out, its labels behind its gate: unread
    got, printed = run_line(mine, l)
    if got != printed: bad.append('this file\'s reading: run %s, printed %s' % (got, printed))
    other = CondRx(r'(?P<x>(?P<d0>\d))(?P<d>\d)', lt5)         # the contrast: the copy's d read (the last mention)
    alt = answers_str(other, l)
    def pc_run():
        rx = PcRx(r'(?<x>(?<d>\d))(?&x)(?C"c")', {'c': lambda c: int(c.get('d')) < 5})
        return run_line(rx, l)[0]
    pres = with_opts(pc_run); pfirst = next(iter(pres.values()))
    if any(v != pfirst for v in pres.values()): bad.append('option sets differ')
    if pfirst != got: bad.append('PCRE\'s contrast differs: %s' % pfirst)
    def wit():
        rx = P.Pcre(r'(?<x>(?<d>\d)+),(?&x)'); sb = b'12,345'
        rc = P.L.pcre2_match_8(rx.code, sb, len(sb), 0, P.PCRE2_ANCHORED | P.PCRE2_ENDANCHORED, rx.md, None)
        w = rx.match('12,345', 0, P.PCRE2_ANCHORED | P.PCRE2_ENDANCHORED); return rc, w[2]['d']
    wr = with_opts(wit); rc, wd = next(iter(wr.values()))
    if any(v != (rc, wd) for v in wr.values()) or rc != 3 or wd != '2': bad.append('witness rc %s d %s' % (rc, wd))
    l2 = line(pc, 'Labels inside a placed copy')
    cap = CondRx(r'(?P<x>(?P<d>\d)+),(?:\d+)')
    g2, p2 = run_line(cap, l2)
    if g2 != p2: bad.append('"Labels inside a placed copy": run %s, printed %s' % (g2, p2))
    m = cap.rx.fullmatch('12,345')
    if not m or m.group('d') != '2' or '(d = `2`)' not in l2: bad.append('"Labels inside a placed copy": d %s' % (m and m.group('d')))
    print('   the line: `%s`: %s' % (PL_PROG, answers_str(mine, l)))
    print('   the copy\'s d instead (the last mention), for contrast: %s' % alt)
    check('PLACED151', not bad, 'reading (3) gone from the base files; placed-part stated for a bare label\'s copy; `%s` re-run: %s (the group\'s d; PCRE\'s `(?<x>(?<d>\\d))(?&x)` equal, both option sets); witness `(?<x>(?<d>\\d)+),(?&x)` rc %d, d = `%s`, PCRE\'s contrast only; "Labels inside a placed copy" re-run (d = `2`)' % (PL_PROG, ' / '.join(got), rc, wd) if not bad else str(bad))

# ---------- PLAN151 ----------
PARKED = (('parked/ideas/recursion-kinds', 'Trigger: the first `json` member that nests.', 'trigger: the first `json` member that nests'),
          ('parked/ideas/namespace-node', 'Trigger: the first library with two sub-namespaces sharing a helper.', 'trigger: the first library with two sub-namespaces sharing a helper'),
          ('parked/ideas/skip-warning-site', 'Trigger: the first library literal carrying `(*SKIP)`.', 'trigger: the first library literal carrying `(*SKIP)`'))
def plan():
    parked = NOW['parked']
    if sab('s11'): parked = parked.replace('Trigger: the first `json` member that nests.', 'Trigger: a program asking for it.', 1)
    bad = []
    rv = norm(R(REVIEW + '.md'))
    for tag, trig, inrev in PARKED:
        try: pc = piece(parked, tag)
        except AssertionError: bad.append('no parked piece ' + tag); continue
        if trig not in pc: bad.append('%s: trigger %r missing' % (tag, trig))
        if inrev not in rv: bad.append('the review lacks the trigger words %r' % inrev)
        e = entry(NOW['parked_details'], tag)
        if not e or 'PARKED with the critic\'s trigger' not in e: bad.append('%s: details entry' % tag)
    rd = field(entry(NOW['library_details'], 'lib/builtin/pattern'), 'readings')
    for s in ('PLAN (r151 F9) binding-own-name', 'PLAN (r151 F11) a bare label in pattern position, site by site', 'to ask later as bare-name-in-hole',
              '(r151 F12 (a)) a bare label as the one-step path of core/labels/paths/placed-part', 'the unification TAKEN by F10'):
        if s not in rd: bad.append('pattern readings lack: ' + s[:50])
    check('PLAN151', not bad, 'F9 PLAN binding-own-name and F11 site lines (the hole to ask later as bare-name-in-hole) in lib/builtin/pattern\'s readings; F12 (a) noted; F12 (b)-(d) parked (%s), triggers equal to the filed review\'s words' % ', '.join(t for t, _, _ in PARKED) if not bad else str(bad))

# ---------- PLACEMENT151 ----------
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
# every move against the cut, with its reason (his sense: the group as labelled where it is set)
PLMOVES = {
    ('library', 'lib/builtin/pattern'): (-1, 'F10: "label the placement to read anything" (the pattern sense) removed with reading (3)'),
    ('core', 'core/conditions/form'): (+3, 'R-1: his table, "the PLACEMENT, the group where it is set", "the placement", "its own placement" (his sense)'),
    ('core', 'core/labels/flow'): (+1, 'R-1: "its own placement, as the condition written outside" (his sense)'),
    ('core_details', 'core/labels/paths/placed-part'): (+7, 'the DISCUSSION citation: his words (3), the record title (1), "his placement is the labelled group" (1), the census remark (2)'),
    ('library_details', 'lib/builtin/pattern'): (+7, 'the DISCUSSION citation: his words (3), the record title (1), "the placement (the group where it is set" (1); R-1\'s item "the label is the placement" (1); the history item quoting the removed pattern-sense text (1)'),
    ('core_details', 'core/conditions/form'): (+8, 'the DISCUSSION citation: his words (3), the record title (1), "a bare label is the placement" (1); R-1\'s item "the placement", "both the placement", "its own placement" (3)'),
    ('core_details', 'core/labels/flow'): (+1, 'R-1\'s item: "its own placement"'),
    ('core_details', 'core/conditions/form/value-left'): (+1, 'his question quoted: "a pattern not a placement"'),
    ('core_details', 'core/conditions/form/optional-edges'): (+1, 'his question quoted'),
    ('core_details', 'core/conditions/defaults'): (+1, 'his question quoted'),
}
PATTERN_SENSE = ('label the placement', 'flag at the placement', 'placement of the pattern', 'placement of its pattern', 'the placement places', 'placed copy is a placement')
def placement():
    now = dict(NOW)
    if sab('s12'): now['library'] = now['library'].replace('to read the copy\'s, label it,', 'to read the copy\'s, label the placement,', 1)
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
    for n in NAMES:
        for s in PATTERN_SENSE:
            if s in norm(now[n] if n in BASE else nohist(now[n])).lower(): bad.append('%s: pattern-sense "%s"' % (n, s))
    tot = sum(b.values())
    check('PLACEMENT151', not bad, 'the six files: %d occurrences of "placement" in %d (file, piece) cells; %d cells moved against the cut, each declared (1 pattern-sense use removed; the rest his sense or his words quoted); no pattern-sense phrase' % (tot, len(b), len(moves)) if not bad else str(bad))

# ---------- CITES151 ----------
def rec_range():
    heads = re.findall(r'^### (.*)$', REC, re.M); i, j = heads.index(TD), heads.index(END); return heads[i:j + 1]
def cites():
    now = dict(NOW)
    if sab('s13'): now['core_details'] = now['core_details'].replace('(record: "%s")' % RB, '(record: "x")', 1)
    bad, n = [], 0
    WORDS[RS] = [his_words(RS)]; WORDS[LRB] = [his_words(LRB)]
    rng = rec_range()
    if rng != [TD, TM, RB, RQ, RA, RR, LRB, RS, RT]: bad.append('range is %s' % rng)
    for t in rng:
        if t in NOT_FOLDED:
            cited = sum(NOW[d].count('(record: "%s")' % t) for d in ('core_details', 'library_details', 'parked_details'))
            print('   %s: %s (cited %d times)' % (t[:60], NOT_FOLDED[t], cited))
            if cited: bad.append('declared not folded but cited: ' + t[:50])
            continue
        blk = norm(recblock(t))
        for w in WORDS[t] or []:
            if norm(w) not in blk: bad.append('the record moved: %s' % w[:40])
        for tag in re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split():
            e = entry(det_of(tag, now), tag)
            item = [l for l in field(e or '', 'rulings').split('\n') if '(record: "%s")' % t in l]
            if not item: bad.append('not at %s: %s' % (tag, t[:50])); continue
            if WORDS[t] is None:
                if not item[0].startswith('- 2026-12-02 (class: MANAGER, no owner words) (record:'): bad.append('the MANAGER entry not marked at %s' % tag); continue
            elif not all('"%s"' % norm(w) in norm(item[0]) for w in WORDS[t]): bad.append('his words not verbatim at %s: %s' % (tag, t[:40])); continue
            n += 1
    for tag, s in (('lib/builtin/pattern', 'label-rhs-binding'), ('core/modules/default-set', 'clash-spread-names'), ('core/conditions/form', 'bare-name-conditions'), ('core/conditions/defaults', 'optional-on-always-set'), ('core/modules/default-set', 'strict-spelling')):
        if not re.search(r'^slugs: .*\b%s\b' % s, entry(det_of(tag, now), tag), re.M): bad.append('slug %s missing at %s' % (s, tag))
    check('CITES151', not bad, '%d record entries in range (%s .. %s, END pinned at strict-spelling, extended by R-1..R-7) cited at all %d tags of the %d folded, his words verbatim; the 5 slugs placed' % (len(rng), rng[0][:40], rng[-1][:45], n, len(rng) - len(NOT_FOLDED)) if not bad else str(bad))

# ---------- NAMEGRID151 ----------
VAL_P = '/(?<h>\\d)(?<s>[5-9])/ & (h: s)'
VAL_T = '/(?<h>\\d)(?<s>[5-9])/ & (h: $s)'
def namegrid():
    core = NOW['core']
    if sab('s14'): core = core.replace("A label's pattern on the value side: WHOLE `75` HOLDS, `88` HOLDS", "A label's pattern on the value side: WHOLE `75` HOLDS, `88` FAILS", 1)
    C, L = norm(core), norm(NOW['library'])
    form = piece(core, 'core/conditions/form')
    bad = []
    def tri(rx, s1, s2, s3): return 'WHOLE `%s` %s / SEARCHED `%s` %s / FIND-ALL `%s` %s' % (s1, answer(rx, 'WHOLE', s1), s2, answer(rx, 'SEARCHED', s2), s3, answer(rx, 'FIND-ALL', s3))
    lt5h = lambda m: m.group('h') is not None and int(m.group('h')) < 5
    # the printed value-side lines
    lp, lt = line(form, "A label's pattern on the value side"), line(form, 'Its text on the value side')
    rp = CondRx(r'(?P<h>\d)(?P<s>[5-9])', lambda m: re.fullmatch('[5-9]', m.group('h')) is not None)   # h's text in s's PATTERN
    rt = CondRx(r'(?P<h>\d)(?P<s>[5-9])', lambda m: m.group('h') == m.group('s'))                     # h's text equal to s's TEXT
    for nm, l, rx, pr in (('pattern', lp, rp, VAL_P), ('text', lt, rt, VAL_T)):
        if prog_of(l) != pr: bad.append('%s: program %r, declared %r' % (nm, prog_of(l), pr))
        g, p = run_line(rx, l)
        if g != p: bad.append('value side, %s: run %s, printed %s' % (nm, g, p))
    S = 'Ruled (bare-name-conditions), his table: '
    rows = [
        ('label only', 'pattern position', L, "in pattern position a bare name that is a label written in the definition (a part label or a named group; the manager's reading of the ruled words), with no binding of that name in scope, is `pattern(x)`",
         '`[x = /\\d+/] .. "," .. x`: ' + tri(CondRx(r'(?P<x>\d+),(?:\d+)'), '12,12', 'a 12,345 7,7', '1,2 3,3 45,6')),
        ('binding only', 'pattern position', C, 'A bare name is a LABEL in a label slot (left of `:` or `?:`, left of the labelling `=`, in an export list, a symbol or reference argument its callee\'s head declares) and a BINDING elsewhere',
         '`A .. "," .. A`, A := `/\\d+/`: ' + tri(CondRx(r'(?:\d+),(?:\d+)'), '12,345', 'a 12,345 7,7', '1,2 3,3 45,6')),
        ('both', 'pattern position', L, "a bare name that is both a label written in the definition (a part label or a named group; the manager's reading of the ruled words) and a binding in scope is a compile error naming `pattern(x)` or a rename",
         'compile error (`[x = /\\d+/] .. "," .. x` with x := `/\\w/` in scope)'),
        ('own name', 'pattern position', L, 'Ruled, UNDER CONSTRUCTION (own-name recursion): inside `[x = …x…]` the inner bare `x` is x itself, recursively',
         'under construction (`[x = "a" .. x? .. "b"]`, the meaning to come: ' + ' / '.join(answer(PcRx('(?<x>a(?&x)?b)'), m, s) for m, s in (('WHOLE', 'aabb'), ('SEARCHED', 'xaaabbb'), ('FIND-ALL', 'ab aabb aab'))) + ')'),
        ('label only', 'left of `:`', C, S + 'left of `:` a bare label is the PLACEMENT, the group where it is set, its text tested',
         '`/(?<h>\\d)x/ & (h: <5)`: ' + tri(CondRx(r'(?P<h>\d)x', lt5h), '3x', 'a7x 3x', '3x 7x 4x')),
        ('binding only', 'left of `:`', C, 'a name only a binding there is a compile error',
         'compile error (`/\\dx/ & (A: "1")`, A := `/\\d/`)'),
        ('both', 'left of `:`', C, 'a name both is the placement',
         'the label (`/(?<h>\\d)x/ & (h: <5)`, h := `/z/` in scope): ' + tri(CondRx(r'(?P<h>\d)x', lt5h), '3x', 'a7x 3x', '3x 7x 4x')),
        ('own name', 'left of `:`', C, "a label's own name inside `[x = …]` is its own placement, as the condition written outside (`[x = /\\d/ & (x: <5)]` as `[x = /\\d/] & (x: <5)`)",
         '`[x = /\\d/ & (x: <5)]` as `[x = /\\d/] & (x: <5)`: ' + tri(CondRx(r'(?P<x>\d)', lambda m: int(m.group('x')) < 5), '3', '7 3', '3 7 4')),
        ('label only', 'value side', C, 'On the value side a bare name only a label is its PATTERN',
         '`%s`: %s (the line "A label\'s pattern on the value side")' % (VAL_P, answers_str(rp, lp))),
        ('binding only', 'value side', C, 'a binding its value',
         '`/(?<h>\\d)x/ & (h: S)`, S := `/[0-4]/`: ' + tri(CondRx(r'(?P<h>\d)x', lambda m: re.fullmatch('[0-4]', m.group('h')) is not None), '3x', 'a7x 3x', '3x 7x 4x')),
        ('both', 'value side', C, 'both the clash compile error',
         'compile error (`/(?<h>\\d)(?<s>\\d)x/ & (h: s)`, s := `/[0-4]/` in scope) — MOVED: at the cut the binding, with `pcrec.label.hidden` (predfold1202h NAMEGRID1202H): ' + tri(CondRx(r'(?P<h>\d)(?P<s>\d)x', lambda m: re.fullmatch('[0-4]', m.group('h')) is not None), '39x', 'a71x 39x', '39x 71x 44x')),
        ('own name', 'value side', C, "the label's own name recursion (under construction)",
         'under construction (`[x = /\\d/ & (h: x)]`)'),
    ]
    for kind, pos, t, sent, outcome in rows:
        ok = norm(sent) in t
        if not ok: bad.append('%s x %s: deciding sentence missing: %s' % (kind, pos, sent[:60]))
        print('   %-12s x %-16s | %s | %s' % (kind, pos, ('"' + sent[:60] + '…"') if ok else 'SENTENCE MISSING', outcome[:300]))
    if 'Pending bare-name-conditions' in core: bad.append('the pending mark left')
    check('NAMEGRID151', not bad, '12 cells, all decided by bare-name-conditions or earlier rulings (each sentence present; 7 runs, 3 compile errors, 2 under construction); 1 cell MOVED (both x value side: the binding -> the clash compile error); the two value-side lines re-run (python3 -I re), programs equal to their declared texts' if not bad else str(bad))

# ---------- OPTDOLLAR151 ----------
OPT_LINES = (('`?:` on the label', '/(?<h>\\d)?x/ & (h ?: <5)', True), ('`?:` on its text', '/(?<h>\\d)?x/ & ($h ?: <5)', True),
             ('`:` on the label or its text', '/(?<h>\\d)?x/ & (h: <5)', False))
def optdollar():
    core = NOW['core']
    if sab('s15'): core = core.replace('`?:` on its text: WHOLE `x` HOLDS', '`?:` on its text: WHOLE `x` FAILS', 1)
    pc = piece(core, 'core/conditions/form/value-left'); bad = []
    domain = [str(i) for i in range(10)]                     # the texts `\d` can set
    absent_ok = any(int(v) < 5 for v in domain)              # optional-edges: the domain meets the set
    got = {}
    for nm, prog, opt in OPT_LINES:
        l = line(pc, nm)
        if prog_of(l) != prog: bad.append('%s: program %r, declared %r' % (nm, prog_of(l), prog))
        cond = (lambda m: absent_ok if m.group('h') is None else int(m.group('h')) < 5) if opt else (lambda m: m.group('h') is not None and int(m.group('h')) < 5)
        g, p = run_line(CondRx(r'(?P<h>\d)?x', cond), l); got[nm] = g
        if g != p: bad.append('%s: run %s, printed %s' % (nm, g, p))
    rq = norm(recblock(RQ))
    for nm, rtxt in (('`?:` on the label', '`(h ?: <5)` WHOLE `x` holds, `3x` holds, `7x` fails / SEARCHED `7x x 3x` `x`@1 / FIND-ALL `x 3x 7x` [`x`@0, `3x`@2, `x`@6]'),
                     ('`:` on the label or its text', '`(h: <5)` and `($h: <5)` WHOLE `x` fails, `3x` holds, `7x` fails / `3x`@5 / [`3x`@2]')):
        if rtxt not in rq: bad.append('the record text moved: ' + rtxt[:40])
        g = got[nm]
        rec_ans = re.findall(r'`[^`]*` (holds|fails)', rtxt)
        if [x.upper() for x in rec_ans] != [{'HOLDS': 'HOLDS', 'FAILS': 'FAILS'}[v] for v in g[:3]] or g[3] not in rtxt or g[4] not in rtxt:
            bad.append('%s differs from the record\'s table: %s' % (nm, g))
    if got['`?:` on the label'] != got['`?:` on its text']: bad.append('`($h ?: <5)` does not answer as `(h ?: <5)`')
    if '`($h ?: S)` answers as `(h ?: S)`' not in norm(pc): bad.append('the reading not stated')
    check('OPTDOLLAR151', not bad, '3 lines re-run (python3 -I re, match ends enumerated; the absent case derived: h\'s domain `\\d` meets `<5`, %s): `(h ?: <5)` = `($h ?: <5)` %s; `(h: <5)` %s; equal to the record\'s table' % (absent_ok, ' / '.join(got['`?:` on the label']), ' / '.join(got['`:` on the label or its text'])) if not bad else str(bad))

# ---------- ALWAYS151 ----------
AL_PROG = '[d = rx.digit] .. (d ?: "4")'
def always():
    core = NOW['core']
    if sab('s16'): core = core.replace("a default that can never be used: one beside `?:`; `?:` or a default on a label the compiler proves always set", "a default that can never be used: one beside `?:`, one on `$0`; `?:` on `$0`", 1)
    bad = []
    l = line(piece(core, 'core/conditions/defaults'), 'On a label always set')
    if prog_of(l) != AL_PROG or '`[d = rx.digit] .. (d: "4")`' not in l or '`pcrec.default.unused`' not in l: bad.append('the line\'s programs: %r' % prog_of(l))
    opt = CondRx(r'(?P<d>\d)', lambda m: (m.group('d') == '4') if m.group('d') is not None else True)
    pl = CondRx(r'(?P<d>\d)', lambda m: m.group('d') == '4')
    g1, p1 = run_line(opt, l); g2, _ = run_line(pl, l)
    if g1 != p1: bad.append('`?:` form: run %s, printed %s' % (g1, p1))
    if g1 != g2: bad.append('the two forms differ: %s / %s' % (g1, g2))
    if any(m.group('d') is None for m in opt.seen + pl.seen): bad.append('d unset in some match: not always set')
    C = norm(core)
    for s in ("| `pcrec.default.unused` | a default that can never be used: one beside `?:`; `?:` or a default on a label the compiler proves always set, wherever it can decide (`$0` its first case) | default-unused, optional-on-always-set;",
              "`?:` or a default on a label the compiler proves always set, wherever it can decide, draws the same, `$0` its first case (ruled, optional-on-always-set",
              "it is the first case of the rule for any label the compiler proves always set (ruled, optional-on-always-set",
              "so do `?:` and a default on any label the compiler proves always set, wherever it can decide, `$0` its first case (ruled, optional-on-always-set"):
        if s not in C: bad.append('missing: ' + s[:60])
    check('ALWAYS151', not bad, '`%s` and `(d: "4")` re-run (python3 -I re): %s, equal; d set in all %d matches tried; the warnings row and its three sites (optional-entry, match-so-far, defaults) generalized' % (AL_PROG, ' / '.join(g1), len(opt.seen) + len(pl.seen)) if not bad else str(bad))

# ---------- REVIEW151 ----------
CRITIC_FILES = ('examples.md', 'genform.md', 'ruling.md', 'COMMON.md', 'coordinator_process.md')
def review():
    rv = R(REVIEW + '.md')
    if sab('s17'): rv = '\n'.join(l for l in rv.split('\n') if not l.startswith('> - F10 '))
    bad = []
    if not rv.startswith('# Review r151 — predfold1202h (design, LIGHT) — dispositions RULED\n'): bad.append('first line')
    if '\n## Dispositions RULED (the predicate manager, 2026-12-02)\n' not in rv: bad.append('no Dispositions RULED section')
    disp = os.path.join(SCR, 'pred', 'r151_dispositions.md'); src = 'scratch'
    if os.path.exists(disp):
        dl = [l for l in open(disp, encoding='utf-8').read().split('\n') if l.strip()]
    else:
        src = 'declared'; dl = ['# r151 (predfold1202h) dispositions — RULED by the manager 2026-12-02'] + ['- F%d ' % i for i in range(1, 13)]
    for d in dl:
        if not any(l.startswith('> ' + d) for l in rv.split('\n')): bad.append('dispositions line not quoted: ' + d[:40])
    draft = os.path.join(SCR, 'crit-predfold1202h', '2026-12-02-r151-predfold1202h.md')
    if os.path.exists(draft):
        body = open(draft, encoding='utf-8').read().split('\n', 1)[1]
        if body.rstrip('\n') not in rv: bad.append('the draft body not filed verbatim')
    for f in CRITIC_FILES:
        p = os.path.join(ROOT, REVIEW, f)
        if not os.path.exists(p) or os.path.getsize(p) == 0: bad.append('critic file missing: ' + f)
    idx = [l for l in R('docs/dev/reviews/INDEX.md').split('\n') if l.startswith('- 2026-12-02 r151 predfold1202h ')]
    if len(idx) != 1 or not idx[0].endswith('→ 2026-12-02-r151-predfold1202h.md'): bad.append('INDEX line: %d' % len(idx))
    check('REVIEW151', not bad, 'filed: the draft body verbatim, "Dispositions RULED" quoting all %d lines of r151_dispositions.md (%s), %d critic/coordinator files, the INDEX line' % (len(dl), src, len(CRITIC_FILES)) if not bad else str(bad))

# ---------- HELD151 ----------
HELD = ('tuple-parts', 'zero-bound-alone', 'restriction-limit-spelling', 'explicit default is written inside a computed value')
def held():
    base = {n: NOW[n] for n in BASE}
    if sab('s18'): base['library'] = base['library'] + '\n- Ruled (bare-name-in-hole): x\n'
    bad = []
    for h in HELD:
        a = sum(OLD[n].count(h) for n in BASE); b = sum(t.count(h) for t in base.values())
        if a != b: bad.append((h, a, b))
    B = ' '.join(norm(t) for t in base.values())
    for s in ('bare-name-in-hole', 'binding-own-name'):
        if re.search(r'(?i)ruled[^.;]{0,3}\(?' + s, B) or ('Ruled (%s' % s) in B: bad.append(s + ' written as ruled')
    if 'pending label-rhs-binding' in B or 'pending clash-spread-names' in B: bad.append('a pending mark left for a ruled ask')
    if 'binding-own-name, to ask when recursion\'s meaning is built' not in B: bad.append('binding-own-name not marked to ask')
    for v in ('(*COMMIT)', '(*PRUNE)', '(*THEN)'):
        for t in base.values():
            for m in re.finditer(re.escape(v), t):
                if not re.search(r'parked|refused', t[m.start():m.start() + 160]): bad.append(v + ' not parked')
    check('HELD151', not bad, 'NOT RULED phrases unchanged in the base files; label-rhs-binding and clash-spread-names ruled (no pending mark left), bare-name-in-hole and binding-own-name to ask later, none written as ruled; `(*COMMIT)`, `(*PRUNE)`, `(*THEN)` only parked or refused' if not bad else str(bad[:4]))

# ---------- SPREAD151 ----------
FIRST = ('some every count exactly at_least at_most range pattern when within contains starts_with ends_with length length_of left '
         'right slice join sort unique occurrences hits anchored anything any_case any_order atomic capture return rx math assert sys '
         'date json file text enumerate each each_group where where_group list_of left_of limited param everything').split()
RENAMES = (('library', 'lib/search/occurrences', 'Plain read, the last hit', 'found', 'hits'),
           ('library', 'lib/search/occurrences', 'Every hit, a group question', 'found', 'hits'))
PROSE_RENAMES = (('core', '(`[l = chars]`, `l.ch`)', '(`[left = chars]`, `left.ch`)'),
                 ('core', '`M([x = [dt = isodate]])` gives the body `q.dt.year`', '`M([x = [date = isodate]])` gives the body `q.date.year`'))
def spread():
    base = {n: NOW[n] for n in BASE}
    if sab('s20'): base['library'] = base['library'].replace('(`[found = occurrences(/\\d+/)] & (found.hit: <5)`)', '(`[hits = occurrences(/\\d+/)] & (hits.hit: <5)`)', 1)
    bad, hits_ = [], []
    # every label SET in a printed program or a prose example, named like a name `{*} := pcrec` spreads
    for f, txt in base.items():
        tag = ''
        for l in txt.split('\n'):
            m = re.match(r'^### .*\[(\S+)\]', l)
            if m: tag = m.group(1)
            for mm in re.finditer(r"\[\s*(\w+)\s*=(?!=)|\(\?<(\w+)>|\(\?P<(\w+)>|\(\?'(\w+)'", l):
                nm = [g for g in mm.groups() if g][0]
                if nm in FIRST:
                    about = 'compile error' in l and 'clash-spread-names' in l
                    hits_.append((f, tag, nm, about))
                    if not about and not l.startswith('His words') and 'his example: `[ hits = occurences' not in l:
                        bad.append('%s %s sets a label `%s`: %s' % (f, tag, nm, l[max(0, mm.start() - 30):mm.end() + 30]))
    for f, tag, nm_line, new, old in RENAMES:
        l = line(piece(base[f], tag), nm_line)
        o = line(piece(OLD[f], tag), nm_line)
        if re.sub(r'\b%s\b' % new, old, l) != o: bad.append('%s: not the cut line renamed' % nm_line)
    for f, new, old in PROSE_RENAMES:
        if new not in base[f] or old not in OLD[f]: bad.append('prose rename %s' % new[:30])
    cp = piece(base['core'], 'core/labels/paths/call-prefix')
    if not line(cp, 'A part label named like the macro').startswith('A part label named like the macro: modes: a compile error (`[hits = occurrences(/\\d+/)] & hits(/\\d/) & (hits.hit: <5)`: under `{*} := pcrec` `hits` is a binding in scope'):
        bad.append('the call-prefix line not the compile error')
    C, Lb, Pk = norm(base['core']), norm(base['library']), base['parked']
    for s in ('Ruled (clash-spread-names): a name spread in by `{*}` is a binding in scope like any other, so setting a label of its name is the label-rhs-binding compile error',
              'finished code names its imports, `{sys, rx, range} := pcrec`',
              'ruled (strict-spelling): `{*}` draws `pcrec.names.spread`, off by default, and strict is `sys.warn.error(…)` on it',
              '| `pcrec.names.spread` | a `{*}` binding list; OFF by default, and strict is `sys.warn.error(…)` on it'):
        if s not in C: bad.append('core lacks: ' + s[:60])
    if 'Ruled (clash-spread-names): a strict mode refuses `{*}`' not in Lb or 'ruled (strict-spelling)' not in Lb: bad.append('lib/builtin/warn lacks the strict mode')
    for s in ('to confirm (strict-spelling)',):
        if s in C or s in Lb: bad.append('"%s" left' % s)
    if 'Trigger: the first test suite that hits a spread-name clash.' not in piece(Pk, 'parked/ideas/spread-names-yield'): bad.append('the parked option\'s trigger')
    n_about = sum(1 for h in hits_ if h[3])
    check('SPREAD151', not bad, 'R-5/R-7 stated (default-set, all-symbols, warn, the row `pcrec.names.spread`, the parked option with its trigger); R-6: %d label settings named like a spread name left in the base files, %d of them a line ABOUT the error (call-prefix\'s "A part label named like the macro", now a compile error), the rest his quoted example; 2 printed lines renamed `hits` -> `found`, each the cut line renamed; 2 prose examples renamed (`left` -> `l`, `date` -> `dt`)' % (len(hits_), n_about) if not bad else str(bad))

# ---------- LINT151 ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s19'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT151', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC151', succ), ('F1_151', f1), ('F2_151', f2), ('F3_151', f3), ('CALL151', call), ('F5_151', f5), ('F6_151', f6),
                ('F7_151', f7), ('EDGES151', edges), ('PLACED151', placed), ('PLAN151', plan), ('PLACEMENT151', placement),
                ('CITES151', cites), ('NAMEGRID151', namegrid), ('OPTDOLLAR151', optdollar), ('ALWAYS151', always),
                ('REVIEW151', review), ('HELD151', held), ('SPREAD151', spread), ('LINT151', lint)):
    print('== ' + name)
    try:
        f()
    except Exception as e:  # a crash is a FAIL of that check, never a silent pass
        check(name, False, 'crashed: %s: %s' % (type(e).__name__, e))
failed = [n for n, ok in RESULTS if not ok]
print('predfix151_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
