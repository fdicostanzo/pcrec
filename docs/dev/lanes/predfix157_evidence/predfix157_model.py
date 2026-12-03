#!/usr/bin/env python3
r"""predfix157_model.py -- lane predfix157's evidence, the NEW CHAIN HEAD (successor of predfold1203b_model.py).

Cut 05e78dac4 (lane/pred-rev28): review r157's ruled dispositions (scratch crit-predfold1203b/dispositions.md; record
"2026-12-03 MANAGER — review r157 (predfold1203b): dispositions ruled; label-paths to ask") applied by fix.py, then fix2.py, each run once.
Premise (verified at the cut): pred_doc_lint "failed 0"; predfold1203b_model "9 checks, 0 failed". The record range is
PINNED: from the entry after BNOG (binding-names-own-group) through END = LPR (label-paths, ruled after the cut and
merged from lane/pred-rev28 on the rulings file's R-1; fix3.py folds it).

Checks (plants: PREDFIX157_SABOTAGE=<id>; document plants alter the documents' text in memory only):
  SUCC157      predfold1203b_model.py re-run (it re-runs the chain below it); every FAIL line and its last line declared
               by their own text in predfix157_succ_decl.tsv with a reason, none declared but unseen; the tracked tree
               unchanged by the run.                                                     plant s1: an undeclared FAIL line
  CITES157     the record range after BNOG is exactly [MGR157, LPR] (END pinned; a later entry is reported); MGR157
               cited in a history item at every tag of its `tags:` line, no owner words in it; LPR cited in `rulings:`
               with his words verbatim at every tag of its `tags:` line.
                                                                                       plant s2 (document): one cite dropped
  RETIRE157    the fold census of the reversed rule with the synonyms r157 found ("may shadow", "the inner name winning",
               "overrides the outer", "hiding it", ...): none in a base file (a CONTRARY sentence: "may reuse", "may
               shadow"); every details readings or rulings item carrying an old word or "stays as written" is marked by a
               bracket that NAMES no-shadowing.                plant s3 (document): a readings item's mark dropped
  BASE157      the restated base sentences present in their pieces; count pinned.  plant s4 (document): one altered
  READINGS157  every reading this lane wrote or restated: its verdict AND its ground present in its entry; count pinned;
               no readings item of the touched entries cites the grid as support (circular, r157 A10).
                                                                                       plant s5 (document): a ground replaced
  NAMEGRID157  the name grid as PINNED DATA. (A) label spelling x occurrences x read kind, RUN (python3 -I re and
               libpcre2 on each rx-text spelling verbatim), from predfold1203b. (A2) the binding's own body, 5 spellings x
               5 read kinds: the error, its pinned verdict compared to its key's polarity. (B) 10 name kinds written x 14 outer names (140 cells), each cell a verdict
               (E error, L legal, U undecided, C under construction, n/a) and the KEYS of its deciding sentences; every key
               a fragment found in its piece (or details entry) carrying its sense word, every key of a cell of the cell's
               polarity (or a neutral scope fact); cell, row and column counts pinned; no base sentence CONTRARY to the
               ban; the legal cells with a printed line RUN, the six printed lines of the label-paths cell RUN, the
               sibling-hole cell and the two-path cell RUN (constructed).   plant s6: arm B's `(?P<x>…)` body altered; plant s6v: a verdict flipped
  RENAME157    (i) predfold1203b's 47 `date`->`ymd` lines: every base line now carrying `ymd` is one of them (the cut
               9d1d5d06c's line with `ymd` for `date` only) or one of the pinned lines the fold wrote new; the one extended
               line pinned by name; (ii) this lane's renames (renames.tsv): each the cut's (05e78dac4) line with only
               `date`->`ymd`, `rx`->`x`, `text`->`t` tokens changed, found once now, and the diff cut..now holds no
               undeclared rename; no renamed line carries answers.       plant s7 (document): one renamed line altered
  SWEEP157     the base files: every printed program and prose unit; a binding / macro / parameter / hole binding /
               binding-list name / label reusing a name in scope (a `{*}` name, a binding or macro of the unit, an
               enclosing hole binding), one name bound twice in a printed program, a binding or macro whose body sets a
               label of its own name; allowed only (a) on a `modes: a compile error` line, (b) in a sentence about the
               error, (c) inside his quoted words, (d) a provided name's own definition in pcrec's file. A parameter piece it cannot read (marks
               `->`, `<-`, `@`, `=`) is a FAIL, never skipped. Each arm's witness (the plant's
               program) is scanned on EVERY run and must reach its arm; one plant PER ARM (w1..w11), each caught by its arm.
  NEGSWEEP157  the same scanner over all six files' live units (details: not `history:`, `rulings:`, `rejected:`): no
               program reuses a name in scope except as allowed, (e) a details readings item at a tag the dated item
               (core/operators/bindings, review r157 A6) lists; (f) an item marked WITHDRAWN/REVERSED/...; the list equals the census.
                                                                                       plant s9 (document): a reading binding `date`
  LINT157      pred_doc_lint ends "failed 0".                                         plant s10: the verdict line replaced
Verdict: the last line `predfix157_model: N checks, F failed`; exit non-zero iff F > 0.
Run: timeout 900 python3 -I -B <this file>   (any cwd)
"""
import os, re, subprocess, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT = '05e78dac4'
CUT0 = '9d1d5d06c'
SAB = set(os.environ.get('PREDFIX157_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(rev, p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (rev, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
NAMES = ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')
BASE = ('core', 'library', 'parked')
DETS = ('core_details', 'library_details', 'parked_details')
NOW = {n: R(DP + n + '.md') for n in NAMES}
OLD = {n: G(CUT, DP + n + '.md') for n in NAMES}
OLD0 = {n: G(CUT0, DP + n + '.md') for n in BASE}
for _f, _o, _n in json.loads(os.environ.get('MUT_DOC', '[]')):      # the mutation driver's in-memory document plants
    assert _o in NOW[_f], ('MUT_DOC miss', _f, _o[:60])
    NOW[_f] = NOW[_f].replace(_o, _n, 1)
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
BNOG = "2026-12-03 OWNER RULING — binding-names-own-group: error (a binding's own name is in scope in its body for name clashes)"
MGR157 = "2026-12-03 MANAGER — review r157 (predfold1203b): dispositions ruled; label-paths to ask"
LPR = "2026-12-03 OWNER RULING — label-paths: two labels (a label is in scope by its full path; `b.x` and `c.x` are not a reuse)"
END = LPR
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))

# ---------- helpers (from predfold1203b_model.py, unchanged) ----------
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


SPELLS = ('[x = …]', '(?<x>…)', '(?<:x>…)', '(?P<x>…)', "(?'x'…)")
KINDS = ('pattern position', 'left of `:`', 'value side', 'hole `${x}`', '`$x`')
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

# ---------- SUCC157 ----------
def tracked_state():
    return subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--untracked-files=no'], capture_output=True, text=True).stdout
def succ():
    g = os.path.join(LANES, 'predfold1203b_evidence', 'predfold1203b_model.py')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix157_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    before = tracked_state()
    env = {k: v for k, v in os.environ.items() if k not in ('MUT_DOC', 'PREDFIX157_SABOTAGE')}
    p = subprocess.run([sys.executable, '-I', '-B', g], cwd=ROOT, capture_output=True, text=True, timeout=900, env=env)
    after = tracked_state()
    out = (p.stdout + p.stderr).rstrip('\n').split('\n')
    fails = [l for l in out if l.startswith('FAIL ')]
    if sab('s1'): fails.append('FAIL PLANTED: an undeclared FAIL line')
    want = {d[1]: d[2] for d in decl if d[0] == 'FAIL'}
    last = [d[1] for d in decl if d[0] == 'LAST']
    und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
    noreason = [w for w, r in want.items() if not r.strip()]
    print('   predfold1203b_model: rc %d; last line: %s' % (p.returncode, out[-1][:200]))
    for u in und: print('   UNDECLARED: %s' % u[:400])
    for s in stale: print('   NOT SEEN: %s' % s[:300])
    bad = []
    if und or stale or noreason or last != [out[-1]] or p.returncode == 0: bad.append('%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1][:120]))
    if before != after: bad.append('the run changed tracked files: %s' % after)
    check('SUCC157', not bad, 'predfold1203b_model: %d FAIL lines, each declared by its text with a reason; last "%s"; tracked tree unchanged by the run' % (len(fails), out[-1]) if not bad else str(bad))

# ---------- CITES157 ----------
def cites():
    now = dict(NOW)
    if sab('s2'):
        e = entry(now['core_details'], 'core/diagnostics/errors'); now['core_details'] = now['core_details'].replace(e, e.replace('"%s"' % MGR157, '"x"'), 1)
    bad = []
    heads = re.findall(r'^### (.*)$', REC, re.M); i, j = heads.index(BNOG), heads.index(END)
    rng, later = heads[i + 1:j + 1], heads[j + 1:]
    if rng != [MGR157, LPR]: bad.append('range after BNOG is %s' % rng)
    blk = recblock(MGR157)
    if 'No owner words' not in blk: bad.append('MGR157 carries owner words')
    tags = re.search(r'^tags: (.*)$', blk, re.M).group(1).split(); n = 0
    for tag in tags:
        e = entry(det_of(tag, now), tag) or ''
        if '"%s"' % MGR157 not in field(e, 'history'): bad.append('MGR157 not cited in the history of %s' % tag)
        else: n += 1
    lb = recblock(LPR); words = re.search(r'^His words, verbatim: "(.*)"$', lb, re.M).group(1); lt = re.search(r'^tags: (.*)$', lb, re.M).group(1).split(); m = 0
    for tag in lt:
        if not [x for x in items(field(entry(det_of(tag, now), tag) or '', 'rulings')) if '"%s" (record: "%s")' % (words, LPR) in x]: bad.append('LPR not cited with his words in the rulings of %s' % tag)
        else: m += 1
    check('CITES157', not bad, 'range after BNOG = [MGR157, LPR] (END pinned; later entries at this run: %s); MGR157 cited in the history of all %d tags of its tags: line (%s), no owner words in it; LPR cited in rulings with his words "%s" at all %d tags (%s)' % (later or 'none', n, ' '.join(tags), words, m, ' '.join(lt)) if not bad else str(bad))

# ---------- RETIRE157 ----------
OLDWORDS = ('may be shadowed', 'hides the outer', 'the shadow rule', 'inner name wins', 'inner one winning', 'ordinary scoping', 'hiding pcrec', '`rx` that hides',
            'may shadow', 'the inner name winning', 'inner one hiding', 'overrides the outer', 'stays as written')
CONTRARY = re.compile(r"\b(?:may|can) (?:re-?use|shadow)\b|\boverrides? the outer\b|\bhid(?:es?|ing) the outer\b|\binner (?:one|name|binding) (?:wins?|winning|hides?|hiding|overrides?)\b|\bmay be shadowed\b|\bordinary scoping\b")
MARK = re.compile(r'(?:REVERSED|SUPERSEDED|APPLIED|ANSWERED|REMOVED|NOT SUPPORTED|RETIRED)[^\]\n]{0,90}?no-shadowing')
def contrary(txt):
    return [m.group(0) for m in CONTRARY.finditer(txt)] + [w for w in OLDWORDS if w in txt and not CONTRARY.search(w)]
def retire():
    now = dict(NOW)
    if sab('s3'): now['core_details'] = now['core_details'].replace('[REVERSED 2026-12-03 by no-shadowing: such a binding or parameter is the compile error; no shadow rule is left] ', '', 1)
    bad, nbase, ndet, nmark = [], 0, 0, 0
    for f in BASE:
        c = contrary(now[f]); nbase += len(c)
        if c: bad.append('%s carries %s' % (f, c[:4]))
    for d in DETS:
        for seg in re.split(r'\n(?=## )', now[d]):
            for fl in ('readings', 'rulings'):
                for it in items(field(seg, fl)):
                    if contrary(it) or re.search(r'\bhides? (?:a family|the outer)\b', it):
                        ndet += 1
                        if fl == 'rulings' and 'stays as written' not in it and 'shadow' not in it: continue
                        if MARK.search(it): nmark += 1
                        elif fl == 'rulings' and 'REVERSED' in it and 'no-shadowing' in it: nmark += 1
                        else: bad.append('%s %s %s: unmarked: %s' % (d, seg.split(' — ')[0][3:], fl, it[:110]))
    check('RETIRE157', not bad, 'old words and synonyms (%d) in the base files: %d (no CONTRARY sentence); details readings/rulings items carrying them: %d, each marked by a bracket naming no-shadowing (%d)' % (len(OLDWORDS), nbase, ndet, nmark) if not bad else str(bad[:6]))

# ---------- BASE157 ----------
NEWBASE = (
 ('core/operators/bindings', "a name in scope where it is written (an imported name, a `{*}` name or a named import; `pcrec`; a program binding; a macro's name; an enclosing parameter or hole binding; a label set in scope; `pcrec` and a hole binding by the manager's reading)"),
 ('core/operators/bindings', "A callee's parameters and a named argument's name (`range(lo := 1)`) are not in the caller's scope (ruled, as asked)."),
 ('core/operators/bindings', 'One label set twice is no reuse (ruled, as asked: "one label, two settings, not shadowing")'),
 ('core/operators/bindings', "nor is a symbol's own setting in its body, a symbol being the label its body sets (the manager's reading; core/operators/bindings/label-variables)"),
 ('core/operators/bindings', "nor is a use of a name, a recursive macro's own name in its body included (the manager's reading)"),
 ('core/operators/bindings', 'A label is in scope by its full path (ruled, label-paths): two labels of one last name under different parents in one definition (`[y = /(?<v>\\d)/] .. "-" .. [m = /(?<v>\\d)/]`) are two labels, neither a reuse; one name written twice at one path is one label set twice.'),
 ('core/operators/bindings', "One name bound twice in one program (`x := /a/` and `x := /b/`) is the error, a program's bindings being in scope throughout (core/operators/statements; the manager's reading)"),
 ('core/operators/bindings', "`rx` being a `{*}` name, no parameter is named `rx`; examples name it `x`."),
 ('core/operators/bindings', "A binding's own name is in scope in its body (core/operators/statements; the manager's reading): `year := /(?<year>\\d{4})/` is the error (ruled, binding-names-own-group; lib/builtin/pattern); what a use of the name there means is binding-own-name, not stated."),
 ('core/operators/bindings/label-variables', "one-label-rule, one-kind-per-name and no-shadowing do not reach the body's own setting of it, that setting being the one label, not a reuse"),
 ('core/operators/bindings/label-variables', 'Two symbols sent one name set one label twice: not shadowing (ruled, as asked).'),
 ('core/operators/bindings/label-needs-mark', 'so neither rule, nor no-shadowing, reaches it'),
 ('core/operators/statements', 'no keyword is reserved, and `pcrec` can never be reused (no-shadowing)'),
 ('core/operators/bindings/call-forms', 'one head per name, no overloading; the general rule is no-shadowing, core/operators/bindings, this line its message'),
 ('core/modules/all-symbols', 'a binding, a parameter or a label of that name (`count := …`, `[range = …]`, `(?<range>…)`) becomes a compile error (ruled, clash-spread-names, one-label-rule and no-shadowing'),
 ('core/modules/default-set', 'or like a name a named import list brings (`{sys, rx, range} := pcrec`, then `range := …`), is a compile error'),
 ('core/modules/default-set', "pcrec's own library file has its own names in scope, so a provided head names no parameter after one (the manager's reading)"),
 ('core/modules/default-set', 'through a binding, a parameter or a label of its name (one-label-rule, no-shadowing): the accepted cost'),
 ('core/modules/default-set', 'A binding named like a brought name: modes: a compile error (`count .. " items"`, count := `/\\d+/`'),
 ('core/diagnostics/errors', "a binding or a parameter (a symbol, a reference) over an imported name (a `{*}` name or a named import), `pcrec`, a program binding, a macro's name, or an enclosing parameter or hole binding (ruled, no-shadowing"),
 ('lib/builtin/pattern', "the binding's own name is in scope in its body (core/operators/statements), so one-label-rule decides it"),
 ('lib/builtin/pattern', 'what a use of the name there means is binding-own-name, not stated.'),
 ('lib/builtin/pattern', 'A binding naming its own group: modes: a compile error (`year & (year.year: < 2000)`, year := `/(?<year>\\d{4})/`'),
 ('lib/records/records', '`file.records(t, x)` is an rx whose array has one item per compile-time match of the item rx `x` over a compile-time text `t`.'),
 ('parked/ideas/spread-names-yield', 'so is a binding, a parameter or a symbol of its name (ruled, no-shadowing)'),
)
NBASE_PIN = 25
def basecheck():
    now = dict(NOW)
    if sab('s4'): now['core'] = now['core'].replace("are not in the caller's scope (ruled, as asked).", "are in the caller's scope (ruled, as asked).", 1)
    bad = []
    if len(NEWBASE) != NBASE_PIN: bad.append('NEWBASE has %d rows, pinned %d' % (len(NEWBASE), NBASE_PIN))
    for tag, s in NEWBASE:
        if norm(s) not in norm(piece(base_of(tag, now), tag)): bad.append('%s lacks: %s' % (tag, s[:70]))
    check('BASE157', not bad, '%d restated sentences present in their pieces (pinned %d)' % (len(NEWBASE), NBASE_PIN) if not bad else str(bad))

# ---------- READINGS157 ----------
VERDICTS = (
 ('core/operators/bindings', '- (review r157 A1, the manager\'s reading, to tell)', "— SUPPORTED by the documents' words (no run): the asked \"one label, two settings, not shadowing\""),
 ('core/operators/bindings', '- (review r157 A2, the manager\'s reading, to tell)', "— SUPPORTED by the documents' words (no run): lib/builtin/pattern's"),
 ('core/operators/bindings', '- [ANSWERED 2026-12-03 by label-paths (ruled): two labels, neither a reuse; the six lines below stay legal, unchanged] (review r157 A5; asked as label-paths)', 'Six printed legal lines rest on it'),
 ('core/operators/bindings', '- UNDECIDED (review r157 A11) a parameter of a nested definition', 'no definition inside a definition is defined or printed'),
 ('core/operators/bindings', '- UNDECIDED (review r157 A11) a label named `pcrec`', '`pcrec` is a binding only by inference'),
 ('core/operators/bindings', '- (review r157 A7 (GEN-6 (b)), the manager\'s reading)', "— SUPPORTED by the documents' words (no run)."),
 ('core/operators/bindings', '- (review r157 A6 (EX-1, GEN-3))', 'the residue, read renamed by this item:'),
 ('core/operators/bindings', '- (no-shadowing, the manager\'s reading 1)', '— UNTESTED (no build'),
 ('core/operators/bindings', '- (no-shadowing, reading 2)', "— SUPPORTED by the documents' words (no run): the rule names what is WRITTEN"),
 ('core/operators/bindings', '- (no-shadowing, reading 3)', '— SUPPORTED (predfold1203b_model.py RENAME1203B'),
 ('core/operators/bindings', '- (no-shadowing, reading 4)', "[review r157 A6 (GEN-3), the manager's reading: pcrec's own library file has its own names in scope"),
 ('core/operators/bindings', '- (no-shadowing, reading 5)', "in scope at its definition is the error, the caller's `->x` remaining under one-label-rule and one-kind-per-name — SUPPORTED by his words \"It would include label symbols\""),
 ('lib/builtin/pattern', "- (binding-names-own-group, the manager's reading 1)", "— SUPPORTED by the record (the RULING's class line: the example is a compile error)"),
 ('lib/builtin/pattern', '- (binding-names-own-group, reading 2)', "— SUPPORTED by the documents' words (no run): one-label-rule covers every spelling"),
 ('lib/builtin/pattern', '- (binding-names-own-group, reading 3)', '— UNTESTED (no build; the D26 tier)'),
 ('core/labels/paths/argument-default', '- (one-label-rule, the manager\'s readings; tested by lane predfold1203', '[this cited base sentence REMOVED 2026-12-03 by no-shadowing'),
 ('core/diagnostics/warnings', '- [ANSWERED 2026-12-03 by one-kind-per-name and no-shadowing', 'the binding-hides-label warning'),
)
NREAD_PIN = 17
CIRC = ('core/operators/bindings', 'lib/builtin/pattern')
def readings():
    now = dict(NOW)
    if sab('s5'): now['core_details'] = now['core_details'].replace("is not shadowing — SUPPORTED by the documents' words (no run): the rule", "is not shadowing — SUPPORTED by the grid: the rule", 1)
    bad = []
    if len(VERDICTS) != NREAD_PIN: bad.append('VERDICTS has %d rows, pinned %d' % (len(VERDICTS), NREAD_PIN))
    for tag, pre, v in VERDICTS:
        its = [norm(x) for x in items(field(entry(det_of(tag, now), tag), 'readings')) if norm(x).startswith(norm(pre))]
        if len(its) != 1: bad.append('%s: %d items start %s' % (tag, len(its), pre[:50])); continue
        if norm(v) not in its[0]: bad.append('%s %s: lacks its verdict/ground: %s' % (tag, pre[:40], v[:60]))
    ncirc = 0
    for tag in CIRC:
        for x in items(field(entry(det_of(tag, now), tag), 'readings')):
            for m in re.finditer(r'SUPPORTED([^—;]*)', x):
                ncirc += 1
                if re.search(r'\bgrid\b|NAMEGRID', m.group(1)) and not re.search(r"his words|the record|documents' words|\bRUN\b|as run", m.group(1)): bad.append('%s: SUPPORTED by the grid (circular): %s' % (tag, x[:100]))
    check('READINGS157', not bad, '%d readings, each its verdict and ground present (pinned %d); %d SUPPORTED grounds in the two touched entries, none the grid' % (len(VERDICTS), NREAD_PIN, ncirc) if not bad else str(bad[:6]))

# ---------- NAMEGRID157 ----------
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
    if kind in ('pattern position', 'hole `${x}`'): return CondRx(r'(?P<x1>\d),(?P<x2>\d);(?:\d)')
    if kind == '`$x`': return CondRx(r'(?P<x1>\d),(?P<x2>\d);(?P=x2)')
    if kind == 'left of `:`': return CondRx(r'(?P<x1>\d),(?P<x2>\d)', lambda m: int(m.group('x2')) < 5)
    return CondRx(r'(?P<h>\d);(?P<x1>[5-9]),(?P<x2>[5-9])', lambda m: re.fullmatch('[5-9]', m.group('h')) is not None)
# the deciding sentences: key -> (where, tag, fragment, polarity, sense word that the fragment must carry)
# polarity: E error, L legal, U undecided, C under construction, S a neutral scope fact
KEYS = {
 'NOSH': ('base', 'core/operators/bindings', "in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse a name in scope where it is written (an imported name, a `{*}` name or a named import; `pcrec`; a program binding; a macro's name; an enclosing parameter or hole binding; a label set in scope", 'E', 'may not reuse'),
 'OUT': ('base', 'core/operators/bindings', "A callee's parameters and a named argument's name (`range(lo := 1)`) are not in the caller's scope (ruled, as asked)", 'L', "not in the caller's scope"),
 'TWICE': ('base', 'core/operators/bindings', 'One label set twice is no reuse (ruled, as asked', 'L', 'no reuse'),
 'SYMOWN': ('base', 'core/operators/bindings', "nor is a symbol's own setting in its body, a symbol being the label its body sets", 'L', 'nor is'),
 'SYMOWN2': ('base', 'core/operators/bindings/label-variables', "one-label-rule, one-kind-per-name and no-shadowing do not reach the body's own setting of it, that setting being the one label, not a reuse", 'L', 'do not reach'),
 'LPATH': ('base', 'core/operators/bindings', 'A label is in scope by its full path (ruled, label-paths): two labels of one last name under different parents in one definition (`[y = /(?<v>\\d)/] .. "-" .. [m = /(?<v>\\d)/]`) are two labels, neither a reuse', 'L', 'neither a reuse'),
 'TWICEB': ('base', 'core/operators/bindings', 'One name bound twice in one program (`x := /a/` and `x := /b/`) is the error', 'E', 'is the error'),
 'OWN': ('base', 'core/operators/bindings', "A binding's own name is in scope in its body (core/operators/statements; the manager's reading): `year := /(?<year>\\d{4})/` is the error", 'E', 'is the error'),
 'PAIR': ('base', 'core/operators/bindings', 'A parameter reusing a binding: modes: a compile error', 'E', 'compile error'),
 'THRU': ('base', 'core/operators/statements', 'each is in scope over the whole program, before its own line as after', 'S', 'before its own line as after'),
 'HOLE': ('base', 'core/operators/statements', "a hole's own binding is in scope inside its hole only", 'S', 'inside its hole only'),
 'HOLEL': ('base', 'core/operators/statements', "a hole's own binding is in scope inside its hole only", 'L', 'inside its hole only'),
 'OLR': ('base', 'core/operators/statements', 'a label set to the name of a binding in scope is a compile error however it is set', 'E', 'compile error'),
 'OKN': ('base', 'core/operators/statements', 'and so is a binding made where a label of its name is set', 'E', 'so is'),
 'OWNG': ('base', 'lib/builtin/pattern', 'A binding naming its own group (`year := /(?<year>\\d{4})/`) is a compile error (ruled, binding-names-own-group', 'E', 'compile error'),
 'BON': ('base', 'lib/builtin/pattern', 'what a use of the name there means is binding-own-name, not stated', 'U', 'not stated'),
 'OWNREC': ('base', 'lib/builtin/pattern', 'Ruled, UNDER CONSTRUCTION (own-name recursion)', 'C', 'UNDER CONSTRUCTION'),
 'SPR': ('base', 'core/modules/default-set', "A program's own binding or parameter named like a name the line brings (`date := …`, a parameter `text`), or like a name a named import list brings (`{sys, rx, range} := pcrec`, then `range := …`), is a compile error", 'E', 'compile error'),
 'SPRP': ('base', 'core/modules/default-set', '`pcrec` alike, a reading', 'E', 'alike'),
 'CSN': ('base', 'core/modules/default-set', 'a name spread in by `{*}` is a binding in scope like any other, so setting a label of its name is the label-rhs-binding compile error', 'E', 'compile error'),
 'TWOSP': ('base', 'core/modules/all-symbols', 'A name brought by two spreads (two `*`, a nested list\'s included: core/modules/binding-list) is a compile error', 'E', 'compile error'),
 'SYM': ('base', 'core/operators/bindings/label-variables', 'A symbol is a parameter: `->a` may not reuse a name in scope where its definition is written (ruled, no-shadowing', 'E', 'may not reuse'),
 'CALLER': ('base', 'core/operators/bindings/label-variables', "the caller's `->x` sets a label `x` in the caller, under one-label-rule and one-kind-per-name", 'E', 'under one-label-rule'),
 'TWOSYM': ('base', 'core/operators/bindings/label-variables', 'Two symbols sent one name set one label twice: not shadowing (ruled, as asked)', 'L', 'not shadowing'),
 'LNM': ('base', 'core/operators/bindings/label-needs-mark', 'A body that writes a label under the name of a parameter not marked as a label (`[l = …]` with `l` not `->l`) is a compile error at the definition', 'E', 'compile error'),
 'REFSET': ('base', 'core/operators/bindings/reference', 'A body that places or sets the reference is a compile error at the definition', 'E', 'compile error'),
 'CALLF': ('base', 'core/operators/bindings/call-forms', 'one head per name, no overloading; the general rule is no-shadowing', 'E', 'one head per name'),
 'NESTU': ('det', 'core/operators/bindings', 'UNDECIDED (review r157 A11) a parameter of a nested definition over an enclosing parameter', 'U', 'UNDECIDED'),
 'PCRECU': ('det', 'core/operators/bindings', 'UNDECIDED (review r157 A11) a label named `pcrec`', 'U', 'UNDECIDED'),
 'FLOW': ('base', 'core/labels/flow', 'the last mention wins, nothing skipped', 'S', 'last mention wins'),
}
ROWS = ('a binding `n := …`', 'a macro name `n(p) := …`', 'an unmarked parameter `f(n)` (a default `f(n := …)` alike)', 'a symbol `f(->n)`', 'a reference `f(<-n)`',
        "a hole's own binding `${ n := … }`", 'a binding-list or named-import name `{n} := X`', 'a spread name (`{*} := X` brings n)', 'a label `[n = …]`, `(?<n>…)`, `(?<:n>…)`', "the caller's `->n` at a call")
COLS = ('a: a program binding n, on a line before', 'b: a program binding n, on a line after', "c: a macro's name n", 'd: a `{*} := pcrec` name', 'e: a named-import name n',
        'f: `pcrec`', 'g: an enclosing parameter n', 'h: the same label n (one path) set again', 'i: a label of last name n at another path, same definition',
        "j: a callee's parameter n / a named argument `f(n := …)`", 'k1: a label of its own name set in its own body', 'k2: its own name used in its own body',
        'l: a binding n in a sibling hole', 'm: an enclosing hole binding n')
def NA(why): return ('n/a', why)
_E, _L, _U = (lambda *k: ('E', k)), (lambda *k: ('L', k)), (lambda *k: ('U', k))
GRID = {
 0: [_E('NOSH', 'TWICEB'), _E('NOSH', 'TWICEB', 'THRU'), _E('NOSH'), _E('SPR'), _E('SPR', 'NOSH'), _E('SPRP', 'NOSH'), NA('a program binding is never inside a parameter\'s scope'),
     _E('OKN'), _E('OKN'), _L('OUT'), _E('OWN', 'OWNG'), _U('BON'), NA('a program binding is not inside a hole'), NA('a program binding is not inside a hole')],
 1: [_E('NOSH'), _E('NOSH', 'THRU'), _E('NOSH', 'CALLF'), _E('NOSH'), _E('NOSH'), _E('SPRP', 'NOSH'), NA('a head is written at program level'),
     NA('a head is written at program level, where no label is set'), NA('a head is written at program level, where no label is set'), _L('OUT'), _E('OWN'), _U('BON'), NA('a head is not inside a hole'), NA('a head is not inside a hole')],
 2: [_E('NOSH', 'PAIR'), _E('NOSH', 'THRU'), _E('NOSH'), _E('SPR'), _E('NOSH'), _E('SPRP', 'NOSH'), _U('NESTU'),
     NA('no label is set where a head is written'), NA('no label is set where a head is written'), _L('OUT'), _E('LNM'), NA('a parameter used in its body is its ordinary use'), NA('a head is not inside a hole'), NA('a head is not inside a hole')],
 3: [_E('SYM', 'NOSH'), _E('SYM', 'THRU'), _E('SYM'), _E('SYM'), _E('SYM'), _E('SYM', 'SPRP'), _U('NESTU'),
     NA('no label is set where a head is written'), NA('no label is set where a head is written'), _L('OUT'), _L('SYMOWN', 'SYMOWN2'), NA('a symbol read in its body is its ordinary use'), NA('a head is not inside a hole'), NA('a head is not inside a hole')],
 4: [_E('NOSH'), _E('NOSH', 'THRU'), _E('NOSH'), _E('NOSH'), _E('NOSH'), _E('SPRP', 'NOSH'), _U('NESTU'),
     NA('no label is set where a head is written'), NA('no label is set where a head is written'), _L('OUT'), _E('REFSET'), NA('a reference read in its body is its ordinary use'), NA('a head is not inside a hole'), NA('a head is not inside a hole')],
 5: [_E('HOLE', 'NOSH'), _E('HOLE', 'NOSH', 'THRU'), _E('HOLE', 'NOSH'), _E('SPR'), _E('NOSH'), _E('SPRP', 'NOSH'), _E('NOSH'),
     _E('OKN'), _E('OKN'), _L('OUT'), _E('OWN'), _U('BON'), _L('HOLEL'), _E('HOLE', 'NOSH')],
 6: [_E('NOSH', 'TWICEB'), _E('NOSH', 'THRU'), _E('NOSH'), _E('SPR'), _E('NOSH', 'TWICEB'), _E('SPRP'), NA('a binding list is a program statement'),
     _E('OKN'), _E('OKN'), _L('OUT'), NA('a binding list has no body of its own'), NA('a binding list has no body of its own'), NA('a binding list is a program statement'), NA('a binding list is a program statement')],
 7: [_E('SPR'), _E('SPR', 'THRU'), _E('SPR'), _E('TWOSP'), _E('SPR'), _E('SPRP'), NA('a spread line is a program statement'),
     _E('CSN'), _E('CSN'), _L('OUT'), NA('a spread line has no body'), NA('a spread line has no body'), NA('a spread line is a program statement'), NA('a spread line is a program statement')],
 8: [_E('OLR'), _E('OLR', 'THRU'), _E('OLR'), _E('CSN'), _E('OLR'), _U('PCRECU'), _E('LNM'),
     _L('TWICE', 'FLOW'), _L('LPATH'), _L('OUT'), NA('a label set inside its own setting is column h'), ('C', ('OWNREC',)), _E('OKN'), NA('the label is the outer name of row f, column m is a hole binding\'s')],
 9: [_E('CALLER', 'OLR'), _E('CALLER', 'THRU'), _E('CALLER'), _E('CALLER', 'CSN'), _E('CALLER'), _U('PCRECU'), NA('a call written at program level has no enclosing parameter'),
     _L('TWOSYM'), _L('LPATH'), NA('the caller\'s name is the caller\'s'), NA('a call has no body'), NA('a call has no body'), NA('a call is no hole binding'), NA('a call is no hole binding')],
}
A2V = 'E'   # (A2): every spelling x read kind of a label named like its binding, set in the binding's own body
PIN = {'rows': 10, 'cols': 14, 'B': 140, 'tally': {'E': 75, 'L': 15, 'U': 8, 'C': 1, 'n/a': 41}, 'A': 51, 'A2': 25, 'all': 216}
def run_line(rx, l):
    cl = claims(l); want = [v for _, _, v in cl]; got = run_claims(rx, cl); return got, want
LPATH_LINES = (   # the six printed lines resting on the label-paths cell, each RUN by its hand translation (python3 -I re)
 ('core/patterns/atomic', 'A part label over an expression in an argument', CondRx(r'(?>(?P<b>\d\d)|(?P<a>\d)\d)', lambda m: int(m.group('b') or m.group('a')) < 20)),
 ('core/labels/rule/one-path', 'A loop around an alternation, the array form', CondRx(r'(?:\d|x\d)+', lambda m: any(int(c) < 5 for c in re.findall(r'\d', m.group(0))))),
 ('core/labels/export/flat-read-outside', 'Across `|`', CondRx(r'(?P<bx>\d)|a(?P<cx>\d)', lambda m: int(m.group('bx') or m.group('cx')) < 5)),
 ('core/labels/export/flat-read-outside', 'Across a sequence, the full path', CondRx(r'(?P<yv>\d)-(?P<mv>\d)', lambda m: int(m.group('mv')) < 5)),
 ('core/labels/export/flat-read-outside', 'Through a part label inside the binding', CondRx(r'(?P<bx>\d)|a(?P<cx>\d)', lambda m: m.group('bx') is not None and int(m.group('bx')) < 5)),
 ('core/operators/precedence', 'One alternative labelled', CondRx(r'(?P<b>\d\d)|(?P<a>\d)\d', lambda m: m.group('b') is not None and int(m.group('b')) < 20)),
)
TWOPATH = [('WHOLE', '1-3', 'HOLDS'), ('WHOLE', '1-7', 'FAILS'), ('SEARCHED', 'x 1-7 2-3', '`2-3`@6'), ('FIND-ALL', '1-3 4-8 5-2', '[`1-3`@0, `5-2`@8]')]
SIBLING = ([('WHOLE', 'a-b', 'HOLDS'), ('WHOLE', 'a-a', 'FAILS'), ('SEARCHED', 'x a-b', '`a-b`@2'), ('FIND-ALL', 'a-b b-b a-b', '[`a-b`@0, `a-b`@8]')])
def namegrid():
    now = dict(NOW); C = now['core']; L = now['library']
    grid = {r: list(v) for r, v in GRID.items()}
    if sab('s6v'): grid[2][6] = ('E', ('NOSH',)); grid[0][11] = ('L', ('BON',))
    bad, cells, nrun = [], [], 0
    keyok = {}
    for k, (where, tag, frag, pol, word) in KEYS.items():
        txt = norm(piece(base_of(tag, now), tag)) if where == 'base' else norm(field(entry(det_of(tag, now), tag) or '', 'readings'))
        ok = norm(frag) in txt and word in frag
        keyok[k] = ok
        if not ok: bad.append('deciding sentence missing (or its sense word) in %s %s: %s' % (where, tag, frag[:60]))
    c = contrary('\n'.join(now[f] for f in BASE))
    if c: bad.append('a base sentence CONTRARY to the ban: %s' % c[:3])
    def S(k): return '%s %s: "%s…"' % (KEYS[k][1], KEYS[k][3], KEYS[k][2][:48])
    # ---- (A) labels: spelling x occurrences x read kind (from predfold1203b), deciding sentences by key-like lookups
    def F(tag, s):
        if norm(s) not in norm(piece(base_of(tag, now), tag)): bad.append('deciding sentence missing in %s: %s' % (tag, s[:60]))
        return '%s: "%s…"' % (tag, s[:48])
    DEC_ONCE = {'pattern position': F('lib/builtin/pattern', "in pattern position a bare name that is a label written in the definition"),
                'left of `:`': F('core/conditions/form', 'Ruled (bare-name-conditions), his table: left of `:` a bare label is the PLACEMENT, the group where it is set, its text tested'),
                'value side': F('core/conditions/form', 'On the value side a bare name only a label is its PATTERN'),
                'hole `${x}`': F('lib/builtin/pattern', 'Ruled (bare-name-in-hole): inside a pattern-position hole a bare label (no binding of the name) is its pattern too'),
                '`$x`': F('lib/builtin/pattern', 'the same text is `$x` (core/values/reads)')}
    na = 0
    for kind in KINDS:
        prog, tag, nm = ONCE[kind]
        cl = claims(line(piece(base_of(tag, now), tag), nm)) if tag else LEFT_ONCE
        want = [v for _, _, v in cl]
        a = run_claims(interp('(`%s`, )' % prog) if kind != '`$x`' else CondRx(r'(?P<x>\d+),(?P=x)'), cl); nrun += 1
        if a != want: bad.append('once arm A %s: %s, expected %s' % (kind, a, want))
        cells.append(('[x = …]', 'set once', kind, 'L', DEC_ONCE[kind], 'arm A: ' + ' / '.join(a))); na += 1
        for sp in SPELLS[1:]:
            rx = armB(sp, kind, False); na += 1
            if rx is None: cells.append((sp, 'set once', kind, 'L', DEC_ONCE[kind], 'arm A only')); continue
            b = (callout_opts if '(?C' in rx.rx.pattern else with_opts)(lambda: run_claims(rx, cl)); nrun += 1
            for o, v in b.items():
                if v != want: bad.append('once arm B %s x %s (%s): %s, expected %s' % (sp, kind, o, v, want))
            cells.append((sp, 'set once', kind, 'L', DEC_ONCE[kind], 'arm B: ' + ' / '.join(list(b.values())[-1])))
        cl = TWICE[kind]; want = [v for _, _, v in cl]
        a = run_claims(armA_twice(kind), cl); nrun += 1
        if a != want: bad.append('twice arm A %s: %s, expected %s' % (kind, a, want))
        cells.append(('[x = …] twice', 'set twice', kind, 'L', S('TWICE') + ' + ' + S('FLOW'), 'arm A: ' + ' / '.join(a))); na += 1
        for sp in SPELLS[1:]:
            rx = armB(sp, kind, True); na += 1
            if rx is None: cells.append((sp + ' twice', 'set twice', kind, 'L', S('TWICE'), 'arm A only')); continue
            b = (callout_opts if '(?C' in rx.rx.pattern else with_opts)(lambda: run_claims(rx, cl)); nrun += 1
            for o, v in b.items():
                if v != want: bad.append('twice arm B %s x %s (%s): %s, expected %s' % (sp, kind, o, v, want))
            cells.append((sp + ' twice', 'set twice', kind, 'L', S('TWICE'), 'arm B: ' + ' / '.join(list(b.values())[-1])))
    lv = piece(C, 'core/operators/bindings/label-variables')
    got, want = run_line(CondRx(r'(?P<a>\d),(?P<b>\d)', lambda m: int(m.group('a')) < 5 and int(m.group('b')) == 5), line(lv, 'Two symbols sent one name')); nrun += 1
    if got != want: bad.append('two symbols one name: %s printed %s' % (got, want))
    cells.append(('`B(->x, ->x)`', 'one label set twice by a call', 'left of `:`', 'L', S('TWOSYM'), 'RUN ' + ' / '.join(got))); na += 1
    # ---- (A2) the binding's own body sets its own name: 5 spellings x 5 read kinds, the error
    n2 = 0
    for sp in SPELLS:
        for kind in KINDS:
            n2 += 1; cells.append((sp.replace('x', 'year'), 'inside `year := …`', kind, A2V, S('OWNG'), 'the setting inside its own binding'))
            if not keyok['OWNG'] or KEYS['OWNG'][3] != A2V: bad.append('(A2) %s x %s: verdict %s, its key OWNG of polarity %s' % (sp, kind, A2V, KEYS['OWNG'][3]))
    # ---- (B) the pinned data
    tally = {}
    if len(grid) != PIN['rows'] or len(ROWS) != PIN['rows'] or len(COLS) != PIN['cols']: bad.append('grid shape %d rows / %d labels / %d cols, pinned %d x %d' % (len(grid), len(ROWS), len(COLS), PIN['rows'], PIN['cols']))
    nb = 0
    for r in sorted(grid):
        if len(grid[r]) != PIN['cols']: bad.append('row %d has %d cells' % (r, len(grid[r])))
        for ci, (v, ks) in enumerate(grid[r]):
            nb += 1; tally[v] = tally.get(v, 0) + 1
            if v == 'n/a':
                if not ks.strip(): bad.append('n/a without a reason at %d,%d' % (r, ci))
                cells.append((ROWS[r], COLS[ci], '-', v, '-', ks)); continue
            pols = [KEYS[k][3] for k in ks]
            if v not in pols or any(p not in (v, 'S') for p in pols): bad.append('cell %s x %s: verdict %s, keys %s of polarity %s' % (ROWS[r][:30], COLS[ci][:30], v, ks, pols))
            for k in ks:
                if not keyok[k]: bad.append('cell %s x %s: key %s not found' % (ROWS[r][:30], COLS[ci][:30], k))
            cells.append((ROWS[r], COLS[ci], '-', v, ' + '.join(S(k) for k in ks), ''))
    if nb != PIN['B'] or tally != PIN['tally']: bad.append('(B) %d cells, tally %s; pinned %d, %s' % (nb, tally, PIN['B'], PIN['tally']))
    if na != PIN['A'] or n2 != PIN['A2'] or len(cells) != PIN['all']: bad.append('(A) %d, (A2) %d, all %d; pinned %d, %d, %d' % (na, n2, len(cells), PIN['A'], PIN['A2'], PIN['all']))
    # ---- RUN the legal and undecided cells with printed lines
    runs = []
    bl = line(piece(C, 'core/operators/bindings'), 'The parameter renamed'); got, want = run_line(interp(bl), bl); nrun += 1
    if got != want: bad.append('the renamed pair: %s printed %s' % (got, want))
    runs.append('param x a (renamed, legal): "The parameter renamed" ' + ' / '.join(got))
    wl = line(piece(L, 'lib/control/when'), "The caller's own label"); cl = claims(wl); want = [v for _, _, v in cl]
    a = run_claims(CondRx(r'(?P<a>(?P<h>\d))', lambda m: int(m.group('h')) < 5), cl); nrun += 1
    b = callout_opts(lambda: run_claims(PcRx('(?<a>(?<h>\\d))(?C"t")', {'t': lambda c: int(c.get('h')) < 5}), cl)); nrun += 1
    if a != want or any(v != want for v in b.values()): bad.append('caller label vs callee parameter: A %s B %s printed %s' % (a, b, want))
    runs.append('label x j: "The caller\'s own label" A ' + ' / '.join(a))
    got, want = run_line(CondRx(r'(?P<a>\d)', lambda m: int(m.group('a')) < 5 and int(m.group('a')) == 3), line(lv, 'Read by its body and by the caller')); nrun += 1
    if got != want: bad.append('symbol own setting: %s printed %s' % (got, want))
    runs.append('symbol x k1 (A1): "Read by its body and by the caller" ' + ' / '.join(got))
    got = run_claims(CondRx(r'(?P<yv>\d)-(?P<mv>\d)', lambda m: int(m.group('mv')) < 5), TWOPATH); nrun += 1
    if got != [v for _, _, v in TWOPATH]: bad.append('two paths: %s' % got)
    runs.append('label x i (legal, label-paths ruled; constructed `[y = /(?<v>\\d)/] .. "-" .. [m = /(?<v>\\d)/] & (m.v: < 5)`, the base example read at its full path): ' + ' / '.join(got))
    got = run_claims(CondRx(r'(?:a)-(?:b)'), SIBLING); nrun += 1
    if got != [v for _, _, v in SIBLING]: bad.append('sibling holes: %s' % got)
    runs.append('hole x l (constructed `/${ x := /a/ ; x }-${ x := /b/ ; x }/` as `(?:a)-(?:b)`): ' + ' / '.join(got))
    for tag, nm, rx in LPATH_LINES:
        got, want = run_line(rx, line(piece(base_of(tag, now), tag), nm)); nrun += 1
        if got != want: bad.append('label-paths line %s: %s printed %s' % (nm, got, want))
        runs.append('label x i (legal, label-paths ruled): "%s" (%s) %s' % (nm, tag, ' / '.join(got)))
    for r in cells: print('   %-40s | %-48s | %-16s | %-3s | %s | %s' % (r[0][:40], r[1][:48], r[2], r[3], r[4][:110], r[5][:120]))
    for r in runs: print('   RUN ' + r)
    check('NAMEGRID157', not bad, '%d cells (pinned): (A) %d label cells RUN, (A2) %d own-body cells, (B) %d = %d name kinds written x %d outer names, tally %s, every verdict of its keys\' polarity, %d keys each found in its piece with its sense word; %d runs (arm A python3 -I re; arm B libpcre2 %s), each equal to its printed line or pinned run; no base sentence contrary to the ban' % (
        len(cells), na, n2, nb, len(ROWS), len(COLS), tally, len(KEYS), nrun, P.version()) if not bad else str(bad[:6]))

# ---------- RENAME157 ----------
EXTENDED_RENAMED = "- Line 3's example runs with the condition written over the labelled part, `ymd`'s own `year`, in place"   # the one renamed line the fold later extended (core/labels/paths/placed-part)
NEWLINES_PIN = ()   # base lines carrying `ymd` that the fold wrote new: none (the rename's note sits inside the extended line)
ALLOWED_TOK = {('date', 'ymd'), ('rx', 'x'), ('text', 't')}
def toks(l): return re.split(r'(\W)', l)
def tokdiff(a, b):
    ta, tb = toks(a), toks(b)
    if len(ta) != len(tb): return None
    return {(x, y) for x, y in zip(ta, tb) if x != y}
def rename():
    now = dict(NOW)
    if sab('s7'): now['core_details'] = now['core_details'].replace('`[y = ymd.year]`', '`[y = ymd.month]`', 1)
    bad = []
    src = open(os.path.join(LANES, 'predfold1203b_evidence', 'rename.py'), encoding='utf-8').read()
    LINES = eval(re.search(r'^LINES = (\{.*?\})\n', src, re.M | re.S).group(1))
    # (i) predfold1203b's renames, cross-counted against every base line now carrying `ymd`
    olds = {}
    for f, ns in LINES.items():
        o = OLD0[f[:-3]].split('\n')
        for k in ns: olds.setdefault(f[:-3], []).append(o[k - 1])
    n1 = sum(len(v) for v in olds.values()); found, new, ext, nrun, outs = 0, [], 0, 0, []
    for f in BASE:
        for c in now[f].split('\n'):
            if not re.search(r'\bymd\b', c): continue
            back = re.sub(r'\bymd\b', 'date', c)
            if back in olds.get(f, []):
                found += 1
                if ' WHOLE ' in c and not c.startswith('- '):
                    try:
                        a = run_claims(interp(c), claims(c)); nrun += 1
                        if a != [v for _, _, v in claims(c)]: bad.append('%s renamed answer line: %s' % (f, c[:80]))
                    except Exception as e: bad.append('interpreter on %s: %s' % (c[:60], e))
                continue
            pre = [o for o in olds.get(f, []) if back.startswith(o)]
            if pre and c.startswith(EXTENDED_RENAMED): ext += 1; continue
            new.append((f, c))
    newok = [x for x in new if any(norm(x[1]).startswith(norm(p)) for p in NEWLINES_PIN)]
    und = [x for x in new if x not in newok]
    for f, c in und: bad.append('a base line carrying `ymd` that is no declared rename and no pinned new line: %s: %s' % (f, c[:100]))
    if found + ext != n1: bad.append('predfold1203b renames found %d (+%d extended), rename.py lists %d' % (found, ext, n1))
    if ext != 1: bad.append('the extended line found %d times' % ext)
    if len(newok) != len(NEWLINES_PIN): bad.append('pinned new `ymd` lines: %d found, %d pinned' % (len(newok), len(NEWLINES_PIN)))
    # (ii) this lane's renames
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'renames.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    dset = set()
    for f, o, n in decl:
        ol, nl = OLD[f].split('\n'), now[f].split('\n')
        if ol.count(o) != 1 or nl.count(n) != 1: bad.append('%s: declared rename not found once (cut %d, now %d): %s' % (f, ol.count(o), nl.count(n), n[:70])); continue
        d = tokdiff(o, n)
        if not d or not d <= ALLOWED_TOK: bad.append('%s: not a token rename: %s' % (f, d))
        if re.search(r'WHOLE .*?/ SEARCHED .*?/ FIND-ALL', n): bad.append('%s: a renamed line carries answers, not run: %s' % (f, n[:60]))
        dset.add((f, o, n))
    disc = set()
    for f in NAMES:
        ol, nl = set(OLD[f].split('\n')), set(now[f].split('\n'))
        rem, add = ol - nl, nl - ol
        for o in rem:
            for n in add:
                d = tokdiff(o, n)
                if d and d <= ALLOWED_TOK: disc.add((f, o, n))
    if disc != dset: bad.append('renames in the diff cut..now %d, declared %d (undeclared: %s; unseen: %s)' % (len(disc), len(dset), [x[2][:60] for x in disc - dset][:3], [x[2][:60] for x in dset - disc][:3]))
    check('RENAME157', not bad, '(i) %d predfold1203b renames found among the base lines carrying `ymd` (%d as written, 1 extended), %d new lines pinned, no other; %d renamed answer lines RUN by the interpreter; (ii) %d renames of this lane (renames.tsv), each a token rename (date->ymd, rx->x, text->t), equal to the renames found in the diff cut %s..now' % (
        n1, found, len(newok), nrun, len(dset), CUT) if not bad else str(bad[:6]))

# ---------- the scanner (SWEEP157, NEGSWEEP157) ----------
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
FIELDS = ('slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history')
def units(txt, details=False):
    """(line, tag, unit text, printed, field): a base or details line with its continuation lines"""
    out, tag, fld = [], '', None
    for i, l in enumerate(txt.split('\n'), 1):
        m = re.match(r'^### .*\[(\S+)\]', l) or re.match(r'^## (\S+) — ', l)
        if m: tag, fld = m.group(1), None
        m = re.match(r'^(%s):' % '|'.join(FIELDS), l)
        if details and m: fld = m.group(1)
        if l.startswith('  ') and out and not out[-1][3]: out[-1][2] += ' ' + l.strip(); continue
        printed = (' WHOLE ' in l or 'modes: ' in l) and not l.startswith('- ')
        out.append([i, tag, l, printed, fld])
    return out
DEF = re.compile(r'(?<![\w.$>-])(\w+)\(((?:[^()]|\([^()]*\))*)\) :=')
def inspan(u):
    ins, st = [False] * len(u), None
    for j, c in enumerate(u):
        if c == '`': st = j if st is None else None
        else: ins[j] = st is not None
    return ins
def quoted(u, ins):
    q, k = [False] * len(u), [j for j, c in enumerate(u) if c == '"' and not ins[j]]
    for a, b in zip(k[0::2], k[1::2]):
        for j in range(a, b): q[j] = True
    return q
def body_after(u, ins, k):
    """the definition body after `:=` ending at k: the next code span, or the rest of this span"""
    j = k
    while j < len(u) and u[j] == ' ': j += 1
    if j < len(u) and u[j] == '`':
        e = u.find('`', j + 1); return u[j + 1:e if e > 0 else len(u)]
    e = j
    while e < len(u) and ins[e]: e += 1
    return u[j:e]
def owngroup(name, body):
    return re.search(r'\[\s*%s\s*=(?!=)|\(\?<:?%s>|\(\?P<%s>|\(\?\'%s\'' % ((re.escape(name),) * 4), body)
def holes(u):
    """(start, end, names bound directly in it) for every `${ … }` hole"""
    out = []
    for m in re.finditer(r'\$\{', u):
        d, j = 1, m.end()
        while j < len(u) and d:
            if u[j] == '{': d += 1
            elif u[j] == '}': d -= 1
            j += 1
        out.append([m.start(), j, []])
    for m in re.finditer(r'(?:\$\{|;)\s*(\w+) :=', u):
        p = m.start(1); inner = [h for h in out if h[0] < p < h[1]]
        if inner: min(inner, key=lambda h: h[1] - h[0])[2].append((m.group(1), p))
    return out
ARMS = ('binding over a {*} name', 'macro name over a {*} name', 'parameter over a {*} name', 'parameter over a binding or macro of the unit',
        "hole binding over an outer name", 'hole binding over an enclosing hole binding', 'body sets a label of its own name',
        'one name bound twice', 'label over a {*} name', 'label over a binding or macro of the unit')
UNPARSED = []   # parameter pieces the scanner could not read: any is a FAIL (a parameter the arms never saw)
def scan(u, printed, FIRST):
    ins = inspan(u); qu = quoted(u, ins); found = []   # (arm, name, pos)
    defs, params, binds, holeb = {}, [], [], {}
    for m in DEF.finditer(u):
        defs.setdefault(m.group(1), m.start())
        for p in re.split(r',\s*', m.group(2)):
            mm = re.match(r'\s*(->|<-|@|=)?(\w+)', p)
            if mm: params.append((mm.group(2), m.group(1), m.start()))
            elif p.strip(): UNPARSED.append((p, u[:80]))
        if owngroup(m.group(1), body_after(u, ins, m.end())): found.append((ARMS[6], m.group(1), m.start()))
    for m in re.finditer(r'(?<![\w.$>-])(\w+) :=', u):
        j = m.start()
        if not ins[j]:
            if u[m.end():].lstrip().startswith('`'): binds.append((m.group(1), j, m.end()))
            continue
        s = j
        while s > 0 and ins[s - 1]: s -= 1
        seg = u[s:j]
        if re.search(r'\$\{\s*$', seg) or (re.search(r';\s*$', seg) and seg.count('${') > seg.count('}')): holeb.setdefault(m.group(1), j); continue
        if seg.count('(') - seg.count(')') or seg.count('[') - seg.count(']') or seg.count('{') - seg.count('}'): continue
        binds.append((m.group(1), j, m.end()))
    blist = []
    for m in re.finditer(r'\{([^{}`]*)\} :=', u):
        for e in m.group(1).split(','):
            mm = re.match(r'\s*(\w+)', e)
            if mm and mm.group(1) != '_': blist.append((mm.group(1), m.start()))
    prog = {b: p for b, p, _ in binds}; prog.update(defs)
    for b, p, k in binds:
        if b in FIRST: found.append((ARMS[0], b, p))
        if owngroup(b, body_after(u, ins, k)): found.append((ARMS[6], b, p))
    for d, p in defs.items():
        if d in FIRST: found.append((ARMS[1], d, p))
    for p, mac, pos in params:
        if p in FIRST: found.append((ARMS[2], p, pos))
        elif p in prog: found.append((ARMS[3], p, pos))
    for h, pos in holeb.items():
        if h in prog or h in FIRST or h in {x[0] for x in params}: found.append((ARMS[4], h, pos))
    hs = holes(u)
    for h in hs:
        for nm, p in h[2]:
            if any(o is not h and o[0] < h[0] and h[1] <= o[1] and nm in [x[0] for x in o[2]] for o in hs): found.append((ARMS[5], nm, p))
    if printed:
        allb = [(b, p) for b, p, _ in binds] + list(defs.items()) + blist
        seen = {}
        for b, p in allb:
            if b in seen: found.append((ARMS[7], b, p))
            seen[b] = p
    for m in re.finditer(r'\[\s*(\w+)\s*=(?!=)|\(\?<:?(\w+)>|\(\?P<(\w+)>|\(\?\'(\w+)\'', u):
        nm = next(g for g in m.groups() if g)
        if not ins[m.start()] or nm == '_': continue
        if nm in FIRST: found.append((ARMS[8], nm, m.start()))
        elif printed and nm in prog and nm not in {x[0] for x in params}: found.append((ARMS[9], nm, m.start()))
    return found, qu, ins
ABOUT = ('compile error', 'no-shadowing', 'is the error', 'the error', 'binding-names-own-group', 'one-label-rule', 'REVERSED', 'UNDECIDED', 'clash', 'not stated')
LIBFILES = ('library', 'library_details', 'parked', 'parked_details')
def allow(f, tag, u, printed, fld, arm, nm, pos, qu, ins, dated):
    sent = [s for s in re.split(r'(?<=[.;])\s+(?=[-A-Z(`\[])', u) if nm in s]
    if printed and 'modes: a compile error' in u: return '(a) the error line'
    k = u.rfind('`', 0, pos + 1)
    if qu[pos] or re.search(r'\b[Hh]is (?:quoted |own |example |placeholder |first sketch )?`?$', u[max(0, k - 24):k]) or u.lstrip('- ').startswith('His words'): return '(c) his quoted words'
    if dated is not None and f == 'core_details' and fld == 'readings' and tag in dated: return '(e) read renamed by the dated item'
    if fld in ('readings', 'evidence') and re.match(r'- \[(?:WITHDRAWN|REVERSED|SUPERSEDED|ANSWERED|RETIRED|NOT SUPPORTED)', u): return '(f) a marked (retired) item'
    if f in LIBFILES and arm in (ARMS[0], ARMS[1]): return "(d) a provided name's own definition, pcrec's file"
    if not printed and any(any(w in s for w in ABOUT) for s in sent): return '(b) prose about the error'
    return None
PL = 'Planted: WHOLE `1` HOLDS / SEARCHED `x 1` `1`@2 / FIND-ALL `1 2` [`1`@0, `2`@2] (%s)\n\n### '
SWPLANT = {   # one printed plant line per arm (w9: a named import, the W10 shape of the twice arm)
 'w1': (ARMS[0], '`count`, count := `/\\d+/`'), 'w2': (ARMS[1], '`range(/\\d/)`, range(p) := `/${p}/`'),
 'w3': (ARMS[2], '`f(/\\d/)`, f(text) := `/${text}/`'), 'w4': (ARMS[3], '`pair(/[a-z]/) .. n`, n := `/\\d/`, pair(n) := `/${n}/`'),
 'w5': (ARMS[4], '`/${ n := /a/ ; n }/ .. n`, n := `/\\d/`'), 'w6': (ARMS[5], '`/${ m := /a/ ; /${ m := /b/ ; m }/ }/`'),
 'w7': (ARMS[6], '`year(/\\d/)`, year(p) := `/(?<year>${p})/`'), 'w8': (ARMS[7], '`n`, n := `/\\d/`, n := `/a/`'),
 'w9': (ARMS[7], '`n`, {n} := `sys.import("lib")`, n := `/\\d/`'), 'w10': (ARMS[8], '`[count = /\\d+/] .. "!"`'),
 'w11': (ARMS[9], '`x .. [x = /\\d/]`, x := `/a/`'),
}
def dated_tags(now):
    it = [x for x in items(field(entry(now['core_details'], 'core/operators/bindings'), 'readings')) if x.startswith('- (review r157 A6 (EX-1, GEN-3))')]
    if len(it) != 1: return None
    m = re.search(r'the residue, read renamed by this item: (.*?) \(predfix157_model', it[0])
    return [t.strip() for t in m.group(1).split(',')] if m else None
def sweepcore(texts, FIRST, files, details, dated):
    hits, nunits = [], 0
    for f in files:
        for i, tag, u, printed, fld in units(texts[f], details=f in DETS):
            if f in DETS and fld in ('history', 'rulings', 'rejected'): continue
            if ':=' not in u and '[' not in u and '(?' not in u: continue
            nunits += 1
            found, qu, ins = scan(u, printed, FIRST)
            for arm, nm, pos in found:
                ok = allow(f, tag, u, printed, fld, arm, nm, pos, qu, ins, dated)
                hits.append((f, i, tag, arm, nm, ok or 'NOT ALLOWED', u[:140]))
    return hits, nunits
def sweep():
    base = {n: NOW[n] for n in BASE}
    for w, (arm, prog) in SWPLANT.items():
        if sab(w): base['core'] = base['core'].replace('\n### ', '\n' + PL % prog, 1)
    FIRST = first_level(base['core'])
    hits, nunits = sweepcore(base, FIRST, BASE, False, None)
    reach = []   # every arm reached on every run: its witness (the plant's program, scanned in memory) must hit it
    for w, (arm, prog) in SWPLANT.items():
        if arm not in [a for a, _, _ in scan((PL % prog)[:-6], True, FIRST)[0]]: reach.append('%s does not reach its arm: %s' % (w, arm))
    bad = [h for h in hits if h[5] == 'NOT ALLOWED']
    unp = list(UNPARSED); del UNPARSED[:]
    for h in hits: print('   %-7s %5d %-40s %-46s `%s` | %s' % h[:6])
    tally = {}
    for h in hits: tally[h[5]] = tally.get(h[5], 0) + 1
    check('SWEEP157', not bad and not unp and not reach, '%d units scanned in the base files, %d arms (%s); %d first-level names read from default-set; %d witnesses, each reaching its arm; %d hits, each allowed (%s)' % (
        nunits, len(ARMS), '; '.join(ARMS), len(FIRST), len(SWPLANT), len(hits), ', '.join('%s %d' % kv for kv in sorted(tally.items()))) if not bad and not unp and not reach else
        str(['%s:%d %s `%s` [%s]' % (h[0], h[1], h[3], h[4], h[6][:80]) for h in bad[:5]] + ['unparsed parameter %r in %s' % x for x in unp[:3]] + reach))
def negsweep():
    now = dict(NOW)
    if sab('s9'):
        e = entry(now['core_details'], 'core/labels/flow'); now['core_details'] = now['core_details'].replace(e, e.replace('\nreadings:\n', '\nreadings:\n- a planted reading: `date := /\\d/` is legal (RUN) — SUPPORTED.\n', 1), 1)
    FIRST = first_level(now['core']); dated = dated_tags(now)
    bad = []
    if not dated: bad.append('the dated readings item (core/operators/bindings, review r157 A6) or its residue list is missing'); dated = []
    hits, nunits = sweepcore(now, FIRST, NAMES, True, dated)
    bad += ['unparsed parameter %r in %s' % x for x in UNPARSED[:3]]; del UNPARSED[:]
    bad += ['%s:%d %s %s `%s` [%s]' % (h[0], h[1], h[2], h[3], h[4], h[6][:80]) for h in hits if h[5] == 'NOT ALLOWED']
    etags = sorted({h[2] for h in hits if h[5].startswith('(e)')})
    if etags != sorted(dated): bad.append('the dated item lists %s; the census reads renamed at %s' % (sorted(dated), etags))
    tally = {}
    for h in hits: tally[h[5]] = tally.get(h[5], 0) + 1
    for h in hits:
        if h[0] in DETS: print('   %-15s %5d %-40s %-46s `%s` | %s' % h[:6])
    check('NEGSWEEP157', not bad, '%d live units scanned in all six files (details: not history, rulings, rejected); %d hits, each allowed (%s); the dated item\'s %d tags equal the census' % (
        nunits, len(hits), ', '.join('%s %d' % kv for kv in sorted(tally.items())), len(dated)) if not bad else str(bad[:5]))

# ---------- LINT157 ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s10'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT157', last.endswith('failed 0') and p.returncode == 0, last)

CHECKS = (('SUCC157', succ), ('CITES157', cites), ('RETIRE157', retire), ('BASE157', basecheck), ('READINGS157', readings),
          ('NAMEGRID157', namegrid), ('RENAME157', rename), ('SWEEP157', sweep), ('NEGSWEEP157', negsweep), ('LINT157', lint))
ONLY = set(os.environ.get('ONLY', '').split(',')) - {''}   # the mutation driver's selector; never set by the plain run
for name, f in CHECKS:
    if ONLY and name not in ONLY: continue
    print('== ' + name)
    try:
        f()
    except Exception as e:  # a crash is a FAIL of that check, never a silent pass
        check(name, False, 'crashed: %s: %s' % (type(e).__name__, e))
failed = [n for n, ok in RESULTS if not ok]
print('predfix157_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
