#!/usr/bin/env python3
r"""predfix150_model.py -- lane predfix150's evidence, the NEW CHAIN HEAD (successor of predfold1202g_model.py).

Cut 93715b1c4 (lane/pred-rev28); record-only merge of 5da0f81f9 (the point-scope ruling, R-1). Premise (verified at
the cut): pred_doc_lint "failed 0"; predfold1202g_model "11 checks, 0 failed". The fold is review r150's ruled
dispositions (fold.py, details_fold.py), then R-1 point-scope CONFINED (fold2.py, details_fold2.py), then R-2 (fold3.py).
The record range this lane cites is PINNED: from TD (the DISCUSSION) through END = TL (the "Log idea." entry; R-1, R-3
and R-5 extend the brief's END there), never the record's tail.

Checks (one sabotage plant per check, PREDFIX150_SABOTAGE=sN; plants on the documents' text in memory where the check
reads the documents):
  SUCC150     predfold1202g_model.py re-run twice: PLAIN (as committed) and SKIPNGB (the same source with its
              NOGOBACK1202G entry removed from the run list, so the checks after the crash still run); every FAIL line
              and the last line declared by their own text in predfix150_succ_decl.tsv, with a reason; none declared
              but not seen. Its census.out is restored after each run.          plant s1: an undeclared FAIL line
  NOGOBACK150 every answer line of core/patterns/no-go-back PARSED: the program in its parenthetical (a binding
              `p := …` read from it) is translated by THIS file's parser (`::` -> `(*SKIP)` written in the root
              sequence; a sequence holding `::` anywhere else -> a PCRE subroutine call, point-scope CONFINED; `&` and
              conditions by callouts), compared with the declared program set, run through libpcre2 under
              no-auto-possess/no-start-optimize AND default options; every printed answer compared, and every
              control in the parenthetical ("spliced globally …", "with `..` for (the second) `::` …", "as without
              the point") run and compared; the ruled bullet present, no OPEN mark left.
                                                                  plant s2 (document): "A binding"'s `abc`@1 -> `abc`@0
  AND150      core/filters/and's `(A :: B) & C` table: each row's program run (`&` by a callout judging the right
              operand whole on the stretch; confined or spliced globally as the row says); the symmetry sentence
              unqualified; the confined bullet present.              plant s3 (document): the confined row's FIND-ALL
  LOOK150     the lines "A point inside" of core/patterns/lookaround and core/patterns/atomic (with their global
              controls), and `"x" .. !^(/a|ab/ :: "c")` SEARCHED `xabc` `x`@0 (the negative lookahead's reading).
                                                                  plant s4 (document): `x`@0 -> `b`@2 in lookaround
  DOMAIN150   the line "A point in the domain pattern": the domain of h computed over every path at every start of
              every subject (alphabet of the line's subjects, length <= 5) with the point kept (empty) and with `..`
              (`q`); the printed answers re-run with the condition as a callout deciding the absent case from that
              domain; GENFORM-7: `/(?:1|(?<h>1))?x/` reports h unset on `1x` while a path sets it.
                                                                  plant s5 (document): `11qx` FAILS -> HOLDS
  SORT150     lib/structural/sort's readings: a top-level splitter over rx text gives `/a|ab/` two parts,
              `/(?:a|ab)/` and `/x(?:a|ab)/` one; the parts' alternation answers as the whole (libpcre2, a pool);
              reordering `(a)x|(b)y` renumbers group 1; the named form keeps its names; the bullet present.
                                                                  plant s6: the splitter made to split inside groups
  SKIPFAIL150 the skip-fail idiom: inside one literal `"[^"]*"(*SKIP)(?!)|\w+` FIND-ALL `"ab" cd "e" f` [`cd`@5,
              `f`@12]; the language spelling with the point confined to its `|` operand finds 4; the parked piece says
              it is not expressible with a confined `::`.            plant s7 (document): "NOT the idiom" removed
  LEX150      colon-lexing RULED (R-3): a longest-first tokenizer with the ruled look-ahead: `x?::y` -> `x ? :: y`,
              `h?:x` keeps `?:`, `A+?::B` etc. -> `::`; the three rules stated in the base; no open reading left.
                                                                  plant s8: `::` dropped from the token list
  MARKS150    every DOC/FIX-NOW mark of the dispositions present: RULING-1 (three REVERSED marks, the slug),
              RULING-2 (the five sites marked), RULING-4 (SUPERSEDED), RULING-5 (parked atomic: status date, "the
              other verbs"), RULING-7 (the VM bullet's two halves), EXAMPLES-3 (`..` in "Without it"), EXAMPLES-4 (no
              `..` elision left in enumerate's displays), GENFORM-7 (a match is a path), GENFORM-9 (the ladder table,
              its trigger, the Raku difference SUSPECTED), the skip-fail parked piece with its trigger; no base line
              equates `::` with atomic.                             plant s9 (document): one REVERSED mark dropped
  SHADOW150   core/modules/default-set states the shadowing reading; every printed program binding a family name
              (`date :=`, …) or a head with such a parameter uses no member of that family in the same piece.
                                                                  plant s10 (document): `date.days(` added beside `date :=`
  CITES150    the record range pinned at END = TL (R-5) is exactly [TD, TO, TM, TP, TA, TC, TS, TL]; each cited `(record: "<title>")` in the
              rulings field of EVERY tag its `tags:` line gives; the point-scope ruling with his words verbatim; the
              slug point-scope on core/patterns/no-go-back.          plant s11 (document): one citation dropped
  REVIEW150   the filed review: the draft's findings, a "Dispositions RULED" section quoting r150_dispositions.md
              line by line (compared with the scratch file while it exists), the critic files, the INDEX line.
                                                                  plant s12 (document): one quoted line altered
  HELD150     the NOT RULED phrases counted in the base files at the cut and now: unchanged; `(*COMMIT)`, `(*PRUNE)`,
              `(*THEN)` only parked or refused.                     plant s13: one slug written in
  RXSKIP150   R-4: the no-go-back bullet on a `(*SKIP)` inside rx text: the literal alone (PCRE's idiom, its printed
              FIND-ALL) and as a `|` operand (every word) run through libpcre2 under both option sets, with the two
              controls (its own `|` confining; spliced globally); the skip-fail piece's edge clause.
                                                                  plant s15 (document): the printed FIND-ALL altered
  SKIPOVER150 R-5: parked/ideas/skip-over present (statement, the trigger verbatim, its details' citations of TS and
              TL); the discussion's four FIND-ALL runs (global/confined x `(*FAIL)`/`(?!)`) re-run under both option
              sets equal to the piece and its details; the skip-fail piece points at it.
                                                                  plant s16 (document): the piece's trigger altered
  LINT150     pred_doc_lint ends "failed 0".                        plant s14: the verdict line replaced (s15 is RXSKIP150's)
Verdict: the last line `predfix150_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import itertools, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT = '93715b1c4'
BASE_OPTS = P.BASE_OPTS
SAB = set(os.environ.get('PREDFIX150_SABOTAGE', '').split(',')) - {''}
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
TD = "2026-12-02 OWNER DISCUSSION — `::` after an alternation: order longest first, or sort by length"
TO = "2026-12-02 OWNER OBSERVATION — a pattern seen as an array is its top-level alternatives; my `{}` remark corrected"
TM = "2026-12-02 MANAGER — review r150 (predfold1202e + predfold1202f): dispositions ruled; point-scope and colon-lexing to ask"
TP = "2026-12-02 OWNER RULING — point-scope: confined (a `::` acts only within the operand it is written in)"
TA = "2026-12-02 MANAGER — point-scope applied to `|`: a point is confined to its alternative (reading, told)"
TC = "2026-12-02 OWNER RULING — colon-lexing: agree with the three rules"
TS = '2026-12-02 OWNER DISCUSSION — the skip-fail idiom: "what we\'re missing is the (*fail)"'
TL = '2026-12-02 OWNER — "Log idea." (skip_over parked)'
END = TL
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

# ======================= the program parser and translator (this file's own) =======================
class Node:
    def __init__(self, k, *a): self.k, self.a = k, list(a)
    def __repr__(self): return '%s%r' % (self.k, self.a)
def tokens(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c.isspace(): i += 1; continue
        if c == '/':
            j = i + 1
            while s[j] != '/':
                j += 2 if s[j] == '\\' else 1
            out.append(('RX', s[i + 1:j])); i = j + 1; continue
        if c == '"':
            j = s.index('"', i + 1); out.append(('STR', s[i + 1:j])); i = j + 1; continue
        for op in ('?:', '::', '..', '!^', '(', ')', '|', '&', '+', '^', '<', ','):
            if s.startswith(op, i): out.append(('OP', op)); i += len(op); break
        else:
            m = re.match(r'[A-Za-z_]\w*|\d+', s[i:]); assert m, s[i:]
            out.append(('NAME' if not m.group().isdigit() else 'NUM', m.group())); i += len(m.group())
    return out
class Parser:
    def __init__(self, s, env): self.t, self.i, self.env = tokens(s), 0, env
    def peek(self): return self.t[self.i] if self.i < len(self.t) else (None, None)
    def eat(self, v=None):
        tk = self.t[self.i]; assert v is None or tk[1] == v, (tk, v); self.i += 1; return tk
    def parse(self):
        n = self.alt(); assert self.i == len(self.t), self.t[self.i:]; return n
    def alt(self):
        xs = [self.amp()]
        while self.peek() == ('OP', '|'): self.eat(); xs.append(self.amp())
        return xs[0] if len(xs) == 1 else Node('ALT', *xs)
    def amp(self):
        xs = [self.seq()]
        while self.peek() == ('OP', '&'): self.eat(); xs.append(self.seq())
        return xs[0] if len(xs) == 1 else Node('AND', *xs)
    def seq(self):
        xs, ops = [self.post()], []
        while self.peek() in (('OP', '..'), ('OP', '::')): ops.append(self.eat()[1]); xs.append(self.post())
        return xs[0] if not ops else Node('SEQ', xs, ops)
    def post(self):
        x = self.atom()
        while self.peek() == ('OP', '+'): self.eat(); x = Node('PLUS', x)
        return x
    def atom(self):
        k, v = self.peek()
        if k == 'RX': self.eat(); return Node('RX', v)
        if k == 'STR': self.eat(); return Node('STR', v)
        if (k, v) == ('OP', '^'): self.eat(); return Node('AHEAD', self.atom())
        if (k, v) == ('OP', '!^'): self.eat(); return Node('NAHEAD', self.atom())
        if (k, v) == ('OP', '('):
            if self.t[self.i + 1][0] == 'NAME' and self.i + 2 < len(self.t) and self.t[self.i + 2] == ('OP', '?:'):
                self.eat(); lab = self.eat()[1]; self.eat('?:')
                if self.peek() == ('OP', '<'): self.eat(); s = ('LT', int(self.eat()[1]))
                else: s = ('EQ', self.eat()[1])
                self.eat(')'); return Node('COND', lab, s)
            self.eat(); x = self.alt(); self.eat(')'); return Node('PAREN', x)
        if k == 'NAME':
            self.eat()
            if v == 'atomic' and self.peek() == ('OP', '('):
                self.eat(); x = self.alt(); self.eat(')'); return Node('ATOMIC', x)
            return Node('BIND', v, Parser(self.env[v], self.env).parse())
        raise AssertionError((k, v))
def has_point(n):
    if n.k == 'SEQ': return '::' in n.a[1] or any(has_point(x) for x in n.a[0])
    return any(has_point(x) for x in n.a if isinstance(x, Node))
class Emit:
    """PCRE text for a program. mode 'confined' (point-scope, ruled): a `::` acts on the root sequence; any other
    sequence holding one is a subroutine call `(?&gN)` (PCRE confines a fired (*SKIP) to the call). 'global': spliced.
    `&` -> a callout judging the right operand whole on the stretch; a condition -> a callout (absent case given)."""
    def __init__(self, mode, absent=None):
        self.mode, self.defs, self.callouts, self.n, self.absent = mode, [], {}, 0, absent or {}
    def top(self, n):
        body = self.e(n, root=True)
        return body + ('(?(DEFINE)%s)' % ''.join(self.defs) if self.defs else ''), self.callouts
    def sub(self, txt):
        self.n += 1; nm = 'g%d' % self.n; self.defs.append('(?<%s>%s)' % (nm, txt)); return '(?&%s)' % nm
    def e(self, n, root=False):
        k = n.k
        if k == 'RX': return '(?:%s)' % n.a[0] if len(top_split(n.a[0])) > 1 else n.a[0]
        if k == 'STR': return re.escape(n.a[0]) if n.a[0] else ''
        if k == 'PAREN': return self.e(n.a[0], root)
        if k == 'BIND':
            body = self.e(n.a[1])
            return body if '(?&' in body or not has_point(n.a[1]) else body
        if k == 'ALT': return '(?:%s)' % '|'.join(self.e(x) for x in n.a)
        if k == 'PLUS': return '(?:%s)+' % self.e(n.a[0])
        if k == 'AHEAD': return '(?=%s)' % self.e(n.a[0])
        if k == 'NAHEAD': return '(?!%s)' % self.e(n.a[0])
        if k == 'ATOMIC': return '(?>%s)' % self.e(n.a[0])
        if k == 'COND':
            self.n += 1; nm = 'c%d' % self.n; lab, (op, v) = n.a
            ab = self.absent[lab]
            def f(c, lab=lab, op=op, v=v, ab=ab):
                x = c.get(lab)
                if x is None: return ab
                return (int(x) < v) if op == 'LT' else (x == v)
            self.callouts[nm] = f; return '(?C"%s")' % nm
        if k == 'AND':
            left = self.e(n.a[0]); out = left
            for q in n.a[1:]:
                qe = Emit(self.mode); qt, qc = qe.top(q); qrx = P.Pcre(qt, qc)
                self.n += 1; nm = 'q%d' % self.n
                self.callouts[nm] = lambda c, qrx=qrx: qrx.whole(c.stretch())
                out += '(?C"%s")' % nm
            return out
        if k == 'SEQ':
            xs, ops = n.a
            txt = self.e(xs[0]) + ''.join(('(*SKIP)' if op == '::' else '') + self.e(x) for op, x in zip(ops, xs[1:]))
            if '::' in ops and not root and self.mode == 'confined': return self.sub(txt)
            return txt
        raise AssertionError(k)
def compile_prog(prog, env, mode, absent=None):
    t, cb = Emit(mode, absent).top(Parser(prog, env).parse()); return t, cb
def strip_conds(n):
    if n.k == 'SEQ':
        keep = [(op, x) for op, x in zip([None] + n.a[1], n.a[0]) if x.k != 'COND']
        xs = [strip_conds(x) for _, x in keep]; ops = [op for op, _ in keep[1:]]
        return xs[0] if not ops else Node('SEQ', xs, ops)
    if n.k in ('RX', 'STR'): return n
    if n.k == 'BIND': return Node('BIND', n.a[0], strip_conds(n.a[1]))
    return Node(n.k, *[strip_conds(x) if isinstance(x, Node) else x for x in n.a])
def conds(n): return ([n] if n.k == 'COND' else []) + [c for x in (n.a[0] + [] if n.k == 'SEQ' else [y for y in n.a if isinstance(y, Node)]) for c in conds(x)]
def domain(prog, env, lab, alphabet, maxlen=5, mode='confined'):
    """the values `lab` holds on every path at every start of every subject, the condition-free domain pattern."""
    t, cb = Emit(mode).top(strip_conds(Parser(prog, env).parse()))
    vals = set()
    def rec(c): vals.add(c.get(lab)); return False
    rx = P.Pcre(t + '(?C"dom")', dict(cb, dom=rec))
    for n in range(maxlen + 1):
        for tup in itertools.product(sorted(alphabet), repeat=n):
            s = ''.join(tup)
            for st in range(len(s) + 1): rx.match(s, st)
    return {v for v in vals if v is not None}
def runner(prog, env, mode, opts):
    """a Pcre for the program; conditions decided from the domain (absent: some domain value in S)."""
    pn = Parser(prog, env).parse(); absent = {}
    for c in conds(pn):
        lab, (op, v) = c.a
        dom = domain(prog, env, lab, ALPHA[0], mode=mode)
        absent[lab] = any((int(x) < v if op == 'LT' else x == v) for x in dom if (op != 'LT' or x.isdigit()))
    t, cb = Emit(mode, absent).top(pn)
    keep = P.BASE_OPTS
    try:
        P.BASE_OPTS = opts; return P.Pcre(t, cb), t
    finally:
        P.BASE_OPTS = keep
ALPHA = [set('ab')]
def fmt_s(rx, s):
    r = rx.search(s); return 'FAILS' if r is None else '`%s`@%d' % (s[r[0]:r[1]], r[0])
def fmt_fa(rx, s): return '[' + ', '.join('`%s`@%d' % (s[i:j], i) for i, j, _ in rx.findall(s)) + ']'
def claims(seg, fa_subj=None):
    """(mode, subject, printed) claims named in a line or a control segment."""
    out = []
    w = re.search(r'WHOLE (.*?)(?: / SEARCHED|, SEARCHED|, FIND-ALL|\)|;|$)', seg)
    if w:
        for s, v in re.findall(r'`([^`]*)` (HOLDS|FAILS)', w.group(1)): out.append(('WHOLE', s, v))
    m = re.search(r'SEARCHED `([^`]*)` (FAILS|`[^`]*`@\d+)', seg)
    if m: out.append(('SEARCHED', m.group(1), m.group(2)))
    m = re.search(r'FIND-ALL (?:`([^`]*)` )?(\[[^\]]*\])', seg)
    if m: out.append(('FIND-ALL', m.group(1) or fa_subj, m.group(2)))
    return out
def answer(rx, mode, s): return ('HOLDS' if rx.whole(s) else 'FAILS') if mode == 'WHOLE' else fmt_s(rx, s) if mode == 'SEARCHED' else fmt_fa(rx, s)
def line_parts(l):
    """label, the answer part, the program, the binding env, the parenthetical tail."""
    lab, rest = l.split(': ', 1) if not l.startswith('WHOLE') else ('', l)
    i = rest.index(' (`'); ans, par = rest[:i], rest[i + 2:]
    prog = re.match(r'`([^`]*)`', par).group(1)
    env = dict(re.findall(r'(\w+) := `([^`]*)`', par))
    return lab, ans, prog, env, par
def second_point_to_seq(prog):
    k = [m.start() for m in re.finditer('::', prog)]; return prog[:k[1]] + '..' + prog[k[1] + 2:]
DECLARED = {  # program -> confined PCRE text (this file's parser must give exactly this)
    r'/(?:(?<=a)(?<h>\d))?x/ :: (h ?: <5)': r'(?:(?<=a)(?<h>\d))?x(*SKIP)(?C"c1")',
    r'/(?:(?<=a)(?<h>\d))?x/ .. (h ?: <5)': r'(?:(?<=a)(?<h>\d))?x(?C"c1")',
    r'/a|ab/ :: "c"': r'(?:a|ab)(*SKIP)c',
    r'/a|ab/ .. "c"': r'(?:a|ab)c',
    r'p | /abc/': r'(?:(?&g1)|abc)(?(DEFINE)(?<g1>(?:a|ab)(*SKIP)c))',
    r'"a" :: "c" | "ab"': r'(?:(?&g1)|ab)(?(DEFINE)(?<g1>a(*SKIP)c))',
    r'/\w/ :: /\w/ :: "c"': r'\w(*SKIP)\w(*SKIP)c',
    r'"x" .. ^(/a|ab/ :: "c") | /./': r'(?:x(?=(?&g1))|.)(?(DEFINE)(?<g1>(?:a|ab)(*SKIP)c))',
    r'atomic(/a|ab/ :: "c") | "a"': r'(?:(?>(?&g1))|a)(?(DEFINE)(?<g1>(?:a|ab)(*SKIP)c))',
    r'/(?:1|11(?<h>q))?/ :: "x" .. (h ?: "q")': r'(?:1|11(?<h>q))?(*SKIP)x(?C"c1")',
}
def run_line(l, where, bad, stats, controls=True):
    lab, ans, prog, env, par = line_parts(l)
    ALPHA[0] = set(''.join(s for _, s, _ in claims(l) if s)) - {' '} or {'a'}
    t, _ = compile_prog(prog, env, 'confined', {c.a[0]: True for c in conds(Parser(prog, env).parse())})
    if prog not in DECLARED: bad.append('%s: program not declared: %s' % (where, prog)); return
    if t != DECLARED[prog]: bad.append('%s: translation %r != declared %r' % (where, t, DECLARED[prog]))
    fa_subj = (claims(ans) or [(0, 0, 0)])[-1][1]
    for opts, on in ((BASE_OPTS, 'no-auto-possess'), (0, 'default')):
        rx, _ = runner(prog, env, 'confined', opts)
        for mode, s, want in claims(ans):
            got = answer(rx, mode, s); stats['n'] += 1
            if got != want:
                (bad if on == 'no-auto-possess' else stats['optdiff']).append('%s %s %s %r: printed %s, libpcre2 %s (%s)' % (where, lab, mode, s, want, got, on))
    if not controls: return
    for m in re.finditer(r'(spliced globally|with `\.\.` for the second `::`|with `\.\.` for `::`)(.*?)(?=; |\)$|$)', par):
        kind, seg = m.group(1), m.group(2)
        p2, mode2 = (prog, 'global') if kind == 'spliced globally' else ((second_point_to_seq(prog) if 'second' in kind else prog.replace('::', '..')), 'confined')
        rx2, _ = runner(p2, env, mode2, BASE_OPTS); cl = claims(seg, fa_subj)
        dm = re.search(r'the domain is `([^`]*)`', seg)
        if dm:
            got = domain(p2, env, 'h', ALPHA[0], mode=mode2)
            if got != {dm.group(1)}: bad.append('%s %s: control domain %s, printed %s' % (where, lab, got, dm.group(1)))
        if not cl and not dm: bad.append('%s %s: control "%s" names no answer' % (where, lab, kind))
        for mode, s, want in cl:
            got = answer(rx2, mode, s); stats['n'] += 1; stats['ctl'] += 1
            if got != want: bad.append('%s %s control %s %s %r: printed %s, libpcre2 %s' % (where, lab, kind, mode, s, want, got))
    if 'as without the point' in par or 'as without it' in par:
        rx0, _ = runner(prog.replace('::', '..'), env, 'confined', BASE_OPTS)
        rx1, _ = runner(prog, env, 'confined', BASE_OPTS)
        for mode, s, _ in claims(ans):
            stats['n'] += 1
            if answer(rx0, mode, s) != answer(rx1, mode, s): bad.append('%s %s: "as without the point" false on %s %r' % (where, lab, mode, s))
def answer_lines(pc): return [l for l in pc.split('\n') if 'WHOLE ' in l and 'SEARCHED' in l and 'FIND-ALL' in l and ' (`' in l]

# ---------- SUCC150 ----------
def succ():
    g = os.path.join(LANES, 'predfold1202g_evidence', 'predfold1202g_model.py')
    co = os.path.join(LANES, 'predfold1202g_evidence', 'census.out')
    tmp = os.path.join(os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'pcrec')), 'scratch', 'predfix150')
    os.makedirs(tmp, exist_ok=True)
    src = open(g, encoding='utf-8').read()
    skip = os.path.join(tmp, 'predfold1202g_model_skipngb.py')
    open(skip, 'w', encoding='utf-8').write(src.replace("('NOGOBACK1202G', nogoback),\n", '', 1).replace(
        'HERE = os.path.dirname(os.path.abspath(__file__))', 'HERE = %r' % os.path.dirname(g), 1))
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix150_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    bad, seen = [], []
    for kind, path in (('PLAIN', g), ('SKIPNGB', skip)):
        keep = open(co, 'rb').read()
        try:
            p = subprocess.run([sys.executable, '-I', '-B', path], cwd=ROOT, capture_output=True, text=True, timeout=900)
        finally:
            open(co, 'wb').write(keep)
        out = (p.stdout + p.stderr).rstrip('\n').split('\n')
        fails = [l for l in out if l.startswith('FAIL ')]
        if sab('s1') and kind == 'PLAIN': fails.append('FAIL PLANTED: an undeclared FAIL line')
        want = {d[2]: d[3] for d in decl if d[0] == kind and d[1] == 'FAIL'}
        last = [d[2] for d in decl if d[0] == kind and d[1] == 'LAST']
        und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
        noreason = [w for w, r in want.items() if not r.strip()]
        print('   %s: rc %d; last line: %s' % (kind, p.returncode, out[-1][:200]))
        print('   %s: FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (kind, len(fails), len(want), len(und), len(stale)))
        for u in und: print('   UNDECLARED: %s' % u[:300])
        for s in stale: print('   NOT SEEN: %s' % s[:300])
        if und or stale or noreason or last != [out[-1]] or p.returncode == 0: bad.append('%s: %d undeclared, %d not seen, last %s' % (kind, len(und), len(stale), out[-1][:120]))
        seen.append('%s %d FAIL, last "%s"' % (kind, len(fails), out[-1][:70]))
    check('SUCC150', not bad, 'every FAIL line and the last line declared by their text (%s)' % '; '.join(seen) if not bad else str(bad))

# ---------- NOGOBACK150 ----------
def nogoback():
    core = NOW['core']
    if sab('s2'): core = core.replace("(`p | /abc/`", "(`p | /abc/`", 1).replace("SEARCHED `xabc` `abc`@1 / FIND-ALL `abc ac`", "SEARCHED `xabc` `abc`@0 / FIND-ALL `abc ac`", 1)
    pc = piece(core, NGB); bad, stats = [], {'n': 0, 'ctl': 0, 'optdiff': []}
    ls = answer_lines(pc)
    labs = [line_parts(l)[0] for l in ls]
    want = ['', 'Without it', 'Before alternatives', "Into A's choices", "Into A's choices, without it", 'A binding', 'A later alternative', 'Two points']
    if labs != want: bad.append('answer lines %s, expected %s' % (labs, want))
    for l in ls: run_line(l, 'no-go-back', bad, stats)
    n = norm(pc)
    for s in ('acting only within the operand it is written in', 'Ruled (point-scope: confined)', 'one pass of a loop',
              'Every composition (binding, hole, argument, array lift) confines its points', 'An operand of `&` or `|` confines it too (the manager\'s readings',
              'the search restarts at the point, and within an attempt it cuts paths by their order'):
        if s not in n: bad.append('missing: ' + s)
    for nm in BASE:
        if re.search(r'OPEN \(point-scope|(?<!rx-skip-)scope open', NOW[nm]): bad.append('%s: an OPEN point-scope mark left' % nm)
    for d in stats['optdiff']: print('   OPTION DIFFERENCE: ' + d)
    check('NOGOBACK150', not bad, '%d printed lines, %d answers re-run through libpcre2 %s (%d of them parenthetical controls), programs equal to the declared runs; default options: %d differences' % (len(ls), stats['n'], P.version(), stats['ctl'], len(stats['optdiff'])) if not bad else str(bad[:6]))

# ---------- AND150 ----------
def and_table():
    core = NOW['core']
    if sab('s3'): core = core.replace('| `(/\\w\\w/ :: /c?/) & "bb"`, confined | HOLDS | `bb`@1 | [`bb`@1, `bb`@6] |', '| `(/\\w\\w/ :: /c?/) & "bb"`, confined | HOLDS | `bb`@1 | [`bb`@6] |', 1)
    pc = piece(core, 'core/filters/and'); bad, n = [], 0
    rows = [l for l in pc.split('\n') if l.startswith('| `') and not l.startswith('| `(A :: B) & C`')]
    hdr = re.search(r'^\| `\(A :: B\) & C` \| WHOLE `([^`]*)` \| SEARCHED `([^`]*)` \| FIND-ALL `([^`]*)` \|$', pc, re.M)
    if len(rows) != 4 or not hdr: bad.append('%d rows, header %s' % (len(rows), bool(hdr)))
    else:
        ws, ss, fs = hdr.groups()
        for r in rows:
            cells = [c.strip() for c in r.strip('|').split('|')]
            prog = re.match(r'`([^`]*)`', cells[0]).group(1); mode = 'global' if 'spliced globally' in cells[0] else 'confined'
            rx, _ = runner(prog, {}, mode, BASE_OPTS)
            for m, s, want in (('WHOLE', ws, cells[1]), ('SEARCHED', ss, cells[2]), ('FIND-ALL', fs, cells[3])):
                got = answer(rx, m, s); n += 1
                if got != want: bad.append('%s (%s) %s: printed %s, libpcre2 %s' % (prog, mode, m, want, got))
    t = norm(pc)
    if '`&` is symmetric for whether a program holds and left to right' not in t: bad.append('the symmetry sentence is qualified or gone')
    if 'A point `::` inside an operand acts only within it' not in t or 'so the symmetry holds with a point too (the manager\'s reading' not in t: bad.append('the confined bullet missing')
    check('AND150', not bad, '4 table rows, %d answers re-run (`&` by a callout, no-auto-possess); the symmetry sentence unqualified, the confined reading stated' % n if not bad else str(bad[:5]))

# ---------- LOOK150 ----------
def look():
    core = NOW['core']
    if sab('s4'): core = core.replace("SEARCHED `xabc` `x`@0 / FIND-ALL `xabc` [`x`@0, `a`@1", "SEARCHED `xabc` `b`@2 / FIND-ALL `xabc` [`x`@0, `a`@1", 1)
    DECLARED.setdefault(r'"x" .. !^(/a|ab/ :: "c")', r'x(?!(?&g1))(?(DEFINE)(?<g1>(?:a|ab)(*SKIP)c))')
    bad, stats = [], {'n': 0, 'ctl': 0, 'optdiff': []}
    for tag in ('core/patterns/lookaround', 'core/patterns/atomic'):
        ls = [l for l in answer_lines(piece(core, tag)) if l.startswith('A point inside: ')]
        if len(ls) != 1: bad.append('%s: %d "A point inside" lines' % (tag, len(ls))); continue
        run_line(ls[0], tag, bad, stats)
    run_line('Negative: WHOLE `xabc` FAILS / SEARCHED `xabc` `x`@0 / FIND-ALL `xabc xac` [`x`@0] (`"x" .. !^(/a|ab/ :: "c")`)', 'negative lookahead (this file)', bad, stats)
    lk = norm(piece(core, 'core/patterns/lookaround'))
    if 'a negative lookahead tries every inner path its points leave (the manager\'s reading)' not in lk: bad.append('lookaround reading missing')
    check('LOOK150', not bad, '%d answers re-run (%d global controls); the lookaround and atomic readings stated' % (stats['n'], stats['ctl']) if not bad else str(bad[:5]))

# ---------- DOMAIN150 ----------
def domain_check():
    core = NOW['core']
    if sab('s5'): core = core.replace('A point in the domain pattern: WHOLE `x` FAILS, `11qx` FAILS', 'A point in the domain pattern: WHOLE `x` FAILS, `11qx` HOLDS', 1)
    pc = piece(core, 'core/conditions/form/optional-general'); bad, stats = [], {'n': 0, 'ctl': 0, 'optdiff': []}
    ls = [l for l in answer_lines(pc) if l.startswith('A point in the domain pattern: ')]
    if len(ls) != 1: bad.append('%d lines' % len(ls))
    else:
        _, _, prog, env, _ = line_parts(ls[0])
        kept = domain(prog, env, 'h', set('1qx '), 5); dropped = domain(prog.replace('::', '..'), env, 'h', set('1qx '), 5)
        print('   domain of h: point kept %s, with `..` %s' % (sorted(kept), sorted(dropped)))
        if kept or dropped != {'q'}: bad.append('domains %s / %s' % (kept, dropped))
        run_line(ls[0], 'optional-general', bad, stats)
    # GENFORM-7: a match is a path
    rep = P.Pcre(r'(?:1|(?<h>1))?x'); r = rep.search('1x')
    paths = domain(r'/(?:1|(?<h>1))?x/', {}, 'h', set('1x'), 3)
    if r[2]['h'] is not None or paths != {'1'}: bad.append('GENFORM-7: reported h %r, path domain %s' % (r[2]['h'], paths))
    t = norm(pc)
    for s in ("The pattern's own control stays (the point `::`, atomic, possessive): only its conditions are removed (the manager's reading",
              "a match is a path (core/model/match): a label set only on a later path counts (the manager's reading)"):
        if s not in t: bad.append('missing: ' + s[:60])
    check('DOMAIN150', not bad, 'the domain of h empty with the point, `q` with `..`; %d answers re-run; a reported match leaves h unset where a path sets it (GENFORM-7)' % stats['n'] if not bad else str(bad[:5]))

# ---------- SORT150 ----------
def top_split(rx, deep=False):
    parts, depth, cls, i, cur = [], 0, False, 0, ''
    while i < len(rx):
        c = rx[i]
        if c == '\\': cur += rx[i:i + 2]; i += 2; continue
        if cls: cls = c != ']'; cur += c; i += 1; continue
        if c == '[': cls = True
        elif c == '(': depth += 1
        elif c == ')': depth -= 1
        elif c == '|' and (depth == 0 or deep): parts.append(cur); cur = ''; i += 1; continue
        cur += c; i += 1
    return parts + [cur]
def sort_check():
    bad = []
    deep = sab('s6')
    for rx, n in (('a|ab', 2), ('(?:a|ab)', 1), ('x(?:a|ab)', 1), ('[a|b]c|d', 2), (r'\||a', 2)):
        ps = top_split(rx, deep)
        if len(ps) != n: bad.append('%s: %d parts, expected %d' % (rx, len(ps), n)); continue
        whole = P.Pcre(rx); alt = P.Pcre('|'.join('(?:%s)' % p for p in ps))
        for k in range(5):
            for tup in itertools.product('abxcd|[', repeat=k):
                s = ''.join(tup)
                if whole.whole(s) != alt.whole(s) or (whole.search(s) or (None, None))[:2] != (alt.search(s) or (None, None))[:2]:
                    bad.append('%s: parts answer apart on %r' % (rx, s)); break
            else: continue
            break
    a = P.Pcre('(a)x|(b)y'); b = P.Pcre('|'.join(reversed(top_split('(a)x|(b)y'))))
    def g1(rx, s):
        rx.match(s); ov = P.L.pcre2_get_ovector_pointer_8(rx.md); return None if ov[2] == P.UNSET else s[ov[2]:ov[3]]
    if not (g1(a, 'by') is None and g1(b, 'by') == 'b'): bad.append('renumbering not seen: %r %r' % (g1(a, 'by'), g1(b, 'by')))
    na = P.Pcre('(?<p>a)x|(?<q>b)y'); nb = P.Pcre('|'.join(reversed(top_split('(?<p>a)x|(?<q>b)y'))))
    if na.match('by')[2] != nb.match('by')[2]: bad.append('named form moved')
    s = norm(piece(NOW['library'], 'lib/structural/sort'))
    if 'A pattern given where an array is expected is the array of its TOP-LEVEL alternatives' not in s or "(the manager's readings, run)" not in s: bad.append('the bullet missing')
    check('SORT150', not bad, 'SUPPORTED: only the top level splits (5 rx texts, the parts\' alternation answers as the whole over a pool); reordering renumbers group 1, names stay' if not bad else str(bad[:5]))

# ---------- SKIPFAIL150 ----------
def skipfail():
    parked = NOW['parked']
    if sab('s7'): parked = parked.replace('is NOT the idiom', 'is the idiom', 1)
    bad = []
    lit = P.Pcre(r'"[^"]*"(*SKIP)(?!)|\w+'); s = '"ab" cd "e" f'
    if fmt_fa(lit, s) != '[`cd`@5, `f`@12]': bad.append('literal: %s' % fmt_fa(lit, s))
    rx, t = runner(r'/"[^"]*"/ :: !^"" | /\w+/', {}, 'confined', BASE_OPTS)
    if fmt_fa(rx, s) != '[`ab`@1, `cd`@5, `e`@9, `f`@12]': bad.append('confined spelling: %s (%s)' % (fmt_fa(rx, s), t))
    pc = norm(piece(parked, 'parked/ideas/skip-fail'))
    for w in ('is NOT the idiom', 'not expressible', 'a candidate for the reserved colon run', 'Trigger: a program asking for "not inside quotes"'):
        if w not in pc: bad.append('parked piece lacks: ' + w)
    check('SKIPFAIL150', not bad, 'inside one literal [`cd`@5, `f`@12]; `X :: !^"" | Y` confined finds 4 (not the idiom); the parked piece says so' if not bad else str(bad))

# ---------- LEX150 ----------
TOKENS = ['?:', '::', '..', '+?', '??', '*?', '++', '?+', '*+', '+', '*', '?', ':', '.']
def lex(s, toks):
    """longest first, with the ruled one-character look-ahead (colon-lexing rule 1): `?:` followed by `:` is `?`."""
    out, i = [], 0
    while i < len(s):
        for t in sorted(toks, key=len, reverse=True):
            if s.startswith(t, i):
                if t == '?:' and s.startswith('::', i + 1) and '::' in toks: t = '?'
                out.append(t); i += len(t); break
        else: out.append(s[i]); i += 1
    return out
def lex_check():
    toks = [t for t in TOKENS if not (sab('s8') and t == '::')]
    bad = []
    for s, want in (('x?::y', ['x', '?', '::', 'y']), ('A+?::B', ['A', '+?', '::', 'B']), ('A??::B', ['A', '??', '::', 'B']),
                    ('A*?::B', ['A', '*?', '::', 'B']), ('h?:x', ['h', '?:', 'x']), ('A::B', ['A', '::', 'B']), ('A..B', ['A', '..', 'B'])):
        if lex(s, toks) != want: bad.append('%s -> %s' % (s, lex(s, toks)))
    c = NOW['core']
    for tag, s in (('core/operators/precedence', 'a `?` before `::` is `?` then `::`, `x?::y` (ruled, colon-lexing)'),
                   ('core/diagnostics/errors', 'a `::` beginning an operand, "nothing before the point" (ruled, colon-lexing)'),
                   ('core/patterns/sequence', 'Beside it the extra colon (`(date.month::"12")` for `(date.month: "12")`): no rule but the can-never-match warning where decidable (ruled, colon-lexing)'),
                   (NGB, 'Ruled (colon-lexing): `x?::y` is `x?` then the point; a `::` beginning an operand is a compile error, "nothing before the point"')):
        if s not in norm(piece(c, tag)): bad.append('%s lacks rule text' % tag)
    for nm in BASE:
        if 'colon-lexing open' in NOW[nm] or '`A?::B`' in NOW[nm]: bad.append('%s: the open reading left' % nm)
    check('LEX150', not bad, 'RULED rules folded: a longest-first lexer with the one-character look-ahead gives `x?::y` -> `x ? :: y`, `h?:x` still `?:`, `+?::`/`??::`/`*?::` -> `::`; the three rules stated at precedence, no-go-back, the errors index, sequence; no open reading left' if not bad else str(bad))

# ---------- MARKS150 ----------
def marks():
    d = dict(NOW)
    if sab('s9'): d['core_details'] = d['core_details'].replace('- [REVERSED 2026-12-02 by sequence-mark', '- 2026-12-02 by sequence-mark', 1)
    bad = []
    rev = '- [REVERSED 2026-12-02 by sequence-mark (record "2026-12-02 OWNER RULING — sequence-mark: `..` the sequence, `::` no-go-back, no spacing rule"): `..` is the sequence, `...` the compile error] 2026-12-01 "ellipsis-sequence: let\'s do it."'
    for tag in ('core/patterns/sequence', 'core/operators/precedence', 'core/spellings/syntax-summary'):
        e = entry(d['core_details'], tag) or ''
        if rev not in e: bad.append('RULING-1 mark missing at ' + tag)
    if not re.search(r'^slugs: .*\bsequence-mark\b', entry(d['core_details'], 'core/spellings/syntax-summary'), re.M) or 'shared: sequence-mark' not in d['core_details']: bad.append('RULING-1 slug')
    c = d['core']
    for tag, s in (('core/diagnostics/errors', "three or more dots, `...` (it names `..`; a reading); three or more colons (reserved for a stronger verb; a reading)"),
                   ('core/spellings/placeholders', "`...` a compile error (a reading)"),
                   ('core/spellings/placeholders', "a run of three or more colons reserved for a stronger verb (a reading)"),
                   ('core/spellings/syntax-summary', "(`...` a compile error, a reading; no spacing rule)"),
                   ('core/patterns/atomic', "colon run, reserved: the manager's reading)")):
        if s not in norm(piece(c, tag)): bad.append('RULING-2 at %s' % tag)
    if "reserved: the manager's reading), all parked" not in norm(piece(d['parked'], 'parked/ideas/atomic')): bad.append('RULING-2 at parked/ideas/atomic')
    if '[SUPERSEDED IN PART 2026-12-02 by no-go-back' not in (entry(d['core_details'], 'core/patterns/literals') or ''): bad.append('RULING-4')
    pa = piece(d['parked'], 'parked/ideas/atomic')
    if 'parked 2026-12-02' not in pa.split('\n')[0] or 'Atomic itself is in the language' not in pa or 'Atomic stays here' in pa: bad.append('RULING-5')
    if 'within an attempt it cuts paths by their order, as an atomic group does' not in norm(piece(c, NGB)): bad.append('RULING-7')
    if not re.search(r'^Without it: .*\(`/\(\?:\(\?<=a\)\(\?<h>\\d\)\)\?x/ \.\. \(h \?: <5\)`\)$', piece(c, NGB), re.M): bad.append('EXAMPLES-3')
    if re.search(r'`, \.\., `', d['library']) or not all(s in d['library'] for s in ('[`0`, `1`, …, `9`]', '[`a0`, `a1`, …, `a9`, `b0`, …, `b9`]', '[`0`, …, `9`]')): bad.append('EXAMPLES-4')
    lad = norm(pa)
    for s in ('THE CUT-SCOPE LADDER', '| `(*THEN)` | the enclosing alternative |', '| `(*SKIP)` | this start and the text before the point | the point | `::` (in the language) |',
              'the `(*THEN)` rung (parked here)', '(SUSPECTED, from knowledge, not run)', 'Trigger for the ladder: the owner asks for'):
        if s not in lad: bad.append('GENFORM-9: ' + s[:40])
    sk = piece(d['parked'], 'parked/ideas/skip-fail')
    if 'Trigger: ' not in sk or not entry(d['parked_details'], 'parked/ideas/skip-fail'): bad.append('skip-fail piece')
    for nm in BASE:
        for l in d[nm].split('\n'):
            if '::' in l and re.search(r'`::`[^.;]*\b(is|means) (an )?atomic\b', l): bad.append('base equates :: with atomic: ' + l[:60])
    check('MARKS150', not bad, 'RULING-1 (3 marks, slug), RULING-2 (6 sites), RULING-4, RULING-5, RULING-7, EXAMPLES-3, EXAMPLES-4, GENFORM-7 (DOMAIN150), GENFORM-9, the skip-fail piece: present; no base line equates `::` with atomic' if not bad else str(bad))

# ---------- SHADOW150 ----------
FAMS = {'date': ('days', 'weekday_of', 'days_in', 'month_numbered'), 'text': ('quoted', 'padded', 'padded_to', 'upper_start', 'luhn'),
        'file': ('file_text', 'file_literals', 'records'), 'json': ('row', 'string')}
def shadow():
    core = NOW['core']
    if sab('s10'): core = re.sub(r'(date := `)', r'date.days(x) & \1', core, count=1)
    bad, nb = [], 0
    for nm in BASE:
        t = core if nm == 'core' else NOW[nm]
        hs = [m.start() for m in re.finditer(r'^#{2,3} ', t, re.M)] + [len(t)]
        for a, b in zip(hs, hs[1:]):
            pcx = t[a:b]
            for f, mem in FAMS.items():
                if re.search(r'(?<![\w.`])%s(\([^()]*\))? := `|\w\((?:[^()]*, )?%s(?:, [^()]*)?\) :=' % (f, f), pcx):
                    nb += 1
                    used = re.findall(r'(?<![\w.])%s\.(%s)\b' % (f, '|'.join(mem)), pcx)
                    if used: bad.append('%s: a piece binds `%s` and uses %s.%s' % (nm, f, f, used[0]))
    ds = norm(piece(core, 'core/modules/default-set'))
    if "hides it, by the shadow rule (the inner name wins, core/operators/bindings): legal, and not the two-spreads error; `pcrec.label.hidden` only where its own case applies, a label hidden (the manager's reading)" not in ds: bad.append('the default-set bullet missing')
    check('SHADOW150', not bad, 'SUPPORTED as consistent: %d pieces bind a family name or take it as a parameter, none uses that family\'s member through it; the reading stated' % nb if not bad else str(bad[:4]))

# ---------- CITES150 ----------
def rec_range():
    heads = re.findall(r'^### (.*)$', REC, re.M); i, j = heads.index(TD), heads.index(END); return heads[i:j + 1]
def cites():
    det = {'core': NOW['core_details'], 'lib': NOW['library_details'], 'parked': NOW['parked_details']}
    if sab('s11'): det['core'] = det['core'].replace('(record: "%s"); here: the symmetry' % TM, '(record: "x"); here: the symmetry', 1)
    bad, n = [], 0
    rng = rec_range()
    if rng != [TD, TO, TM, TP, TA, TC, TS, TL]: bad.append('range is %s' % rng)
    for t in rng:
        for tag in re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split():
            e = entry(det[tag.split('/')[0]], tag)
            item = [l for l in field(e or '', 'rulings').split('\n') if '(record: "%s")' % t in l]
            if not item: bad.append('not at %s: %s' % (tag, t[:50])); continue
            if t == TP and not item[0].startswith('- 2026-12-02 "Point scope: confined How would it be affected: (A :: B) & C" (record:'): bad.append('his words not verbatim at %s' % tag); continue
            if t == TC and not item[0].startswith('- 2026-12-02 "colon-lexing: agree with three rules." (record:'): bad.append('his words not verbatim at %s' % tag); continue
            n += 1
    if not re.search(r'^slugs: .*\bpoint-scope\b', entry(det['core'], NGB), re.M): bad.append('slug point-scope missing')
    check('CITES150', not bad, '%d record entries in range (%s .. %s, END pinned) cited at all %d tags (END pinned at the "Log idea." entry, R-5)' % (len(rng), rng[0][:30], rng[-1][:30], n) if not bad else str(bad))

# ---------- REVIEW150 ----------
DISP = '/var/tmp/pcrec-pcrec/scratch/pred/r150_dispositions.md'
def review():
    rv = 'docs/dev/reviews/2026-12-02-r150-predfold1202f'
    t = R(rv + '.md')
    if sab('s12'): t = t.replace('> - GENFORM-7, RULING-7: DOC as proposed.', '> - GENFORM-7, RULING-7: NOTED.', 1)
    bad = []
    sec = t[t.find('## Dispositions RULED'):] if '## Dispositions RULED' in t else ''
    quoted = [l[2:] for l in sec.split('\n') if l.startswith('> ')]
    if os.path.exists(DISP):
        src = [l for l in open(DISP, encoding='utf-8').read().split('\n') if l.strip()]
        if quoted != src: bad.append('the quote differs from %s' % DISP)
    elif len(quoted) < 10 or not all(any(i in q for q in quoted) for i in ('EVIDENCE-1', 'RULING-1', 'RULING-3', 'EXAMPLES-1', 'EXAMPLES-2', 'RULING-6', 'GENFORM-6', 'GENFORM-7', 'GENFORM-9')): bad.append('the quote lacks an id')
    for i in ('EVIDENCE-1', 'RULING-9', 'EXAMPLES-4', 'GENFORM-9', '## By-id completeness'):
        if i not in t: bad.append('the draft lacks ' + i)
    for f in ('COMMON.md', 'examples.md', 'genform.md', 'ruling.md', 'coordinator_process.md'):
        if not os.path.exists(os.path.join(ROOT, rv, f)): bad.append('missing ' + f)
    if not re.search(r'^- 2026-12-02 r150 predfold1202f .*→ 2026-12-02-r150-predfold1202f\.md$', R('docs/dev/reviews/INDEX.md'), re.M): bad.append('INDEX line')
    check('REVIEW150', not bad, 'filed with %d quoted disposition lines%s, 5 files in its directory, the INDEX line' % (len(quoted), ' equal to the scratch file' if os.path.exists(DISP) else ' (scratch file gone; ids checked)') if not bad else str(bad))

# ---------- HELD150 ----------
HELD = ('bare-label-pattern', 'namespace-construction', 'tuple-parts', 'zero-bound-alone', 'restriction-limit-spelling', 'explicit default is written inside a computed value')
def held():
    base = {n: NOW[n] for n in BASE}
    if sab('s13'): base['core'] = base['core'] + '\ntuple-parts\n'
    moved = []
    for h in HELD:
        a = sum(OLD[n].count(h) for n in base); b = sum(t.count(h) for t in base.values())
        if a != b: moved.append((h, a, b))
    for v in ('(*COMMIT)', '(*PRUNE)', '(*THEN)'):
        for t in base.values():
            for m in re.finditer(re.escape(v), t):
                if not re.search(r'parked|refused', t[m.start():m.start() + 160]): moved.append(v + ' not parked: ' + t[m.start():m.start() + 60])
    check('HELD150', not moved, 'NOT RULED phrases unchanged in the base files; `(*COMMIT)`, `(*PRUNE)`, `(*THEN)` only parked or refused' if not moved else str(moved[:4]))

# ---------- RXSKIP150 (R-4) ----------
def rxskip():
    core = NOW['core']
    if sab('s15'): core = core.replace('FIND-ALL `say "hello world" now` [`say`@0, `now`@18]', 'FIND-ALL `say "hello world" now` [`say`@0, `hello`@5, `now`@18]', 1)
    pc = norm(piece(core, NGB)); bad = []
    m = re.search(r'So `/(.*?)/` alone, FIND-ALL `([^`]*)` (\[[^\]]*\]); `/(.*?)/ \| "x"` finds every word\.', pc)
    if not m: check('RXSKIP150', False, 'the rx-text bullet not found'); return
    alone, s, printed, operand = m.groups()
    if 'acting within its literal: inside it PCRE\'s own, the literal\'s whole pattern its scope, its own `|` not confining it; the literal, an operand, confines it at its edge (the manager\'s reading; rx-skip-scope open)' not in pc: bad.append('the reading text')
    words = '[' + ', '.join('`%s`@%d' % (w.group(), w.start()) for w in re.finditer(r'\w+', s)) + ']'
    keep = P.BASE_OPTS; res = {}
    try:
        for o, on in ((keep, 'no-auto-possess'), (0, 'default')):
            P.BASE_OPTS = o
            res[on] = (fmt_fa(P.Pcre(alone), s),                                                        # the literal alone: PCRE's own
                       fmt_fa(P.Pcre(r'(?:(?&g1)|x)(?(DEFINE)(?<g1>%s))' % operand), s),                # an operand of `|`, confined at its edge
                       fmt_fa(P.Pcre(r'(?:(?&g1)|%s)(?(DEFINE)(?<g1>%s))' % tuple(reversed(top_split(alone)))), s),  # its own `|` confining (the rejected-by-reading form)
                       fmt_fa(P.Pcre(r'(?:%s|x)' % operand), s))                                         # spliced globally
    finally:
        P.BASE_OPTS = keep
    a, b, c, d = res['no-auto-possess']
    if a != printed: bad.append('alone: printed %s, libpcre2 %s' % (printed, a))
    if b != words: bad.append('operand: libpcre2 %s, not every word %s' % (b, words))
    if c != words or d != printed: bad.append('controls: own-| %s, global %s' % (c, d))
    if res['default'] != res['no-auto-possess']: bad.append('option sets differ: %s' % (res,))
    if 'rx-skip-scope open' not in norm(piece(NOW['parked'], 'parked/ideas/skip-fail')): bad.append('skip-fail piece lacks the edge clause')
    check('RXSKIP150', not bad, 'the reading stated; libpcre2 (both option sets): the literal alone %s (PCRE: `say`, `now`), as a `|` operand %s, its own `|` confining %s, spliced %s' % (a, b, c, d) if not bad else str(bad))

# ---------- SKIPOVER150 (R-5) ----------
def skipover():
    parked = NOW['parked']
    if sab('s16'): parked = parked.replace('Trigger: the first program that must find something except inside strings, comments or tags.', 'Trigger: a program asking for it.', 1)
    bad = []
    pc = piece(parked, 'parked/ideas/skip-over'); n = norm(pc)
    for s in ('wherever X matches, step over it; never start a match inside X (`skip_over(X, Y)` a placeholder)',
              'Trigger: the first program that must find something except inside strings, comments or tags.', 'It needs no unconfined point'):
        if s not in n: bad.append('piece lacks: ' + s[:50])
    if 'parked/ideas/skip-over' not in norm(piece(parked, 'parked/ideas/skip-fail')): bad.append('skip-fail does not point at it')
    e = entry(NOW['parked_details'], 'parked/ideas/skip-over') or ''
    for title in (TS, TL):
        if '(record: "%s")' % title not in field(e, 'rulings'): bad.append('details lack ' + title[:40])
    s = 'say "hello world" now'; words = '[`say`@0, `hello`@5, `world`@11, `now`@18]'; outside = '[`say`@0, `now`@18]'
    keep = P.BASE_OPTS; got = {}
    try:
        for o, on in ((keep, 'nap'), (0, 'default')):
            P.BASE_OPTS = o
            for f in ('(*FAIL)', '(?!)'):
                got[(on, f, 'global')] = fmt_fa(P.Pcre(r'"[^"]*"(*SKIP)%s|\w+' % f), s)
                got[(on, f, 'confined')] = fmt_fa(P.Pcre(r'(?:(?&g1)|\w+)(?(DEFINE)(?<g1>"[^"]*"(*SKIP)%s))' % f), s)
    finally:
        P.BASE_OPTS = keep
    for (on, f, m), v in got.items():
        if v != (outside if m == 'global' else words): bad.append('%s %s %s: %s' % (on, f, m, v))
    if 'global point finds [`say`@0, `now`@18] in `say "hello world" now`, a confined point every word' not in n: bad.append('piece answers')
    if 'both [`say`@0, `now`@18]; confined (a called subroutine), both %s' % words not in e: bad.append('details answers')
    check('SKIPOVER150', not bad, 'the piece, its trigger and citations present; 8 FIND-ALL runs (global/confined x `(*FAIL)`/`(?!)` x two option sets): global %s, confined every word, as printed' % outside if not bad else str(bad))

# ---------- LINT150 ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s14'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT150', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC150', succ), ('NOGOBACK150', nogoback), ('AND150', and_table), ('LOOK150', look), ('DOMAIN150', domain_check),
                ('SORT150', sort_check), ('SKIPFAIL150', skipfail), ('LEX150', lex_check), ('MARKS150', marks), ('SHADOW150', shadow),
                ('CITES150', cites), ('RXSKIP150', rxskip), ('SKIPOVER150', skipover), ('REVIEW150', review), ('HELD150', held), ('LINT150', lint)):
    print('== ' + name)
    try:
        f()
    except Exception as e:  # a crash is a FAIL of that check, never a silent pass
        check(name, False, 'crashed: %s: %s' % (type(e).__name__, e))
failed = [n for n, ok in RESULTS if not ok]
print('predfix150_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
