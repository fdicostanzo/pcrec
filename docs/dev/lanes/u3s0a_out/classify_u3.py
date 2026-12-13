#!/usr/bin/env python3
"""classify_u3.py -- blinded (D27) text classifier predicting the movers of the
lookaround-default flip ([CHECKERS] U3).  Run:  python3 -I classify_u3.py [outdir]

Reads (inside the cell only): ../u3s0a_inputs/{tuples,axes,witnesses,island}.tsv.
Writes: predictions.tsv, counts.txt, survivors.txt, axes_counts.txt, ambig.txt into outdir
(default: the directory of this script).

Predicts from PATTERN TEXT + FLAGS + the spec (tuning.md 2.32 rows/paragraphs, 2.57, limits.md
3.3.4a, match_api.md 6.3.3, cli.md 1.9, pattern_language.md, checkers_d27_extract.md).  The
bundle's TODAY columns (rx_engine, rx_engine_sel, refusal_text) are used only as the "before"
side of a diff, never as a predictor of the "after" side except where a rule says "unchanged".
It never runs the compiler.
"""
import csv, os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, '..', 'u3s0a_inputs')
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE

CELLS_BUDGET = 16384          # limits.md 3.3.4a para 1
INF = 10 ** 9

# ----------------------------------------------------------------------------
# decoding of the bundle's pattern escaping (emit_sweep decode_escape)
# ----------------------------------------------------------------------------

def decode_escape(s):
    out = bytearray()
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == '\\' and i + 1 < n:
            d = s[i + 1]
            if d == '\\':
                out.append(92); i += 2
            elif d == 't':
                out.append(9); i += 2
            elif d == 'n':
                out.append(10); i += 2
            elif d == 'r':
                out.append(13); i += 2
            elif d == 'x' and i + 3 < n + 0 and re.match(r'[0-9a-fA-F]{2}', s[i + 2:i + 4]):
                out.append(int(s[i + 2:i + 4], 16)); i += 4
            else:
                out.append(92); i += 1
        else:
            out.extend(c.encode('latin-1', 'replace') if ord(c) < 256 else c.encode('utf-8'))
            i += 1
    return bytes(out)

# ----------------------------------------------------------------------------
# AST.  Every node is a dict: k (kind), pos (pattern offset), and kind fields.
#  length is carried as lo/hi in CHARACTERS (hi INF = unbounded), 'asc' = every member is one byte
#  of the encoding (row 1's "one byte" test), 'minb' = shortest match in bytes.
# ----------------------------------------------------------------------------


def mk(k, pos, **kw):
    d = dict(k=k, pos=pos, lo=0, hi=0, asc=True, minb=0)
    d.update(kw)
    return d


class Bail(Exception):
    pass


class Parser:
    def __init__(self, text, utf8, ucp, init_i=False):
        self.s = text
        self.i = 0
        self.utf8 = utf8
        self.ucp = ucp
        self.ngroups = 0
        self.flags = dict(i=init_i, s=False, m=False, x=False, n=False, aW=False, aD=False, aS=False, aP=False)
        self.start_i = 0
        self.notes = set()      # ambiguity notes
        self.ucp_word_boundaries = []   # (pos, aW_restricted)

    # -- utils
    def peek(self, k=0):
        j = self.i + k
        return self.s[j] if j < len(self.s) else ''

    def startswith(self, t):
        return self.s.startswith(t, self.i)

    def eof(self):
        return self.i >= len(self.s)

    # -- top
    def parse(self):
        node = self.alt(top=True)
        if not self.eof():
            raise Bail('unmatched )')
        return node

    def alt(self, top=False):
        saved = dict(self.flags)
        branches = [self.seq()]
        while self.peek() == '|':
            self.i += 1
            branches.append(self.seq())
        if not top:
            pass
        self.flags_after = dict(self.flags)
        if len(branches) == 1:
            return branches[0]
        return self.mk_alt(branches)

    def mk_alt(self, bs):
        lo = min(b['lo'] for b in bs)
        hi = max(b['hi'] for b in bs)
        return mk('alt', bs[0]['pos'], kids=bs, lo=lo, hi=hi, asc=all(b['asc'] for b in bs),
                  minb=min(b['minb'] for b in bs))

    def mk_seq(self, items, pos):
        if len(items) == 1:
            return items[0]
        lo = sum(b['lo'] for b in items)
        hi = INF if any(b['hi'] >= INF for b in items) else sum(b['hi'] for b in items)
        return mk('seq', pos, kids=items, lo=lo, hi=hi, asc=all(b['asc'] for b in items),
                  minb=sum(b['minb'] for b in items))

    def skip_x(self):
        if not self.flags['x']:
            return
        while not self.eof():
            c = self.peek()
            if c in ' \t\n\r\x0b\x0c':
                self.i += 1
            elif c == '#':
                j = self.s.find('\n', self.i)
                self.i = len(self.s) if j < 0 else j + 1
            else:
                break

    def seq(self):
        items = []
        pos0 = self.i
        while True:
            self.skip_x()
            if self.eof() or self.peek() in '|)':
                break
            it = self.item()
            if it is None:
                continue
            it = self.quant(it)
            items.append(it)
        if not items:
            return mk('empty', pos0)
        return self.mk_seq(items, pos0)

    # -- quantifier
    def quant(self, it):
        while True:
            self.skip_x()
            c = self.peek()
            lo = hi = None
            j = self.i
            if c == '*':
                lo, hi = 0, INF; self.i += 1
            elif c == '+':
                lo, hi = 1, INF; self.i += 1
            elif c == '?':
                lo, hi = 0, 1; self.i += 1
            elif c == '{':
                m = re.match(r'\{(\d*)(?:(,)(\d*))?\}', self.s[self.i:])
                if m and (m.group(1) or (m.group(2) and m.group(3))):
                    a = int(m.group(1)) if m.group(1) else 0
                    if m.group(2):
                        b = int(m.group(3)) if m.group(3) else INF
                    else:
                        b = a
                    lo, hi = a, b
                    self.i += m.end()
                else:
                    return it
            else:
                return it
            mode = 'g'
            if self.peek() == '?':
                mode = 'l'; self.i += 1
            elif self.peek() == '+':
                mode = 'p'; self.i += 1
            return self.mk_rep(it, lo, hi, mode, j)

    def mk_rep(self, it, lo, hi, mode, pos):
        if it['k'] in ('empty',):
            pass
        ilo, ihi = it['lo'], it['hi']
        nlo = ilo * lo
        if hi >= INF:
            nhi = INF if ihi > 0 else 0
        else:
            nhi = ihi * hi if ihi < INF else INF
        return mk('rep', it['pos'], kid=it, rmin=lo, rmax=hi, mode=mode, lo=nlo, hi=nhi,
                  asc=it['asc'], minb=it['minb'] * lo, qpos=pos)

    # -- atoms
    def lit(self, ch, pos):
        o = ord(ch)
        asc = True
        if self.utf8:
            asc = o < 128
            if self.flags['i'] and ch in 'kKsS':
                asc = False  # K (U+212A) / long s (U+017F) fold into these
        mb = 1
        if self.utf8 and o >= 128:
            mb = 2 if o < 0x800 else (3 if o < 0x10000 else 4)
        return mk('lit', pos, lo=1, hi=1, asc=asc, minb=mb)

    def setnode(self, pos, asc):
        return mk('set', pos, lo=1, hi=1, asc=(asc if self.utf8 else True), minb=1)

    def ucp_on(self, fam):
        return self.ucp and not self.flags['a' + fam]

    def item(self):
        c = self.peek()
        pos = self.i
        if c == '(':
            return self.group()
        if c == '[':
            return self.char_class()
        if c == '\\':
            return self.escape()
        if c == '.':
            self.i += 1
            return self.setnode(pos, False)
        if c == '^':
            self.i += 1
            return mk('assert', pos, a='^')
        if c == '$':
            # ${name} variable (pcrec var module)?
            if self.peek(1) == '{':
                j = self.s.find('}', self.i)
                if j > 0:
                    self.i = j + 1
                    return mk('var', pos)
            self.i += 1
            return mk('assert', pos, a='$')
        if c in '*+?':
            raise Bail('quantifier does not follow')
        if c == '{':
            self.i += 1
            return self.lit('{', pos)
        self.i += 1
        return self.lit(c, pos)

    # -- escapes
    def escape(self):
        pos = self.i
        self.i += 1
        if self.eof():
            raise Bail('trailing backslash')
        c = self.peek()
        self.i += 1
        if c == 'Q':
            j = self.s.find('\\E', self.i)
            lit = self.s[self.i:] if j < 0 else self.s[self.i:j]
            self.i = len(self.s) if j < 0 else j + 2
            items = [self.lit(ch, pos) for ch in lit]
            if not items:
                return None
            return self.mk_seq(items, pos)
        if c == 'E':
            return None
        if c in 'dDsSwWhHvV':
            if c in 'DSWHV':
                return self.setnode(pos, False)
            if c in 'hv':
                return self.setnode(pos, False)
            fam = {'d': 'D', 's': 'S', 'w': 'W'}[c]
            return self.setnode(pos, not self.ucp_on(fam))
        if c in 'pP':
            self.prop()
            return self.setnode(pos, False)
        if c in 'bB':
            self.ucp_word_boundaries.append((pos, not self.ucp_on('W')))
            return mk('assert', pos, a='\\' + c)
        if c in 'AzZG':
            return mk('assert', pos, a='\\' + c)
        if c == 'K':
            return mk('keep', pos)
        if c in 'RXC':
            self.notes.add('\\' + c)
            return mk('set', pos, lo=1, hi=(2 if c == 'R' else INF), asc=False, minb=1, special='\\' + c)
        if c == 'N':
            if self.peek() == '{':
                m = re.match(r'\{U\+([0-9A-Fa-f]+)\}', self.s[self.i:])
                if m:
                    self.i += m.end()
                    return self.lit(chr(int(m.group(1), 16)), pos)
            return self.setnode(pos, False)
        if c in '123456789':
            m = re.match(r'\d*', self.s[self.i:])
            num = int(c + m.group(0))
            self.i += m.end()
            return mk('backref', pos)
        if c == '0':
            m = re.match(r'[0-7]{0,2}', self.s[self.i:])
            self.i += m.end()
            return self.lit(chr(int('0' + m.group(0), 8)), pos)
        if c == 'g':
            m = re.match(r'\{[^}]*\}|<[^>]*>|\'[^\']*\'|[+-]?\d+', self.s[self.i:])
            if not m:
                raise Bail('bad \\g')
            t = m.group(0)
            self.i += m.end()
            if t[0] in "<'":
                return mk('call', pos)
            return mk('backref', pos)
        if c == 'k':
            m = re.match(r'\{[^}]*\}|<[^>]*>|\'[^\']*\'', self.s[self.i:])
            if not m:
                raise Bail('bad \\k')
            self.i += m.end()
            return mk('backref', pos)
        if c == 'x':
            if self.peek() == '{':
                m = re.match(r'\{\s*([0-9A-Fa-f]+)\s*\}', self.s[self.i:])
                if not m:
                    raise Bail('bad \\x{')
                self.i += m.end()
                return self.lit(chr(int(m.group(1), 16)), pos)
            m = re.match(r'[0-9A-Fa-f]{0,2}', self.s[self.i:])
            self.i += m.end()
            return self.lit(chr(int(m.group(0) or '0', 16)), pos)
        if c == 'o':
            m = re.match(r'\{([0-7]+)\}', self.s[self.i:])
            if not m:
                raise Bail('bad \\o')
            self.i += m.end()
            return self.lit(chr(int(m.group(1), 8)), pos)
        if c == 'c':
            ch = self.peek()
            self.i += 1
            return self.lit(chr(ord(ch.upper()) ^ 64), pos)
        mp = {'n': '\n', 'r': '\r', 't': '\t', 'f': '\f', 'e': '\x1b', 'a': '\x07'}
        if c in mp:
            return self.lit(mp[c], pos)
        return self.lit(c, pos)

    def prop(self):
        if self.peek() == '{':
            j = self.s.find('}', self.i)
            if j < 0:
                raise Bail('bad \\p')
            self.i = j + 1
        else:
            self.i += 1

    # -- classes: a class is a set of code points tracked as intervals plus a 'big' flag
    #    ("contains non-ASCII members we do not enumerate": \W, \p{..}, UCP sets, ...).
    def class_escape_char(self):
        """self.i just after the backslash.  Returns a code point (char escape) or a tuple
        ('set', intervals, big) for a set escape, or None for \\E / ignorable."""
        c = self.peek()
        self.i += 1
        if c in 'dsw':
            fam = {'d': 'D', 's': 'S', 'w': 'W'}[c]
            if self.ucp_on(fam):
                return ('set', [(48, 57), (65, 90), (97, 122)], True) if self.utf8 else ('set', [(0, 255)], False)
            base = {'d': [(48, 57)], 's': [(9, 13), (32, 32)],
                    'w': [(48, 57), (65, 90), (95, 95), (97, 122)]}[c]
            return ('set', base, False)
        if c in 'DSWhHvVNRX':
            return ('set', [], self.utf8)
        if c in 'pP':
            self.prop()
            return ('set', [], self.utf8)
        if c == 'x':
            if self.peek() == '{':
                m = re.match(r'\{\s*([0-9A-Fa-f]+)\s*\}', self.s[self.i:])
                if not m:
                    raise Bail('bad \\x{')
                self.i += m.end()
                return int(m.group(1), 16)
            m = re.match(r'[0-9A-Fa-f]{0,2}', self.s[self.i:])
            self.i += m.end()
            return int(m.group(0) or '0', 16)
        if c == 'o':
            m = re.match(r'\{([0-7]+)\}', self.s[self.i:])
            if not m:
                raise Bail('bad \\o')
            self.i += m.end()
            return int(m.group(1), 8)
        if c == 'c':
            ch = self.peek(); self.i += 1
            return ord(ch.upper()) ^ 64
        if c in '01234567':
            m = re.match(r'[0-7]{0,2}', self.s[self.i:])
            self.i += m.end()
            return int(c + m.group(0), 8)
        if c in '89':
            return ord(c)
        if c == 'E':
            return None
        if c == 'Q':
            raise Bail('Q-in-class')
        mp = {'n': 10, 'r': 13, 't': 9, 'f': 12, 'e': 27, 'a': 7, 'b': 8}
        return mp.get(c, ord(c))

    def char_class(self):
        pos = self.i
        self.i += 1
        neg = False
        if self.peek() == '^':
            neg = True; self.i += 1
        ivs = []
        big = False
        first = True
        fold = self.flags['i']
        while True:
            if self.eof():
                raise Bail('missing ]')
            if self.flags['x'] and self.flags.get('xx') and self.peek() in ' \t':
                self.i += 1
                continue
            c = self.peek()
            if c == ']' and not first:
                self.i += 1
                break
            first = False
            if c == '[' and self.peek(1) in ':.=':
                m = re.match(r'\[:\^?([a-z]+):\]', self.s[self.i:])
                if m:
                    self.i += m.end()
                    if self.ucp and not self.flags['aP']:
                        big = big or self.utf8
                    else:
                        ivs.append((0, 127))   # ASCII-ish superset; only the ASCII/non-ASCII question matters
                    continue
                m = re.match(r'\[[:.=][^\]]*[:.=]\]', self.s[self.i:])
                if m:
                    self.i += m.end()
                    continue
            lo = None
            if c == '\\':
                self.i += 1
                if self.eof():
                    raise Bail('trailing backslash')
                if self.peek() == 'Q':
                    self.i += 1
                    j = self.s.find('\\E', self.i)
                    lit = self.s[self.i:] if j < 0 else self.s[self.i:j]
                    self.i = len(self.s) if j < 0 else j + 2
                    for ch in lit:
                        ivs.append((ord(ch), ord(ch)))
                    continue
                r = self.class_escape_char()
                if r is None:
                    continue
                if isinstance(r, tuple):
                    ivs.extend(r[1]); big = big or r[2]
                    continue
                lo = r
            else:
                self.i += 1
                lo = ord(c)
            hi = lo
            if self.peek() == '-' and self.peek(1) not in (']', ''):
                save = self.i
                self.i += 1
                if self.peek() == '\\':
                    self.i += 1
                    r = self.class_escape_char()
                    if isinstance(r, tuple) or r is None:
                        # "a-\d": the hyphen is literal
                        ivs.append((lo, lo)); ivs.append((45, 45))
                        if isinstance(r, tuple):
                            ivs.extend(r[1]); big = big or r[2]
                        continue
                    hi = r
                else:
                    hi = ord(self.peek()); self.i += 1
                if hi < lo:
                    raise Bail('range out of order')
            ivs.append((lo, hi))
        # fold: ASCII letters and the two non-ASCII folds
        if fold and self.utf8:
            for (a, b) in list(ivs):
                for L in (ord('k'), ord('K'), ord('s'), ord('S')):
                    if a <= L <= b:
                        big = True
        nonasc = big or any(b >= 128 for a, b in ivs)
        if neg:
            if big:
                nonasc = True
            else:
                # complement within the universe: it contains non-ASCII unless the set covers 128..max
                top = 0x10FFFF if self.utf8 else 255
                cover = sorted((a, b) for a, b in ivs if b >= 128)
                cur = 128
                for a, b in cover:
                    if a > cur:
                        break
                    cur = max(cur, b + 1)
                nonasc = cur <= top
        return self.setnode(pos, not nonasc)

    # -- groups
    LOOK_ALPHA = {
        'pla': ('a', False, False), 'positive_lookahead': ('a', False, False),
        'nla': ('a', True, False), 'negative_lookahead': ('a', True, False),
        'plb': ('b', False, False), 'positive_lookbehind': ('b', False, False),
        'nlb': ('b', True, False), 'negative_lookbehind': ('b', True, False),
        'napla': ('a', False, True), 'non_atomic_positive_lookahead': ('a', False, True),
        'naplb': ('b', False, True), 'non_atomic_positive_lookbehind': ('b', False, True),
    }

    def body(self, closing=True):
        n = self.alt()
        if self.peek() != ')':
            raise Bail('missing )')
        self.i += 1
        return n

    def scoped(self, fn):
        saved = dict(self.flags)
        try:
            return fn()
        finally:
            self.flags = saved

    def look(self, pos, dirn, neg, nonatomic, spelling):
        child = self.scoped(self.body)
        return mk('look', pos, dir=dirn, neg=neg, na=nonatomic, spelling=spelling, kid=child,
                  lo=0, hi=0, asc=True, minb=0)

    def group(self):
        pos = self.i
        s = self.s
        if s.startswith('(*', self.i):
            m = re.match(r'\(\*([A-Za-z_]+)(:)?', s[self.i:])
            if m:
                nm = m.group(1)
                if nm in self.LOOK_ALPHA and m.group(2):
                    self.i += m.end()
                    d, neg, na = self.LOOK_ALPHA[nm]
                    return self.look(pos, d, neg, na, 'alpha')
                if nm in ('atomic',) and m.group(2):
                    self.i += m.end()
                    ch = self.scoped(self.body)
                    return self.wrap('atomic', pos, ch)
                if nm in ('sr', 'script_run', 'asr', 'atomic_script_run') and m.group(2):
                    self.i += m.end()
                    ch = self.scoped(self.body)
                    return self.wrap('scriptrun', pos, ch)
                if nm in ('nla', 'nlb') or nm.startswith('na'):
                    raise Bail('alpha_assertion not recognized')
                j = s.find(')', self.i)
                if j < 0:
                    raise Bail('missing )')
                self.i = j + 1
                if nm in ('ACCEPT', 'COMMIT', 'PRUNE', 'SKIP', 'THEN', 'MARK', 'F', 'FAIL'):
                    return mk('verb', pos, nm=nm)
                if nm in ('UCP', 'UTF', 'UTF8'):
                    raise Bail('option not at start')
                return mk('verb', pos, nm=nm)
            j = s.find(')', self.i)
            if j < 0:
                raise Bail('missing )')
            self.i = j + 1
            return mk('verb', pos, nm='?')
        # (? ...
        if not s.startswith('(?', self.i):
            self.i += 1
            if self.flags['n']:
                ch = self.scoped(self.body)
                return self.wrap('ncap', pos, ch)
            self.ngroups += 1
            ch = self.scoped(self.body)
            return self.wrap('cap', pos, ch)
        t = s[self.i + 2:self.i + 4]
        r = s[self.i + 2:]
        if r.startswith('#'):
            j = s.find(')', self.i)
            if j < 0:
                raise Bail('missing )')
            self.i = j + 1
            return None
        if r.startswith(':'):
            self.i += 3
            ch = self.scoped(self.body)
            return self.wrap('ncap', pos, ch)
        if r.startswith('|'):
            self.i += 3
            ch = self.scoped(self.body)
            return self.wrap('branchreset', pos, ch)
        if r.startswith('>'):
            self.i += 3
            ch = self.scoped(self.body)
            return self.wrap('atomic', pos, ch)
        if r.startswith('='):
            self.i += 3
            return self.look(pos, 'a', False, False, 'sym')
        if r.startswith('!'):
            self.i += 3
            return self.look(pos, 'a', True, False, 'sym')
        if r.startswith('<='):
            self.i += 4
            return self.look(pos, 'b', False, False, 'sym')
        if r.startswith('<!'):
            self.i += 4
            return self.look(pos, 'b', True, False, 'sym')
        if r.startswith('*'):
            self.i += 3
            return self.look(pos, 'a', False, True, 'nasym')
        if r.startswith('<*'):
            self.i += 4
            return self.look(pos, 'b', False, True, 'nasym')
        if r.startswith('[') or r.startswith('(?['):
            raise Bail('extclass')
        m = re.match(r"(?:<[^\W\d]\w*>|'[^\W\d]\w*'|P<[^\W\d]\w*>)", r)
        if m:
            self.i += 2 + m.end()
            self.ngroups += 1
            ch = self.scoped(self.body)
            return self.wrap('cap', pos, ch)
        m = re.match(r"P=[^\W\d]\w*\)|P>[^\W\d]\w*\)|R\)|&[^\W\d]\w*\)|[+-]?\d+\)", r)
        if m:
            self.i += 2 + m.end()
            if r.startswith('P='):
                return mk('backref', pos)
            return mk('call', pos)
        if r.startswith('C'):
            m = re.match(r'C(?:\d+|`[^`]*`|"[^"]*"|\'[^\']*\'|[^)]*)\)', r)
            if not m:
                raise Bail('bad callout')
            self.i += 2 + m.end()
            return mk('callout', pos)
        if r.startswith('('):
            # conditional
            m = re.match(r"\((?:\d+|[+-]\d+|<[^>]*>|'[^']*'|R\d*|R&\w+|DEFINE|[^\W\d]\w*)\)", r)
            if m:
                self.i += 2 + m.end()
                ch = self.scoped(self.body_alt_keep)
                return self.wrap('cond', pos, ch)
            # condition is an assertion: (?(?=...)yes|no)
            self.i += 2
            cond = self.group()
            ch = self.scoped(self.body_alt_keep)
            nd = self.wrap('cond', pos, ch)
            nd['condlook'] = cond
            return nd
        # inline flags
        m = re.match(r'(\^?)([A-Za-z]*)(?:-([A-Za-z]*))?([:)])', r)
        if m:
            self.i += 2 + m.end()
            on, off, endc = m.group(2), m.group(3) or '', m.group(4)
            if m.group(1):
                for k in ('i', 's', 'm', 'x', 'n'):
                    self.flags[k] = False
            def apply():
                f = self.flags
                j = 0
                while j < len(on):
                    ch = on[j]
                    if ch == 'a':
                        nxt = on[j + 1] if j + 1 < len(on) else ''
                        if nxt in ('D', 'S', 'W', 'P', 'T'):
                            if nxt in f:
                                f['a' + nxt] = True
                            else:
                                f['a' + nxt] = True
                            j += 2
                            continue
                        for q in 'DSWPT':
                            f['a' + q] = True
                        j += 1
                        continue
                    if ch in 'imsxn':
                        f[ch] = True
                    j += 1
                j = 0
                while j < len(off):
                    ch = off[j]
                    if ch == 'a':
                        nxt = off[j + 1] if j + 1 < len(off) else ''
                        if nxt in 'DSWPT' and nxt:
                            f['a' + nxt] = False
                            j += 2
                            continue
                        for q in 'DSWPT':
                            f['a' + q] = False
                        j += 1
                        continue
                    if ch in 'imsxn':
                        f[ch] = False
                    j += 1
            if endc == ')':
                apply()
                return None
            saved = dict(self.flags)
            apply()
            ch = self.body()
            self.flags = saved
            return self.wrap('ncap', pos, ch)
        raise Bail('unrecognized after (?')

    def body_alt_keep(self):
        return self.body()

    def wrap(self, kind, pos, ch):
        return mk(kind, pos, kid=ch, lo=ch['lo'], hi=ch['hi'], asc=ch['asc'], minb=ch['minb'])


# ----------------------------------------------------------------------------
# analysis
# ----------------------------------------------------------------------------

def walk(n, f, inlook=False):
    f(n, inlook)
    for key in ('kids',):
        for c in n.get(key, ()):
            walk(c, f, inlook)
    if 'kid' in n:
        walk(n['kid'], f, inlook or n['k'] == 'look')
    if 'condlook' in n:
        walk(n['condlook'], f, inlook)


def body_flaws(body):
    """reasons the body is NOT admitted by tuning.md 2.32 row 2's applies cell."""
    flaws = set()

    def f(n, _):
        k = n['k']
        if k == 'cap': flaws.add('capture')
        elif k == 'look': flaws.add('nested-look')
        elif k == 'assert': flaws.add('assertion')
        elif k in ('atomic', 'scriptrun'): flaws.add('atomic')
        elif k == 'rep':
            if n['mode'] == 'p': flaws.add('possessive')
            if n['rmax'] >= INF: flaws.add('unbounded')
        elif k == 'backref': flaws.add('backref')
        elif k == 'call': flaws.add('call')
        elif k == 'callout': flaws.add('callout')
        elif k == 'var': flaws.add('var')
        elif k == 'keep': flaws.add('keep')
        elif k == 'cond': flaws.add('cond')
        elif k == 'branchreset': flaws.add('branchreset')
        elif k == 'verb':
            flaws.add('verb-fail' if n.get('nm') in ('F', 'FAIL') else 'cut')
        elif k == 'set' and n.get('special'):
            flaws.add('amb-' + n['special'])
    walk(body, f)
    return flaws


def is_single(n):
    """the body's AST is a set of single characters (lit/set, groups/alternations/{1} of them);
    a {0} section or a longer sequence is not."""
    k = n['k']
    if k in ('lit', 'set'):
        return not n.get('special')
    if k == 'ncap':
        return is_single(n['kid'])
    if k == 'alt':
        return all(is_single(c) for c in n['kids'])
    if k == 'rep':
        return n['rmin'] == 1 and n['rmax'] == 1 and is_single(n['kid'])
    return False


def classify_look(n):
    """returns (cls, flaws): cls in row1 | row2 | bad | amb"""
    body = n['kid']
    fl = body_flaws(body)
    amb = {x for x in fl if x.startswith('amb-') or x == 'verb-fail'}
    hard = fl - amb
    if hard:
        return 'bad', fl
    if amb:
        return 'amb', fl
    # one-character-set language, every member one byte?  (row 1)
    if is_single(body) and body['asc']:
        return 'row1', fl
    return 'row2', fl


def other_causes(root):
    """DFA-excluding/VM-needing constructs outside any HOSTED/row1 lookaround body, in offset order."""
    causes = []

    def rec(n, in_prod):
        k = n['k']
        if k == 'look':
            cls, fl = classify_look(n)
            if cls == 'bad' or cls == 'amb':
                causes.append((n['pos'], 'look-inadmissible' if cls == 'bad' else 'look-amb'))
                # anything inside an inadmissible body is VM anyway; but record captures there too
                walk(n['kid'], lambda m, il: causes.append((m['pos'], 'cap-in-look')) if m['k'] == 'cap' else None)
            return
        if k == 'cap':
            causes.append((n['pos'], 'capture'))
        elif k == 'backref':
            causes.append((n['pos'], 'backref'))
        elif k == 'call':
            causes.append((n['pos'], 'call'))
        elif k in ('atomic', 'scriptrun'):
            causes.append((n['pos'], 'atomic'))
        elif k == 'rep' and n['mode'] == 'p':
            causes.append((n['pos'], 'possessive'))
        elif k == 'keep':
            causes.append((n['pos'], 'keep'))
        elif k == 'callout':
            causes.append((n['pos'], 'callout'))
        elif k == 'var':
            causes.append((n['pos'], 'var'))
        elif k == 'cond':
            causes.append((n['pos'], 'cond'))
        elif k == 'branchreset':
            causes.append((n['pos'], 'branchreset'))
        elif k == 'verb':
            causes.append((n['pos'], 'verb'))
        for key in ('kids',):
            for c in n.get(key, ()):
                rec(c, in_prod)
        if 'kid' in n:
            rec(n['kid'], in_prod)
        if 'condlook' in n:
            rec(n['condlook'], in_prod)
    rec(root, False)
    return sorted(causes)


def find_looks(root):
    out = []

    def f(n, inlook):
        if n['k'] == 'look' and not inlook:
            out.append(n)
    walk(root, f)
    return out


def leading_anchor(n):
    """True / 'amb' / False : a start anchor ^ \\A \\G outside lookaround bodies.
    True when it is the first item of some branch; 'amb' when it occurs elsewhere."""
    found = {'lead': False, 'other': False}

    def first_is_anchor(n):
        k = n['k']
        if k == 'assert':
            return n['a'] in ('^', '\\A', '\\G')
        if k == 'seq':
            for c in n['kids']:
                if c['k'] in ('empty',):
                    continue
                return first_is_anchor(c)
            return False
        if k == 'alt':
            return any(first_is_anchor(c) for c in n['kids'])
        if k in ('cap', 'ncap', 'atomic', 'branchreset', 'cond'):
            return first_is_anchor(n['kid'])
        if k == 'rep' and n['rmin'] >= 1:
            return first_is_anchor(n['kid'])
        return False

    def rec(n, lead_pos):
        k = n['k']
        if k == 'look':
            return
        if k == 'assert' and n['a'] in ('^', '\\A', '\\G'):
            found['other'] = True
        for c in n.get('kids', ()):
            rec(c, lead_pos)
        if 'kid' in n:
            rec(n['kid'], lead_pos)
    rec(n, None)
    # the "(?m)^" form is the same node
    if not found['other']:
        return False
    # lead if a branch of the whole pattern (or its first-item chain) starts with the anchor
    def any_branch_lead(n):
        k = n['k']
        if k == 'alt':
            return any(first_is_anchor(c) for c in n['kids'])
        return first_is_anchor(n)
    if any_branch_lead(n):
        return True
    return 'amb'


def count_assert_ucpb(root):
    return None


def strip_prefix(b, utf8, ucp):
    """leading (*...) options"""
    s = b
    while True:
        m = re.match(rb'\(\*(UTF8|UTF|UCP|NO_[A-Z_]+|LIMIT_[A-Z_]+=\d+|CRLF|CR|LF|ANYCRLF|ANY|NUL|BSR_ANYCRLF|BSR_UNICODE|NOTEMPTY_ATSTART|NOTEMPTY)\)', s)
        if not m:
            break
        w = m.group(1)
        if w in (b'UTF', b'UTF8'):
            utf8 = True
        if w == b'UCP':
            ucp = True
        s = s[m.end():]
    return s, utf8, ucp, len(b) - len(s)


def width_bytes_estimate(n):
    """maximum match length in bytes of a (bounded) body, rough: chars * (4 if non-asc utf8 else 1)"""
    return n['hi']


def est_cells(body, utf8):
    """Rough running-cells estimate for one hosted lookaround body: states ~ max length + 1,
    classes ~ (distinct atoms + 1), times the machines the compile interns (lookaround machine,
    priming table, forward, reverse) = 4.  A heuristic; only flags the extremes."""
    atoms = set()

    def f(n, _):
        if n['k'] in ('lit', 'set'):
            atoms.add((n['k'], n['pos']))
    walk(body, f)
    states = (body['hi'] if body['hi'] < INF else body['lo']) + 1
    classes = min(len(atoms), 6) + 1
    return states * classes * 4


def analyse(patbytes, base, init_i=False, ucp0=False):
    """parse one pattern for one base -> info dict"""
    utf8 = (base == 'utf8')
    s, utf8e, ucp, plen = strip_prefix(patbytes, utf8, ucp0)
    info = dict(ok=True, utf8=utf8e, ucp=ucp)
    try:
        text = s.decode('utf-8') if utf8e else s.decode('latin-1')
    except UnicodeDecodeError:
        info['ok'] = False; info['why'] = 'bad-utf8'
        return info
    p = Parser(text, utf8e, ucp, init_i)
    try:
        root = p.parse()
    except Bail as e:
        info['ok'] = False; info['why'] = 'parse:' + str(e)
        return info
    except (IndexError, ValueError, OverflowError, RecursionError) as e:
        info['ok'] = False; info['why'] = 'parse-exc:' + type(e).__name__
        return info
    info['root'] = root
    info['ngroups'] = p.ngroups
    info['looks'] = find_looks(root)
    info['lookcls'] = [classify_look(l) for l in info['looks']]
    info['others'] = other_causes(root)
    info['anchor'] = leading_anchor(root)
    info['ucpb'] = [pos for pos, restricted in p.ucp_word_boundaries if not restricted] if ucp and utf8e else []
    info['notes'] = p.notes
    return info


# ----------------------------------------------------------------------------
# the predictor
# ----------------------------------------------------------------------------

LOOK_TEXT = re.compile(r'^pcrec: \((\?<=|\?<!|\?=|\?!|\?<\*|\?\*|\*[a-z_]+:)')
LA_SYNTAX = re.compile(r'\(\?(<=|<!|=|!|\*|<\*)|\(\*(pla|plb|nla|nlb|napla|naplb|positive_look|negative_look|non_atomic)')


def predict(pat_esc, base, flag, today_engine, today_sel, today_text, info):
    """returns (class, detail).  See report.md for the rule behind every class."""
    arm = flag
    if arm == '-fprefilter':
        # tuning.md 2.5 para 11 + 2.32 para 2: -fprefilter removes row 2 (passes it as if denied), so
        # a forced hybrid's lookarounds are the VM's inline code: nothing in this arm moves.
        return 'P-UNCHANGED', 'prefilter keeps priority over row 2 (design expects 0 movers)'
    if not info['ok']:
        if today_engine == 'refused':
            return 'U-REFUSED-UNCHANGED', 'unparsed here, refused today (syntax/limit error): no lowering involved'
        if LA_SYNTAX.search(pat_esc):
            return 'A-UNPARSED-WITH-LOOKAROUND', info['why']
        return 'U-UNMOVED-' + today_engine.upper(), 'unparsed (no lookaround syntax)'
    looks = info['looks']
    cls = [c for c, _ in info['lookcls']]
    ctxdeny = (arm == '-fno-ctx-node')

    def is_prod(c):
        return c == 'row2' or (c == 'row1' and ctxdeny)
    prod = [l for l, c in zip(looks, cls) if is_prod(c)]
    amb = [l for l, c in zip(looks, cls) if c == 'amb']
    bad = [l for l, c in zip(looks, cls) if c == 'bad']
    allcauses = info['others']
    # causes other than lookarounds (captures outside lookaround bodies included)
    nonlook = [o for o in allcauses if o[1] not in ('look-inadmissible', 'look-amb', 'cap-in-look')]
    caps = [o for o in nonlook if o[1] == 'capture']
    nocap_other = [o for o in nonlook if o[1] != 'capture']
    naprod = [l for l in prod if l['na'] or l['spelling'] in ('alpha', 'nasym')]

    if not prod and not amb:
        if today_engine == 'refused':
            return 'U-REFUSED-UNCHANGED', ''
        return ('U-UNMOVED-' + today_engine.upper()), ('no lookaround' if not looks else 'only row-1 / inadmissible lookarounds')

    # ---------------- Unicode word set island (cli.md 1.9 para 7, tuning.md 2.32 row 2, extract P11)
    if info['ucpb'] and info['utf8'] and prod:
        if today_engine == 'refused' and ('character-stepped' in today_text or LOOK_TEXT.search(today_text)):
            if nocap_other or bad or caps:
                return 'I-ISLAND-OTHERCAUSE', 'refusal persists, text names another node; wording unknown'
            return 'I-ISLAND-P11', 'text -> "a lookaround beside a word boundary over the Unicode word set is not supported yet; restrict the word set with (?aW)"'
        if today_engine == 'refused':
            return 'U-REFUSED-UNCHANGED', 'refused for another reason'
        return 'I-ISLAND-NEWREFUSAL', 'today ' + today_engine

    # ---------------- --engine=dfa arm: decided from the AST before any automaton (cli.md 1.13 para 1)
    if arm == '--engine=dfa':
        today_nodes = [(l['pos'], 'look') for l, c in zip(looks, cls) if c != 'row1' or ctxdeny and False] \
            + [(o[0], o[1]) for o in nocap_other]
        # (inadmissible-body lookarounds and every non-row-1 lookaround exclude today)
        after_nodes = [(l['pos'], 'look') for l, c in zip(looks, cls) if c in ('bad', 'amb')] \
            + [(o[0], o[1]) for o in nocap_other]
        if today_engine == 'refused' and not LOOK_TEXT.search(today_text):
            # today's refusal does not name a lookaround (a syntax error, an earlier node, the captures
            # advice): removing product lookarounds from the excluders cannot move it
            return 'E-REFUSED-UNCHANGED', 'today text does not name a lookaround'
        if after_nodes:
            first_today = min(today_nodes)
            first_after = min(after_nodes)
            if first_today == first_after:
                return 'E-REFUSED-UNCHANGED', 'earliest excluding node is not a product lookaround'
            return 'E-TEXT-MOVES-TO-OTHER-NODE', 'refusal names the next excluding node (' + first_after[1] + ' at ' + str(first_after[0]) + ')'
        # only product lookarounds exclude today
        if caps:
            return 'E-CAPTURE-ADVICE', 'text -> "this pattern requires captures ... pass --no-captures"'
        if naprod or amb:
            return 'A-AMBIG-NONATOMIC-OR-ALPHA-SPELLING', 'dfa arm'
        if prod and any(l['dir'] == 'b' for l in prod) and info['anchor']:
            return ('S-SHAPE-A-ATTEMPT-VM' if info['anchor'] is True else 'A-AMBIG-ANCHOR-POSITION'), 'refusal text unchanged (extract P10)'
        lb = sum(l['kid']['minb'] + 1 for l in prod)
        if lb > CELLS_BUDGET:
            return 'C-DECLINE-LOWERBOUND', 'under --engine=dfa the decline ends as the deny\'s compile: refusal with today\'s text'
        if many_looks_blowup(prod):
            return 'C-DECLINE-ATTEMPT-EST', 'under --engine=dfa: refusal with today\'s text'
        if today_engine == 'refused':
            return 'E-REFUSAL-TO-ARTIFACT', 'capture-free; every excluder was a hosted lookaround; ships a forced dfa artifact'
        return 'U-UNMOVED-' + today_engine.upper(), 'already shipping under --engine=dfa'

    # ---------------- default / -fno-ctx-node arms
    if today_engine == 'refused':
        return 'U-REFUSED-UNCHANGED', ''
    if bad or nocap_other:
        what = sorted({o[1] for o in nocap_other} | ({'inadmissible-look'} if bad else set()))
        # a call/DEFINE/{0}-only pattern may be inlined to a DFA-eligible form today
        if set(what) <= {'call', 'cond'} and today_engine == 'vm':
            return 'A-AMBIG-CALL-INLINE', 'the other cause is a (non-recursive?) call/DEFINE; calls inline to the DFA in places today'
        if today_engine == 'vm' and today_sel != '"selected"':
            return 'A-AMBIG-OTHERCAUSE-STAMP', ','.join(what) + ' with today sel ' + today_sel + ': a hosted lookaround may change the hybrid prefilter stamp'
        return 'V-OTHERCAUSE-UNCHANGED', ','.join(what)
    if amb:
        return 'A-AMBIG-LOOK-BODY', ','.join(sorted({x for l in amb for x in classify_look(l)[1] if x.startswith('amb') or x == 'verb-fail'}))
    if caps:
        return 'V-CAPTURE-UNCHANGED', 'a capture group keeps the VM (a never-matching capture pattern would be dfa today and after)'
    if today_engine == 'dfa':
        return 'U-DFA-UNCHANGED', 'product lookaround but dfa today (never-match / empty machine, or folded)'
    # ---- the attempt-form exclusion: shape A (extract P10)
    if any(l['dir'] == 'b' for l in prod) and info['anchor']:
        if info['anchor'] is True:
            return 'S-SHAPE-A-ATTEMPT-VM', 'start anchor beside a product lookbehind: stays vm, stamps unchanged'
        return 'A-AMBIG-ANCHOR-POSITION', 'anchor not at the start of a branch: "routes to the attempt form" undecided'
    if naprod:
        return 'A-AMBIG-NONATOMIC-OR-ALPHA-SPELLING', ''
    # ---- the cells budget (limits.md 3.3.4a)
    lb = sum(l['kid']['minb'] + 1 for l in prod)
    if lb > CELLS_BUDGET:
        return 'C-DECLINE-LOWERBOUND', 'site A: lower bound %d > %d, stamp -> declined-lookaround-dfa' % (lb, CELLS_BUDGET)
    est = sum(est_cells(l['kid'], info['utf8']) for l in prod)
    if est > CELLS_BUDGET or many_looks_blowup(prod) or today_sel == '"overflowed-dfa"':
        return 'C-DECLINE-ATTEMPT-EST', 'running cells / state ceiling estimate (est %d)' % est
    if zero_count_big(prod):
        return 'A-AMBIG-ZEROCOUNT-HUGE', 'huge counts inside a {0} section of a hosted body'
    return 'M-VM2DFA', 'engine vm -> dfa, ENGINE_SEL -> "selected"'


def many_looks_blowup(prod):
    """a conjunction of many independent product lookarounds multiplies states (2^k); >=15 crosses 32000"""
    return len(prod) >= 15


def zero_count_big(prod):
    big = []

    def f(n, _):
        if n['k'] == 'rep' and n['rmax'] == 0:
            hi = n['kid']['hi']
            if hi >= 10000:
                big.append(n)
    for l in prod:
        walk(l['kid'], f)
    return bool(big)


# ----------------------------------------------------------------------------
# driver
# ----------------------------------------------------------------------------

def load_tsv(name):
    with open(os.path.join(IN, name), newline='', encoding='utf-8', errors='surrogateescape') as fh:
        r = csv.reader(fh, delimiter='\t', quoting=csv.QUOTE_NONE)
        hdr = next(r)
        return hdr, list(r)


def after_engine(cls, today):
    """the engine a class predicts after the flip (default-engine selection), 'ambig' when undecided"""
    if cls in ('M-VM2DFA',):
        return 'dfa'
    if cls.startswith('A-'):
        return 'ambig'
    return today


def unesc(pat):
    return decode_escape(pat)


def block_base(enc):
    return 'utf8' if enc == 'utf8' else 'byte'


def main():
    hdr, rows = load_tsv('tuples.tsv')
    cache = {}
    preds = []
    counts = collections.Counter()
    stamp_from = collections.Counter()
    for r in rows:
        pat, base, flag, eng, sel, txt = r[:6]
        key = (pat, base)
        if key not in cache:
            cache[key] = analyse(decode_escape(pat), base)
        info = cache[key]
        c, d = predict(pat, base, flag, eng, sel, txt, info)
        preds.append((pat, base, flag, eng, sel, c, d))
        counts[(flag, base, c)] += 1
        if c == 'M-VM2DFA':
            stamp_from[(flag, base, sel)] += 1
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'predictions.tsv'), 'w') as fh:
        fh.write('pattern_esc\tbase\tflags\tpredicted_class\tdetail\n')
        for pat, base, flag, eng, sel, c, d in preds:
            fh.write('%s\t%s\t%s\t%s\t%s\n' % (pat, base, flag, c, d))
    with open(os.path.join(OUT, 'counts.txt'), 'w') as fh:
        for (flag, base, c), n in sorted(counts.items()):
            fh.write('%s\t%s\t%s\t%d\n' % (flag or '(default)', base, c, n))
        fh.write('\n# M-VM2DFA by today ENGINE_SEL stamp\n')
        for (flag, base, sel), n in sorted(stamp_from.items()):
            fh.write('%s\t%s\t%s\t%d\n' % (flag or '(default)', base, sel, n))

    # ---------------- axes.tsv
    ah, arows = load_tsv('axes.tsv')
    ai = {n: i for i, n in enumerate(ah)}
    out = []
    island_blocks = []
    corp = collections.Counter()
    for r in arows:
        grp = r[ai['axis_group']]
        enc = r[ai['rxt_encoding']]
        fl = r[ai['rxt_flags']]
        base = block_base(enc)
        pat = r[ai['pattern_esc']]
        info = analyse(decode_escape(pat), base, init_i=('i' in fl), ucp0=('u' in fl))
        base_eng = r[ai['base_rx_engine']]
        ax_eng = r[ai['axis_rx_engine']]
        ax_txt = r[ai['axis_refusal']]
        flag = r[ai['axis_flag']]
        c, d = predict(pat, base, flag, ax_eng if grp == 'engine-dfa-corpus' else base_eng, '"selected"', ax_txt if grp == 'engine-dfa-corpus' else r[ai['base_refusal']], info)
        if grp == 'island-file':
            # today's axis result is the "after" side of -fno-ctx-node; classify with today's axis outcome
            c, d = predict(pat, base, '-fno-ctx-node', ax_eng, '"selected"', ax_txt, info)
            island_blocks.append((r[ai['line']], pat, ax_eng, c))
        else:
            corp[(ax_eng, c)] += 1
        out.append((grp, r[ai['file']], r[ai['line']], pat, ax_eng, c))
    with open(os.path.join(OUT, 'axes_counts.txt'), 'w') as fh:
        fh.write('# island-file blocks under -fno-ctx-node: line pattern today_axis_engine predicted_class\n')
        for x in island_blocks:
            fh.write('%s\t%s\t%s\t%s\n' % x)
        fh.write('\n# engine-dfa-corpus blocks: (today axis engine, predicted class) -> blocks\n')
        for (e, c), n in sorted(corp.items()):
            fh.write('%s\t%s\t%d\n' % (e, c, n))
        before = sum(n for (e, c), n in corp.items() if e == 'refused')
        art = sum(n for (e, c), n in corp.items() if c == 'E-REFUSAL-TO-ARTIFACT')
        amb = sum(n for (e, c), n in corp.items() if c.startswith('A-') and e == 'refused')
        fh.write('\nblocks refused today (--engine=dfa): %d\n' % before)
        fh.write('blocks predicted refusal->artifact: %d ; ambiguous refused blocks: %d\n' % (art, amb))
        fh.write('blocks predicted still refused: %d (range %d..%d with ambiguous resolved)\n' % (
            before - art - 0, before - art - amb, before - art))

    # ---------------- witnesses.tsv
    wh, wrows = load_tsv('witnesses.tsv')
    wi = {n: i for i, n in enumerate(wh)}
    per = collections.defaultdict(lambda: collections.Counter())
    surv = collections.defaultdict(list)
    for r in wrows:
        row = r[wi['sab_row']]
        enc = r[wi['rxt_encoding']]
        fl = r[wi['rxt_flags']]
        base = block_base(enc)
        pat = r[wi['pattern_esc']]
        today = r[wi['rx_engine']]
        info = analyse(decode_escape(pat), base, init_i=('i' in fl), ucp0=('u' in fl))
        c, d = predict(pat, base, '', today, '"selected"', r[wi['refusal_text']], info)
        after = after_engine(c, today)
        forced_vm = (r[wi['rxt_engine_col']] == 'vm')
        has_look = bool(info.get('looks')) if info['ok'] else bool(LA_SYNTAX.search(pat))
        per[row]['blocks'] += 1
        per[row]['today=' + today] += 1
        per[row]['after=' + after] += 1
        if forced_vm:
            per[row]['forced-vm-by-block'] += 1
        if today == 'vm' and after == 'vm':
            per[row]['SURVIVOR(vm->vm)'] += 1
            if has_look:
                per[row]['SURVIVOR-with-lookaround'] += 1
            surv[row].append((r[wi['file']], r[wi['line']], pat, c, 'lookaround' if has_look else 'no-lookaround', 'forced-vm' if forced_vm else ''))
        if today == 'vm' and after == 'ambig':
            per[row]['UNDECIDED(vm->ambig)'] += 1
            surv[row].append((r[wi['file']], r[wi['line']], pat, c, 'AMBIG', 'forced-vm' if forced_vm else ''))
        if today == 'dfa' and after == 'dfa':
            per[row]['stays-dfa'] += 1
    with open(os.path.join(OUT, 'survivors.txt'), 'w') as fh:
        for row in sorted(per):
            fh.write('## %s\n' % row)
            for k, v in sorted(per[row].items()):
                fh.write('  %s = %d\n' % (k, v))
            fh.write('  -- listing (file:line pattern class lookaround?)\n')
            seen = set()
            for f, l, p, c, lk, fv in surv[row]:
                key = (f, l)
                if key in seen:
                    continue
                seen.add(key)
                fh.write('  %s:%s\t%s\t%s\t%s\t%s\n' % (f, l, p, c, lk, fv))
    # ---------------- island.tsv
    ih, irows = load_tsv('island.tsv')
    with open(os.path.join(OUT, 'island_pred.txt'), 'w') as fh:
        for r in irows:
            leg, pat, flags, rc, eng, scan, text, note = r[:8]
            info = analyse(decode_escape(pat), 'utf8', ucp0=('--ucp' in flags))
            c, d = predict(pat, 'utf8', '', 'refused' if rc != '0' else eng, '"selected"', text, info)
            fh.write('%s\t%s\t%s\t%s\n' % (leg, pat, c, d))
    return preds, cache, counts


if __name__ == '__main__':
    import threading
    sys.setrecursionlimit(200000)
    threading.stack_size(512 * 1024 * 1024)
    t = threading.Thread(target=main)
    t.start()
    t.join()
