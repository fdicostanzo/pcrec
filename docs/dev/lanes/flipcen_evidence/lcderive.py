#!/usr/bin/env python3
"""flipcen: an INDEPENDENT derivation of the design's LC (left context) fact for a PRE-site entry,
written from flipcand_design.md H1 only (no pcrec source read), over a pattern's TEXT.
It is the census instrument for C-b1, not the build's code (there is none): a Python mini-parser for the
byte-mode PCRE subset the lookaround corpus uses, the width-group expansion (same-width pure-set groups
hull-merge, as desc.c's alt/cat do), the alignment enumeration of H1 and the union fact.

API: parse(pat, flags) -> AST or raises Unparsed(reason)
     expand(ast) -> list of expansions (each a list of cells); raises OverCap
     lc_for_byte(exps, b) / lc_for_run(exps, runsets) -> LCResult
Cells: ('s', frozenset, exact, regions) consuming byte | ('i', [sets], regions) positive lookbehind item |
       ('n',) negative lookbehind | ('w',) wall (unbounded piece edge / backref / call).
"""
import re, itertools

class Unparsed(Exception): pass
class OverCap(Exception): pass

ALL = frozenset(range(256))
DIG = frozenset(range(48, 58))
WORD = frozenset(list(range(48, 58)) + list(range(65, 91)) + list(range(97, 123)) + [95])
SPACE = frozenset([9, 10, 11, 12, 13, 32])
HSP = frozenset([9, 32, 160])
MAX_EXP = 6000
import os
TIGHT = bool(os.environ.get('LC_TIGHT'))   # the UNLOCK reading: an unbounded repeat's mandatory copies (H1 WHERE A MAP ENDS)

def fold(s):
    out = set(s)
    for c in s:
        if 65 <= c <= 90: out.add(c + 32)
        elif 97 <= c <= 122: out.add(c - 32)
    return frozenset(out)

class P:
    def __init__(self, pat, flags):
        self.s = pat; self.i = 0
        self.fl = {'i': 'i' in flags, 's': 's' in flags, 'x': 'x' in flags}
        self.nid = 0
    def peek(self, k=0): return self.s[self.i + k] if self.i + k < len(self.s) else ''
    def eof(self): return self.i >= len(self.s)
    def newid(self): self.nid += 1; return self.nid

    def parse_alt(self, fl):
        branches = [self.parse_cat(fl)]
        while self.peek() == '|':
            self.i += 1; branches.append(self.parse_cat(fl))
        return branches[0] if len(branches) == 1 else ('alt', branches)

    def parse_cat(self, fl):
        items = []
        while not self.eof() and self.peek() not in '|)':
            a = self.parse_atom(fl)
            if a is None: continue
            a = self.parse_quant(a)
            items.append(a)
        return ('cat', items)

    def parse_quant(self, a):
        while True:
            c = self.peek(); lo = hi = None
            if c == '?': lo, hi = 0, 1; self.i += 1
            elif c == '*': lo, hi = 0, None; self.i += 1
            elif c == '+': lo, hi = 1, None; self.i += 1
            elif c == '{':
                m = re.match(r'\{(\d+)(,(\d*))?\}', self.s[self.i:])
                if not m: return a
                lo = int(m.group(1))
                hi = lo if m.group(2) is None else (int(m.group(3)) if m.group(3) else None)
                self.i += m.end()
            else: return a
            if self.peek() in ('?', '+'): self.i += 1   # lazy / possessive: same widths
            a = ('rep', a, lo, hi)

    def parse_class(self, fl):
        neg = False
        if self.peek() == '^': neg = True; self.i += 1
        s = set(); first = True
        while True:
            if self.eof(): raise Unparsed('class-unterminated')
            c = self.peek()
            if c == ']' and not first: self.i += 1; break
            first = False
            if c == '[' and self.peek(1) == ':':
                m = re.match(r'\[:(\^?)(\w+):\]', self.s[self.i:])
                if not m: raise Unparsed('posix')
                nm = m.group(2)
                tab = {'alpha': set(range(65, 91)) | set(range(97, 123)), 'digit': set(DIG), 'alnum': set(WORD) - {95},
                       'upper': set(range(65, 91)), 'lower': set(range(97, 123)), 'space': set(SPACE), 'punct': {c for c in range(33, 127) if not chr(c).isalnum()},
                       'xdigit': set(DIG) | set(range(65, 71)) | set(range(97, 103)), 'word': set(WORD)}
                if nm not in tab: raise Unparsed('posix-' + nm)
                t = tab[nm]; s |= (set(range(256)) - t) if m.group(1) else t
                self.i += m.end(); continue
            lo = self.class_atom()
            if isinstance(lo, frozenset): s |= lo; continue
            if self.peek() == '-' and self.peek(1) not in (']', ''):
                self.i += 1; hi = self.class_atom()
                if isinstance(hi, frozenset): s |= {lo, 45} | set(hi); continue
                if hi < lo: raise Unparsed('class-range')
                s |= set(range(lo, hi + 1))
            else: s.add(lo)
        r = frozenset(s)
        if fl['i']: r = fold(r)
        return frozenset(ALL - r) if neg else r

    def class_atom(self):
        c = self.peek(); self.i += 1
        if c != '\\':
            if ord(c) > 127: raise Unparsed('nonascii')
            return ord(c)
        e = self.peek(); self.i += 1
        simple = {'d': DIG, 'D': ALL - DIG, 'w': WORD, 'W': ALL - WORD, 's': SPACE, 'S': ALL - SPACE, 'h': HSP, 'H': ALL - HSP}
        if e in simple: return frozenset(simple[e])
        return self.esc_byte(e)

    def esc_byte(self, e):
        m = {'t': 9, 'n': 10, 'r': 13, 'f': 12, 'e': 27, 'a': 7}
        if e in m: return m[e]
        if e == 'x':
            mm = re.match(r'\{([0-9a-fA-F]+)\}|([0-9a-fA-F]{0,2})', self.s[self.i:])
            self.i += mm.end(); v = int(mm.group(1) or mm.group(2) or '0', 16)
            if v > 255: raise Unparsed('x>255')
            return v
        if e == '0':
            mm = re.match(r'[0-7]{0,2}', self.s[self.i:]); self.i += mm.end(); return int('0' + mm.group(0), 8)
        if e.isalnum(): raise Unparsed('esc-' + e)
        return ord(e)

    def parse_atom(self, fl):
        c = self.peek()
        if self.fl['x'] and fl.get('x'): raise Unparsed('extended')
        if c == '(':
            return self.parse_group(fl)
        self.i += 1
        if c == '[': return ('set', self.parse_class(fl), self.newid())
        if c == '.': return ('set', frozenset(ALL if fl['s'] else ALL - {10}), self.newid())
        if c in '^$': return ('zw',)
        if c == '\\':
            e = self.peek(); self.i += 1
            if e in 'bBAzZGK': return ('zw',)
            if e == 'Q':
                j = self.s.find('\\E', self.i)
                lit = self.s[self.i:] if j < 0 else self.s[self.i:j]
                self.i = len(self.s) if j < 0 else j + 2
                if any(ord(x) > 127 for x in lit): raise Unparsed('nonascii')
                return ('cat', [('set', fold({ord(x)}) if fl['i'] else frozenset({ord(x)}), self.newid()) for x in lit])
            if e == 'E': return None
            if e in '123456789' or e in 'gk': return ('wall',)
            simple = {'d': DIG, 'D': ALL - DIG, 'w': WORD, 'W': ALL - WORD, 's': SPACE, 'S': ALL - SPACE, 'h': HSP, 'H': ALL - HSP, 'N': ALL - {10}}
            if e in simple: return ('set', frozenset(simple[e]), self.newid())
            if e in 'pPXRvVC': raise Unparsed('esc-' + e)
            v = self.esc_byte(e); s = frozenset({v})
            return ('set', fold(s) if fl['i'] else s, self.newid())
        if ord(c) > 127: raise Unparsed('nonascii')
        s = frozenset({ord(c)})
        return ('set', fold(s) if fl['i'] else s, self.newid())

    def parse_group(self, fl):
        self.i += 1   # (
        fl2 = dict(fl)
        kind = 'cap'
        if self.peek() == '?':
            self.i += 1; c = self.peek()
            if c == ':': self.i += 1; kind = 'nc'
            elif c == '>': self.i += 1; kind = 'nc'
            elif c == '|': self.i += 1; kind = 'nc'
            elif c == '=': self.i += 1; kind = 'la'
            elif c == '!': self.i += 1; kind = 'nla'
            elif c == '<' and self.peek(1) in '=*': self.i += 2; kind = 'lb'
            elif c == '<' and self.peek(1) == '!': self.i += 2; kind = 'nlb'
            elif c in '<P\'':
                m = re.match(r'P?[<\']\w+[>\']', self.s[self.i:])
                if not m: raise Unparsed('group-syntax')
                self.i += m.end(); kind = 'cap'
            elif c == 'C':
                m = re.match(r'C\d*\)', self.s[self.i:])
                if not m: raise Unparsed('callout')
                self.i += m.end(); return ('zw',)
            elif c == '#':
                j = self.s.find(')', self.i); self.i = j + 1; return None
            elif c in '&R0123456789+-' and not re.match(r'[-a-zA-Z]*[:)]', self.s[self.i:]):
                raise Unparsed('call')
            elif c == '(':
                raise Unparsed('conditional')
            else:
                m = re.match(r'([-a-zA-Z^]*)([:)])', self.s[self.i:])
                if not m: raise Unparsed('group-syntax')
                self.i += m.end()
                on = True
                for ch in m.group(1):
                    if ch == '-': on = False
                    elif ch == '^': pass
                    elif ch in 'isx': fl2[ch] = on
                    elif ch in 'mnJU': pass
                    else: raise Unparsed('flag-' + ch)
                if m.group(2) == ')':
                    fl.update({k: fl2[k] for k in 'isx'})    # applies to the rest of the enclosing group
                    self.fl = dict(fl); return None
                kind = 'nc'
        elif self.peek() == '*':
            raise Unparsed('verb')
        body = self.parse_alt(fl2)
        if self.peek() != ')': raise Unparsed('unbalanced')
        self.i += 1
        if kind in ('cap', 'nc'): return body
        if kind == 'la': return ('la', body)
        if kind == 'nla': return ('zw',)
        if kind == 'lb': return ('lb', body, False)
        if kind == 'nlb': return ('lb', body, True)

def parse(pat, flags=''):
    p = P(pat, flags)
    fl = {'i': 'i' in flags, 's': 's' in flags, 'x': 'x' in flags}
    p.fl = fl
    ast = p.parse_alt(fl)
    if not p.eof(): raise Unparsed('trailing')
    return ast

# ---- expansion -------------------------------------------------------------------------------
class Ctx:
    def __init__(self): self.count = 0; self.rid = 0

def pure(cells): return all(c[0] == 's' for c in cells)

def merge_groups(exps):
    """hull-merge pure-set expansions of equal width (the D-arms' same-width groups)."""
    out = []; byw = {}
    for e in exps:
        if pure(e):
            w = len(e)
            if w in byw:
                j = byw[w]; old = out[j]
                out[j] = [('s', a[1] | b[1], a[2] and b[2] and a[1] == b[1], a[3] | b[3]) for a, b in zip(old, e)]
            else: byw[w] = len(out); out.append(list(e))
        else: out.append(e)
    return out

def width(e): return sum(1 for c in e if c[0] == 's')

def expand(n, ctx):
    t = n[0]
    if t == 'set': return [[('s', n[1], True, frozenset())]]
    if t in ('zw', 'la'): return [[]]
    if t == 'wall': return [[('w',)]]
    if t == 'cat':
        res = [[]]
        for x in n[1]:
            ex = expand(x, ctx)
            if len(res) * len(ex) > MAX_EXP: raise OverCap()
            res = merge_groups([a + b for a in res for b in ex])
        return res
    if t == 'alt':
        subs = [expand(b, ctx) for b in n[1]]
        allx = [e for s in subs for e in s]
        widths = {width(e) for e in allx}
        res = merge_groups(allx)
        if len(widths) > 1:
            ctx.rid += 1; rid = ctx.rid
            res = [tag(e, rid) for e in res]
        return res
    if t == 'lb':
        if n[2]: return [[('n',)]]
        bn = n[1]
        body = [e for b2 in (bn[1] if bn[0] == 'alt' else [bn]) for e in expand(b2, ctx)]   # each ALTERNATIVE counts (H1 THE BOUNDS)
        out = []
        for b in body:
            # place the segment right of the last wall; nested items/negatives place nothing here
            seg = []
            for c in b:
                if c[0] == 'w': seg = []
                elif c[0] == 's': seg.append(c[1])
            out.append([('i', tuple(seg), frozenset())])
        return out
    if t == 'rep':
        _, body, lo, hi = n
        if hi is None:
            inner = merge_groups(expand(body, ctx))
            if TIGHT and lo >= 1:
                bx = expand(body, ctx); cur = [[]]
                for _ in range(lo):
                    if len(cur) * len(bx) > MAX_EXP: raise OverCap()
                    cur = merge_groups([a + b for a in cur for b in bx])
                return [m + [('w',)] + e + [('w',)] for m in cur for e in inner]
            return [[('w',)] + e + [('w',)] for e in inner]
        if hi > 64: raise OverCap()
        bx = expand(body, ctx)
        res = []
        cur = [[]]
        for k in range(0, hi + 1):
            if k >= lo: res.extend(cur)
            if k < hi:
                if len(cur) * len(bx) > MAX_EXP: raise OverCap()
                cur = merge_groups([a + b for a in cur for b in bx])
        res = merge_groups(res)
        if lo != hi:
            ctx.rid += 1; rid = ctx.rid
            res = [tag(e, rid) for e in res]
        return res
    raise Unparsed('ast-' + t)

def tag(e, rid):
    out = []
    for c in e:
        if c[0] == 's': out.append(('s', c[1], c[2], c[3] | {rid}))
        elif c[0] == 'i': out.append(('i', c[1], c[2] | {rid}))
        else: out.append(c)
    return out

def expand_top(ast):
    ctx = Ctx()
    exps = expand(ast, ctx)
    if len(exps) > MAX_EXP: raise OverCap()
    return exps

# ---- the fact -------------------------------------------------------------------------------
class LC:
    pass

def alignments(exps, match_cell):
    """yield (map, free_causes, gapflag) per alignment: map offset(<0)->set|None; for p chosen by match_cell(e, idx)->length of p span.
    The p span is cells idx..idx+L-1 (L=1 for a byte, run length for a run); offsets are relative to cell idx."""
    out = []
    for e in exps:
        cells = e
        # ord of consumed cells
        ords = []; o = 0
        for c in cells:
            ords.append(o)
            if c[0] == 's': o += 1
        for ip, c in enumerate(cells):
            if c[0] != 's': continue
            L = match_cell(cells, ip)
            if not L: continue
            k = ords[ip]
            # walls
            lw = max([j for j in range(ip) if cells[j][0] == 'w'], default=-1)
            rw = min([j for j in range(ip + 1, len(cells)) if cells[j][0] == 'w'], default=len(cells))
            m = {}; dead = False; negs = False
            def put(off, s):
                nonlocal dead
                if off in m:
                    m[off] = m[off] & s
                    if not m[off]: dead = True
                else: m[off] = frozenset(s)
            for j in range(lw + 1, rw):
                cj = cells[j]
                if cj[0] == 's': put(ords[j] - k, cj[1])
                elif cj[0] == 'i':
                    cur = ords[j] - k
                    n = len(cj[1])
                    for q, s in enumerate(cj[1]): put(cur - n + q, s)
                elif cj[0] == 'n': negs = True
            if dead: out.append(None); continue
            # run entries: the run's own positions are within [0, L) and need not meet anything beyond the cells
            exact = all(c2[2] for j, c2 in enumerate(cells) if c2[0] == 's')
            # gap: a variable region strictly left / right of the span with a context constraint beyond it
            gap = False
            regs = {}
            for j, cj in enumerate(cells):
                rs = cj[3] if cj[0] == 's' else (cj[2] if cj[0] == 'i' else frozenset())
                for r in rs: regs.setdefault(r, []).append(j)
            for r, js in regs.items():
                left = [j for j in js if j < ip]; right = [j for j in js if j > ip + L - 1]
                if left and any(cells[j][0] in ('s', 'i') and lw < j < min(left) for j in range(len(cells))): gap = True
                if right and any(cells[j][0] == 'i' and max(right) < j < rw for j in range(len(cells))): gap = True
            # what the free offset -1.. is caused by
            cause = None
            if -1 not in {d for d in m if d < 0}:
                lw_adj = (lw >= 0 and all(cells[j][0] != 's' for j in range(lw + 1, ip)) )
                if lw >= 0 and ords[ip] - (ords[lw] if lw < len(ords) else 0) == 0 or lw_adj: cause = 'wall'
                elif negs: cause = 'neg'
                else: cause = 'nocontext'
            out.append((m, cause, gap, exact))
    return out

def byte_matcher(b):
    return lambda cells, ip: 1 if b in cells[ip][1] else 0

def run_matcher(runsets):
    """the run's cells: consecutive CONSUMED cells (zero-width items/negatives between them are skipped).
    returns the index of the run's last cell + 1 (the span end), 0 when the run does not sit here."""
    L = len(runsets)
    def f(cells, ip):
        q = 0; j = ip
        while q < L:
            if j >= len(cells): return 0
            c = cells[j]
            if c[0] in ('i', 'n'): j += 1; continue
            if c[0] != 's' or not (c[1] <= runsets[q]): return 0
            q += 1; j += 1
        return j - ip
    return f

def derive(exps, matcher, cap=16):
    """returns dict: n_align, n_dropped, lc (list of (set, exact)), empty_cause, gap, over_cap, nopos"""
    allal = alignments(exps, matcher)
    als = [a for a in allal if a is not None]
    r = {'count_enum': None}
    # the COUNT is the number enumerated before empty-meet drops: recompute without drops
    r['n'] = len(allal)
    r['n_live'] = len(als)
    if not als:
        r.update(lc=[], cause='none-possible', gap=False, exact_all=True); return r
    lc = []; cause = None
    d = 1
    while d <= 64:
        sets = []
        for m, c, g, ex in als:
            if -d not in m: sets = None; break
            sets.append(m[-d])
        if sets is None: break
        u = frozenset().union(*sets)
        exact = all(s == sets[0] for s in sets) and all(a[3] for a in als)
        lc.append((u, exact)); d += 1
    if not lc:
        causes = [c for m, c, g, ex in als if c]
        pri = 'wall' if 'wall' in causes else ('neg' if 'neg' in causes else 'nocontext')
        cause = pri
    r.update(lc=lc, cause=cause, gap=any(g for m, c, g, ex in als))
    return r

import re
def parse_run(tok):
    """'646f6e65@0', '[30-39][30-39]63@4', '424152@0/dfdfdf' -> (sets list, K)"""
    m = re.match(r'^(.*?)@(-?\d+|\w+)(?:/(\w+))?$', tok)
    if not m: return None
    body, K, mask = m.group(1), m.group(2), m.group(3)
    K = int(K) if re.match(r'-?\d+$', K) else None   # 'unbounded'/'none': no static K
    sets = []; i = 0
    while i < len(body):
        if body[i] == '[':
            mm = re.match(r'\[((?:[0-9a-f]{2}(?:-[0-9a-f]{2})?)+)\]', body[i:])
            st = set()
            for lo, hi in re.findall(r'([0-9a-f]{2})(?:-([0-9a-f]{2}))?', mm.group(1)):
                st |= set(range(int(lo, 16), int(hi or lo, 16) + 1))
            sets.append(frozenset(st)); i += mm.end()
        else:
            sets.append(frozenset({int(body[i:i + 2], 16)})); i += 2
    if mask:
        ms = [int(mask[j:j + 2], 16) for j in range(0, len(mask), 2)]
        sets = [frozenset(b for b in range(256) if any((b & ms[q]) == (v & ms[q]) for v in sets[q])) for q in range(len(sets))]
    return sets, K

