#!/usr/bin/env python3
"""pgraph.py -- lane predgraph1: a SPIKE of the predicate graph form.

PROTOTYPE, NOT PRODUCT. The form (THE FORM in docs/dev/lanes/predgraph1_report.md):
a syntax graph whose leaves are character edges carrying how their case was
decided; holes, `&`, `~`, lookarounds and backreferences are boxes; evaluating an
`&` or `~` replaces its box by an automaton region (a priority NFA) built as ONE
checker product (cond_family.md C3).  Back to text: the predicate spelling (exact)
and PCRE text (state elimination).  Forward: Thompson NFA, a backtracking matcher
(WHOLE / SEARCHED / FIND-ALL, PCRE leftmost-first) and a DFA (subset construction).

Run: python3 -I pgraph.py [all|quick]  (writes the report text to stdout; the last
line is RESULT: PASS or RESULT: FAIL; exit status non-zero iff FAIL).
PGRAPH_SABOTAGE=<name> plants one defect (see SABOTAGES).
PCRE2 source is off-limits (D181): libpcre2 is used through studies/andspike/p2cb.py.
"""
import os
import random
import re as pyre
import sys
import time

sys.setrecursionlimit(1000000)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ANDSPIKE = os.path.join(ROOT, "studies", "andspike")
SYSLIB = "/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0"
if "ANDSPIKE_PCRE2" not in os.environ and os.path.exists(SYSLIB):
    os.environ["ANDSPIKE_PCRE2"] = SYSLIB
SAB = os.environ.get("PGRAPH_SABOTAGE", "")
SABOTAGES = {
    "nowiden": "an explicit i at a place does not widen a result of & or ~",
    "widenown": "an explicit i at a place widens own-flag edges too",
    "sidesfirst": "the place's i is applied to the sides of & before the product",
    "prodorder": "the product reverses A's edge order (priority)",
    "lookbox": "a lookaround inside an & operand is left unevaluated (a box)",
    "compnoflip": "a complement checker does not invert its accept",
    "emptyiter": "the PCRE empty-iteration rule is not applied",
    "elimlazy": "state elimination prints every star greedy",
    "printflag": "the text printer drops own (?-i:..) wrappers",
    "detnoeps": "the subset construction ignores tag edges in the closure",
    "minterm": "the product splits edges with a coarse partition (first set only)",
}

# ======================================================================
# 1. Alphabet and case folding
# ======================================================================
OTHER = -1  # every code point outside the explicit universe
U = frozenset(list(range(128)) + [0xC9, 0xE9, 0x17F, 0x212A, OTHER])
FOLD = {"mode": "ascii"}  # ascii (PCRE2 8-bit default tables) | ucp | restrict (PCRE2's r)
_FOLDCACHE = {}


def sym(ch):
    o = ord(ch)
    return o if o in U else OTHER


def _classes(mode):
    if mode in _FOLDCACHE:
        return _FOLDCACHE[mode]
    keyof = {}
    for c in U:
        if c == OTHER:
            k = ("other",)
        elif mode == "ascii":
            k = chr(c).lower() if c < 128 else ("self", c)
        else:
            up = chr(c).upper()
            k = up.lower() if len(up) == 1 else chr(c).lower()
            if mode == "restrict" and (c >= 128) != (ord(k[0]) >= 128):
                k = ("self", c)
            if mode == "restrict" and c < 128 and ord(k[0]) < 128:
                k = chr(c).lower()
        keyof[c] = k
    groups = {}
    for c, k in keyof.items():
        groups.setdefault(k, set()).add(c)
    cls = {c: frozenset(groups[k]) for c, k in keyof.items()}
    _FOLDCACHE[mode] = cls
    return cls


def fold(S):
    cls = _classes(FOLD["mode"])
    out = set()
    for c in S:
        out |= cls[c]
    return frozenset(out)


def has_case(S):
    return fold(S) != frozenset(S)


DIGIT = frozenset(range(48, 58))
WORD = frozenset(list(range(48, 58)) + list(range(65, 91)) + list(range(97, 123)) + [95])
SPACE = frozenset([32, 9, 10, 13, 12, 11])
NL = frozenset([10])


# ======================================================================
# 2. The form: regions (a syntax graph) and its leaves
# ======================================================================
class Ch:
    """A character edge. base/neg: the set as WRITTEN (neg = a negated class);
    ci: case-insensitive as decided; mk: how its case was decided:
    'own' (an explicit flag: in the literal's text, or applied at a place),
    'file' (its file's weak program option i), 'open' (no flag at all).
    spelled=False for an edge made by a product: base is then the matched subset
    and narrow is the left side's case-sensitive spelling (for -i)."""
    __slots__ = ("base", "neg", "ci", "mk", "spelled", "narrow")

    def __init__(self, base, neg=False, ci=False, mk="open", spelled=True, narrow=None):
        self.base, self.neg, self.ci, self.mk = frozenset(base), neg, ci, mk
        self.spelled, self.narrow = spelled, narrow

    def eff(self):
        b = fold(self.base) if self.ci else self.base
        return U - b if self.neg else b

    def sens(self):
        if not self.spelled:
            return self.narrow
        return U - self.base if self.neg else self.base

    def copy(self):
        return Ch(self.base, self.neg, self.ci, self.mk, self.spelled, self.narrow)


class Seq:
    def __init__(self, xs): self.xs = xs
class Alt:
    def __init__(self, xs): self.xs = xs
class Rep:
    def __init__(self, x, lo, hi, greedy): self.x, self.lo, self.hi, self.greedy = x, lo, hi, greedy
class Grp:
    _n = [0]
    def __init__(self, x, num, name, gid=None):
        self.x, self.num, self.name = x, num, name
        if gid is None:
            Grp._n[0] += 1
            gid = Grp._n[0]
        self.gid = gid
class Asrt:
    def __init__(self, k): self.k = k  # A z Z mL mE b B
class Look:
    def __init__(self, x, ahead, neg, world=None): self.x, self.ahead, self.neg, self.world = x, ahead, neg, world
class Bref:
    def __init__(self, gid, ci, mk): self.gid, self.ci, self.mk = gid, ci, mk
class Hole:
    """An unresolved hole: its expression and the EXPLICIT case flag in force at it
    (True = i, False = -i, None = no explicit flag)."""
    def __init__(self, e, place): self.e, self.place = e, place
class Auto:
    """An evaluated region: a plain priority NFA (char/eps/tag/loop edges only)."""
    def __init__(self, nfa, why): self.nfa, self.why = nfa, why
class Box:
    """An & that is NOT evaluated (a side has no automaton, or a label test):
    judged on the stretch by the matcher (cond_family.md C4)."""
    def __init__(self, a, checks, why): self.a, self.checks, self.why = a, checks, why


class FormError(Exception):
    """A compile error the form raises; .kind names the limitation."""
    def __init__(self, kind, msg):
        Exception.__init__(self, "%s: %s" % (kind, msg))
        self.kind = kind


def rcopy(r):
    if isinstance(r, Ch): return r.copy()
    if isinstance(r, Seq): return Seq([rcopy(x) for x in r.xs])
    if isinstance(r, Alt): return Alt([rcopy(x) for x in r.xs])
    if isinstance(r, Rep): return Rep(rcopy(r.x), r.lo, r.hi, r.greedy)
    if isinstance(r, Grp): return Grp(rcopy(r.x), r.num, r.name, r.gid)
    if isinstance(r, Asrt): return Asrt(r.k)
    if isinstance(r, Look): return Look(rcopy(r.x), r.ahead, r.neg, r.world)
    if isinstance(r, Bref): return Bref(r.gid, r.ci, r.mk)
    if isinstance(r, Hole): return Hole(r.e, r.place)
    if isinstance(r, Auto): return Auto(r.nfa.copy(), r.why)
    if isinstance(r, Box): return Box(rcopy(r.a), [(k, rcopy(x) if k == "rx" else x, *rest) for (k, x, *rest) in r.checks], r.why)
    raise TypeError(r)


def has_nonregular(r):
    if isinstance(r, Bref) or isinstance(r, Box): return True
    if isinstance(r, (Seq, Alt)): return any(has_nonregular(x) for x in r.xs)
    if isinstance(r, (Rep, Grp, Look)): return has_nonregular(r.x)
    return False


# --- placing an explicit flag: "An explicit i at a place widens only the open edges"
def apply_flag(r, f):
    if isinstance(r, Ch):
        if r.mk in ("open", "file") or SAB == "widenown":
            if f:
                if r.spelled: r.ci = True
                elif SAB != "nowiden": r.base = fold(r.base)
            else:
                if r.spelled: r.ci = False
                else:
                    if r.mk == "file" and has_case(r.base) and r.base != r.base & r.narrow:
                        raise FormError("minus-i-over-result", "an explicit -i over the result of & or ~ whose edge "
                                        "set %s came from a weakly insensitive file: the form keeps the left side's "
                                        "spelling, so it CAN narrow (to %s), but the rule is not ruled" % (
                                            show_set(r.base), show_set(r.base & r.narrow)))
                    r.base = r.base & r.narrow
            r.mk = "own"
    elif isinstance(r, Bref):
        if r.mk in ("open", "file"):
            r.ci, r.mk = f, "own"
    elif isinstance(r, (Seq, Alt)):
        for x in r.xs: apply_flag(x, f)
    elif isinstance(r, (Rep, Grp, Look)):
        apply_flag(r.x, f)
    elif isinstance(r, Auto):
        for edges in r.nfa.E:
            for e in edges:
                if e[0] == "c": apply_flag(e[1], f)
        r.nfa.recache()
    elif isinstance(r, Box):
        raise FormError("line-4", "an & under an explicit %s whose side has no automaton (%s) cannot be formed into "
                        "one pattern" % ("i" if f else "-i", r.why))


# ======================================================================
# 3. Expressions (the predicate level) and the parser
# ======================================================================
class E:
    def __init__(self, k, *a): self.k, self.a = k, a
    def __repr__(self): return "E(%s,%r)" % (self.k, self.a)


class File:
    """A file: its program options (weak values) and its bindings."""
    def __init__(self, name, i=False, s=False, m=False):
        self.name, self.i, self.s, self.m = name, i, s, m
        self.bind = {}


class Env:
    def __init__(self):
        self.files = {}
        self.names = {}  # name -> (File, expr text or E)
        self.macros = {"any_case": ("rx", "/(?i:${rx})/")}
        self.cache = {}

    def file(self, name, **kw):
        f = File(name, **kw)
        self.files[name] = f
        return f

    def bind(self, f, name, text):
        self.names[name] = (f, text)


class Parser:
    """PCRE subset + predicate holes. One instance per literal."""
    def __init__(self, text, f, env):
        self.t, self.i, self.f, self.env = text, 0, f, env
        self.groups = []  # by number

    def peek(self, k=0):
        j = self.i + k
        return self.t[j] if j < len(self.t) else ""

    def eat(self, s):
        if self.t.startswith(s, self.i):
            self.i += len(s)
            return True
        return False

    def err(self, msg):
        raise FormError("parse", "%s at %d in %r" % (msg, self.i, self.t))

    # flags: dict ci, own (explicit?), s, m
    def regex(self, flags):
        r, flags = self.alt(flags)
        if self.i != len(self.t):
            self.err("unexpected )")
        return r

    def alt(self, flags):
        branches = []
        while True:
            r, flags = self.seq(flags)  # PCRE: an option change carries into later branches
            branches.append(r)
            if not self.eat("|"):
                break
        return (branches[0] if len(branches) == 1 else Alt(branches)), flags

    def seq(self, flags):
        xs = []
        while self.i < len(self.t) and self.peek() not in "|)":
            fl = self.flag_group()
            if fl is not None:
                flags = dict(flags, **fl)
                continue
            a = self.atom(flags)
            a = self.quant(a)
            xs.append(a)
        return (xs[0] if len(xs) == 1 else Seq(xs)), flags

    def flag_group(self):
        """(?i) (?-i) (?is-m) and the option hole (?${o}); returns a flag delta or None."""
        m = pyre.match(r"\(\?([ism]*)(?:-([ism]*))?\)", self.t[self.i:])
        if m and (m.group(1) or m.group(2) is not None):
            self.i += m.end()
            return self._delta(m.group(1), m.group(2) or "")
        if self.t.startswith("(?${", self.i):
            j = self.t.index("})", self.i)
            name = self.t[self.i + 4:j].strip()
            self.i = j + 2
            val = self.env.names[name][1].strip().strip('"')
            return self._delta(val, "")  # an i through an option hole is explicit (option-hole-explicit)
        return None

    @staticmethod
    def _delta(on, off):
        d = {}
        for c in on:
            if c == "i": d["ci"], d["own"] = True, True
            else: d[c] = True
        for c in off:
            if c == "i": d["ci"], d["own"] = False, True
            else: d[c] = False
        return d

    def mk(self, flags):
        if flags.get("own"): return "own"
        return "file" if flags["ci"] else "open"

    def ch(self, S, flags, neg=False):
        return Ch(S, neg, flags["ci"], self.mk(flags))

    def atom(self, flags):
        c = self.peek()
        if c == "(":
            return self.group(flags)
        if c == "[":
            return self.cls(flags)
        if c == ".":
            self.i += 1
            return Ch(frozenset() if flags.get("s") else NL, True, False, "open")
        if c == "^":
            self.i += 1
            return Asrt("mL" if flags.get("m") else "A")
        if c == "$":
            if self.peek(1) == "{":
                return self.hole(flags)
            self.i += 1
            return Asrt("mE" if flags.get("m") else "Z")
        if c == "\\":
            return self.escape(flags)
        if c in "*+?{" and not (c == "{" and not pyre.match(r"\{\d", self.t[self.i:])):
            self.err("nothing to repeat")
        self.i += 1
        return self.ch(frozenset([sym(c)]), flags)

    def hole(self, flags):
        j = scan_hole(self.t, self.i + 2)
        text = self.t[self.i + 2:j - 1]
        self.i = j
        place = flags["ci"] if flags.get("own") else None
        return Hole(parse_expr(text, self.f, self.env), place)

    def escape(self, flags):
        self.i += 1
        c = self.peek()
        self.i += 1
        simple = {"d": (DIGIT, False), "D": (DIGIT, True), "w": (WORD, False), "W": (WORD, True),
                  "s": (SPACE, False), "S": (SPACE, True)}
        if c in simple:
            S, neg = simple[c]
            return Ch(S, neg, flags["ci"], self.mk(flags))
        if c in "bB": return Asrt(c)
        if c == "A": return Asrt("A")
        if c == "z": return Asrt("z")
        if c == "Z": return Asrt("Z")
        if c.isdigit():
            n = int(c)
            return Bref(self.groups[n - 1].gid, flags["ci"], self.mk(flags))
        if c == "k":
            m = pyre.match(r"<(\w+)>", self.t[self.i:])
            self.i += m.end()
            g = [g for g in self.groups if g.name == m.group(1)][0]
            return Bref(g.gid, flags["ci"], self.mk(flags))
        lit = {"n": 10, "t": 9, "r": 13, "f": 12}.get(c)
        if lit is None: lit = sym(c)
        return self.ch(frozenset([lit]), flags)

    def cls(self, flags):
        self.i += 1
        neg = self.eat("^")
        S = set()
        first = True
        while True:
            c = self.peek()
            if c == "": self.err("unclosed class")
            if c == "]" and not first:
                self.i += 1
                break
            first = False
            if c == "\\":
                self.i += 1
                e = self.peek(); self.i += 1
                sets = {"d": DIGIT, "w": WORD, "s": SPACE}
                if e in sets: S |= sets[e]; continue
                if e in "DWS": S |= U - sets[e.lower()]; continue
                lo = {"n": 10, "t": 9, "r": 13, "f": 12}.get(e, sym(e))
            else:
                self.i += 1
                lo = sym(c)
            if self.peek() == "-" and self.peek(1) not in ("]", ""):
                self.i += 1
                hc = self.peek(); self.i += 1
                if hc == "\\":
                    hc = self.peek(); self.i += 1
                hi = sym(hc)
                S |= set(k for k in range(lo, hi + 1) if k in U)
            else:
                S.add(lo)
        return Ch(frozenset(S), neg, flags["ci"], self.mk(flags))

    def group(self, flags):
        t = self.t[self.i:]
        for pre, ahead, neg in (("(?=", True, False), ("(?!", True, True), ("(?<=", False, False), ("(?<!", False, True)):
            if t.startswith(pre):
                self.i += len(pre)
                r, _ = self.alt(dict(flags))
                if not self.eat(")"): self.err("unclosed look")
                return Look(r, ahead, neg)
        m = pyre.match(r"\(\?([ism]*)(?:-([ism]*))?:", t)
        if m:
            self.i += m.end()
            r, _ = self.alt(dict(flags, **self._delta(m.group(1), m.group(2) or "")))
            if not self.eat(")"): self.err("unclosed group")
            return r
        m = pyre.match(r"\(\?P?<(\w+)>", t)
        name = None
        if m:
            name = m.group(1)
            self.i += m.end()
        else:
            self.i += 1
        g = Grp(None, len(self.groups) + 1, name)
        self.groups.append(g)
        r, _ = self.alt(dict(flags))
        if not self.eat(")"): self.err("unclosed group")
        g.x = r
        return g

    def quant(self, a):
        while True:
            c = self.peek()
            if c == "*": lo, hi = 0, None; self.i += 1
            elif c == "+": lo, hi = 1, None; self.i += 1
            elif c == "?": lo, hi = 0, 1; self.i += 1
            elif c == "{":
                m = pyre.match(r"\{(\d+)(,(\d*))?\}", self.t[self.i:])
                if not m: return a
                self.i += m.end()
                lo = int(m.group(1))
                hi = lo if m.group(2) is None else (int(m.group(3)) if m.group(3) else None)
            else:
                return a
            greedy = not self.eat("?")
            a = Rep(a, lo, hi, greedy)


def parse_literal(text, flagstr, f, env):
    """A literal /text/flagstr written in file f: its letters start from f's weak
    defaults ('file' or 'open' marks); flags it writes are 'own'."""
    p = Parser(text, f, env)
    flags = {"ci": f.i, "own": False, "s": f.s, "m": f.m}
    flags.update(Parser._delta(flagstr, ""))
    return p.regex(flags)


def scan_lit(t, j):
    """j just after a literal's opening '/': the index of its closing '/'."""
    while j < len(t):
        c = t[j]
        if c == "\\": j += 2; continue
        if c == "$" and t.startswith("${", j): j = scan_hole(t, j + 2); continue
        if c == "/": return j
        j += 1
    raise FormError("parse", "unclosed literal in %r" % t)


def scan_hole(t, j):
    """j just after '${': the index just past the hole's closing '}'."""
    depth = 0
    while j < len(t):
        c = t[j]
        if c == "/": j = scan_lit(t, j + 1) + 1; continue
        if c == '"': j = t.index('"', j + 1) + 1; continue
        if c in "{[(": depth += 1
        elif c in "}])":
            if depth == 0: return j + 1
            depth -= 1
        j += 1
    raise FormError("parse", "unclosed hole in %r" % t)


def _split_top(text, sep):
    out, depth, j, start = [], 0, 0, 0
    while j < len(text):
        c = text[j]
        if c == "/": j = scan_lit(text, j + 1) + 1; continue
        if c == '"': j = text.index('"', j + 1) + 1; continue
        if c in "([{": depth += 1
        elif c in ")]}": depth -= 1
        elif depth == 0 and text.startswith(sep, j):
            out.append(text[start:j]); start = j + len(sep); j += len(sep); continue
        j += 1
    out.append(text[start:])
    return out


def parse_expr(text, f, env):
    """expr := unary ('&' unary)* ; unary := '~' unary | '!' unary | primary."""
    text = text.strip()
    parts = _split_top(text, "&")
    if len(parts) > 1:
        e = parse_expr(parts[0], f, env)
        for p in parts[1:]:
            e = E("and", e, parse_expr(p, f, env))
        return e
    if text.startswith("~"): return E("comp", parse_expr(text[1:], f, env))
    if text.startswith("!"): return E("not", parse_expr(text[1:], f, env))
    if text.startswith("/"):
        j = scan_lit(text, 1)
        if text[j + 1:].strip() and not pyre.match(r"^[ism]+$", text[j + 1:].strip()):
            raise FormError("parse", "after a literal: %r" % text)
        return E("lit", text[1:j], text[j + 1:].strip(), f)
    if text.startswith('"'): return E("str", text[1:-1], f)
    if text.startswith("["):
        return E("arr", [parse_expr(p, f, env) for p in _split_top(text[1:-1], ",")])
    m = pyre.match(r"^\(\s*(\w+)\s*(\?)?:(.*)\)$", text, pyre.S)
    if m: return E("label", m.group(1), parse_expr(m.group(3), f, env), bool(m.group(2)))
    if text.startswith("(") and text.endswith(")"): return parse_expr(text[1:-1], f, env)
    m = pyre.match(r"^(<=|<|>=|>)\s*(\d+)$", text)
    if m: return E("num", m.group(1), int(m.group(2)))
    m = pyre.match(r"^(\w+)\((.*)\)$", text, pyre.S)
    if m: return E("call", m.group(1), parse_expr(m.group(2), f, env))
    if pyre.match(r"^\w+$", text): return E("name", text, f)
    raise FormError("parse", "expression %r" % text)


# ======================================================================
# 4. Resolve (evaluate & and ~ where written) and place
# ======================================================================
class CompVal:
    def __init__(self, r): self.r = r


def resolve_region(r):
    """Fill every hole of a parsed literal: resolve its expression, apply the
    explicit flag in force at it to the finished pattern, insert."""
    if isinstance(r, Hole):
        v = resolve(r.e)
        if isinstance(v, CompVal):
            raise FormError("lone-complement", "a complement cannot be placed (filter-only)")
        if isinstance(v, tuple):
            raise FormError("label-test", "a test cannot be placed")
        v = rcopy(v)
        if r.place is not None:
            apply_flag(v, r.place)
        return v
    if isinstance(r, (Seq, Alt)): return type(r)([resolve_region(x) for x in r.xs])
    if isinstance(r, Rep): return Rep(resolve_region(r.x), r.lo, r.hi, r.greedy)
    if isinstance(r, Grp): return Grp(resolve_region(r.x), r.num, r.name, r.gid)
    if isinstance(r, Look): return Look(resolve_region(r.x), r.ahead, r.neg, r.world)
    return r


def resolve(e):
    """Resolve an expression to one pattern (a region), a CompVal, or a label test."""
    env = CUR_ENV[0]
    k = e.k
    if k == "lit":
        text, fl, f = e.a
        return resolve_region(parse_literal(text, fl, f, env))
    if k == "resolved":
        return e.a[0]
    if k == "str":
        s, f = e.a
        return Seq([Ch(frozenset([sym(c)]), False, f.i, "file" if f.i else "open") for c in s]) if s else Seq([])
    if k == "name":
        name = e.a[0]
        if name not in env.cache:  # a binding is resolved where it is WRITTEN (one-scope-rule)
            f, text = env.names[name]
            env.cache[name] = resolve(parse_expr(text, f, env)) if isinstance(text, str) else resolve(text)
        return env.cache[name]
    if k == "arr":
        return Alt([rcopy(resolve(x)) for x in e.a[0]])
    if k == "num":
        return num_region(e.a[0], e.a[1])
    if k == "comp":
        v = resolve(e.a[0])
        if isinstance(v, tuple): raise FormError("comp-on-test", "the logical not of a test is !")
        return CompVal(v)
    if k == "label":
        name, sub, opt = e.a
        return ("label", name, resolve(sub), opt, False)
    if k == "not":
        v = resolve(e.a[0])
        if not isinstance(v, tuple): raise FormError("not-on-pattern", "! applies to a test")
        return v[:4] + (not v[4],)
    if k == "call":
        name, arg = e.a
        param, body = env.macros[name]
        argv = resolve(arg)  # the argument is resolved first, in the caller's environment
        lib = File("<macro %s>" % name)
        sub = Env.__new__(Env); sub.__dict__.update(env.__dict__)
        sub.names = dict(env.names); sub.names[param] = (lib, E("resolved", argv)); sub.cache = dict(env.cache)
        sub.cache.pop(param, None)
        CUR_ENV[0] = sub
        try:
            return resolve(parse_expr(body, lib, sub))
        finally:
            CUR_ENV[0] = env
    if k == "and":
        a, b = resolve(e.a[0]), resolve(e.a[1])
        if isinstance(a, CompVal) and not isinstance(b, CompVal):
            a, b = b, a  # ~B & A = A & ~B
        if isinstance(a, CompVal) or isinstance(a, tuple):
            raise FormError("and-left", "the left of & must be a pattern")
        return make_and(a, b)
    raise FormError("expr", k)


CUR_ENV = [None]


def make_and(a, b):
    """A & B, evaluated where written: ONE product of A's priority NFA with a
    checker for B (cond_family.md C3, row 1). Falls back to a Box (judged on the
    stretch by the matcher) when a side has no automaton or B is a label test."""
    if isinstance(a, Box) and not isinstance(b, (CompVal,)) and isinstance(b, tuple):
        return Box(a.a, a.checks + [b], a.why)
    if isinstance(b, tuple):
        return Box(a, [b], "a test on a label's value")
    neg = isinstance(b, CompVal)
    br = b.r if neg else b
    if has_nonregular(a) or has_nonregular(br):
        return Box(a, [("rx", br, neg)], "a backreference")
    if SAB == "lookbox":
        return Box(a, [("rx", br, neg)], "sabotage")
    A = compile_region(desugar(a, world_all=False))
    Bd = region_dfa(br, world_all=False)
    if neg and SAB != "compnoflip":
        Bd = Bd.complement()
    nfa = product(A, [Bd], world_all=False)
    return Auto(nfa, "&")


def num_region(op, n):
    """<n etc. over a numeral (digits; leading zeros allowed): an automaton built
    directly (states = the value so far, capped)."""
    nfa = NFA()
    cap = n + 1
    st = {}
    def S(v):
        if v not in st: st[v] = nfa.st()
        return st[v]
    s0 = nfa.st()
    nfa.start, nfa.final = s0, nfa.st()
    ok = {"<": lambda v: v < n, "<=": lambda v: v <= n, ">": lambda v: v > n, ">=": lambda v: v >= n}[op]
    todo, seen = [None], set()
    while todo:
        v = todo.pop()
        src = s0 if v is None else S(v)
        if v in seen: continue
        seen.add(v)
        if v is not None and ok(v):
            nfa.E[src].append(("e", nfa.final))
        for d in range(10):
            w = min((0 if v is None else v) * 10 + d, cap)
            nfa.E[src].append(("c", Ch(frozenset([48 + d])), S(w)))
            todo.append(w)
    nfa.recache()
    return Auto(nfa, "num")


# ======================================================================
# 5. Forward: Thompson NFA
# ======================================================================
class NFA:
    def __init__(self):
        self.E = []
        self.start = self.final = None

    def st(self):
        self.E.append([])
        return len(self.E) - 1

    def copy(self):
        n = NFA()
        n.E = [[(e[0], e[1].copy()) + e[2:] if e[0] == "c" else e for e in es] for es in self.E]
        n.start, n.final = self.start, self.final
        n.recache()
        return n

    def recache(self):
        self.eff = [[(e[1].eff() if e[0] == "c" else None) for e in es] for es in self.E]

    def size(self):
        return len(self.E), sum(len(es) for es in self.E)


_LOOPID = [0]


def compile_region(r):
    n = NFA()
    n.start, n.final = n.st(), n.st()
    emit(n, r, n.start, n.final)
    n.recache()
    return n


def emit(n, r, a, b):
    if isinstance(r, Ch):
        n.E[a].append(("c", r, b))
    elif isinstance(r, Seq):
        if not r.xs:
            n.E[a].append(("e", b)); return
        cur = a
        for k, x in enumerate(r.xs):
            nxt = b if k == len(r.xs) - 1 else n.st()
            emit(n, x, cur, nxt)
            cur = nxt
    elif isinstance(r, Alt):
        for x in r.xs:
            m = n.st()
            n.E[a].append(("e", m))
            emit(n, x, m, b)
    elif isinstance(r, Rep):
        cur = a
        for _ in range(r.lo):
            m = n.st(); emit(n, r.x, cur, m); cur = m
        if r.hi is None:
            L, s0, s1 = n.st(), n.st(), n.st()
            _LOOPID[0] += 1
            lid = _LOOPID[0]
            n.E[cur].append(("e", L))
            opts = [("ls", lid, s0), ("e", b)]
            n.E[L].extend(opts if r.greedy else opts[::-1])
            emit(n, r.x, s0, s1)
            n.E[s1].append(("lb", lid, L, b))
        else:
            for _ in range(r.hi - r.lo):
                m, nx = n.st(), n.st()
                opts = [("e", m), ("e", nx)]
                n.E[cur].extend(opts if r.greedy else opts[::-1])
                emit(n, r.x, m, nx)
                cur = nx
            n.E[cur].append(("e", b))
    elif isinstance(r, Grp):
        o, c = n.st(), n.st()
        n.E[a].append(("t", (r.gid, r.name, r.num), True, o))
        emit(n, r.x, o, c)
        n.E[c].append(("t", (r.gid, r.name, r.num), False, b))
    elif isinstance(r, Asrt):
        n.E[a].append(("a", r.k, b))
    elif isinstance(r, Look):
        n.E[a].append(("l", compile_region(r.x), r.ahead, r.neg, b, r.world))
    elif isinstance(r, Bref):
        n.E[a].append(("r", r.gid, r.ci, b))
    elif isinstance(r, Auto):
        off = len(n.E)
        sub = r.nfa
        for es in sub.E:
            n.E.append([shift(e, off) for e in es])
        n.E[a].append(("e", sub.start + off))
        n.E[sub.final + off].append(("e", b))
    elif isinstance(r, Box):
        n.E[a].append(("x", r, b))
    elif isinstance(r, Hole):
        raise FormError("unresolved", "a hole reached the forward compiler")
    else:
        raise TypeError(r)


def shift(e, off):
    k = e[0]
    if k in ("c", "a", "r", "x"): return e[:-1] + (e[-1] + off,) if k != "c" else ("c", e[1].copy(), e[2] + off)
    if k == "e": return ("e", e[1] + off)
    if k == "t": return ("t", e[1], e[2], e[3] + off)
    if k == "ls": return ("ls", e[1], e[2] + off)
    if k == "lb": return ("lb", e[1], e[2] + off, e[3] + off)
    if k == "l": return ("l", e[1], e[2], e[3], e[4] + off, e[5])
    raise TypeError(e)


# ======================================================================
# 6. The backtracking matcher (PCRE leftmost-first; captures; looks; backrefs)
# ======================================================================
class Budget(Exception):
    pass


class Ctx:
    def __init__(self, s, lo, hi, limit=3_000_000):
        self.s, self.lo, self.hi, self.steps, self.limit = s, lo, hi, 0, limit
        self.syms = [sym(c) for c in s]


def isword(ctx, p):
    return ctx.lo <= p < ctx.hi and ctx.syms[p] in WORD


def asrt(ctx, k, p):
    if k == "A": return p == ctx.lo
    if k == "z": return p == ctx.hi
    if k == "Z": return p == ctx.hi or (p == ctx.hi - 1 and ctx.s[p] == "\n")
    if k == "mL": return p == ctx.lo or ctx.s[p - 1] == "\n"
    if k == "mE": return p == ctx.hi or ctx.s[p] == "\n"
    if k == "b": return isword(ctx, p - 1) != isword(ctx, p)
    if k == "B": return isword(ctx, p - 1) == isword(ctx, p)
    raise ValueError(k)


def go(n, q, pos, caps, loops, ctx, k):
    ctx.steps += 1
    if ctx.steps > ctx.limit:
        raise Budget()
    if q == n.final:
        return k(pos, caps)
    for idx, e in enumerate(n.E[q]):
        t = e[0]
        if t == "c":
            if pos < ctx.hi and ctx.syms[pos] in n.eff[q][idx]:
                if go(n, e[2], pos + 1, caps, loops, ctx, k): return True
        elif t == "e":
            if go(n, e[1], pos, caps, loops, ctx, k): return True
        elif t == "t":
            (gid, name, num), isopen, tgt = e[1], e[2], e[3]
            c2 = dict(caps)
            if isopen: c2[("o", gid)] = pos
            else: c2[gid] = (caps[("o", gid)], pos, name, num)
            if go(n, tgt, pos, c2, loops, ctx, k): return True
        elif t == "ls":
            l2 = dict(loops); l2[e[1]] = pos
            if go(n, e[2], pos, caps, l2, ctx, k): return True
        elif t == "lb":
            lid, L, ex = e[1], e[2], e[3]
            if pos != loops.get(lid) or SAB == "emptyiter":
                if go(n, L, pos, caps, loops, ctx, k): return True
            else:
                if go(n, ex, pos, caps, loops, ctx, k): return True
        elif t == "a":
            if asrt(ctx, e[1], pos):
                if go(n, e[2], pos, caps, loops, ctx, k): return True
        elif t == "l":
            sub, ahead, neg, tgt = e[1], e[2], e[3], e[4]
            got = [None]
            def kk(p2, c2, want=None):
                if want is not None and p2 != want: return False
                got[0] = c2
                return True
            if ahead:
                go(sub, sub.start, pos, caps, {}, ctx, kk)
            else:
                for j in range(pos, ctx.lo - 1, -1):
                    if go(sub, sub.start, j, caps, {}, ctx, lambda p2, c2: kk(p2, c2, pos)): break
            if (got[0] is not None) != neg:
                c3 = got[0] if (got[0] is not None and not neg) else caps
                if go(n, tgt, pos, c3, loops, ctx, k): return True
        elif t == "r":
            gid, ci, tgt = e[1], e[2], e[3]
            if gid not in caps: continue
            a0, a1 = caps[gid][0], caps[gid][1]
            w = a1 - a0
            if pos + w > ctx.hi: continue
            x, y = ctx.syms[a0:a1], ctx.syms[pos:pos + w]
            if all((u == v) or (ci and v in fold([u])) for u, v in zip(x, y)):
                if go(n, tgt, pos + w, caps, loops, ctx, k): return True
        elif t == "x":
            box, tgt = e[1], e[2]
            if not hasattr(box, "_nfa"):
                box._nfa = compile_region(box.a)
                box._chk = [(c[0], compile_region(c[1]) if c[0] == "rx" else compile_region(c[2]) if not isinstance(c[2], CompVal) else compile_region(c[2].r), c) for c in box.checks]
            p0 = pos
            def kx(p2, c2):
                for kind, cn, c in box._chk:
                    if kind == "rx":
                        ok = whole_nfa(cn, ctx.s, p0, p2) != c[2]
                    else:
                        _, name, val, opt, notf = c
                        hit = [v for g, v in c2.items() if not isinstance(g, tuple) and v[2] == name]
                        if not hit:
                            ok = opt
                        else:
                            inside = whole_nfa(cn, ctx.s, hit[0][0], hit[0][1])
                            ok = inside != isinstance(val, CompVal)
                        if notf: ok = not ok
                    if not ok: return False
                return go(n, tgt, p2, c2, loops, ctx, k)
            if go(box._nfa, box._nfa.start, pos, caps, {}, ctx, kx): return True
    return False


def whole_nfa(n, s, lo, hi):
    """Does n match s[lo:hi] whole, the stretch being its whole world?"""
    ctx = Ctx(s, lo, hi)
    return go(n, n.start, lo, {}, {}, ctx, lambda p, c: p == hi)


def m_whole(n, s):
    return whole_nfa(n, s, 0, len(s))


def m_search(n, s, start=0, anchored=False, notempty_atstart=False):
    ctx = Ctx(s, 0, len(s))
    res = [None]
    for i in range(start, len(s) + 1):
        def k(p, c, i=i):
            if notempty_atstart and i == start and p == i:
                return False
            res[0] = (i, p, c)
            return True
        if go(n, n.start, i, {}, {}, ctx, k):
            return res[0]
        if anchored:
            break
    return None


def m_findall(n, s):
    out, start, retry = [], 0, False
    while start <= len(s):
        m = m_search(n, s, start, anchored=retry, notempty_atstart=retry)
        if m is None:
            if retry:
                retry = False
                start += 1
                continue
            break
        out.append((m[0], m[1]))
        retry = m[0] == m[1]
        start = m[1]
    return out


def groups_of(c):
    out = {}
    for g, v in c.items():
        if not isinstance(g, tuple):
            out[v[3] if v[2] is None else v[2]] = (v[0], v[1])
    return out


# ======================================================================
# 7. Regular forms: desugared assertions, the checker product, the DFA
# ======================================================================
ANYSET = U
def _look(body, ahead, neg, world): return Look(body, ahead, neg, world)


def desugar(r, world_all):
    """Every assertion becomes a lookaround (so the product sees one kind of box).
    ^ \\A $ \\z \\Z (and their m forms) mean the STRETCH's ends (world=True);
    \\b \\B and written lookarounds may look outside an operand (world=world_all)."""
    if isinstance(r, Asrt):
        k = r.k
        w = Ch(WORD); nw = Ch(WORD, True)
        if k == "A": return _look(Ch(ANYSET), False, True, True)
        if k == "z": return _look(Ch(ANYSET), True, True, True)
        if k == "Z": return _look(Alt([Ch(NL, True), Seq([Ch(NL), Ch(ANYSET)])]), True, True, True)
        if k == "mL": return _look(Ch(NL, True), False, True, True)
        if k == "mE": return _look(Ch(NL, True), True, True, True)
        if k == "b":
            return Alt([Seq([_look(w, False, False, world_all), _look(w, True, True, world_all)]),
                        Seq([_look(w, False, True, world_all), _look(w, True, False, world_all)])])
        if k == "B":
            return Alt([Seq([_look(w, False, False, world_all), _look(w, True, False, world_all)]),
                        Seq([_look(w, False, True, world_all), _look(w, True, True, world_all)])])
    if isinstance(r, Look):
        return Look(desugar(r.x, world_all), r.ahead, r.neg, world_all if r.world is None else r.world)
    if isinstance(r, (Seq, Alt)): return type(r)([desugar(x, world_all) for x in r.xs])
    if isinstance(r, Rep): return Rep(desugar(r.x, world_all), r.lo, r.hi, r.greedy)
    if isinstance(r, Grp): return Grp(desugar(r.x, world_all), r.num, r.name, r.gid)
    return r


def partition(sets):
    blocks = [frozenset(U)]
    for S in sets:
        S = frozenset(S)
        nb = []
        for b in blocks:
            i, d = b & S, b - S
            if i: nb.append(i)
            if d: nb.append(d)
        blocks = nb
    return blocks


class DFA:
    def __init__(self, blocks):
        self.blocks = blocks
        self.cls = {}
        for i, b in enumerate(blocks):
            for c in b: self.cls[c] = i
        self.T, self.acc = [], []
        self.q0 = 0

    def step(self, q, c):
        return self.T[q][self.cls[c]]

    def finish(self):
        n = len(self.T)
        rev = [set() for _ in range(n)]
        for q in range(n):
            for t in self.T[q]: rev[t].add(q)
        live = set(q for q in range(n) if self.acc[q])
        todo = list(live)
        while todo:
            q = todo.pop()
            for p in rev[q]:
                if p not in live: live.add(p); todo.append(p)
        self.dead = [q not in live for q in range(n)]
        return self

    def complement(self):
        d = DFA(self.blocks)
        d.T = [list(t) for t in self.T]
        d.acc = [not a for a in self.acc]
        return d.finish()

    def reach(self):
        seen, todo = {self.q0}, [self.q0]
        while todo:
            q = todo.pop()
            for t in self.T[q]:
                if t not in seen: seen.add(t); todo.append(t)
        return frozenset(seen)

    def minimize(self):
        n = len(self.T)
        part = [int(a) for a in self.acc]
        while True:
            sig = {}
            new = []
            for q in range(n):
                key = (part[q], tuple(part[t] for t in self.T[q]))
                new.append(sig.setdefault(key, len(sig)))
            if len(sig) == len(set(part)):
                break
            part = new
        m = DFA(self.blocks)
        k = len(set(part))
        m.T = [None] * k
        m.acc = [False] * k
        for q in range(n):
            m.T[part[q]] = [part[t] for t in self.T[q]]
            m.acc[part[q]] = self.acc[q]
        m.q0 = part[self.q0]
        return m.finish()


class Blowup(Exception):
    pass


DET_CAP = [200000]


def eps_targets(e):
    k = e[0]
    if k == "e": return [e[1]]
    if k == "t": return [] if SAB == "detnoeps" else [e[3]]
    if k == "ls": return [e[2]]
    if k == "lb": return [e[2], e[3]]
    return None


def determinize(n):
    """Subset construction of a plain NFA (char/eps/tag/loop edges)."""
    sets = [n.eff[q][i] for q in range(len(n.E)) for i, e in enumerate(n.E[q]) if e[0] == "c"]
    blocks = partition(sets)
    d = DFA(blocks)
    reps = [next(iter(b)) for b in blocks]

    def close(S):
        out, todo = set(S), list(S)
        while todo:
            q = todo.pop()
            for e in n.E[q]:
                ts = eps_targets(e)
                if ts is None:
                    if e[0] != "c": raise FormError("not-plain", "edge %s in a plain NFA" % e[0])
                    continue
                for t in ts:
                    if t not in out: out.add(t); todo.append(t)
        return frozenset(out)

    start = close({n.start})
    ids = {start: 0}
    order = [start]
    d.T.append(None); d.acc.append(n.final in start)
    i = 0
    while i < len(order):
        S = order[i]
        row = []
        for b, c in zip(blocks, reps):
            nxt = set()
            for q in S:
                for j, e in enumerate(n.E[q]):
                    if e[0] == "c" and c in n.eff[q][j]:
                        nxt.add(e[2])
            T = close(nxt)
            if T not in ids:
                ids[T] = len(order); order.append(T)
                d.T.append(None); d.acc.append(n.final in T)
                if len(order) > DET_CAP[0]: raise Blowup("DFA over %d states" % DET_CAP[0])
            row.append(ids[T])
        d.T[i] = row
        i += 1
    return d.finish()


def region_dfa(r, world_all):
    """The DFA of a region judged as a whole (its stretch is its world)."""
    A = compile_region(desugar(r, world_all))
    return determinize(product(A, [], world_all))


def look_dfa(sub, ahead):
    """A lookaround body's DFA: ahead, X (accept = a prefix matched); behind,
    (?s:.)*X read at the point. Nested lookarounds inside a body: not built."""
    for es in sub.E:
        for e in es:
            if e[0] in ("l", "a", "r", "x"):
                raise FormError("nested-look", "a lookaround inside a lookaround body (not built in the spike)")
    if ahead:
        return determinize(sub)
    n = NFA()
    n.E = [list(es) for es in sub.E]
    s = n.st()
    n.E[s] = [("c", Ch(ANYSET), s), ("e", sub.start)]
    n.start, n.final = s, sub.final
    n.recache()
    return determinize(n)


def product(A, checkers, world_all):
    """THE construction (cond_family.md C3): A's priority NFA run in product with
    deterministic checkers. Product state = (A state, lookbehind checker state-sets,
    pending lookahead obligations, &-checker states, taint). The output is a plain
    priority NFA whose paths are A's paths, in A's order, that every checker admits.
    - a lookahead (?=X)/(?!X) starts an obligation (row 2: start at p, read when X's
      DFA accepts or dies); at the stretch end a pending one is decided by the world
      (world=True: the stretch is all there is) or is the operand-context error;
    - a lookbehind reads a checker started at the stretch start on (?s:.)*X (row 3);
      when the operand may look before its start (world=False) the checker starts in
      every state reachable, and a mixed answer is the operand-context error;
    - an & checker starts at the stretch start and is read at the end (row 1)."""
    lbs, lbi, las = [], {}, {}
    for es in A.E:
        for e in es:
            if e[0] == "l":
                sub, ahead, world = e[1], e[2], e[5]
                if ahead:
                    if id(sub) not in las: las[id(sub)] = look_dfa(sub, True)
                elif id(sub) not in lbi:
                    lbi[id(sub)] = len(lbs)
                    d = look_dfa(sub, False)
                    lbs.append((d, world))
            elif e[0] in ("r", "x"):
                raise FormError("no-automaton", "a backreference or an unevaluated & has no automaton")
            elif e[0] == "a":
                raise FormError("internal", "assertion not desugared")
    dfas = [d for d, _ in lbs] + list(las.values()) + list(checkers)
    sets = [A.eff[q][i] for q in range(len(A.E)) for i, e in enumerate(A.E[q]) if e[0] == "c"]
    for d in dfas:
        sets.extend(d.blocks)
    blocks = partition(sets if SAB != "minterm" else sets[:1])
    reps = {b: next(iter(b)) for b in blocks}
    out = NFA()
    out.start = out.st()
    FINAL = out.st()
    out.final = FINAL
    lb0 = tuple(frozenset([d.q0]) if world else d.reach() for d, world in lbs)
    key0 = (A.start, lb0, frozenset(), tuple(c.q0 for c in checkers), False)
    ids = {key0: out.start}
    todo = [key0]
    errs = []

    def sid(key):
        if key not in ids:
            ids[key] = out.st()
            todo.append(key)
            if len(ids) > DET_CAP[0]: raise Blowup("product over %d states" % DET_CAP[0])
        return ids[key]

    while todo:
        key = todo.pop()
        q, lbst, obl, bq, taint = key
        me = ids[key]
        if q == A.final:
            ok = True
            for (did, oq, neg, world) in obl:
                if world:
                    if not neg: ok = False
                else:
                    errs.append("a lookahead may read past the operand's end")
                    ok = False
            for c, s in zip(checkers, bq):
                if not c.acc[s]: ok = False
            if ok and taint:
                errs.append("a lookbehind may read before the operand's start")
            if ok:
                out.E[me].append(("e", FINAL))
            continue
        edges = A.E[q]
        if SAB == "prodorder":
            edges = edges[::-1]
        for j, e in enumerate(edges):
            if SAB == "prodorder":
                j = len(edges) - 1 - j
            t = e[0]
            if t == "e":
                out.E[me].append(("e", sid((e[1], lbst, obl, bq, taint))))
            elif t == "t":
                out.E[me].append(("t", e[1], e[2], sid((e[3], lbst, obl, bq, taint))))
            elif t == "ls":
                out.E[me].append(("ls", e[1], sid((e[2], lbst, obl, bq, taint))))
            elif t == "lb":
                out.E[me].append(("lb", e[1], sid((e[2], lbst, obl, bq, taint)), sid((e[3], lbst, obl, bq, taint))))
            elif t == "l":
                sub, ahead, neg, tgt, world = e[1], e[2], e[3], e[4], e[5]
                if ahead:
                    d = las[id(sub)]
                    did = id(sub)
                    if d.acc[d.q0]: alive = not neg; o2 = obl
                    elif d.dead[d.q0]: alive = neg; o2 = obl
                    else: alive = True; o2 = obl | {(did, d.q0, neg, world)}
                    if alive:
                        out.E[me].append(("e", sid((tgt, lbst, o2, bq, taint))))
                else:
                    i = lbi[id(sub)]
                    d = lbs[i][0]
                    accs = set(d.acc[x] for x in lbst[i])
                    if len(accs) == 2:
                        out.E[me].append(("e", sid((tgt, lbst, obl, bq, True))))
                    elif accs.pop() != neg:
                        out.E[me].append(("e", sid((tgt, lbst, obl, bq, taint))))
            elif t == "c":
                S = A.eff[q][j]
                groups = {}
                for b in blocks:
                    if not (b <= S):
                        continue
                    c = reps[b]
                    nl = tuple(frozenset(lbs[i][0].step(x, c) for x in st) for i, st in enumerate(lbst))
                    o2, dead = set(), False
                    for (did, oq, neg, world) in obl:
                        d = las[did]
                        nq = d.step(oq, c)
                        if d.acc[nq]:
                            if neg: dead = True; break
                        elif d.dead[nq]:
                            if not neg: dead = True; break
                        else:
                            o2.add((did, nq, neg, world))
                    if dead:
                        continue
                    nb = tuple(ck.step(s, c) for ck, s in zip(checkers, bq))
                    if any(ck.dead[s] for ck, s in zip(checkers, nb)):
                        continue
                    k2 = (e[2], nl, frozenset(o2), nb, taint)
                    groups.setdefault(k2, set()).update(b)
                for k2, cs in groups.items():
                    ch = e[1]
                    out.E[me].append(("c", Ch(frozenset(cs), False, False, ch.mk, False, ch.sens()), sid(k2)))
            else:
                raise FormError("internal", t)
    if errs:
        raise FormError("operand-context", errs[0])
    out.recache()
    return trim(out)


def trim(n):
    """Drop states that cannot reach the final state; renumber."""
    rev = [set() for _ in n.E]
    for q, es in enumerate(n.E):
        for e in es:
            for t in edge_targets(e): rev[t].add(q)
    live, todo = {n.final}, [n.final]
    while todo:
        q = todo.pop()
        for p in rev[q]:
            if p not in live: live.add(p); todo.append(p)
    if n.start not in live:
        m = NFA(); m.start, m.final = m.st(), m.st(); m.recache(); return m
    keep = sorted(live)
    ren = {q: i for i, q in enumerate(keep)}
    m = NFA()
    for q in keep:
        es = []
        for e in n.E[q]:
            ts = edge_targets(e)
            if all(t in live for t in ts):
                es.append(retarget(e, ren))
            elif e[0] == "lb":
                # one arm of an empty-iteration check died: keep the live arm
                es.append(retarget(e, {**ren, **{t: ren[[x for x in ts if x in live][0]] for t in ts if t not in live}}) if any(t in live for t in ts) else None)
                if es[-1] is None: es.pop()
        m.E.append(es)
    m.start, m.final = ren[n.start], ren[n.final]
    m.recache()
    return m


def edge_targets(e):
    k = e[0]
    if k == "c": return [e[2]]
    if k == "e": return [e[1]]
    if k == "t": return [e[3]]
    if k == "ls": return [e[2]]
    if k == "lb": return [e[2], e[3]]
    if k in ("a", "r", "x"): return [e[-1]]
    if k == "l": return [e[4]]
    raise TypeError(e)


def retarget(e, ren):
    k = e[0]
    if k == "c": return ("c", e[1], ren[e[2]])
    if k == "e": return ("e", ren[e[1]])
    if k == "t": return ("t", e[1], e[2], ren[e[3]])
    if k == "ls": return ("ls", e[1], ren[e[2]])
    if k == "lb": return ("lb", e[1], ren[e[2]], ren[e[3]])
    return e[:-1] + (ren[e[-1]],)


def whole_dfa(r):
    """WHOLE by the DFA (the forward regular form; the text is the world)."""
    d = region_dfa(r, world_all=True)
    return lambda s: _dfa_run(d, s)


def _dfa_run(d, s):
    q = d.q0
    for ch in s:
        q = d.step(q, sym(ch))
    return d.acc[q]


# ======================================================================
# 8. Back to text: the predicate spelling (unevaluated) and PCRE text
# ======================================================================
def show_set(S):
    S = frozenset(S)
    if S == U: return r"[\s\S]"
    if S == U - NL: return "."
    if OTHER in S:
        return "[^" + _ranges(U - S) + "]"
    if len(S) == 1:
        return _esc(next(iter(S)), False)
    if S == DIGIT: return r"\d"
    if S == WORD: return r"\w"
    return "[" + _ranges(S) + "]"


def _esc(c, incls):
    if c == OTHER: return ""
    if c == 10: return r"\n"
    if c == 9: return r"\t"
    if c == 13: return r"\r"
    if c == 12: return r"\f"
    if c == 11: return r"\x0b"
    if c < 32 or c == 127: return "\\x%02x" % c
    ch = chr(c)
    if c > 127: return "\\x{%x}" % c
    special = "\\]^-[" if incls else "\\.^$|?*+()[]{}/"
    return "\\" + ch if ch in special else ch


def _ranges(S):
    cs = sorted(c for c in S if c != OTHER)
    out, i = [], 0
    while i < len(cs):
        j = i
        while j + 1 < len(cs) and cs[j + 1] == cs[j] + 1: j += 1
        if j - i >= 2: out.append(_esc(cs[i], True) + "-" + _esc(cs[j], True))
        else: out.extend(_esc(cs[k], True) for k in range(i, j + 1))
        i = j + 1
    return "".join(out)


def ch_text(c, file_ci=None):
    """A character edge as text, with its case mark: own case-insensitive ->
    (?i:..); own (or made) case-sensitive with letters -> (?-i:..); a 'file' edge
    prints bare when the printer is inside its own file (predicate spelling),
    else (?i:..); open -> bare."""
    if c.spelled:
        body = ("[^" + _ranges(c.base) + "]" if c.base else r"[\s\S]") if c.neg else show_set(c.base)
        if c.neg and c.base == NL: body = "."
        if c.neg and c.base in (DIGIT, WORD) : body = r"\D" if c.base == DIGIT else r"\W"
    else:
        body = show_set(c.base)
    letters = has_case(c.sens()) if c.spelled else has_case(c.base) and fold(c.base) != c.base
    if c.mk == "own":
        if c.ci and c.spelled: return ("(?i:%s)" % body)
        if letters and SAB != "printflag": return "(?-i:%s)" % body
        return body
    if c.mk == "file":
        if file_ci: return body
        return "(?i:%s)" % body if (c.ci and c.spelled) else body
    return body


class Printer:
    def __init__(self, file_ci=None):
        self.file_ci = file_ci
        self.num = {}

    def number(self, r):
        if isinstance(r, Grp):
            self.num[r.gid] = len(self.num) + 1
            self.number(r.x)
        elif isinstance(r, (Seq, Alt)):
            for x in r.xs: self.number(x)
        elif isinstance(r, (Rep, Look)):
            self.number(r.x)
        elif isinstance(r, Box):
            self.number(r.a)

    def text(self, r):
        self.number(r)
        return self.p(r, 0)

    def p(self, r, prec):
        # prec: 0 alt context, 1 seq context, 2 atom context
        if isinstance(r, Ch):
            return ch_text(r, self.file_ci)
        if isinstance(r, Seq):
            s = "".join(self.p(x, 1) for x in r.xs)
            if not r.xs: return "(?:)" if prec == 2 else ""
            return "(?:%s)" % s if prec == 2 and len(r.xs) > 1 else s
        if isinstance(r, Alt):
            s = "|".join(self.p(x, 0) for x in r.xs)
            return "(?:%s)" % s if prec >= 1 else s
        if isinstance(r, Rep):
            q = {(0, None): "*", (1, None): "+", (0, 1): "?"}.get((r.lo, r.hi))
            if q is None:
                q = "{%d}" % r.lo if r.hi == r.lo else "{%d,%s}" % (r.lo, "" if r.hi is None else r.hi)
            return self.p(r.x, 2) + q + ("" if r.greedy else "?")
        if isinstance(r, Grp):
            inner = self.p(r.x, 0)
            return "(?<%s>%s)" % (r.name, inner) if r.name else "(%s)" % inner
        if isinstance(r, Asrt):
            return {"A": "^", "z": r"\z", "Z": "$", "mL": "(?m:^)", "mE": "(?m:$)", "b": r"\b", "B": r"\B"}[r.k]
        if isinstance(r, Look):
            return "(?%s%s%s)" % ("" if r.ahead else "<", "!" if r.neg else "=", self.p(r.x, 0))
        if isinstance(r, Bref):
            t = "\\%d" % self.num[r.gid] if r.gid in self.num else "(?!)"
            return "(?i:%s)" % t if (r.ci and r.mk == "own") else t
        if isinstance(r, Auto):
            t = elim_text(r.nfa)
            return "(?:%s)" % t if prec >= 1 else t
        if isinstance(r, Box):
            raise FormError("box-text", "an unevaluated & (%s) has no PCRE text" % r.why)
        if isinstance(r, Hole):
            inner = expr_text(r.e)
            if r.place is None: return "${%s}" % inner
            return "(?%s:${%s})" % ("i" if r.place else "-i", inner)
        raise TypeError(r)


def expr_text(e):
    """The predicate spelling of an unevaluated expression (the round-trip printer)."""
    k = e.k
    if k == "lit":
        text, fl, f = e.a
        r = Parser(text, f, CUR_ENV[0]).regex({"ci": f.i, "own": False, "s": f.s, "m": f.m, **Parser._delta(fl, "")})
        return "/" + Printer(file_ci=f.i).text(r).replace("/", "\\/") + "/"
    if k == "and": return "%s & %s" % (expr_text(e.a[0]), expr_text(e.a[1]))
    if k == "comp": return "~" + expr_text(e.a[0])
    if k == "not": return "!" + expr_text(e.a[0])
    if k == "name": return e.a[0]
    if k == "str": return '"%s"' % e.a[0]
    if k == "num": return "%s%d" % e.a
    if k == "arr": return "[" + ", ".join(expr_text(x) for x in e.a[0]) + "]"
    if k == "label": return "(%s %s: %s)" % (e.a[0], "?" if e.a[2] else "", expr_text(e.a[1]))
    if k == "call": return "%s(%s)" % (e.a[0], expr_text(e.a[1]))
    raise TypeError(k)


# --- state elimination (PCRE text of an automaton region), priority-ordered ----
def R_eps(): return ("eps",)
def R_seq(a, b):
    if a[0] == "eps": return b
    if b[0] == "eps": return a
    xs = (a[1] if a[0] == "seq" else [a]) + (b[1] if b[0] == "seq" else [b])
    return ("seq", xs)
def R_alt(xs):
    flat = []
    for x in xs:
        flat.extend(x[1] if x[0] == "alt" else [x])
    out = []
    for x in flat:
        if x not in out: out.append(x)
    return out[0] if len(out) == 1 else ("alt", out)
def R_star(x, greedy):
    if x[0] == "eps": return x
    return ("star", x, greedy)


def r_text(x, prec=0):
    k = x[0]
    if k == "eps": return "(?:)" if prec == 2 else ""
    if k == "set": return ch_text(x[1])
    if k == "seq":
        s = "".join(r_text(y, 1) for y in x[1])
        return "(?:%s)" % s if prec == 2 else s
    if k == "alt":
        xs = x[1]
        if ("eps",) in xs and len(xs) == 2:
            other = xs[0] if xs[1] == ("eps",) else xs[1]
            return r_text(other, 2) + ("?" if xs[1] == ("eps",) else "??")
        s = "|".join(r_text(y, 0) for y in xs)
        return "(?:%s)" % s if prec >= 1 else s
    if k == "star":
        return r_text(x[1], 2) + ("*" if x[2] or SAB == "elimlazy" else "*?")
    raise TypeError(k)


def elim_text(n, stats=None):
    """Ordered state elimination: each state's out-edges keep A's priority order;
    a self-loop first is a greedy star, last a lazy one; mixed is recorded."""
    out = {q: [] for q in range(len(n.E))}
    for q, es in enumerate(n.E):
        for i, e in enumerate(es):
            k = e[0]
            if k == "c": out[q].append((("set", e[1]), e[2]))
            elif k == "e": out[q].append((R_eps(), e[1]))
            elif k == "t": out[q].append((R_eps(), e[3]))
            elif k == "ls": out[q].append((R_eps(), e[2]))
            elif k == "lb": out[q].append((R_eps(), e[2]))
            else: raise FormError("elim", "edge %s" % k)
    S0, F = "S0", n.final
    out[S0] = [(R_eps(), n.start)]
    mixed = [0]
    states = [q for q in range(len(n.E)) if q != F]
    while states:
        def deg(q):
            ins = sum(1 for p in out for (_, t) in out[p] if t == q and p != q)
            return ins * max(1, len([1 for (_, t) in out[q] if t != q]))
        q = min(states, key=deg)
        states.remove(q)
        es = out.pop(q)
        selfi = [i for i, (_, t) in enumerate(es) if t == q]
        exits = [(l, t) for (l, t) in es if t != q]
        if selfi:
            loop = R_alt([es[i][0] for i in selfi])
            exi = [i for i, (_, t) in enumerate(es) if t != q]
            greedy = not exi or min(selfi) < min(exi)
            if exi and not (max(selfi) < min(exi) or min(selfi) > max(exi)):
                mixed[0] += 1
            st = R_star(loop, greedy)
            cont = [(R_seq(st, l), t) for (l, t) in exits]
        else:
            cont = exits
        for p in out:
            new = []
            for (l, t) in out[p]:
                if t == q:
                    new.extend((R_seq(l, c), t2) for (c, t2) in cont)
                else:
                    new.append((l, t))
            merged = []
            for (l, t) in new:
                if merged and merged[-1][1] == t:
                    merged[-1] = (R_alt([merged[-1][0], l]), t)
                else:
                    merged.append((l, t))
            out[p] = merged
    fin = [l for (l, t) in out[S0] if t == F]
    if not fin:
        return "(?!)"
    if stats is not None: stats["mixed"] = mixed[0]
    return r_text(R_alt(fin))


# ======================================================================
# 9. Programs: the three modes
# ======================================================================
class Program:
    def __init__(self, env, text, f):
        CUR_ENV[0] = env
        self.env, self.text, self.f = env, text, f
        self.expr = parse_expr(text, f, env)
        self.region = resolve(self.expr)
        if isinstance(self.region, CompVal):
            raise FormError("lone-complement", "a program that is a lone complement")
        if isinstance(self.region, tuple):
            raise FormError("label-test", "a program that is a lone test")
        self.nfa = compile_region(self.region)

    def whole(self, s): return m_whole(self.nfa, s)
    def searched(self, s):
        m = m_search(self.nfa, s)
        return None if m is None else (s[m[0]:m[1]], m[0])
    def findall(self, s): return [(s[a:b], a) for a, b in m_findall(self.nfa, s)]


def unesc(t):
    return t.replace("\\n", "\n")
