#!/usr/bin/env python3
r"""predfold1203b_model.py -- lane predfold1203b's evidence, the NEW CHAIN HEAD (successor of predfix152_model.py).

Cut 9d1d5d06c (lane/pred-rev28): the owner's ruling no-shadowing folded by rename.py (the census's renames, `date` to
`ymd`) then fold.py (the restatements), each run once. Premise (verified at the cut): pred_doc_lint "failed 0";
predfix152_model "9 checks, 0 failed". The record range is PINNED: from DISC (no-shadowing: scope of the ban) through
END = RUL (no-shadowing: yes), the record's tail at the cut.

Checks (one plant per check, PREDFOLD1203B_SABOTAGE=<id>; document plants alter the documents' text in memory only):
  SUCC1203B     predfix152_model.py re-run (it re-runs the chain below it); every FAIL line and its last line declared
                by their own text in predfold1203b_succ_decl.tsv with a reason, none declared but unseen; the tracked
                tree unchanged by the run.                               plant s1: an undeclared FAIL line
  CITES1203B    the record range DISC..END is exactly [DISC, RUL, BNOG] (BNOG: binding-names-own-group, R-1);
                BNOG cited in `rulings:` at its four tags, the slug binding-names-own-group at lib/builtin/pattern; RUL cited in `rulings:` at every tag its `tags:` line
                names, his words verbatim (equal to the words pinned here); DISC cited in `rulings:` (class DISCUSSION)
                at every tag of its `tags:` line; the naming-pass item (5) cited and marked REVERSED at
                core/operators/bindings; the slug no-shadowing placed once. plant s2 (document): one RUL citation dropped
  RETIRE1203B   the FOLD CENSUS of the reversed rule by its trigger words and prose synonyms, all six files: no base
                file carries "may be shadowed", "hides the outer", "the shadow rule", "inner name wins", "inner one
                winning", "ordinary scoping", "hiding pcrec", "that hides"; in a details file every `readings:` item
                carrying one of them, "hide(s) a family", or the NOT APPLIED "stays as written", is marked (a bracketed verdict).
                                                                         plant s3 (document): the shadow bullet back
  BASE1203B     the restated base sentences present in their pieces (looked up in the piece, never the file).
                                                                         plant s4 (document): one sentence altered
  READINGS1203B the five manager readings' verdicts stated in their details entries; the predecessor's NOT APPLIED
                item and default-set's shadow item marked.               plant s5 (document): a verdict dropped
  NAMEGRID1203B the name grid under no-shadowing. (A) label SPELLING (`[x = …]`, `(?<x>…)`, `(?<:x>…)`, `(?P<x>…)`,
                `(?'x'…)`) x OCCURRENCES (set once; set twice, one label) x READ KIND (pattern position, left of `:`,
                value side, the hole `${x}`, `$x`): legal, RUN by arm A (python3 -I re from the `[x = …]` program text)
                and arm B (libpcre2 on each rx-text spelling VERBATIM; set twice under `(?J)`, reads by callouts
                where PCRE's name lookup has no "last" answer, else arm A only, said per cell). (B) every NAME KIND
                that is written (binding, unmarked parameter, parameter with a default, symbol `->n`, reference
                `<-n`, a hole's own binding, a binding-list name, a spread name, a label) x every OUTER name
                (a program binding, a macro's name, a `{*}` name, `pcrec`, an enclosing parameter, a label set in
                scope, a callee's parameter / named argument, another file's name, the same label set again, its own
                name used in its body): each cell names its deciding sentence looked up in ITS piece, or prints
                UNDECIDED / NO PRINTED CASE; legal cells with a printed line RUN. (A2) the binding being defined, its
                own name set in its body, 5 spellings x 5 read kinds: the error (binding-names-own-group).   plant s6: arm B's `(?P<x>…)` body altered
  RENAME1203B   every line rename.py changed: the current line is the cut's line with `ymd` for `date` and nothing
                else, `ymd` free in the cut's line, found once in the current file; every renamed line carrying
                WHOLE/SEARCHED/FIND-ALL answers RUN from its program text (a small interpreter: bindings, part
                labels, export lists, paths placed and read, pattern and reference macros, conditions) in BOTH
                spellings, the cut's and the current, each equal to the printed answers.
                                                                         plant s7 (document): one renamed answer altered
  SWEEP1203B    the census rerun: every printed program and prose unit in the base files, each binding / parameter /
                hole binding reusing a name in scope (a `{*} := pcrec` name, a binding or macro of the same unit, an
                enclosing parameter), and every binding whose body sets a label of its own name
                (binding-names-own-group); allowed only (a) on a `modes: a compile error` line, (b) in a sentence about the
                error, (c) inside his quoted words, (d) a provided name's own definition in library.md / parked.md
                (pcrec's own file: reading 4).                           plant s8 (document): a printed line with
                                                                         answers binding `count := …`
  LINT1203B     pred_doc_lint ends "failed 0".                           plant s9: the verdict line replaced
Verdict: the last line `predfold1203b_model: N checks, F failed`; exit non-zero iff F > 0.
Run: timeout 900 python3 -I -B <this file>   (any cwd)
"""
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT = '9d1d5d06c'
SAB = set(os.environ.get('PREDFOLD1203B_SABOTAGE', '').split(',')) - {''}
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
DISC = "2026-12-03 OWNER DISCUSSION — no-shadowing: scope of the ban (imported functions' argument names out; label symbols in)"
RUL = "2026-12-03 OWNER RULING — no-shadowing: yes (no name in scope is reused; naming-pass (5) reversed; relaxable)"
NP = "2026-12-01 OWNER RULING — naming-pass: adopt the set"
BNOG = "2026-12-03 OWNER RULING — binding-names-own-group: error (a binding's own name is in scope in its body for name clashes)"
END = BNOG
WORDS = {RUL: "no-shadowing: yes. It's a ruling that can be relaxed.", BNOG: "binding-names-own-group: error",
         DISC: "no-shadowing: this does not include argument names provided by imported functions correct? It would include label symbols"}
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
def items(fld):
    out = []
    for l in fld.split('\n')[1:]:
        if l.startswith('- '): out.append(l)
        elif out and l.strip(): out[-1] += ' ' + l.strip()
    return out
def recblock(title):
    i = REC.index('### ' + title + '\n'); j = REC.find('\n### ', i + 1); return REC[i:j if j > 0 else len(REC)]
def his_words(title):
    b = recblock(title); k = b.index('His words, verbatim:') + len('His words, verbatim:')
    k = b.index('"', k) + 1; return b[k:re.compile(r'"\s*(\(two lines|\.?\s+Class:|\n)').search(b, k).start()].replace('\n', ' ')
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
class PcRx:     # arm B: libpcre2 on rx text passed verbatim
    def __init__(self, p, callouts=None, names=(), opts=0):
        self.rx = P.Pcre(p, callouts, opts)
        for nm in names:
            g = P.L.pcre2_substring_number_from_name_8(self.rx.code, nm.encode()); assert g > 0, nm; self.rx.names[nm] = g
    def whole(self, s): return self.rx.whole(s)
    def search(self, s):
        r = self.rx.search(s); return (r[0], r[1]) if r else None
    def findall(self, s): return [(a, b) for a, b, _ in self.rx.findall(s)]
def answer(rx, mode, s):
    return ('HOLDS' if rx.whole(s) else 'FAILS') if mode == 'WHOLE' else se_fmt(rx.search(s), s) if mode == 'SEARCHED' else fa_fmt(rx.findall(s), s)
def run_claims(rx, cl): return [answer(rx, m, s) for m, s, _ in cl]
def with_opts(f):   # both option sets: no-auto-possess + no-start-optimize (callouts see every attempt), and the default
    keep = P.BASE_OPTS; out = {}
    try:
        for o, on in ((keep, 'no-auto-possess+no-start-optimize'), (0, 'default')):
            P.BASE_OPTS = o; out[on] = f()
    finally:
        P.BASE_OPTS = keep
    return out
def callout_opts(f): return {'no-auto-possess+no-start-optimize': f()}

# ---------- the interpreter (arm A for printed programs): text -> python regex + conditions ----------
class Prog:
    """Bindings and macros of one printed line; evaluates a pattern expression to (regex, conditions). A group is
    (python name, path tuple); a condition reads a path by the LAST group whose path ends with the path's last step and
    holds its steps in order (the last placement, core/labels/flow)."""
    def __init__(self, defs): self.defs, self.groups, self.k, self.labtext = defs, [], 0, {}
    def fresh(self, path):
        self.k += 1; g = 'g%d' % self.k; self.groups.append((g, path)); return g
    @staticmethod
    def split(s, sep):
        out, d, cur, i = [], 0, '', 0
        while i < len(s):
            c = s[i]
            if c == '/' and d == 0 or c == '"':     # a literal runs to its closing mark
                j = s.index(c, i + 1)
                while c == '/' and s[j - 1] == '\\': j = s.index(c, j + 1)
                cur += s[i:j + 1]; i = j + 1; continue
            if c in '([{': d += 1
            if c in ')]}': d -= 1
            if d == 0 and s.startswith(sep, i): out.append(cur); cur = ''; i += len(sep); continue
            cur += c; i += 1
        out.append(cur); return [x.strip() for x in out]
    def resolve(self, path, within=None):
        cands = [(g, p) for g, p in self.groups if (within is None or g in within) and p and p[-1] == path[-1]]
        def sub(q, p):
            it = iter(p); return all(x in it for x in q)
        c = [g for g, p in cands if sub(path, p)]
        assert c, ('no group for path', path, self.groups)
        return c[-1]
    def cond(self, text, within=None):
        neg = text.startswith('!')
        if neg: text = text[1:]
        m = re.fullmatch(r'(\w+)\((.*)\)', text)
        if m and m.group(1) in self.defs:            # a macro whose body is a condition: its reference parameter substituted
            ps, body = self.defs[m.group(1)]; args = self.split(m.group(2), ',')
            for p, a in zip(ps, args): body = re.sub(r'\b%s\b' % re.escape(p), a, body)
            f = self.cond(body, within)
        else:
            m = re.fullmatch(r'\(([\w.]+): *(.*)\)', text); assert m, ('condition', text)
            g = self.resolve(tuple(m.group(1).split('.')), within); v = m.group(2).strip()
            mm = re.fullmatch(r'(<=|>=|<|>)? *(\d+)', v)
            if mm:
                op, n = mm.group(1) or '==', int(mm.group(2))
                test = {'<': lambda x: x < n, '>': lambda x: x > n, '<=': lambda x: x <= n, '>=': lambda x: x >= n, '==': lambda x: x == n}[op]
                f = lambda mt, g=g, test=test: mt.group(g) is not None and test(int(mt.group(g)))
            else:
                mm = re.fullmatch(r'"(.*)"', v)
                if mm:
                    sv = mm.group(1); f = lambda mt, g=g, sv=sv: mt.group(g) == sv
                else:                                       # a bare label on the value side: its pattern
                    pv = self.labtext[v]; f = lambda mt, g=g, pv=pv: mt.group(g) is not None and re.fullmatch(pv, mt.group(g)) is not None
        return (lambda mt: not f(mt)) if neg else f
    def rx(self, body, prefix):
        def grp(m):
            return '(?P<%s>' % self.fresh(prefix + (m.group(1),))
        def hole(m):
            if m.group(1) not in self.defs and m.group(1) in self.labtext: return '(?:%s)' % self.labtext[m.group(1)]
            return '(?:%s)' % self.expr(m.group(1), prefix)[0]
        body = re.sub(r'\$\{(\w+)\}', hole, body)
        return re.sub(r'\(\?<(\w+)>', grp, body)
    def place_path(self, path, prefix):   # a path in pattern position: the part's text, no group, no outside condition
        sub = Prog(self.defs); r, _ = sub.expr(path[0], ())
        g = sub.resolve(path[1:] if len(path) > 1 else path)
        m = re.search(r'\(\?P<%s>' % g, r); i, d = m.end(), 1; j = i
        while d:
            if r[j] == '\\': j += 2; continue
            d += {'(': 1, ')': -1}.get(r[j], 0); j += 1
        return re.sub(r'\(\?P<\w+>', '(?:', r[i:j - 1])
    def item(self, it, prefix):
        m = re.fullmatch(r'/(.*)/', it)
        if m: return self.rx(m.group(1), prefix), []
        m = re.fullmatch(r'"(.*)"', it)
        if m: return re.escape(m.group(1)), []
        m = re.fullmatch(r'\[\{[^}]*\} = (.*)\]', it)      # an export list: the labels pass (the printed reads take an exported one)
        if m: return self.expr(m.group(1), prefix)
        m = re.fullmatch(r'\[(\w+) = (.*)\]', it)
        if m:
            g = self.fresh(prefix + (m.group(1),)); r, c = self.expr(m.group(2), prefix + (m.group(1),))
            self.labtext[m.group(1)] = re.sub(r'\(\?P<\w+>', '(?:', r)
            return '(?P<%s>%s)' % (g, r), c
        m = re.fullmatch(r'(\w+)\((.*)\)', it)
        if m:                                              # a pattern macro: arguments substituted into its body
            ps, body = self.defs[m.group(1)]; args = self.split(m.group(2), ',')
            for p, a in zip(ps, args):
                body = re.sub(r'\$\{%s\}' % re.escape(p), '${%s}' % a if re.fullmatch(r'\w+', a) else '${__arg%s}' % p, body)
                body = re.sub(r'(?<![\w$])%s(?=\.)' % re.escape(p), a, body)
                if not re.fullmatch(r'\w+', a): self.defs['__arg' + p] = ([], a)
            g = self.fresh(prefix + (m.group(1),)); r, c = self.expr(body, prefix + (m.group(1),))
            return '(?P<%s>%s)' % (g, r), c
        m = re.fullmatch(r'(\w+)((?:\.\w+)+)', it)
        if m: return self.place_path((m.group(1),) + tuple(m.group(2)[1:].split('.')), prefix), []
        assert re.fullmatch(r'\w+', it), ('item', it)
        if it not in self.defs and it in self.labtext: return '(?:%s)' % self.labtext[it], []   # a bare label: its pattern
        ps, body = self.defs[it]; assert not ps
        g = self.fresh(prefix + (it,)); k0 = len(self.groups)
        r, c = self.expr(body, prefix + (it,))
        return '(?P<%s>%s)' % (g, r), c
    def expr(self, s, prefix):
        parts = self.split(s, ' & ')
        k0 = len(self.groups); out, conds = [], []
        for it in self.split(parts[0], ' .. '):
            r, c = self.item(it, prefix); out.append(r); conds += c
        within = {g for g, _ in self.groups[k0:]}
        for c in parts[1:]: conds.append(self.cond(c, within if prefix else None))
        return ''.join(out), conds
def defs_of(l):
    d = {}
    for m in re.finditer(r'(?:^|, |\(`[^`]*`, )(\w+)(?:\(([^)]*)\))? := `([^`]*)`', l):
        ps = [re.sub(r'^(->|<-)', '', p.strip()) for p in m.group(2).split(',')] if m.group(2) else []
        d[m.group(1)] = (ps, m.group(3))
    for m in re.finditer(r', (\w+)(?:\(([^)]*)\))? := `([^`]*)`', l):
        ps = [re.sub(r'^(->|<-)', '', p.strip()) for p in m.group(2).split(',')] if m.group(2) else []
        d[m.group(1)] = (ps, m.group(3))
    return d
def interp(l):
    prog = re.search(r'\(`(.*?)`, ', l).group(1)
    p = Prog(defs_of(l)); r, conds = p.expr(prog, ())
    return CondRx(r, lambda m: all(c(m) for c in conds))

# ---------- SUCC1203B ----------
def tracked_state():
    return subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True).stdout
def succ():
    g = os.path.join(LANES, 'predfix152_evidence', 'predfix152_model.py')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1203b_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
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
    print('   predfix152_model: rc %d; last line: %s' % (p.returncode, out[-1][:200]))
    for u in und: print('   UNDECLARED: %s' % u[:300])
    for s in stale: print('   NOT SEEN: %s' % s[:300])
    bad = []
    if und or stale or noreason or last != [out[-1]] or p.returncode == 0: bad.append('%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1][:120]))
    if before != after: bad.append('the run changed tracked files: %s' % after)
    check('SUCC1203B', not bad, 'predfix152_model: %d FAIL lines, each declared by its text with a reason; last "%s"; tracked tree unchanged by the run' % (len(fails), out[-1]) if not bad else str(bad))

# ---------- CITES1203B ----------
def cites():
    now = dict(NOW)
    if sab('s2'): now['core_details'] = now['core_details'].replace('(record: "%s")' % RUL, '(record: "x")', 1)
    bad, nr, nd = [], 0, 0
    heads = re.findall(r'^### (.*)$', REC, re.M); i, j = heads.index(DISC), heads.index(END); rng, tail = heads[i:j + 1], heads[-1]
    if rng != [DISC, RUL, BNOG]: bad.append('range is %s' % rng)
    nb = 0
    for t in rng:
        if norm(his_words(t)) != norm(WORDS[t]): bad.append('the record\'s words differ from the pinned: %s' % his_words(t))
        tags = re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split()
        for tag in tags:
            e = entry(det_of(tag, now), tag) or ''
            it = [x for x in items(field(e, 'rulings')) if '(record: "%s")' % t in x]
            want = '- 2026-12-03 (class: DISCUSSION) "%s"' % WORDS[t] if t == DISC else '- 2026-12-03 "%s"' % WORDS[t]
            if not it or not it[0].startswith(want): bad.append('%s not cited verbatim at %s' % ({RUL: 'RUL', DISC: 'DISC'}.get(t, 'BNOG'), tag)); continue
            if t == RUL: nr += 1
            elif t == DISC: nd += 1
            else: nb += 1
    e = entry(now['core_details'], 'core/operators/bindings')
    npi = [x for x in items(field(e, 'rulings')) if '(record: "%s")' % NP in x]
    if len(npi) != 1 or 'item (5)' not in npi[0] or 'REVERSED 2026-12-03 by no-shadowing' not in npi[0]: bad.append('naming-pass (5) not cited and marked REVERSED at core/operators/bindings')
    sl = [tg for d in DETS for tg, sl_ in re.findall(r'^## (\S+) — .*\nslugs: (.*)$', now[d], re.M) if 'no-shadowing' in sl_.split()]
    if sl != ['core/operators/bindings']: bad.append('slug no-shadowing placed at %s' % sl)
    sb = [tg for d in DETS for tg, sl_ in re.findall(r'^## (\S+) — .*\nslugs: (.*)$', now[d], re.M) if 'binding-names-own-group' in sl_.split()]
    if sb != ['lib/builtin/pattern']: bad.append('slug binding-names-own-group placed at %s' % sb)
    check('CITES1203B', not bad, 'range [DISC, RUL, BNOG] (END pinned; the record\'s tail at this run: %s); RUL in rulings at %d tags, DISC (class DISCUSSION) at %d, BNOG at %d, his words verbatim; naming-pass item (5) marked REVERSED at core/operators/bindings; slug no-shadowing at core/operators/bindings, binding-names-own-group at lib/builtin/pattern' % ('END' if tail == END else 'a LATER entry', nr, nd, nb) if not bad else str(bad))

# ---------- RETIRE1203B ----------
OLDWORDS = ('may be shadowed', 'hides the outer', 'the shadow rule', 'inner name wins', 'inner one winning', 'ordinary scoping', 'hiding pcrec', '`rx` that hides')
MARKS = r'NOT SUPPORTED|NO CASE|RETIRED|WITHDRAWN|SUPERSEDED|REVERSED|MOOT|no case left'
def retire():
    now = dict(NOW)
    if sab('s3'): now['core'] = now['core'].replace('- No shadowing (ruled, no-shadowing):', '- A name may be shadowed: an inner binding hides the outer one. - No shadowing (ruled, no-shadowing):', 1)
    bad, nbase, ndet, nmark = [], 0, 0, 0
    for f in BASE:
        for w in OLDWORDS:
            k = now[f].count(w); nbase += k
            if k: bad.append('%s still carries "%s" (%d)' % (f, w, k))
    for d in DETS:
        for seg in re.split(r'\n(?=## )', now[d]):
            for it in items(field(seg, 'readings')):
                if any(w in it for w in OLDWORDS) or re.search(r'\bthe shadow rule\b|\bhides? (a family|the outer)\b|\bhide a family\b|\bstays as written\b', it):
                    ndet += 1
                    if re.search(MARKS, it): nmark += 1
                    else: bad.append('%s %s: an unmarked readings item: %s' % (d, seg.split(' — ')[0][3:], it[:110]))
    check('RETIRE1203B', not bad, 'the old trigger words (%s) in the base files: %d; details readings items carrying them (or "the shadow rule", "hide(s) a family / the outer", "stays as written"): %d, each marked (%d)' % ('; '.join(OLDWORDS), nbase, ndet, nmark) if not bad else str(bad[:6]))

# ---------- BASE1203B ----------
NEWBASE = (('core/operators/bindings', 'No shadowing (ruled, no-shadowing): in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse a name in scope where it is written'),
           ('core/operators/bindings', "a compile error naming the outer name, asking for a rename (the manager's reading)"),
           ('core/operators/bindings', "A callee's parameters and a named argument's name (`range(lo := 1)`) are not in the caller's scope"),
           ('core/operators/bindings', "one label set twice, and a recursive macro's own name in its body (under construction), are no reuse (the manager's reading)"),
           ('core/operators/bindings', 'A parameter reusing a binding: modes: a compile error'),
           ('core/operators/bindings', 'The parameter renamed: WHOLE `a-b:12` HOLDS'),
           ('core/modules/default-set', 'is a compile error, not the two-spreads error (ruled, no-shadowing: core/operators/bindings; `pcrec` alike, a reading)'),
           ('core/modules/default-set', "its message names the brought name and asks for a rename or a named import list (the manager's reading)"),
           ('core/diagnostics/errors', "a name reused where it is already in scope: a binding, a parameter (a symbol, a reference) or a label over a program binding"),
           ('core/operators/bindings/label-variables', 'A symbol is a parameter: `->a` may not reuse a name in scope where its definition is written (ruled, no-shadowing'),
           ('core/operators/bindings/label-variables', 'Two symbols sent one name set one label twice: not shadowing.'),
           ('core/operators/bindings/reference', 'A label reference is declared in the head, `<-ymd`'),
           ('core/labels/paths/placed-part', 'His `date` is printed `ymd`: under `{*} := pcrec` `date` is in scope (no-shadowing; the manager\'s rename).'),
           ('parked/ideas/namespace-node', 'a library `rx` beside pcrec\'s.'),
           ('lib/builtin/pattern', 'A binding naming its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled, binding-names-own-group)'),
           ('lib/builtin/pattern', "a part label `[year = …]` or a label-only group `(?<:year>…)` in the body alike"),
           ('core/operators/bindings', "A binding's own name is in scope in its body for these clashes: `year := /(?<year>\\d{4})/` is the error (ruled, binding-names-own-group"),
           ('core/diagnostics/errors', "the binding's own body included, `year := /(?<year>\\d{4})/`, ruled, binding-names-own-group"),
           ('parked/ideas/namespace-node', "it is the error in a library file that spreads pcrec, and a program spreading both has the two-spreads error (the manager's reading"))
def basecheck():
    now = dict(NOW)
    if sab('s4'): now['core'] = now['core'].replace('are not in the caller\'s scope;', 'are in the caller\'s scope;', 1)
    bad = []
    for tag, s in NEWBASE:
        if norm(s) not in norm(piece(base_of(tag, now), tag)): bad.append('%s lacks: %s' % (tag, s[:70]))
    check('BASE1203B', not bad, '%d restated sentences present in their pieces' % len(NEWBASE) if not bad else str(bad))

# ---------- READINGS1203B ----------
VERDICTS = (('core/operators/bindings', "(no-shadowing, the manager's reading 1) the compile error names the outer name and asks for a rename — UNTESTED"),
            ('core/operators/bindings', "(no-shadowing, reading 2) a recursive macro's own name in its body is not shadowing — SUPPORTED"),
            ('core/operators/bindings', '(no-shadowing, reading 3) the printed programs that shadow are renamed and no WHOLE/SEARCHED/FIND-ALL answer moves — SUPPORTED'),
            ('core/operators/bindings', "(no-shadowing, reading 4) a macro defined in another file is checked against that file's names only — SUPPORTED"),
            ('core/operators/bindings', '(no-shadowing, reading 5) a symbol parameter `->l` named like a binding or a `{*}` name in scope at its definition is the error'),
            ('core/operators/bindings', '[SUPERSEDED 2026-12-03: applied by the ruling no-shadowing'),
            ('core/operators/bindings/label-variables', '(no-shadowing, reading 5) `->a` named like a binding or a `{*}` name in scope at its definition is the error'),
            ('core/modules/default-set', '[REVERSED 2026-12-03 by no-shadowing: such a binding or parameter is the compile error; no shadow rule is left]'),
            ('lib/builtin/pattern', "(binding-names-own-group, the manager's reading 1) the binding's own name is in scope in its body for name clashes only; what a self-reference MEANS stays binding-own-name (under construction) — SUPPORTED"),
            ('lib/builtin/pattern', '(binding-names-own-group, reading 2) a part label `[year = …]` in the body and a symbol or label-only group `(?<:year>…)` are the same error — SUPPORTED'),
            ('lib/builtin/pattern', '(binding-names-own-group, reading 3) the message names the binding and asks to rename the group or the binding — UNTESTED'),
            ('core/labels/paths/argument-default', '[RULED 2026-12-03 by binding-names-own-group: the error]'))
def readings():
    now = dict(NOW)
    if sab('s5'): now['core_details'] = now['core_details'].replace('reading 2) a recursive macro\'s own name in its body is not shadowing — SUPPORTED', 'reading 2) a recursive macro\'s own name in its body is not shadowing', 1)
    bad = []
    for tag, v in VERDICTS:
        rd = norm(field(entry(det_of(tag, now), tag), 'readings'))
        if norm(v) not in rd: bad.append('verdict missing at %s: %s' % (tag, v[:60]))
    check('READINGS1203B', not bad, '%d verdicts and marks stated in their entries (no-shadowing readings 1-5; binding-names-own-group readings 1-3; the NOT APPLIED item SUPERSEDED; default-set\'s shadow item REVERSED; argument-default\'s r152 A6 item RULED)' % len(VERDICTS) if not bad else str(bad))

# ---------- NAMEGRID1203B ----------
SPELLS = ('[x = …]', '(?<x>…)', '(?<:x>…)', '(?P<x>…)', "(?'x'…)")
KINDS = ('pattern position', 'left of `:`', 'value side', 'hole `${x}`', '`$x`')
# hand-derived answers, pinned (x the digit; set twice: the last setting read, core/labels/flow)
ONCE = {'pattern position': ('[x = /\\d+/] .. "," .. x', 'lib/builtin/pattern', 'A bare label'),
        'hole `${x}`': ('[x = /\\d+/] .. "," .. /${x}/', 'lib/builtin/pattern', 'A bare label in a hole'),
        '`$x`': ('[x = /\\d+/] .. "," .. $x', 'lib/builtin/pattern', 'The same text'),
        'value side': ('/(?<h>\\d)/ .. [x = /[5-9]/] & (h: x)', 'core/conditions/form', "A label's pattern on the value side"),
        'left of `:`': ('[x = /\\d/] .. "x" & (x: <5)', None, None)}
LEFT_ONCE = [('WHOLE', '3x', 'HOLDS'), ('WHOLE', '7x', 'FAILS'), ('SEARCHED', 'a7x 3x', '`3x`@4'), ('FIND-ALL', '3x 7x 4x', '[`3x`@0, `4x`@6]')]
TWICE = {'pattern position': [('WHOLE', '1,2;3', 'HOLDS'), ('WHOLE', '1,2;', 'FAILS'), ('SEARCHED', 'x 1,2;3', '`1,2;3`@2'), ('FIND-ALL', '1,2;3 4,5;x 6,7;8', '[`1,2;3`@0, `6,7;8`@12]')],
         'hole `${x}`': [('WHOLE', '1,2;3', 'HOLDS'), ('WHOLE', '1,2;', 'FAILS'), ('SEARCHED', 'x 1,2;3', '`1,2;3`@2'), ('FIND-ALL', '1,2;3 4,5;x 6,7;8', '[`1,2;3`@0, `6,7;8`@12]')],
         '`$x`': [('WHOLE', '1,2;2', 'HOLDS'), ('WHOLE', '1,2;1', 'FAILS'), ('SEARCHED', 'x 1,2;1 3,4;4', '`3,4;4`@8'), ('FIND-ALL', '1,2;2 3,4;3', '[`1,2;2`@0]')],
         'left of `:`': [('WHOLE', '7,3', 'HOLDS'), ('WHOLE', '3,7', 'FAILS'), ('SEARCHED', '3,7 7,3', '`7,3`@4'), ('FIND-ALL', '7,3 3,7 1,2', '[`7,3`@0, `1,2`@8]')],
         'value side': [('WHOLE', '7;8,9', 'HOLDS'), ('WHOLE', '3;8,9', 'FAILS'), ('SEARCHED', '3;8,9 6;5,5', '`6;5,5`@6'), ('FIND-ALL', '7;8,9 3;5,5', '[`7;8,9`@0]')]}
def armA_twice(kind):
    a, b = 'x1', 'x2'
    if kind in ('pattern position', 'hole `${x}`'): return CondRx(r'(?P<x1>\d),(?P<x2>\d);(?:\d)')
    if kind == '`$x`': return CondRx(r'(?P<x1>\d),(?P<x2>\d);(?P=x2)')
    if kind == 'left of `:`': return CondRx(r'(?P<x1>\d),(?P<x2>\d)', lambda m: int(m.group('x2')) < 5)
    return CondRx(r'(?P<h>\d);(?P<x1>[5-9]),(?P<x2>[5-9])', lambda m: re.fullmatch('[5-9]', m.group('h')) is not None)
import types
def pcre_dup(p, cb):   # pcre2h's name table refuses a duplicate name (`(?J)`); the pattern itself is passed verbatim
    keep = P.re; P.re = types.SimpleNamespace(findall=lambda *a: [])
    try: return P.Pcre(p, cb)
    finally: P.re = keep
def armB(sp, kind, twice):
    """libpcre2 on the rx-text spelling verbatim; a label-only group non-capturing, its (last) span by callouts"""
    span = {}
    body = {'pattern position': r'\d+', 'hole `${x}`': r'\d+', '`$x`': r'\d+', 'left of `:`': r'\d', 'value side': '[5-9]'}[kind]
    if twice: body = {'value side': '[5-9]'}.get(kind, r'\d')
    if sab('s6') and sp == '(?P<x>…)': body = r'\d\d'
    lab = sp == '(?<:x>…)'
    if lab:
        grp = '(?:(?C"o")%s(?C"c"))' % body
        cb = {'o': lambda c: span.__setitem__('o', c.pos) or True, 'c': lambda c: span.__setitem__('c', c.pos) or True}
        get = lambda c: c.subject[span['o']:span['c']] if 'o' in span and 'c' in span else None
    else:
        grp = {'(?<x>…)': '(?<x>%s)', '(?P<x>…)': '(?P<x>%s)', "(?'x'…)": "(?'x'%s)"}[sp] % body
        cb, get = {}, None
    J = '(?J)' if twice and not lab else ''
    two = (grp + ',' + grp) if twice else grp
    names = () if lab or twice else ('x',)
    if kind in ('pattern position', 'hole `${x}`'):
        pat = '%s%s%s(?:%s)' % (J, two, ';' if twice else ',', body)
        if J:
            r = PcRx.__new__(PcRx); r.rx = pcre_dup(pat, cb); return r
        return PcRx(pat, cb, names)
    if kind == '`$x`':
        if lab or twice: return None
        return PcRx('%s,\\k<x>' % grp, cb, names)
    if kind == 'left of `:`':
        if twice and not lab: return None
        if not lab: get = lambda c: c.get('x')
        cb['t'] = lambda c: (lambda v: v is not None and int(v) < 5)(get(c)); return PcRx('%s%s%s(?C"t")' % (J, two, '' if twice else 'x'), cb, names)
    if twice and not lab: return None
    if not lab: get = lambda c: c.get('x')
    cb['t'] = lambda c: (lambda h, v: h is not None and v is not None and re.fullmatch('[5-9]', h) is not None)(c.get('h'), get(c))
    return PcRx('(?<h>\\d)%s%s(?C"t")' % (';' if twice else '', two), cb, names + ('h',) if names else ('h',))
def namegrid():
    now = dict(NOW); C = now['core']; L = now['library']
    bad, cells, nrun, nerr, nund = [], [], 0, 0, 0
    def S(tag, s):
        txt = piece(base_of(tag, now), tag)
        if norm(s) not in norm(txt): bad.append('deciding sentence missing in %s: %s' % (tag, s[:60])); return 'MISSING'
        return '%s: "%s…"' % (tag, s[:56])
    def cell(a, b, c, dec, out): cells.append((a, b, c, dec, out))
    # ---- (A) labels: spelling x occurrences x read kind
    DEC_ONCE = {'pattern position': S('lib/builtin/pattern', "in pattern position a bare name that is a label written in the definition"),
                'left of `:`': S('core/conditions/form', 'Ruled (bare-name-conditions), his table: left of `:` a bare label is the PLACEMENT, the group where it is set, its text tested'),
                'value side': S('core/conditions/form', 'On the value side a bare name only a label is its PATTERN'),
                'hole `${x}`': S('lib/builtin/pattern', 'Ruled (bare-name-in-hole): inside a pattern-position hole a bare label (no binding of the name) is its pattern too'),
                '`$x`': S('lib/builtin/pattern', 'the same text is `$x` (core/values/reads)')}
    DEC_TWICE = S('core/operators/bindings', "one label set twice, and a recursive macro's own name in its body (under construction), are no reuse")
    FLOW = S('core/labels/flow', 'the last mention wins, nothing skipped')
    for kind in KINDS:
        prog, tag, nm = ONCE[kind]
        cl = claims(line(piece(base_of(tag, now), tag), nm)) if tag else LEFT_ONCE
        want = [v for _, _, v in cl]
        a = run_claims(interp('(`%s`, )' % prog) if kind != '`$x`' else CondRx(r'(?P<x>\d+),(?P=x)'), cl); nrun += 1
        if a != want: bad.append('once arm A %s: %s, expected %s' % (kind, a, want))
        cell('[x = …]', 'set once', kind, DEC_ONCE[kind], 'arm A `%s`: %s' % (prog, ' / '.join(a)))
        for sp in SPELLS[1:]:
            rx = armB(sp, kind, False)
            if rx is None: cell(sp, 'set once', kind, DEC_ONCE[kind], 'arm A only: a label-only group has no capture to back-reference'); continue
            b = (callout_opts if '(?C' in rx.rx.pattern else with_opts)(lambda: run_claims(rx, cl)); nrun += 1
            for o, v in b.items():
                if v != want: bad.append('once arm B %s x %s (%s): %s, expected %s' % (sp, kind, o, v, want))
            cell(sp, 'set once', kind, DEC_ONCE[kind], 'arm B `%s`: %s' % (rx.rx.pattern, ' / '.join(list(b.values())[-1])))
        cl = TWICE[kind]; want = [v for _, _, v in cl]
        a = run_claims(armA_twice(kind), cl); nrun += 1
        if a != want: bad.append('twice arm A %s: %s, expected %s' % (kind, a, want))
        cell('[x = …] twice', 'set twice (legal)', kind, DEC_TWICE + ' + ' + FLOW, 'arm A `%s`: %s' % (armA_twice(kind).pat, ' / '.join(a)))
        for sp in SPELLS[1:]:
            rx = armB(sp, kind, True)
            if rx is None: cell(sp + ' twice', 'set twice (legal)', kind, DEC_TWICE, 'arm A only: ' + ('a label-only group has no capture to back-reference' if sp == '(?<:x>…)' else 'with `(?J)` PCRE\'s name lookup has no "last setting" answer (its back-reference and name read take the first set)')); continue
            b = (callout_opts if '(?C' in rx.rx.pattern else with_opts)(lambda: run_claims(rx, cl)); nrun += 1
            for o, v in b.items():
                if v != want: bad.append('twice arm B %s x %s (%s): %s, expected %s' % (sp, kind, o, v, want))
            cell(sp + ' twice', 'set twice (legal)', kind, DEC_TWICE, 'arm B `%s`: %s' % (rx.rx.pattern, ' / '.join(list(b.values())[-1])))
    # the printed "set twice" line (two symbols sent one name) re-run by arm A
    lv = piece(C, 'core/operators/bindings/label-variables'); l2 = line(lv, 'Two symbols sent one name'); cl = claims(l2); want = [v for _, _, v in cl]
    a = run_claims(CondRx(r'(?P<a>\d),(?P<b>\d)', lambda m: int(m.group('a')) < 5 and int(m.group('b')) == 5), cl); nrun += 1
    if a != want: bad.append('two symbols one name: %s printed %s' % (a, want))
    cell('`B(->x, ->x)`', 'one label set twice by a call', 'left of `:`', S('core/operators/bindings/label-variables', 'Two symbols sent one name set one label twice: not shadowing.'), 'arm A: %s (= the printed line "Two symbols sent one name")' % ' / '.join(a))
    # ---- (A2) the binding being defined, its own name set as a label in its body: the error, every spelling and read
    OWNG = S('lib/builtin/pattern', 'A binding naming its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled, binding-names-own-group)')
    for sp in SPELLS:
        for kind in KINDS:
            nerr += 1; cell(sp.replace('x', 'year'), 'inside `year := …` (its own body)', kind, OWNG, 'compile error at the setting: one-label-rule, the binding\'s own name in scope in its body (binding-names-own-group)')
    # ---- (B) every name kind written x every outer name in scope
    NOSH = S('core/operators/bindings', 'No shadowing (ruled, no-shadowing): in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse a name in scope where it is written')
    OUTSC = S('core/operators/bindings', "A callee's parameters and a named argument's name (`range(lo := 1)`) are not in the caller's scope")
    SPREAD = S('core/modules/default-set', 'is a compile error, not the two-spreads error (ruled, no-shadowing')
    TWOSP = S('core/modules/all-symbols', 'A name brought by two spreads')
    SYM = S('core/operators/bindings/label-variables', '`->a` may not reuse a name in scope where its definition is written')
    LRB = S('core/operators/statements', 'a label set to the name of a binding in scope is a compile error however it is set')
    BOL = S('core/operators/statements', 'and so is a binding made where a label of its name is set')
    NEEDMARK = S('core/operators/bindings/label-needs-mark', "It is one-label-rule's row for a parameter (a binding in the body's scope) set as a label, its message the mark's")
    HOLE = S('core/operators/statements', "a hole's own binding is in scope inside its hole only")
    OWNG = S('lib/builtin/pattern', 'A binding naming its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled, binding-names-own-group)')
    OWNR = S('lib/builtin/pattern', 'Ruled, UNDER CONSTRUCTION (own-name recursion)')
    R4 = S('lib/builtin/options', 'A library keeps its own options')
    WRITTEN = ('a binding `n := …`', 'an unmarked parameter `f(n)`', 'a parameter with a default `f(n := …)`', 'a symbol `f(->n)`',
               'a reference `f(<-n)`', "a hole's own binding `${ n := … }`", 'a binding-list name `{n} := X`', 'a spread name (`{*} := X` brings n)', 'a label `[n = …]` / `(?<n>…)`')
    OUTER = ('a program binding n', "a macro's name n", 'a `{*} := pcrec` name (`count`)', '`pcrec` itself', 'an enclosing parameter n',
             'a label n set in scope', "a callee's parameter n / a named argument `f(n := …)`", "another file's name n (a library's own)", 'n used in its own body (a recursive use)')
    PARAMS = WRITTEN[1:5]
    for w in WRITTEN:
        for o in OUTER:
            islab = w.startswith('a label'); isspread = w.startswith('a spread')
            if o.startswith("a callee's"): v, d = 'legal (out of the caller\'s scope)', OUTSC
            elif o.startswith("another file"): v, d = 'legal (that file is checked against its own names: reading 4, SUPPORTED by the documents)', R4
            elif o.startswith('n used in its own body'):
                if w in PARAMS or isspread or w.startswith('a binding-list'): v, d = 'n/a (no body of n here)', '-'
                elif w.startswith('a binding') or w.startswith("a hole"): v, d = 'a label or group of its name in its body: compile error (binding-names-own-group); a self-reference (a use): binding-own-name, UNDER CONSTRUCTION; a recursive macro\'s own name: a use, not a reuse (reading 2)', OWNG + ' / ' + OWNR
                else: v, d = 'UNDER CONSTRUCTION (own-name recursion); not a reuse', OWNR
            elif islab:
                if o.startswith('a label'): v, d = 'legal: one label set twice (part A)', DEC_TWICE
                elif o.startswith('an enclosing parameter'): v, d = "compile error: label-needs-mark (one-label-rule's row), a symbol's `->n` excepted", NEEDMARK
                else: v, d = 'compile error: one-label-rule (a label over a binding in scope)', LRB
            elif o.startswith('a label'):
                if w in PARAMS: v, d = 'NO PRINTED CASE: at program level no label is in scope where a head is written (labels are set inside definitions); a symbol here would be no-shadowing (reading 5, label half UNTESTED)', SYM; nund += 1
                elif isspread: v, d = 'compile error: one-label-rule from the label\'s side (clash-spread-names)', SPREAD
                else: v, d = 'compile error: one-kind-per-name (a binding where a label of its name is set)', BOL
            elif isspread and o.startswith('a `{*}'): v, d = 'compile error: two spreads (it names both)', TWOSP
            elif isspread and o.startswith('an enclosing'): v, d = 'n/a (a spread line is a program statement, never inside a head\'s scope)', '-'
            elif o.startswith('an enclosing parameter') and w.startswith('a binding `n'): v, d = 'n/a (a program binding is never inside a parameter\'s scope; a hole\'s binding is the next row)', '-'
            elif o.startswith('an enclosing parameter') and w.startswith('a binding-list'): v, d = 'n/a (a binding list is a program statement)', '-'
            elif o.startswith('an enclosing parameter') and w in PARAMS: v, d = 'compile error: no-shadowing (a nested definition\'s parameter over its enclosing one)', NOSH
            elif o.startswith('a program binding') and w.startswith('a binding `n'): v, d = 'compile error: one name bound twice in one scope (no-shadowing\'s reuse, the manager\'s reading)', NOSH
            else:
                v = 'compile error: no-shadowing'
                d = SYM if w.startswith('a symbol') else SPREAD if o.startswith('a `{*}') or o.startswith('`pcrec`') or isspread else HOLE + ' + ' + NOSH if w.startswith('a hole') else NOSH
            if v.startswith('compile error'): nerr += 1
            cell(w, o, '-', d, v)
    # the legal reference cells RUN: his example renamed (bindings) and the caller's label beside the callee's parameter (lib/control/when)
    bl = line(piece(C, 'core/operators/bindings'), 'The parameter renamed'); cl = claims(bl); want = [v for _, _, v in cl]
    a = run_claims(interp(bl), cl); nrun += 1
    if a != want: bad.append('the renamed pair: %s printed %s' % (a, want))
    cell('a parameter `pair(p)`', 'a program binding `n` (renamed: no reuse)', '-', NOSH, 'RUN arm A (interpreter): %s (= the printed line "The parameter renamed")' % ' / '.join(a))
    wl = line(piece(L, 'lib/control/when'), "The caller's own label"); cl = claims(wl); want = [v for _, _, v in cl]
    a = run_claims(CondRx(r'(?P<a>(?P<h>\d))', lambda m: int(m.group('h')) < 5), cl); nrun += 1
    b = callout_opts(lambda: run_claims(PcRx('(?<a>(?<h>\\d))(?C"t")', {'t': lambda c: int(c.get('h')) < 5}), cl)); nrun += 1
    if a != want or any(v != want for v in b.values()): bad.append('caller label vs callee parameter: A %s B %s printed %s' % (a, b, want))
    cell('a label `[a = …]` at the call', "the callee's parameter `a`", '-', OUTSC, 'RUN arm A %s; arm B %s (= the printed line "The caller\'s own label")' % (' / '.join(a), ' / '.join(list(b.values())[-1])))
    for r in cells: print('   %-36s | %-52s | %-16s | %s | %s' % (r[0][:36], r[1][:52], r[2], r[3][:100], r[4][:220]))
    check('NAMEGRID1203B', not bad, '%d cells: (A) 5 spellings x 2 occurrences x 5 read kinds + the printed two-symbols line; (A2) the binding\'s own body, 5 spellings x 5 read kinds; (B) %d name kinds written x %d outer names + 2 run lines; %d runs (arm A python3 -I re; arm B libpcre2 %s on each rx-text spelling verbatim, the label-only group non-capturing by callouts, `(?J)` for a name set twice), each equal to the printed line or the pinned hand-derived answers; %d compile-error cells, each its deciding sentence in its piece; %d UNDECIDED / NO PRINTED CASE cells printed' % (len(cells), len(WRITTEN), len(OUTER), nrun, P.version(), nerr, nund) if not bad else str(bad[:6]))

# ---------- RENAME1203B ----------
def rename_lines():
    src = open(os.path.join(HERE, 'rename.py'), encoding='utf-8').read()
    LINES = eval(re.search(r'^LINES = (\{.*?\})\n', src, re.M | re.S).group(1))
    return LINES
def rename():
    now = dict(NOW)
    if sab('s7'): now['core'] = now['core'].replace('`7-3 3-7 1-2` [`7-3`@0, `1-2`@8] (`ymd & (ymd.m.v: <5)`', '`7-3 3-7 1-2` [`7-3`@0, `1-2`@9] (`ymd & (ymd.m.v: <5)`', 1)
    bad, n, nrun, outs = [], 0, 0, []
    for f, ns in rename_lines().items():
        nm = f[:-3]; old = OLD[nm].split('\n'); cur = now[nm].split('\n')
        for k in ns:
            o = old[k - 1]; n += 1
            if 'ymd' in o: bad.append('%s:%d ymd already in the cut line' % (f, k)); continue
            hits = [c for c in cur if 'ymd' in c and re.sub(r'\bymd\b', 'date', c) == o]
            if len(hits) != 1:
                # a line the fold later extended keeps the renamed text as its prefix
                hits = [c for c in cur if 'ymd' in c and re.sub(r'\bymd\b', 'date', c).startswith(o)]
            if len(hits) != 1: bad.append('%s:%d the renamed line not found once (%d)' % (f, k, len(hits))); continue
            c = hits[0]
            if ' WHOLE ' in c and not c.startswith('- '):
                cl = claims(c); want = [v for _, _, v in cl]
                try:
                    a = run_claims(interp(c), cl); b = run_claims(interp(o), claims(o)); nrun += 2
                except Exception as e:
                    bad.append('%s:%d interpreter: %s %s' % (f, k, type(e).__name__, e)); continue
                if a != want or b != [v for _, _, v in claims(o)]: bad.append('%s:%d run %s / cut %s / printed %s' % (f, k, a, b, want))
                outs.append('%s "%s": %s' % (f, c.split(':')[0], ' / '.join(a)))
    for o in outs: print('   ' + o)
    nt = sum(len(re.findall(r'\bymd\b', now[b])) for b in BASE)
    check('RENAME1203B', not bad, '%d renamed lines, each the cut\'s with `ymd` for `date` only (ymd free at the cut, %d tokens now); %d answer lines RUN by the interpreter in both spellings (%d runs), each equal to the printed answers' % (n, nt, len(outs), nrun) if not bad else str(bad[:6]))

# ---------- SWEEP1203B ----------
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
def units(txt):
    out, tag = [], ''
    for i, l in enumerate(txt.split('\n'), 1):
        m = re.match(r'^### .*\[(\S+)\]', l)
        if m: tag = m.group(1)
        if l.startswith('  ') and out and not out[-1][3]: out[-1][2] += ' ' + l.strip(); continue
        printed = (' WHOLE ' in l or 'modes: ' in l) and not l.startswith('- ')
        out.append([i, tag, l, printed])
    return out
DEF = re.compile(r'(?<![\w.$>-])(\w+)\(((?:[^()]|\([^()]*\))*)\) :=')
def inspan(u):
    ins, st = [False] * len(u), None
    for j, c in enumerate(u):
        if c == '`': st = j if st is None else None
        else: ins[j] = st is not None
    return ins
def quoted(u, ins):   # positions inside a "…" written outside code spans (his words, line names)
    q, k = [False] * len(u), [j for j, c in enumerate(u) if c == '"' and not ins[j]]
    for a, b in zip(k[0::2], k[1::2]):
        for j in range(a, b): q[j] = True
    return q
def scan(u):
    ins = inspan(u); qu = quoted(u, ins); out = []   # (kind, name, pos, macro, params-of-unit)
    defs, params, binds, holeb = {}, [], {}, {}
    for m in DEF.finditer(u):
        defs.setdefault(m.group(1), m.start())
        for p in re.split(r',\s*', m.group(2)):
            mm = re.match(r'\s*(->|<-)?(\w+)', p)
            if mm: params.append((mm.group(2), m.group(1), mm.group(1) or '', m.start()))
    for m in re.finditer(r'(?<![\w.$>-])(\w+) :=', u):
        j = m.start()
        if not ins[j]:
            if u[m.end():].lstrip().startswith('`'): binds.setdefault(m.group(1), j)
            continue
        s = j
        while s > 0 and ins[s - 1]: s -= 1
        seg = u[s:j]
        if re.search(r'\$\{\s*$', seg) or (re.search(r';\s*$', seg) and seg.count('${') > seg.count('}')): holeb.setdefault(m.group(1), j); continue
        if seg.count('(') - seg.count(')') or seg.count('[') - seg.count(']') or seg.count('{') - seg.count('}'): continue
        binds.setdefault(m.group(1), j)
    return defs, params, binds, holeb, qu
ABOUT = ('compile error', 'no-shadowing', 'is the error', 'the error in', 'binding-names-own-group')
def sweep():
    base = {n: NOW[n] for n in BASE}
    if sab('s8'): base['core'] = base['core'].replace('\n### ', '\nPlanted: WHOLE `12` HOLDS / SEARCHED `x 12` `12`@2 / FIND-ALL `1 2` [`1`@0, `2`@2] (`count`, count := `/\\d+/`)\n\n### ', 1)
    FIRST = first_level(base['core'])
    bad, hits, nunits, nnames = [], [], 0, 0
    for f, txt in base.items():
        for i, tag, u, printed in units(txt):
            if ':=' not in u: continue
            nunits += 1
            defs, params, binds, holeb, qu = scan(u)
            prog = dict(binds); prog.update(defs)
            nnames += len(prog) + len(params) + len(holeb)
            found = []
            for b, pos in prog.items():
                if b in FIRST: found.append(('binding', b, 'a {*} name', pos))
            for p, mac, mark, pos in params:
                if p in FIRST: found.append(('parameter %s%s of %s' % (mark, p, mac), p, 'a {*} name', pos))
                elif p in prog: found.append(('parameter %s%s of %s' % (mark, p, mac), p, 'a binding or macro of the program', pos))
            for h, pos in holeb.items():
                if h in prog or h in FIRST or h in {p[0] for p in params}: found.append(("a hole's binding", h, 'an outer name', pos))
            for b, pos in binds.items():   # binding-names-own-group: a binding whose body sets a label of its own name
                body = re.match(r'\s*`?([^`]*)', u[u.index(':=', pos) + 2:]).group(1)
                if re.search(r'\[\s*%s\s*=(?!=)|\(\?<:?%s>|\(\?P<%s>|\(\?\'%s\'' % ((re.escape(b),) * 4), body):
                    found.append(('a binding setting its own name in its body', b, 'the binding itself', pos))
            for kind, nm, why, pos in found:
                sent = [s for s in re.split(r'(?<=[.;])\s+(?=[-A-Z(`])', u) if nm in s]
                if printed and 'modes: a compile error' in u: ok = 'printed: the error line'
                elif qu[pos] or re.search(r'\bhis `?$', u[max(0, u.rfind('`', 0, pos + 1) - 5):u.rfind('`', 0, pos + 1)]): ok = 'his quoted words'
                elif f in ('library', 'parked') and kind == 'binding' and nm in FIRST: ok = "a provided name's own definition, pcrec's file (reading 4)"
                elif not printed and any(any(w in s for w in ABOUT) for s in sent): ok = 'prose about the error'
                else: ok = None
                hits.append((f, i, tag, kind, nm, why, ok or 'NOT ALLOWED'))
                if not ok: bad.append('%s:%d %s: %s `%s` over %s: %s' % (f, i, tag, kind, nm, why, u[:140]))
    for h in hits: print('   %-7s %5d %-40s %-34s `%s` over %-34s | %s' % h)
    check('SWEEP1203B', not bad, '%d units with `:=` scanned in the base files (%d names written: bindings, macro names, parameters, hole bindings); %d first-level names read from default-set; %d reuse hits, each allowed (%s); no printed program with answers reuses a name in scope' % (
        nunits, nnames, len(FIRST), len(hits), ', '.join('%s %d' % (k, sum(1 for h in hits if h[6] == k)) for k in sorted({h[6] for h in hits}))) if not bad else str(bad[:5]))

# ---------- LINT1203B ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s9'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT1203B', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC1203B', succ), ('CITES1203B', cites), ('RETIRE1203B', retire), ('BASE1203B', basecheck), ('READINGS1203B', readings),
                ('NAMEGRID1203B', namegrid), ('RENAME1203B', rename), ('SWEEP1203B', sweep), ('LINT1203B', lint)):
    print('== ' + name)
    try:
        f()
    except Exception as e:  # a crash is a FAIL of that check, never a silent pass
        check(name, False, 'crashed: %s: %s' % (type(e).__name__, e))
failed = [n for n, ok in RESULTS if not ok]
print('predfold1203b_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
