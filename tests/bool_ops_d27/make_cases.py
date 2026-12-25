#!/usr/bin/env python3
"""Writes cases.tsv. The expected answers come from two judges written from the
sentences of docs/spec/pattern_language.md (7.13, 4, 5, 6.2, 7.1, 7.4) and never
from build/pcrec.

Judge 1 (class Judge) enumerates the ways a pattern matches in the preference
order of 4.2 and applies 7.13's rules to each `&`.  Judge 2 runs libpcre2: the
operand that takes the text is a group followed by a callout, and the callout
rejects a stretch the filters reject (each filter asked of libpcre2 on the
stretch alone, and of python's re.fullmatch where the text means the same
there).  Where judge 2 applies the two must agree or no file is written.

Usage: make_cases.py OUT.tsv      (prints how many answers judge 2 confirmed)
"""
import ctypes
import re
import sys
import unicodedata
import warnings

warnings.simplefilter('ignore')
sys.setrecursionlimit(20000)

# ---------------------------------------------------------------- judge 1
POSIX = {'alpha': 'A-Za-z', 'digit': '0-9', 'alnum': '0-9A-Za-z', 'lower': 'a-z', 'upper': 'A-Z'}


def uword(c):
    return unicodedata.category(c)[0] in 'LN' or unicodedata.category(c) in ('Mn', 'Pc')


def aword(c):
    return c.isascii() and (c.isalnum() or c == '_')


class Parser:
    def __init__(self, pat, opts):
        w = opts.split()
        self.utf, self.ucp = 'utf8' in w, '--ucp' in w
        self.p, self.i, self.n = pat, 0, len(pat)
        self.fl = {'i'} if '-i' in w else set()
        if pat.startswith('(*UCP)'):
            self.ucp, self.i = True, 6
        self.ops = 'bool-ops' in opts
        self.ands = []              # (start, end, operand that takes the text, the filters)

    def parse(self):
        node = self.alt()
        assert self.i == self.n, (self.p, self.i)
        return node

    def alt(self):
        saved = set(self.fl)
        br = [self.branch()]
        while self.i < self.n and self.p[self.i] == '|':
            self.i += 1
            br.append(self.branch())
        self.fl = saved
        return br[0] if len(br) == 1 else ('alt', br)

    def branch(self):
        start, ops = self.i, []
        while True:
            neg = self.ops and self.i < self.n and self.p[self.i] == '~'
            if neg:
                self.i += 1
            a = self.i
            items = self.seq()
            ops.append((neg, items, (a, self.i)))
            if self.ops and self.i < self.n and self.p[self.i] == '&':
                self.i += 1
                continue
            break
        if len(ops) == 1 and not ops[0][0]:
            return ops[0][1]
        k = next((j for j, o in enumerate(ops) if not o[0]), None)
        if k is None:           # `A&(?:~B&~C)`: only complements, any text that passes them
            self.ands.append((start, self.i, ops[0], ops[1:]))
            anything = ('rep', ('ch', lambda c: True), 0, None, True)
            return ('and', anything, [(o[0], o[1]) for o in ops])
        rest = [o for j, o in enumerate(ops) if j != k]
        self.ands.append((start, self.i, ops[k], rest))
        return ('and', ops[k][1], [(o[0], o[1]) for o in rest])

    SETTING = re.compile(r'\(\?(\^?)([imsxU]*)(?:-([imsxU]*))?\)')

    def seq(self):
        out = []
        while self.i < self.n:
            c = self.p[self.i]
            if c in '|)' or (self.ops and c == '&'):
                break
            if 'x' in self.fl and c in ' \t\n\r\f\v':
                self.i += 1
                continue
            if 'x' in self.fl and c == '#':
                j = self.p.find('\n', self.i)
                self.i = self.n if j < 0 else j + 1
                continue
            assert not (self.ops and c == '~'), 'misplaced ~ in ' + self.p
            m = self.SETTING.match(self.p, self.i)
            if m:
                if m[1]:
                    self.fl -= set('imsxU')
                self.fl = (self.fl | set(m[2])) - set(m[3] or '')
                self.i = m.end()
                continue
            if self.p.startswith('\\Q', self.i):
                e = self.p.index('\\E', self.i)
                out += [self.lit(ch) for ch in self.p[self.i + 2:e]]
                self.i = e + 2
                continue
            a = self.atom()
            out.append(self.quant(a))
        return ('cat', out)

    QUANT = re.compile(r'(?:([*+?])|\{(\d*)(,?)(\d*)\})([?+]?)')

    def quant(self, a):
        m = self.QUANT.match(self.p, self.i)
        if not m or (not m[1] and not m[2] and not m[4]):
            return a
        self.i = m.end()
        if m[1]:
            lo, hi = {'*': (0, None), '+': (1, None), '?': (0, 1)}[m[1]]
        else:
            lo = int(m[2] or 0)
            hi = lo if not m[3] else (int(m[4]) if m[4] else None)
        if m[5] == '+':
            return ('atomic', ('rep', a, lo, hi, True))
        return ('rep', a, lo, hi, (m[5] != '?') != ('U' in self.fl))

    def lit(self, ch):
        if 'i' not in self.fl:
            return ('ch', lambda c: c == ch)
        if self.utf:
            r = re.compile(re.escape(ch), re.I)
            return ('ch', lambda c: r.fullmatch(c) is not None)
        f = lambda c: c.lower() if c.isascii() else c
        return ('ch', lambda c: f(c) == f(ch))

    def cls(self, text):
        if text[0] == '\\' and self.ucp:
            base = {'d': lambda c: unicodedata.category(c) == 'Nd', 'w': uword}[text[1].lower()]
            neg = text[1].isupper()
            return ('ch', lambda c: base(c) != neg)
        text = re.sub(r'\[:(\w+):\]', lambda m: POSIX[m[1]], text)
        fl = re.S | re.A
        if text[0] == '[' and 'i' in self.fl:
            assert not self.utf or not re.search(r'\\[dws]', text)
            fl = re.S | re.I | (0 if self.utf else re.A)
        r = re.compile(text, fl)
        return ('ch', lambda c: r.fullmatch(c) is not None)

    LOOKS = (('(?=', 'la'), ('(?!', 'nla'), ('(?<=', 'lb'), ('(?<!', 'nlb'), ('(?>', 'atomic'))

    def group(self):
        p, i, saved, ucp = self.p, self.i, set(self.fl), self.ucp
        kind = None
        m = re.compile(r'\(\?([imsxUn]*)(?:-([imsxU]*))?:').match(p, i)
        look = [x for x in self.LOOKS if p.startswith(x[0], i)]
        if m:
            self.i = m.end()
            self.fl = (self.fl | set(m[1])) - set(m[2] or '')
        elif p.startswith('(?a', i):
            self.i, self.ucp = p.index(':', i) + 1, False
        elif look:
            self.i, kind = i + len(look[0][0]), look[0][1]
        else:
            self.i = re.compile(r'\((\?<\w+>)?').match(p, i).end()
        node = self.alt()
        assert p[self.i] == ')', (p, self.i)
        self.i += 1
        self.fl, self.ucp = saved, ucp
        return (kind, node) if kind else node

    def atom(self):
        p, i = self.p, self.i
        c = p[i]
        if c == '(':
            return self.group()
        if c == '[':
            j = i + 1
            j += p[j] == '^'
            j += p[j] == ']'
            while p[j] != ']':
                j = p.index(':]', j) + 2 if p.startswith('[:', j) else j + (2 if p[j] == '\\' else 1)
            self.i = j + 1
            return self.cls(p[i:j + 1])
        self.i += 1
        if c == '.':
            s = 's' in self.fl
            return ('ch', lambda c: s or c != '\n')
        if c in '^$':
            return ('as', ('m' if 'm' in self.fl else '') + c)
        if c != '\\':
            return self.lit(c)
        d = p[i + 1]
        self.i += 1
        if d in 'AzZG':
            return ('as', {'A': '^', 'Z': '$'}.get(d, d))
        if d in 'bB':
            return ('wb', d == 'b', uword if self.ucp else aword)
        if d in 'dDwWsS':
            return self.cls(p[i:i + 2])
        if d == 'p':
            m = re.compile(r'\{(\w+)\}').match(p, i + 2)
            self.i = m.end()
            return ('ch', lambda c: unicodedata.category(c).startswith(m[1]))
        if d == 'x':
            m = re.compile(r'\{([0-9a-fA-F]+)\}|([0-9a-fA-F]{1,2})').match(p, i + 2)
            self.i = m.end()
            return self.lit(chr(int(m[1] or m[2], 16)))
        if d == 'n':
            return self.lit('\n')
        assert not d.isalnum(), p
        return self.lit(d)


class Judge:
    """m(node, i, obs, W) yields (end, obs) in preference order.  W = (lo, hi):
    the text `^` and `$` see.  hi None: the stretch of an `&` whose end is not
    known yet; an end anchor passed at q is then an obligation on the end."""

    def __init__(self, node, s):
        self.node, self.s, self.G = node, s, 0

    def met(self, obs, e):
        return all(q == e or (k == '$' and q == e - 1 and self.s[q] == '\n') for k, q in obs)

    def assertion(self, a, i, obs, W):
        lo, hi = W
        s, n = self.s, len(self.s)
        if a in ('$', 'z') and hi is None:
            return obs + ((a, i),)
        good = {'^': lambda: i == lo,
                'z': lambda: i == hi,
                '$': lambda: i == hi or (i == hi - 1 and s[i] == '\n'),
                'G': lambda: i == self.G,
                'm^': lambda: i == 0 or (s[i - 1] == '\n' and i < n),
                'm$': lambda: i == n or s[i] == '\n'}[a]()
        return obs if good else None

    def m(self, nd, i, obs, W):
        k, s = nd[0], self.s
        if k == 'ch':
            if i < (len(s) if W[1] is None else W[1]) and nd[1](s[i]):
                yield i + 1, obs
        elif k == 'cat':
            yield from self.cat(nd[1], 0, i, obs, W)
        elif k == 'alt':
            for b in nd[1]:
                yield from self.m(b, i, obs, W)
        elif k == 'rep':
            yield from self.rep(nd, 0, i, obs, W)
        elif k == 'atomic':
            for r in self.m(nd[1], i, obs, W):
                yield r
                return
        elif k == 'as':
            o = self.assertion(nd[1], i, obs, W)
            if o is not None:
                yield i, o
        elif k == 'wb':
            left = i > 0 and nd[2](s[i - 1])
            right = i < len(s) and nd[2](s[i])
            if (left != right) == nd[1]:
                yield i, obs
        elif k in ('la', 'nla'):
            if any(True for _ in self.m(nd[1], i, (), W)) == (k == 'la'):
                yield i, obs
        elif k in ('lb', 'nlb'):
            hit = any(e == i for st in range(i + 1) for e, _ in self.m(nd[1], st, (), W))
            if hit == (k == 'lb'):
                yield i, obs
        elif k == 'and':
            for e, o in self.m(nd[1], i, (), (i, None)):
                if self.met(o, e) and all(self.whole(f, i, e) != neg for neg, f in nd[2]):
                    yield e, obs
        else:
            raise AssertionError(k)

    def whole(self, f, i, e):
        return any(j == e for j, _ in self.m(f, i, (), (i, e)))

    def cat(self, items, k, i, obs, W):
        if k == len(items):
            yield i, obs
            return
        for j, o in self.m(items[k], i, obs, W):
            yield from self.cat(items, k + 1, j, o, W)

    def rep(self, nd, cnt, i, obs, W):
        _, body, lo, hi, greedy = nd
        if cnt < lo:
            for j, o in self.m(body, i, obs, W):
                yield from self.rep(nd, cnt + 1, j, o, W)
            return
        if not greedy:
            yield i, obs
        if hi is None or cnt < hi:
            for j, o in self.m(body, i, obs, W):
                if j == i and hi is None:
                    # 4.3: an empty iteration ends the repetition.  libpcre2 does this
                    # for a repeat without a maximum only: X{0,2} is (?:X(?:X)?)?, and
                    # the second X is tried after an empty first one.
                    yield j, o
                else:
                    yield from self.rep(nd, cnt + 1, j, o, W)
        if greedy:
            yield i, obs

    def at(self, p, notempty=False):
        for e, _ in self.m(self.node, p, (), (0, len(self.s))):
            if not (notempty and e == p):
                return (p, e)
        return None

    def search(self, p):
        self.G = p
        for q in range(p, len(self.s) + 1):
            r = self.at(q)
            if r:
                return r
        return None

    def here(self, p, notempty=False):
        self.G = p
        return self.at(p, notempty)


def findall(search, nonempty_at, n):
    """match_api.md 3.8 paragraph 2."""
    out, r = [], search(0)
    while r:
        out.append(r)
        q = r[0]
        if r[0] != r[1]:
            r = search(r[1])
        elif q >= n:
            break
        else:
            r = nonempty_at(q) or search(q + 1)
    return out


# ---------------------------------------------------------------- judge 2
lib = ctypes.CDLL('libpcre2-8.so.0')
P, SZ, U32 = ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32


class Block(ctypes.Structure):
    _fields_ = [('version', U32), ('number', U32), ('top', U32), ('last', U32),
                ('ov', ctypes.POINTER(SZ)), ('mark', P), ('subject', P),
                ('slen', SZ), ('start_match', SZ), ('cur', SZ), ('ppos', SZ), ('nlen', SZ)]


CB = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(Block), P)
for name, res, args in (('compile', P, [ctypes.c_char_p, SZ, U32, P, P, P]),
                        ('match_data_create', P, [U32, P]), ('match_context_create', P, [P]),
                        ('match', ctypes.c_int, [P, ctypes.c_char_p, SZ, SZ, U32, P, P]),
                        ('get_ovector_pointer', ctypes.POINTER(SZ), [P]),
                        ('substring_number_from_name', ctypes.c_int, [P, ctypes.c_char_p]),
                        ('set_callout', ctypes.c_int, [P, CB, P])):
    fn = getattr(lib, 'pcre2_%s_8' % name)
    fn.restype, fn.argtypes = res, args
CASELESS, UTF, UCP = 0x8, 0x80000, 0x20000
NO_OPT = 0x4000 | 0x8000 | 0x10000      # no auto-possess, dotstar anchor, start optimize
ANCHORED, NOTEMPTY_ATSTART = 0x80000000, 0x8


class Rx:
    def __init__(self, pat, opts, enc):
        w = opts.split()
        o = NO_OPT | (CASELESS if '-i' in w else 0) | (UTF if 'utf8' in w else 0) | (UCP if '--ucp' in w else 0)
        b = pat.encode(enc)
        err, off = ctypes.c_int(), SZ()
        self.code = lib.pcre2_compile_8(b, len(b), o, ctypes.byref(err), ctypes.byref(off), None)
        assert self.code, ('pcre2 refuses', pat, err.value, off.value)
        self.md = lib.pcre2_match_data_create_8(50, None)
        self.mc = lib.pcre2_match_context_create_8(None)

    def match(self, s, p, o=0):
        rc = lib.pcre2_match_8(self.code, s, len(s), p, o, self.md, self.mc)
        assert rc >= -1, rc
        if rc < 0:
            return None
        ov = lib.pcre2_get_ovector_pointer_8(self.md)
        return ov[0], ov[1]


class Judge2:
    """Does not apply where the operand that takes the text holds an anchor, or
    a filter holds an `&` or an option setting that outlives it."""

    def __init__(self, pat, opts, parser):
        self.enc = 'utf8' if 'utf8' in opts.split() else 'latin-1'
        self.filters, self.fails, self.applies = [], 0, True
        spans = parser.ands
        for _, _, (_, _, (a, b)), fs in spans:
            if re.search(r'(?<!\\)[$^]|\\[AzZ]', re.sub(r'\[[^]]*\]', 'C', pat[a:b])):
                self.applies = False
            for _, _, (c, d) in fs:
                if re.search(r'\(\?[a-zA-Z-]+\)', pat[c:d]) or any(c <= x[0] and x[1] <= d for x in spans):
                    self.applies = False
        if not self.applies:
            return
        head = '(*UCP)' if pat.startswith('(*UCP)') else ''
        portable = not head and not ('ucp' in opts or 'utf8' in opts)
        flag = re.A | (re.I if '-i' in opts.split() else 0)
        done = []

        def tr(a, b):
            out, i = '', a
            while i < b:
                hit = next((x for x in spans if x[0] == i and x[1] <= b and x not in done), None)
                if hit is None:
                    out += pat[i]
                    i += 1
                    continue
                done.append(hit)
                fs = []
                for neg, _, (c, d) in hit[3]:
                    src, py = pat[c:d], None
                    if portable and not re.search(r'\\[ZpPQ]|\[:|\(\?[<^aU]', src):
                        try:
                            py = re.compile(src, flag)
                        except re.error:
                            py = None       # not python's syntax
                    fs.append((neg, Rx(head + r'\A(?:' + src + r')\z', opts, self.enc), py))
                self.filters.append(fs)
                k = len(self.filters)
                out += '(?<zq%d>' % k + tr(*hit[2][2]) + ')(?C%d)' % k
                i = hit[1]
            return out

        if spans and head:
            x = min(spans)              # `(*UCP)A&B`: the branch starts after the verb
            assert x[0] >= 6
        self.rx = Rx(tr(0, len(pat)), opts, self.enc)
        nums = [0] + [lib.pcre2_substring_number_from_name_8(self.rx.code, b'zq%d' % (k + 1))
                      for k in range(len(self.filters))]

        def cb(bp, _):
            try:
                b = bp.contents
                x = self.s[b.ov[2 * nums[b.number]]:b.cur]
                for neg, r, py in self.filters[b.number - 1]:
                    v = r.match(x, 0) is not None
                    if py and (py.fullmatch(x.decode('latin-1')) is not None) != v:
                        self.fails += 1
                    if v == neg:
                        return 1
                return 0
            except BaseException:
                self.fails += 1
                return -37
        self.cb = CB(cb)
        lib.pcre2_set_callout_8(self.rx.mc, self.cb, None)

    def run(self, s, p, o=0):
        self.s = s
        r = self.rx.match(s, p, o)
        assert not self.fails, self.rx
        return r


# ---------------------------------------------------------------- the cases
B = '--features all,bool-ops'
NC = B + ' --no-captures'
U = B + ' -e utf8'
CI = B + ' -i'
T = {
    'same': "7.13p1: A&B means the text A matches, accepted only where B matches exactly the same stretch",
    'not': "7.13p1: A&~B the text A matches, accepted only where B does not match exactly that stretch",
    'mod': "7.13p1: Without the module & and ~ are ordinary characters, as in PCRE2",
    'prec': "7.13p2: & binds looser than concatenation and tighter than |, and ~ covers its whole operand",
    'first': "7.13p2: The first operand without ~ is the one that takes the text, wherever it stands",
    'any': '7.13p2: (?s:.*)&~B spells "any text except B"',
    'plain': "7.13p2: \\&, \\~, [&~] and \\Q&~\\E are the plain characters",
    'order': "7.13p1 with 4.2p1: the text A matches: A's ways in preference order, the first the filters accept",
    'chain': "7.13p3: Every operand is tested against the same stretch",
    'world': "7.13p3: inside an operand ^ and \\A hold at its first character, and $, \\Z and \\z at its end ($ and \\Z also before one final newline)",
    'opts': "7.13p3: An operand starts under the pattern's own options (-i, a leading (*UCP)); 6.2p1",
    'inl': "7.13p3: An inline option set inside an operand lasts to the end of the enclosing group, not to the end of the operand",
    'group': "7.13p2: (?:...) groups; 4.2p5: an earlier item's choice changes after every choice of the later ones failed",
    'rep': "7.13p2 with 4.2p3 and 4.3p1: a quantified group that holds an &",
    'around': "7.13p3: the stretch is all the operand sees; what stands outside the & reads the subject (5.8, 7.1, 7.4)",
    'empty': "7.13p7: empty matches are read with the filters; match_api 3.8p2: the retry after an empty match",
    'caps': "cli 1.11p1: --no-captures; 7.13p4: refused only for a capture group a match can set",
    'fixed': "7.13p3a: a group at a fixed place is reported, so the pattern compiles (D208 add. 7); 7.13p1",
    'utf': "2.2p1: under utf8 a character is one well-formed UTF-8 sequence, under byte one byte; 7.13p1",
    'whole': "match_api 3.6p1: (?:P)\\z; 4.2p5: the & gives its other ways when \\z fails",
    'core': "core/filters/and, core/filters/complement: the worked line; 7.13p1",
    'cut': "7.2p1: a possessive quantifier or atomic group keeps the first way; 7.13p4: one that pcrec could not remove is refused",
    'neither': "7.13p2: a group holding nothing but a chain is part of the chain around it",
    'crash': "7.13p6: never gives up; 4.1p1; match_api 3.1p1: a search returns a match or no match",
    'ref': "1.2p1: libpcre2's answer; 4.3p1 read by the letter gives another (an empty iteration ends a repeat): see the report",
    'engine': "7.13p6: its artifact is <PREFIX>_ENGINE \"dfa\"",
    'retry': "7.13p7: a*&~(?:) and .*&.. never do, so their artifacts carry no retry after an empty match",
    'declined': "limits 3.3.4a p2: the same lookaround without an & crosses the cells budget (the control of the rows above)",
    'cells': "limits 3.3.4a p1: a lookaround beside an & is hosted at any number of cells",
}
A = []      # (pattern, options, subjects, sentence key, modes)


def L(t):
    """The bytes of t as -e byte sees them: one character per byte."""
    return t.encode('utf8').decode('latin-1')


def add(pat, opts, subs, key, modes='search all match@0'):
    A.append((pat, opts, subs, key, modes))


# --- A&B, A&~B, chains
add('a+&..', B, ['aaaa', 'xaab', 'a', '', 'xaxaax'], 'same')
add(r'\d+&^\d$', B, ['a12 1', '12 3', '1'], 'core')
add(r'\d+&~7\d*', B, ['a7 12', '7 12 77 37', '712', '123'], 'core')
add(r'\d+&~7\d*&~8\d*', B, ['7 8 12', '12 7 8 93', '812'], 'core')
add(r'~7\d*&\d+', B, ['a7 12', '7 12 77 37'], 'first')
add(r'~7\d*&\d+&~8\d*', B, ['7 8 12', '12 7 8 93'], 'first')
add('~a+&~b+&[ab]+&~ab', B, ['aabb', 'ab', 'abab', 'bbba'], 'first')
add('~(?:ab|a)&a|ab&~a.', B, ['ab', 'a'], 'first')
add('[a-z]+&.*x.*&.{3}', B, ['axbxc', 'abcxyz', 'ab xyz'], 'chain')
add('[a-z]+&[^aeiou]*&~.&...?', B, ['hello rhythm', 'xyz', 'a bc'], 'chain')
add(r'\w\wc?&bb', B, ['abbc', 'abbc xbb', 'bb'], 'core')
add(r'bb&\w\wc?', B, ['abbc', 'abbc xbb', 'bb'], 'core')
add(r'\d+&[1-5]+', B, ['x9 34', '12 9 45 7', '1239'], 'core')
add('[abAB]{2}&~ab', B, ['ab', 'aB', 'xabA'], 'core')
add('(?s:.*)&~ab', B, ['ab', 'abc', '', 'a\nb'], 'any')
add('(?s:.*)&~(?s:.*)ab(?s:.*)', B, ['ab', 'xxabyy', 'ba\nab'], 'any')
add(r'\A(?:(?s:.*)&~(?s:.*)ab(?s:.*))\z', B, ['ab', 'xxabyy', 'ba\nba', ''], 'any')
add('a&b', B, ['a', 'b', 'a&b', 'ab'], 'same')
add('a&~a', B, ['a', 'aa'], 'not')
add('ab&~a', B, ['ab', 'aab'], 'prec')
add('..&~ab|cd', B, ['ab', 'abcd', 'ac'], 'prec')
# --- precedence
add('ab&cd|e', B, ['abcde', 'e', 'cd'], 'prec')
add('ab&.b|e', B, ['xabe', 'eab', 'bb'], 'prec')
add('e|ab&..', B, ['xabe', 'eab'], 'prec')
add('a|b&b|c', B, ['abc', 'cba'], 'prec')
add('a|b&a|c', B, ['abc', 'b'], 'prec')
add('x(?:a&a|b)y', B, ['xay', 'xby', 'xaby', 'xa'], 'prec')
add('ab+&...', B, ['abbbb', 'abab', 'ab'], 'prec')
add('b&b+', B, ['bbb'], 'prec')
add('(?:ab)+&.{4}', B, ['ababab', 'abab', 'ab'], 'prec')
add('a+&~b|~c&[cd]', B, ['acd', 'c', 'd'], 'prec')
add('ab|a&ab', B, ['a', 'ab', 'aab'], 'prec')
add('a?b&ab?', B, ['b', 'ab', 'aab'], 'prec')
# --- the order of the operand that takes the text
add('(?:a|ab)&.*', B, ['ab', 'xabab'], 'order')
add('(?:a|ab)&..', B, ['ab', 'aab', 'a'], 'order')
add('(?:ab|a)&.*', B, ['ab', 'aab'], 'order')
add('a+?&.*', B, ['aaa'], 'order')
add('a+?&..+', B, ['aaaaa', 'a'], 'order')
add('a*?&a{2,3}', B, ['aaaaaa', 'a'], 'order')
add('a{2,3}?&.*', B, ['aaaaa'], 'order')
add('(?:a|ab)(?:c|bcd)&.*', B, ['abcd', 'abc', 'ac'], 'order')
add('(?:a|ab)(?:c|bcd)&~....', B, ['abcd', 'xabcdac'], 'order')
add('(?:aa|a|aaa)&~aa', B, ['aaaa', 'aaa', 'aa'], 'order')
add('a*&(?:a|aa)', B, ['aaaaa', 'a', 'b'], 'order')
add('a+&a+?', B, ['aaa'], 'order')
add('.*?&.*b.*b', B, ['abab', 'bxxbb', 'b'], 'order')
add('.*&.*b.*b', B, ['ababa', 'bxxbb'], 'order')
add('(?:abc|ab|a)&~abc&~a', B, ['abc', 'ab', 'a'], 'order')
add('(?:foo|foobar)&(?:foobar|foo)', B, ['foobar', 'foofoobar'], 'order')
add('(?:a|b|ab)*?&...', B, ['ababab', 'aab'], 'order')
add('(?U:a+)&..+', B, ['aaaa', 'a'], 'order')
# --- inside groups, alternations, repeats
add('x(?:a+&..)y', B, ['xaay', 'xaaay', 'xay'], 'group')
add('(?:a+&..)a', B, ['aaaa', 'aa', 'aaa'], 'group')
add('(?:a+&~aa)a', B, ['aaaa', 'aaa', 'aa'], 'group')
add('(?:(?:a|ab)&.*)c', B, ['abc', 'acabc'], 'group')
add('(?:a*&(?:..)*)b', B, ['aaab', 'aab', 'b'], 'group')
add('(?:a|b&b)c', B, ['abc', 'ac'], 'group')
add('(?:a+&~a)b&.{3,4}', B, ['aaaab', 'aab', 'ab'], 'group')
add('(?:[ab]+&~a+)c(?:[ab]+&~b+)', B, ['aabcbba', 'aacb', 'abcab', 'abcbb'], 'group')
add('(?:(?:a+&..)|b)&~b', B, ['baaa', 'b'], 'group')
add('(?:a+&..)+', B, ['aaaaa', 'aa', 'a'], 'rep')
add('(?:a+&..){2}', B, ['aaaaa', 'aaa'], 'rep')
add('(?:a+&aaa|a+&aa)+', B, ['aaaa', 'aaaaa', 'a'], 'rep')
add('(?:a+&..|b)*', B, ['aabaaab', 'ab'], 'rep')
add('(?:a+&...)?a', B, ['aaaa', 'aaa'], 'rep')
add('(?:[a-c]+&~.*b){1,2}d', B, ['acbacd', 'abd', 'cd'], 'rep')
add('(?:a+?&..|a)+?b', B, ['aaab', 'ab'], 'rep')
add('(?:(?:a|ab)&.*)*c', B, ['abac', 'aababc'], 'rep')
add('(?:a&b)*c', B, ['ac', 'c'], 'rep')
# --- lookarounds and boundaries outside the operands
add('(?<=x)(?:a+&..)(?=y)', B, ['xaay', 'xaaay', 'aay', 'xaa'], 'around')
add('(?<!x)(?:a+&..)', B, ['xaaa', 'aa'], 'around')
add(r'\b(?:[a-z]+&~(?:if|else))\b', B, ['if foo else iffy', 'if', 'else3 x'], 'around')
add(r'(?:[a-z]+&~(?:if|else))\b', B, ['if foo else'], 'around')
add('[a-z]+&~(?:if|else)', B, ['if', 'elsex if'], 'not')
add(r'(?:a+&..)\B', B, ['aaaa', 'aa', 'aa '], 'around')
add('(?:a+&..)(?!b)', B, ['aab', 'aaab', 'aa'], 'around')
add('^(?:a+&..)', B, ['aaa', 'baa'], 'around', 'search search@1 all match@0')
add('(?:a+&..)$', B, ['aaaa', 'aaab', 'aa\n', 'a'], 'around')
add('(?m:^)(?:a+&~aa)(?m:$)', B, ['aa\naaa\na', 'aa'], 'around')
add(r'\G(?:a+&..)', B, ['aaaab', 'baa', 'aa aa'], 'around', 'search search@1 all')
# --- whole value
add(r'(?:(?:a|ab)&.*)\z', B, ['ab', 'a', 'abb'], 'whole')
add(r'^(?:\d+&~7\d*)$', B, ['123', '712', '12\n', ''], 'whole')
add(r'\A(?:a|ab&~a)\z', B, ['ab', 'a', 'abb'], 'whole')
add(r'(?:a+?&~aa)\z', B, ['aaa', 'aa', 'a'], 'whole')
# --- anchors inside operands
add('^a+$&..', B, ['aaaa', 'baab'], 'world')
add('a+&^..$', B, ['aaaa', 'baab'], 'world')
add('^a&a', B, ['ba', 'aa'], 'world')
add(r'\Aa\z&.', B, ['bab', 'aa'], 'world')
add('a$&.', B, ['ab', 'aab'], 'world')
add('x(?:^a$&a)y', B, ['xay', 'a'], 'world')
add(r'a\n&a$\n', B, ['a\n', 'a\nb'], 'world')
add(r'a\n&a\Z\n', B, ['a\nb'], 'world')
add(r'a\n&a\z\n', B, ['a\nb', 'a\n'], 'world')
add(r'a\n\n&a$\n\n', B, ['a\n\n'], 'world')
add(r'a\n&~a$', B, ['a\n'], 'world')
add(r'a$\n&..', B, ['a\n', 'xa\nb'], 'world')
add(r'a\n?&a$', B, ['a\n', 'ab'], 'world')
add('ab&a^b', B, ['ab'], 'world')
add('ab&~a$b', B, ['ab', 'xab'], 'world')
add('^$&(?:)', B, ['ab', ''], 'world')
add('.*&~^$', B, ['ab', '', 'a\nb'], 'world')
add('(?:^|x)a&.+', B, ['xa', 'aa'], 'world')
add('^(?:^ab$&..)$', B, ['ab', 'xab', 'abc'], 'world')
add('[ab]+&(?:^a|b).*', B, ['ba', 'aab'], 'world')
add(r'[ab]+&~(?:^a$|b\z)', B, ['a', 'b', 'ab ba'], 'world')
# --- inline options and case
add('a+&~AA', CI, ['aaA', 'AA', 'aa'], 'opts')
add('ab&(?-i:AB)', CI, ['ab', 'AB', 'aBAB'], 'opts')
add('[a-z]+&(?-i)[A-Z]+', CI, ['abCDe', 'ab'], 'opts')
add('~ab&[ab]+', CI, ['AB', 'aBb'], 'opts')
add('(?-i:a)&.', CI, ['Aa'], 'opts')
add('(?i:ab)&~ab', B, ['AB ab Ab', 'ab'], 'not')
add('ab&(?i)AB|cd', B, ['CD', 'ab', 'AB', 'cd'], 'inl')
add('(?:ab&(?i)AB|cd)ef', B, ['CDef', 'CDEF', 'abEF', 'abef'], 'inl')
add('..&~(?i)AB', B, ['ab', 'aBab', 'ba'], 'inl')
add('a&b(?i)c|A', B, ['a', 'A'], 'inl')
add('(?:a+&..)(?i)b', B, ['aaB', 'aab', 'AAb'], 'inl')
add('[ab]&(?i:A)b?', B, ['ab', 'A', 'b'], 'opts')
add('a.&(?s)a.', B, ['a\n', 'ab'], 'opts')
add('(?s:a.)&a.', B, ['a\n', 'a\nab'], 'opts')
add('(?s:a.)&~a.', B, ['ab', 'aba\n'], 'opts')
add('(?x: a b )&..', B, ['a b', 'ab'], 'opts')
add('..&(?x) a b  # c', B, ['ab', 'a '], 'opts')
add('(?i:x)(?:a&a)', B, ['Xa', 'XA', 'xa'], 'opts')
# --- a counted run before the end: the generated program reads outside its tables
for p, o in ((r'(?:[^a]a{0,2}&~x)\z', B), ('(?:[^a]a{0,2}&~x)$', B), (r'(?:[^b]+a{2,3}&~c{2,3})\z', B),
             ('[^a]a{0,2}$', '')):       # the last without the module: the & is not needed
    add(p, o, ['aaaa', 'baa', 'caaa', 'caaaca'], 'crash')
add('(?:|aa|b|a){0,2}?&~aa', B, ['aab', 'ab'], 'ref')
# --- captures
add('(a+)(b)&.{3}', NC, ['aab', 'aaab', 'ab'], 'caps')
add('.b&(a)(b)', NC, ['ab', 'bbab'], 'caps')
add('(?:(?<n>a|ab)&..)(c)', NC, ['abc', 'ac'], 'caps')
add('(?n:(a))&a', B, ['ba'], 'caps')
add('(a){0}b&b', B, ['ab'], 'caps')
add('((a|b)+&~a+)', NC, ['aab', 'aa'], 'caps')
# --- groups at fixed places: compiled since D208 add. 7 (these four were refusals)
add('(a)&a', B, ['a', 'ba', 'b', ''], 'fixed')
add('(?<n>a)&a', B, ['a', 'xaa', 'b'], 'fixed')
add('(x)(?:a&a)', B, ['xa', 'axab', 'x', 'a'], 'fixed')
add('(a&a)', B, ['a', 'bab', 'b'], 'fixed')
# --- empty matches
add('a*&~(?:)', B, ['bbaab', '', 'aa'], 'empty')
add('.*&..', B, ['abcde', 'a', ''], 'empty')
add('a*&(?:)', B, ['aab', ''], 'empty')
add('a*&~a', B, ['aba', 'a', 'baab'], 'empty')
add('a*&~aa', B, ['aa', 'aaaa', 'baab'], 'empty')
add('(?:)&a*', B, ['ab', ''], 'empty')
add('(?:)&~a', B, ['a'], 'empty')
add('(?:)&a', B, ['a', ''], 'empty')
add('a*?&.*', B, ['aaa', 'ba'], 'empty')
add('a*?&~a', B, ['aaa', 'aba'], 'empty')
add('a??b?&.*', B, ['ab'], 'empty')
add('(?:|a)&.*', B, ['aaa'], 'empty')
add('(?:x*|y)&.*', B, ['xyy'], 'empty')
add('(?:a|)&~a|b', B, ['ab', 'ba'], 'empty')
add('(?:a*&~aa)b?', B, ['aab', 'aabaaa'], 'empty')
add('(?:a*&~a)*', B, ['aaa', 'a', 'ba'], 'empty')
add('(?:a*?&~a)+', B, ['aab', 'ab'], 'empty')
add('(?:a*&(?:)|b)*c', B, ['bbc', 'abc'], 'empty')
add('b|a*&~(?:a|aaa)', B, ['aaab', 'ab'], 'empty')
add('(?:x|x*&~x)&~xx', B, ['xxx', 'yx', 'xx'], 'empty')
# --- plain characters
add(r'a\&b', B, ['a&b', 'ab'], 'plain')
add(r'\~a&..', B, ['~a', 'a'], 'plain')
add(r'[&~]+&~\&', B, ['&', '~~', '&&~'], 'plain')
add(r'\Q&~\E&[&~]{2}', B, ['&~', '~&~'], 'plain')
add(r'[a&&b]+&~\&+', B, ['a&&b', '&&', '&&a'], 'plain')
for f in ('--features all', '', '--features std1', '--features none'):
    add('a&b', f, ['a&b', 'a', 'ab'], 'mod')
add('a&~b', '--features all', ['a&~b', 'a', 'a~b'], 'mod')
add('&+|~{2}', '--features all', ['a&&~~', '~'], 'mod')
add('&&|a&', '', ['a&&&', '&'], 'mod')
add('(~a)&*', '--features all --no-captures', ['~a&&', 'a&'], 'mod')
# --- UTF-8 and UCP
add('é+&..', U, ['éééé', 'é', 'xéé'], 'utf')
add(L('é+&..'), B, [L('éé'), L('é')], 'utf')
add('.&~é', U, ['éaé', 'ü', '€é'], 'utf')
add('.+&é.*', U, ['aéb', 'éé'], 'utf')
add(r'\p{L}+&~\p{Lu}.*', U, ['Éa éA', 'ßß É'], 'utf')
add('[^a]&~[é€]', U, ['éa€😀', 'aé'], 'utf')
add('é&É', U + ' -i', ['É', 'é'], 'utf')
add('..&~ÉÉ', U + ' -i', ['éÉa', 'éa'], 'utf')
add(r'(?i:k)&\x{212a}', U, ['kK\u212a'], 'utf')
add('.*&~(?:)', U, ['é\nb', ''], 'empty')
add('é*&~é', U, ['éaéé', 'é'], 'empty')
add('x*&.*', U, ['é€', 'xé'], 'empty')
add('.{2}&~.*😀', U, ['a😀b😀', '😀é'], 'utf')
add(r'\w+&~é.*', U + ' --ucp', ['éa bé', 'x'], 'utf')
add(r'(?aW:\b)(?:[a-zé]+&~é)', U + ' --ucp', ['éa', 'x é'], 'utf')
add(r'.&\w', B, ['\xe9'], 'opts')
add(r'(*UCP).&\w', B, ['\xe9', '-'], 'opts')
add(r'(*UCP)\w&~\d', B, ['1\xe9', '\xb2'], 'opts')
add('(?:é+&..)$', U, ['aééé', 'éé\n'], 'around')
add('(?<=€)(?:.+&~.)', U, ['€é', '€éa', 'aa'], 'around')
# --- sizes that must compile
add('a{0,200}&~a{50,60}', B, ['a' * 55, 'a' * 61, 'a' * 250], 'not')
add('[ab]*a[ab]{6}&~[ab]*b[ab]{6}&(?:...)*', B, ['ab' * 8, 'b' * 9, 'a' * 10], 'chain')
add('.+&.*a.*&.*b.*&.*c.*&~.*d.*', B, ['xxaxbxc dabc', 'cba', 'ab'], 'chain')
# --- a cut: the answer of the cut, or the refusal of 7.13p4
for pat, subs in (('a++&..', ['aaa', 'aa', 'aaaa']), ('a*+&~aaa', ['aaa', 'aaaa']),
                  ('(?>a+)&..', ['aaa', 'baab']), ('a?+&(?:)', ['a', 'ba']),
                  ('a*+a&..', ['aaa']), ('(?>a|ab)&..', ['ab']), ('(?>a|ab)c&.*', ['abc', 'ac']),
                  ('a+&a++', ['aaa']), ('aab?&(?>a|aa)b?', ['aab', 'aa']), ('a+b&a++b', ['aab']),
                  ('(?:a++&..)a?', ['aaaa', 'aaa']), ('(?:a+&..)++a', ['aaaaa', 'aaaa', 'aaa']),
                  ('(?>a+&..?)a', ['aaa', 'aa']), ('(?:[ab]++&~aab)', ['aab', 'aabb'])):
    add(pat, B, subs, 'cut')
# --- only complements in a group that is a filter: the group is part of the chain (ruled, r309)
add(r'\d+&(?:~7\d*&~8\d*)', B, ['7 8 12', '12 7 8 93', '812'], 'neither')
add(r'\d+&(?:~7\d*)', B, ['7 12', '712'], 'neither')

STAMP = [(p, B, 'RX_ENGINE=dfa', 'engine') for p in
         ('a+&..', '(?<=x)(?:a+&..)(?=y)', r'\b(?:[a-z]+&~(?:if|else))\b', 'a|b&b|c', '(?:a+&..)+')]
STAMP += [('a*&~(?:)', B, 'RX_ITER_RETRY=none', 'retry'), ('.*&..', B, 'RX_ITER_RETRY=none', 'retry'),
          ('a*&~a', B, 'RX_ITER_RETRY=retry', 'empty'),
          ('(?<=ab{6000})(?:c+&..)', B, 'RX_ENGINE=dfa', 'cells'),
          ('(?<=ab{6000})(?:c+&..)', B, 'RX_ENGINE_SEL!=declined-lookaround-dfa', 'cells'),
          ('(?<=ab{6000})(?:cc)', B, 'RX_ENGINE_SEL=declined-lookaround-dfa', 'declined')]
# by hand: too long for judge 1
HAND = [('(?<=ab{6000})(?:c+&..)', B, 'search', 'a' + 'b' * 6000 + 'ccc', '6001,6003', 'cells'),
        ('(?<=ab{6000})(?:c+&..)', B, 'search', 'a' + 'b' * 5999 + 'ccc', '-', 'cells')]

# The refusals: (pattern, options, offset or * where the page does not decide
# it, a regex of the words that carry the message's meaning)
E = 'empty operand'
NEG_E = "'~'.*" + E
TL = "'~'.*(only|start)"
CO = 'part that matches|complement'
CO_ANY = r'(?=.*(%s)).*\(\?s:\.\*\)' % CO       # with the "any text except B" advice
CO_IN = r'(?!.*\(\?s:).*(%s)' % CO              # in a filter or a lookaround: without it
IN = 'inline (flag|option)'
NE = "'&' inside a filter"
CA = 'subroutine call'
LW = 'lookaround|word boundary'
CAP = 'captures.*--no-captures'
REF = []


def ref(opts, off, rx, *pats):
    REF.extend((p, opts, off, rx) for p in pats)


ref(B, '*', E, '&a', 'a&', 'a&&b', 'a&|b', 'a|&b', 'x(?:&a)', 'a&(?i)', '(?i)&a')
ref(B, '*', NEG_E, 'a&~', '~&a', 'a&~(?i)')
ref(B, '1', TL, 'a~b&c', 'a~', '~~a&b')
ref(B, '3', TL, 'a&b~c')
ref(B, '6', TL, 'a&(?i)~b')
ref(B, '8', TL, 'a|b(?:c)~')
ref(B, '*', CO_ANY, '~a', '~a&~b', 'a|~b', 'x(?:~a)y')
ref(B, '*', CO_IN, 'a&x(?:~b)', 'a&(?:b|~c)', '(?=~a)b')
ref(B, '*', IN, '(?i)a&b', '(?i:a&b)', '(?i)x(?:a&b)', 'a&(?i)b&c', '(?x) a & b', '(?m)^(?:a&b)', 'a(?i)b&c', '~(?i)b&a')
ref(B, '*', NE, 'a&x(?:b&c)', 'a&~(?:b&c)', 'a&(?:b&c|d)', 'a&(?:b&c)+')
ref(B, '*', CA, '(a)(?1)&aa', '(?:(a)&a)(?1)', '(a&a)(?1)', 'a&(?R)')
ref(NC, '*', CA, '(b)(?:a&(?1))')
ref(B, '0', r'\\G', r'\Ga&a')
ref(B, '2', r'\\G', r'a&\Ga')
ref(B, '4', r'\\G', r'a&~x\Ga')
ref(B, '4', 'multiline', '(?m:^)a&a')
ref(B, '7', 'multiline', 'a&a(?m:$)', 'a&(?m)a$')
ref(B, '1', LW, 'a(?=b)&a', r'a\B&a')
ref(B, '2', LW, r'a&\ba', 'a&(?<!b)a', 'a&(?!b)a', 'a&(?<=b)a')
ref(B, '5', LW, r'ab&~a\b')
ref(B, '6', 'edge', '(?:a|)^b&..')
ref(B, '5', 'edge', '..&a?^b', '..&a*$b*')
ref(B, '1', 'edge', 'a$(?:b|)&.*')
ref(B, '*', 'atomic group.*VM', '(?>a|ab)c&..', 'ab&(?>a|ab)b?b')
ref(B, '*', 'possessive quantifier.*VM', '(?:a|ab)++c&.*')
ref(B, '*', 'VM engine', r'(a)\1&..')
ref(NC, '*', 'VM engine', r'..&(a)\1')
ref(B, '1', 'VM engine', r'a\Kb&..')
ref(B, '7', 'VM engine', r'(?:a&a)\Kb')
# a group at no fixed place; the offset is the first such group's (7.13p4)
ref(B, '0', CAP, '(a)?&a', '(x)?(?:a&a)')
ref(B, '5', CAP, '(a)b&(c|a)b')
ref(B, '1', CAP, 'x(a+)(b+)&.*')
ref(B + ' --engine=vm', '*', 'engine=vm.*VM engine', 'a&a')
ref(B + ' -fprefilter', '*', 'prefilter.*VM engine', 'a&a')
ref(B + ' --emit-ir', '*', 'emit-ir.*VM engine', 'a&a')
ref(U + ' --ucp', '*', 'word boundary.*Unicode word set', r'\b(?:a&a)')
ref(U, '*', 'word boundary.*Unicode word set', r'(*UCP)(?:.&a)\B')
# an `&` inside a lookaround (ruled, r309)
ref(B, '0', 'VM engine', '(?=(?:[ab]{1,3}&~ab)c)[abc]+', '(?!(?:[ab]{2}&~ab))[ab]+', '(?<=(?:[ab]{2}&~ab))c',
    '(?<!(?:[ab]{2}&~ab))c')
# two causes: the first message of the table that applies
ref(B, '*', E, r'a&&\Gb', '&a~')
ref(B, '1', TL, 'a~&')       # of the first two kinds, the leftmost (ruled, r309)
ref(B, '5', TL, r'a&\Gb~')
ref(B, '*', IN, r'(?i)a&\Gb', '(?i)a&x(?:b&c)')
ref(B, '*', CO, '(?i)(?:~a&~b)')
ref(B, '4', r'\\G', r'(a)&\Ga', r'a&\b\Ga')
ref(B, '4', LW, r'(a)&\ba')
REFUSED = "7.13p4: refused with the first of these messages that applies, and the offset of the construct it is about"

LIM = "limits 3.3.3p3: a crossing REFUSES it under every --engine, and the message names what helps it; 7.13p6: with offset 0"
STATES = r"this pattern needs more than [\d,]+ DFA states.*'&' has no other engine"
BIG = '[ab]*a[ab]{20}&~[ab]*b[ab]{17}'
LIMR = [(BIG, B, '0', STATES), (BIG, B + ' --engine=dfa', '0', STATES), ('x(?:%s)' % BIG, B, '0', STATES),
        ('^(?:[ab]*a[ab]{20}&.*)', B, '0', '>10000 states.*max-dfa-states-goto'),
        ('^(?:[ab]*a[ab]{20}&.*)', B + ' --engine=dfa', '0', '>10000 states.*max-dfa-states-goto'),
        ('a{0,65535}a{0,65535}b{0,9000}&.*', B, '0', 'NFA exceeds.*max-nfa-states')]


def esc(b):
    return ''.join(chr(c) if 32 <= c < 127 and c != 92 else
                   {92: '\\\\', 9: '\\t', 10: '\\n'}.get(c, '\\x%02x' % c) for c in b)


def answers(pat, opts, subs, modes, notes):
    """Yields (mode, subject bytes, answer, confirmed)."""
    enc = 'utf8' if 'utf8' in opts.split() else 'latin-1'
    par = Parser(pat, opts)
    j2_node = par.parse()
    j2 = Judge2(pat, opts, par)
    for s in subs:
        off = [len(s[:k].encode(enc)) for k in range(len(s) + 1)]
        back = {b: k for k, b in enumerate(off)}
        sb = s.encode(enc)
        j = Judge(j2_node, s)
        chars = lambda r: r and (back[r[0]], back[r[1]])
        judges = [(j.search, j.here)]
        if j2.applies:
            judges.append((lambda p: chars(j2.run(sb, off[p])),
                           lambda p, ne=False: chars(j2.run(sb, off[p], ANCHORED | (NOTEMPTY_ATSTART if ne else 0)))))
        fmt = lambda r: '%d,%d' % (off[r[0]], off[r[1]]) if r else '-'
        for mode in modes.split():
            got = []
            for search, here in judges:
                if mode == 'all':
                    got.append(' '.join(map(fmt, findall(search, lambda p: here(p, True), len(s)))) or '-')
                elif mode == 'match@0':
                    r = here(0)
                    got.append(str(off[r[1]]) if r else '-')
                else:
                    got.append(fmt(search(int(mode[7:] or 0))))
            if len(set(got)) != 1:
                notes.append((pat, opts, s, mode, got))
            yield mode, sb, got[0], len(got) == 2


def main():
    rows, notes, total, confirmed = [], [], 0, 0
    for pat, opts, subs, key, modes in A:
        text = pat.encode('utf8' if 'utf8' in opts.split() else 'latin-1').decode('utf8', 'surrogateescape')
        for mode, sb, ans, two in answers(pat, opts, subs, modes, notes):
            total += 1
            confirmed += two
            rows.append((text, opts, mode + ('/r' if key == 'cut' else ''), esc(sb), ans, T[key]))
    rows += [(p, o, 'stamp', '', v, T[key]) for p, o, v, key in STAMP]
    rows += [(p, o, m, s, a, T[key]) for p, o, m, s, a, key in HAND]
    rows += [(p, o, 'refuse', '', off + ' ' + rx, REFUSED) for p, o, off, rx in REF]
    rows += [(p, o, 'refuse', '', off + ' ' + rx, LIM) for p, o, off, rx in LIMR]
    for x in notes:
        print('JUDGES DISAGREE', x)
    if notes:
        raise SystemExit(1)
    order = {}
    for r in rows:
        order.setdefault(r[:2], []).append(r)
    with open(sys.argv[1], 'w', encoding='utf8', errors='surrogateescape') as f:
        f.write('#pattern\toptions\tmode\tsubject\texpected\tsentence\n')
        for g in order.values():
            for r in g:
                assert not any('\t' in c or '\n' in c for c in r), r
                f.write('\t'.join(r) + '\n')
    print('%d patterns, %d cases; %d answers, %d of them confirmed by libpcre2' % (len(order), len(rows), total, confirmed))


if __name__ == '__main__':
    main()
