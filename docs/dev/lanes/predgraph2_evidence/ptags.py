#!/usr/bin/env python3
"""ptags.py -- lane predgraph2: a SPIKE of capture tags (labels) through the graph
form's operations, determinized to a tagged DFA (TDFA), against libpcre2.

PROTOTYPE, NOT PRODUCT. Nothing here rules; the final design may differ.

The question (the owner, 2026-11-30): can labels be carried through `&`, `~`,
lookaround checkers and operand anchors, and still compile to a DFA, PCRE2-exact?

Built here (a fresh, small construction; the ideas are those of
docs/dev/lanes/predgraph1_evidence/pgraph.py's `product` and
studies/dfacap_spike/tdfa.py's closure and TDFA, re-written so that a thread may
carry a nested checker state; neither file is imported):

  RxM    one rx operand: a tagged priority NFA (Thompson; ENTER/BACK loops in
         PCRE's KET form with the empty-iteration rule carried by the closure's
         visited key, as in tdfa.py). A written lookahead `(?=X)`/`(?!X)` is a
         TAGGED OBLIGATION carried by the thread: X's own ordered thread list,
         cut after its first accept (a lookahead is first-match and atomic), plus
         a SHADOW set (tags written later on the path, which the lookahead's
         values must not overwrite when it resolves later).
  AndM   `A & B`: a thread is (A thread, B checker state); the B checker state is
         B's ORDERED thread list WITH B's tags, started at the stretch start.
         Pairs are ordered A first, then B (left decides: "P's first path with
         every path of Q, then P's next"). B's labels = the first B thread (in
         B's order) that accepts where A's path ends = B's first whole path on
         the stretch. Dedup key = (A key, B list keys).
         `A & ~B`: B built UNTAGGED; accept iff no B thread accepts; no B labels
         can exist (~ cancels labels beneath it).
  Top    the search driver: leftmost start, first accepting thread wins and
         prunes every lower-priority thread (and the start loop); WHOLE mode:
         anchored, the first thread accepting at the end.
  TDFA   subset construction over the Top's state: the nested thread structure
         with every tag value replaced by a canonical value class; a class is a
         register; transitions carry set/copy ops (the as-built Laurikari-style
         allocation of capspike; F4's copy removal is NOT applied).

Two tag semantics: `capture` (PCRE's carried value; libpcre2 is its oracle) and
`label` (core/labels/labels-vs-captures: "a label read after a loop is the last
pass's own value, unset where that pass did not set it" = every pass resets the
tags inside it; the definition backtracker is its oracle).

Oracles: libpcre2 (studies/andspike/p2cb.py, read-only import; the system
libpcre2-8.so.0 unless ANDSPIKE_PCRE2 is set): WHOLE via the PCRE spelling
`^(?:(?=(?:B)\\z)(?:A))\\z` (nested), SEARCHED via a callout enumerating A's ends
in A's order and a PCRE2 run of `(?:B)\\z` on each stretch; and BT, a CPS
backtracker that runs the documents' definition directly (independent code).

Run: python3 -I ptags.py [all|quick|nosab]; last line RESULT: PASS|FAIL; exit
status non-zero iff FAIL. PTAGS_SABOTAGE=<name> plants one defect (SABOTAGES).
PCRE2 source is off-limits (D181).
"""
import itertools
import os
import random
import subprocess
import sys
import time

sys.setrecursionlimit(100000)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
ANDSPIKE = os.path.join(ROOT, "studies", "andspike")
SYSLIB = "/usr/lib/x86_64-linux-gnu/libpcre2-8.so.0"
if "ANDSPIKE_PCRE2" not in os.environ and os.path.exists(SYSLIB):
    os.environ["ANDSPIKE_PCRE2"] = SYSLIB
SAB = os.environ.get("PTAGS_SABOTAGE", "")
SABOTAGES = {
    "mlast": "at an accept, a later (lower-priority) path replaces the earlier one (last wins), so B's labels are its last path's",
    "bprefix": "B is judged as a prefix of the stretch (an earlier accept of B is kept), not whole",
    "compnoflip": "a complement checker does not invert its accept",
    "nopop": "every generated operand is one that never holds (the population guards must notice)",
    "bdedup": "an & thread's dedup key drops B's checker state (A's key only)",
    "compleak": "a complement checker is built tagged and reports B's first live thread's labels",
    "looklast": "a positive lookahead resolves on any accepting body thread, ignoring higher-priority live ones",
    "lookshadow": "a lookahead resolving late overwrites tags the path wrote after it started",
    "nonorm": "pure duplicate lookahead obligations are kept (no merge)",
    "purestrict": "a lookahead that can write no label still waits for its first path (as if it had labels)",
    "noreset": "label mode does not reset a pass's tags",
    "nocopy": "the TDFA drops register copies from its transition ops",
    "prio": "the operand closure explores alternatives in reverse order and flips greedy/lazy loops",
    "btprio": "the definition backtracker tries alternatives in reverse order",
    "premisebad": "the premise runs predgraph1's model under its prodorder plant",
}
DEFAULT_CAP = 6000
WORK = [0, None]  # closure node visits so far, and the budget (None = unlimited)


class Unsupported(Exception):
    pass


class OperandContext(Exception):
    """A lookahead still pending where an operand's stretch ends: its answer (and
    its labels) would depend on text outside the stretch (core/filters/operand-context)."""


class TooBig(Exception):
    pass


# ======================================================================
# 1. Parser (a PCRE subset; byte alphabet)
# ======================================================================
ALL = frozenset(range(256))
NOTNL = ALL - {10}
DIGIT = frozenset(range(48, 58))
WORD = frozenset(list(range(48, 58)) + list(range(65, 91)) + list(range(97, 123)) + [95])
SPACE = frozenset([9, 10, 11, 12, 13, 32])


class Parser:
    """AST: ('set', S) ('cat', [..]) ('alt', [..]) ('cap', gid, sub) ('rep', sub, lo, hi, greedy)
    ('bos',) ('eos',) ('look', neg, sub). Group ids are global (gidoff + local number)."""

    def __init__(self, text, gidoff):
        self.t, self.i, self.gidoff, self.ng = text, 0, gidoff, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def parse(self):
        a = self.alt()
        if self.i != len(self.t):
            raise Unsupported("trailing text at %d" % self.i)
        return a

    def alt(self):
        xs = [self.seq()]
        while self.peek() == "|":
            self.i += 1
            xs.append(self.seq())
        return xs[0] if len(xs) == 1 else ("alt", xs)

    def seq(self):
        xs = []
        while self.peek() not in (None, "|", ")"):
            xs.append(self.quant(self.atom()))
        return ("cat", xs)

    def esc(self, in_class=False):
        c = self.t[self.i]
        self.i += 1
        m = {"d": DIGIT, "w": WORD, "s": SPACE}
        if c in m:
            return m[c]
        if c in "DWS":
            return ALL - m[c.lower()]
        if c == "n":
            return frozenset([10])
        if c in "zA" and not in_class:
            return c
        if c.isalnum():
            raise Unsupported("escape \\" + c)
        return frozenset([ord(c)])

    def atom(self):
        c = self.t[self.i]
        self.i += 1
        if c == "(":
            if self.t.startswith("?:", self.i):
                self.i += 2
                a = self.alt()
            elif self.t.startswith("?=", self.i) or self.t.startswith("?!", self.i):
                neg = self.t[self.i + 1] == "!"
                self.i += 2
                a = ("look", neg, self.alt())
            elif self.t.startswith("?<=", self.i) or self.t.startswith("?<!", self.i):
                raise Unsupported("lookbehind (not built)")
            elif self.t.startswith("?<", self.i) or self.t.startswith("?P<", self.i):
                j = self.t.index(">", self.i)
                self.i = j + 1
                self.ng += 1
                g = self.gidoff + self.ng
                a = ("cap", g, self.alt())
            elif self.peek() == "?":
                raise Unsupported("group syntax")
            else:
                self.ng += 1
                g = self.gidoff + self.ng
                a = ("cap", g, self.alt())
            if self.peek() != ")":
                raise Unsupported("missing )")
            self.i += 1
            return a
        if c == "[":
            neg = self.peek() == "^"
            if neg:
                self.i += 1
            S = set()
            first = True
            while self.peek() != "]" or first:
                first = False
                if self.peek() is None:
                    raise Unsupported("open class")
                if self.peek() == "\\":
                    self.i += 1
                    S |= self.esc(True)
                    continue
                lo = ord(self.t[self.i])
                self.i += 1
                if self.peek() == "-" and self.i + 1 < len(self.t) and self.t[self.i + 1] != "]":
                    hi = ord(self.t[self.i + 1])
                    self.i += 2
                    S |= set(range(lo, hi + 1))
                else:
                    S.add(lo)
            self.i += 1
            return ("set", frozenset(ALL - S if neg else S))
        if c == ".":
            return ("set", NOTNL)
        if c == "^":
            return ("bos",)
        if c == "$":
            return ("eos",)
        if c == "\\":
            r = self.esc()
            if r == "A":
                return ("bos",)
            if r == "z":
                return ("eos",)
            return ("set", r)
        if c in "*+?{":
            raise Unsupported("quantifier without atom")
        return ("set", frozenset([ord(c)]))

    def quant(self, a):
        c = self.peek()
        if c is None or c not in "*+?{":
            return a
        if a[0] in ("bos", "eos", "look"):
            raise Unsupported("quantified assertion")
        if c == "{":
            j = self.t.index("}", self.i)
            body = self.t[self.i + 1:j]
            self.i = j + 1
            if "," in body:
                x, y = body.split(",")
                lo, hi = int(x), (int(y) if y else None)
            else:
                lo = hi = int(body)
        else:
            self.i += 1
            lo, hi = {"*": (0, None), "+": (1, None), "?": (0, 1)}[c]
        greedy = True
        if self.peek() == "?":
            self.i += 1
            greedy = False
        elif self.peek() == "+":
            raise Unsupported("possessive")
        return ("rep", a, lo, hi, greedy)


def ast_tags(a):
    """Every tag a subtree can write (groups inside, lookahead bodies included)."""
    k = a[0]
    if k == "cap":
        return {2 * a[1], 2 * a[1] + 1} | ast_tags(a[2])
    if k in ("cat", "alt"):
        out = set()
        for x in a[1]:
            out |= ast_tags(x)
        return out
    if k == "rep":
        return ast_tags(a[1])
    if k == "look":
        return ast_tags(a[2])
    return set()


def look_gids(a, inside=False):
    """Group ids written inside a lookahead body."""
    k = a[0]
    if k == "cap":
        return ({a[1]} if inside else set()) | look_gids(a[2], inside)
    if k in ("cat", "alt"):
        out = set()
        for x in a[1]:
            out |= look_gids(x, inside)
        return out
    if k == "rep":
        return look_gids(a[1], inside)
    if k == "look":
        return look_gids(a[2], True)
    return set()


def prog_look_gids(tree):
    if tree[0] == "rx":
        return look_gids(tree[2])
    if tree[0] == "comp":
        return set()
    return prog_look_gids(tree[1]) | prog_look_gids(tree[2])


def ast_has(a, kinds):
    k = a[0]
    if k in kinds:
        return True
    if k in ("cat", "alt"):
        return any(ast_has(x, kinds) for x in a[1])
    if k == "rep":
        return ast_has(a[1], kinds)
    if k == "cap":
        return ast_has(a[2], kinds)
    if k == "look":
        return ast_has(a[2], kinds)
    return False


# ======================================================================
# 2. Programs: ('rx', text) | ('and', A, B) | ('comp', X)   (comp only right of &)
# ======================================================================
class Prog:
    """A parsed program: every rx operand numbered (global group ids, A before B)."""

    def __init__(self, p):
        self.src = p
        self.ng = 0
        self.under_comp = set()
        self.tree = self._parse(p, False)

    def _parse(self, p, comp):
        if p[0] == "rx":
            ps = Parser(p[1], self.ng)
            ast = ps.parse()
            gids = list(range(self.ng + 1, self.ng + ps.ng + 1))
            self.ng += ps.ng
            if comp:
                self.under_comp |= set(gids)
            return ("rx", p[1], ast, gids)
        if p[0] == "and":
            a = self._parse(p[1], comp)
            if p[2][0] == "comp":
                b = ("comp", self._parse(p[2][1], True))
            else:
                b = self._parse(p[2], comp)
            return ("and", a, b)
        raise Unsupported("program shape " + p[0])

    def visible(self):
        return [g for g in range(1, self.ng + 1) if g not in self.under_comp]


def prog_text(p):
    if p[0] == "rx":
        return "/" + p[1] + "/"
    if p[0] == "comp":
        return "~" + prog_text(p[1]) if p[1][0] == "rx" else "~(" + prog_text(p[1]) + ")"
    a = prog_text(p[1]) if p[1][0] != "and" else "(" + prog_text(p[1]) + ")"
    b = prog_text(p[2]) if p[2][0] != "and" else "(" + prog_text(p[2]) + ")"
    return a + " & " + b


# ======================================================================
# 3. Machines (shared by the concrete reference run and the TDFA construction)
#    A tag value is an int position (reference run) or a symbol: 'P' (the
#    current position) / ('r', c) (a register of the source state).
#    Tags of a thread: a sorted tuple of (tag, value) for SET tags only.
# ======================================================================
def settag(tags, t, v):
    d = dict(tags)
    d[t] = v
    return tuple(sorted(d.items()))


def deltags(tags, ts):
    return tuple((t, v) for t, v in tags if t not in ts)


def applyw(tags, w, shadow):
    d = dict(tags)
    for t, v in w:
        if t not in shadow or SAB == "lookshadow":
            d[t] = v
    return tuple(sorted(d.items()))


DEAD, PEND = "dead", "pend"


class RxM:
    """One rx operand as a tagged priority NFA. Nodes:
    ['C', set, out] ['S', [outs]] ['T', tag, out] ['R', tags, out] (label-mode reset)
    ['E', loop, out] ['B', loop, enter, exit, greedy] ['A', out] (stretch start)
    ['Z', out] (stretch end: nothing may be consumed after) ['L', look, out] ['M']."""

    def __init__(self, ast, mode, tagged, is_body=False):
        self.n, self.mode, self.tagged, self.nloops = [], mode, tagged, 0
        self.looks = []
        self.tagset = frozenset(ast_tags(ast))
        if is_body and ast_has(ast, ("bos", "eos")):
            raise Unsupported("an anchor inside a lookahead body (not built)")
        if is_body and ast_has(ast, ("look",)):
            raise Unsupported("a lookaround inside a lookaround body (not built)")
        self.match = self.add(["M"])
        self.s0 = self.comp(ast, self.match)

    def add(self, nd):
        self.n.append(nd)
        return len(self.n) - 1

    def reset(self, sub, nxt):
        ts = frozenset(ast_tags(sub))
        if self.mode == "label" and ts and SAB != "noreset":
            return self.add(["R", ts, nxt])
        return nxt

    def comp(self, a, nxt):
        k = a[0]
        if k == "set":
            return self.add(["C", a[1], nxt])
        if k == "cat":
            for x in reversed(a[1]):
                nxt = self.comp(x, nxt)
            return nxt
        if k == "alt":
            return self.add(["S", [self.comp(x, nxt) for x in a[1]]])
        if k == "cap":
            close = self.add(["T", 2 * a[1] + 1, nxt])
            return self.add(["T", 2 * a[1], self.comp(a[2], close)])
        if k == "bos":
            return self.add(["A", nxt])
        if k == "eos":
            return self.add(["Z", nxt])
        if k == "look":
            body = RxM(a[2], self.mode, self.tagged, is_body=True)
            self.looks.append((body, a[1]))
            return self.add(["L", len(self.looks) - 1, nxt])
        if k == "rep":
            _, sub, lo, hi, greedy = a
            if hi is None:
                L = self.nloops
                self.nloops += 1
                back = self.add(["B", L, None, nxt, greedy])
                enter = self.add(["E", L, None])
                self.n[enter][2] = self.reset(sub, self.comp(sub, back))
                self.n[back][2] = enter
                tail = enter
                if lo == 0:
                    tail = self.add(["S", [enter, nxt] if greedy else [nxt, enter]])
                for _ in range(max(lo - 1, 0)):
                    tail = self.reset(sub, self.comp(sub, tail))
                return tail
            tail = nxt
            for _ in range(hi - lo):
                body = self.reset(sub, self.comp(sub, tail))
                tail = self.add(["S", [body, nxt] if greedy else [nxt, body]])
            for _ in range(lo):
                tail = self.reset(sub, self.comp(sub, tail))
            return tail
        raise AssertionError(k)

    # ---- obligations ---------------------------------------------------
    def okey(self, obls):
        return tuple((i, tuple(x[0] for x in xs), sh) for i, xs, sh in obls)

    def shadow(self, obls, ts):
        if not obls:
            return obls
        return self.norm(tuple((i, xs, sh | ts) if not self.looks[i][1] else (i, xs, sh) for i, xs, sh in obls))

    def norm(self, obls):
        """An obligation that can write nothing (negative, untagged, or every tag of
        its body shadowed) is a pure constraint; a pure one whose (lookahead, body
        state) another obligation already carries is the same future: drop it.
        Without this, a lookahead in a loop that stays pending grows the
        obligation list without bound (no DFA)."""
        if len(obls) < 2:
            return obls
        def pure(o):
            body, neg = self.looks[o[0]]
            return neg or not self.tagged or body.tagset <= o[2]
        ck = [(o[0], tuple(x[0] for x in o[1])) for o in obls]
        impure = set(k for k, o in zip(ck, obls) if not pure(o))
        out, seen = [], set()
        for k, o in zip(ck, obls):
            if pure(o) and SAB != "nonorm":
                if k in impure or k in seen:
                    continue
                seen.add(k)
            out.append(o)
        return tuple(out)

    @staticmethod
    def is_m(th):
        return th[0][0] == "M"

    def decide(self, neg, xs, pure=False):
        """xs: the body's ordered threads (already cut after the first accept).
        pure: the obligation can write no label, so ANY accept decides it (its
        first path matters only for the labels it would write)."""
        if neg:
            if any(self.is_m(x) for x in xs):
                return DEAD, None
            return (("ok", ()), None) if not xs else (PEND, xs)
        if not xs:
            return DEAD, None
        if self.is_m(xs[0]):
            return ("ok", xs[0][1]), None
        if pure and SAB != "purestrict" and any(self.is_m(x) for x in xs):
            return ("ok", ()), None
        if SAB == "looklast":
            for x in xs:
                if self.is_m(x):
                    return ("ok", x[1]), None
        return PEND, xs

    @staticmethod
    def cut(xs):
        for k, x in enumerate(xs):
            if x[0][0] == "M":
                return xs[:k + 1]
        return xs

    # ---- the closure ---------------------------------------------------
    def mk(self, ep, tags, obls):
        return ((ep, self.okey(obls)), tags, obls)

    def closure(self, seeds, atstart, cur):
        """seeds: ordered (node, tags, obls). Returns ordered threads (key, tags, obls);
        key = (endpoint, obligation keys); endpoint = a CHAR node id or 'M'.
        Per seed a priority DFS; visited keyed by (node, loops entered in this
        closure, after-end flag, obligations) (tdfa.py's empty-iteration key)."""
        out, claimed = [], set()
        for node0, tags0, obls0 in seeds:
            visited = set()
            stack = [(node0, frozenset(), False, tags0, obls0)]
            while stack:
                i, ctx, z, tags, obls = stack.pop()
                vk = (i, ctx, z, self.okey(obls))
                if vk in visited:
                    continue
                visited.add(vk)
                WORK[0] += 1
                if WORK[1] is not None and WORK[0] > WORK[1]:
                    raise TooBig("work budget")
                nd = self.n[i]
                k = nd[0]
                if k == "C" or k == "M":
                    if k == "C" and z:
                        continue
                    th = self.mk(i if k == "C" else "M", tags, obls)
                    if th[0] not in claimed:
                        claimed.add(th[0])
                        out.append(th)
                    elif SAB == "mlast" and k == "M":
                        out[:] = [x for x in out if x[0] != th[0]] + [th]
                elif k == "T":
                    if self.tagged:
                        tags = settag(tags, nd[1], cur)
                        obls = self.shadow(obls, frozenset([nd[1]]))
                    stack.append((nd[2], ctx, z, tags, obls))
                elif k == "R":
                    if self.tagged:
                        tags = deltags(tags, nd[1])
                        obls = self.shadow(obls, nd[1])
                    stack.append((nd[2], ctx, z, tags, obls))
                elif k == "S":
                    outs = nd[1][::-1] if SAB == "prio" else nd[1]
                    for j in reversed(outs):
                        stack.append((j, ctx, z, tags, obls))
                elif k == "E":
                    stack.append((nd[2], ctx | {nd[1]}, z, tags, obls))
                elif k == "B":
                    L, enter, ex, greedy = nd[1], nd[2], nd[3], nd[4]
                    if SAB == "prio":
                        greedy = not greedy
                    if L in ctx:  # this iteration matched empty: leave the loop
                        stack.append((ex, ctx, z, tags, obls))
                    elif greedy:
                        stack.append((ex, ctx, z, tags, obls))
                        stack.append((enter, ctx, z, tags, obls))
                    else:
                        stack.append((enter, ctx, z, tags, obls))
                        stack.append((ex, ctx, z, tags, obls))
                elif k == "A":
                    if atstart:
                        stack.append((nd[1], ctx, z, tags, obls))
                elif k == "Z":
                    stack.append((nd[1], ctx, True, tags, obls))
                elif k == "L":
                    body, neg = self.looks[nd[1]]
                    xs = self.cut(body.closure([(body.s0, (), ())], atstart, cur))
                    st, pend = self.decide(neg, xs, not self.tagged or not body.tagset)
                    if st == DEAD:
                        continue
                    if st == PEND:
                        o2 = self.norm((self.shadow(obls, body.tagset) if not neg else obls) + ((nd[1], tuple(pend), frozenset()),))
                        stack.append((nd[2], ctx, z, tags, o2))
                    else:
                        stack.append((nd[2], ctx, z, applyw(tags, st[1], frozenset()), obls))
                else:
                    raise AssertionError(k)
        return out

    # ---- the machine interface ------------------------------------------
    def start(self, cur, atstart=True):
        return self.closure([(self.s0, (), ())], atstart, cur)

    def succ(self, th, b, cur):
        (ep, _), tags, obls = th
        if ep == "M":
            return []
        nd = self.n[ep]
        if b not in nd[1]:
            return []
        keep = []
        for i, xs, sh in obls:
            body, neg = self.looks[i]
            xs2 = self.cut(body.step_keep(xs, b, cur))
            st, pend = self.decide(neg, xs2, not self.tagged or body.tagset <= sh)
            if st == DEAD:
                return []
            if st == PEND:
                keep.append((i, tuple(pend), sh))
            else:
                tags = applyw(tags, st[1], sh)
        return self.closure([(nd[2], tags, self.norm(tuple(keep)))], False, cur)

    def step_list(self, ths, b, cur):
        out, seen = [], set()
        for th in ths:
            for t2 in self.succ(th, b, cur):
                if t2[0] not in seen:
                    seen.add(t2[0])
                    out.append(t2)
        return out

    def step_keep(self, ths, b, cur):
        """A lookahead body's step: an accepted thread (the tentative first match)
        stays in place; it is decided once every thread above it has died."""
        out, seen = [], set()
        for th in ths:
            for t2 in ([th] if th[0][0] == "M" else self.succ(th, b, cur)):
                if t2[0] not in seen:
                    seen.add(t2[0])
                    out.append(t2)
        return out

    def accepts(self, th):
        """None (not accepting here), 'ERR' (operand-context), or the labels (tags)."""
        if th[0][0] != "M":
            return None
        if th[2]:
            return "ERR"
        return th[1]

    def mapv(self, th, f):
        key, tags, obls = th
        return (key, tuple((t, f(v)) for t, v in tags),
                tuple((i, tuple(self.looks[i][0].mapv(x, f) for x in xs), sh) for i, xs, sh in obls))

    def sets(self):
        out = [nd[1] for nd in self.n if nd[0] == "C"]
        for body, _ in self.looks:
            out += body.sets()
        return out


class AndM:
    """`A & B` (comp=False) and `A & ~B` (comp=True; B built untagged).
    Thread: (key, A thread, B checker state = B's ordered threads)."""

    def __init__(self, A, B, comp):
        self.A, self.B, self.comp = A, B, comp

    def mk(self, a, bst):
        key = (a[0],) if SAB == "bdedup" else (a[0], tuple(x[0] for x in bst))
        return (key, a, bst)

    def start(self, cur, atstart=True):
        b0 = tuple(self.B.start(cur, atstart))
        if not b0 and not self.comp:
            return []
        return [self.mk(a, b0) for a in self.A.start(cur, atstart)]

    def succ(self, th, b, cur):
        _, a, bst = th
        b2 = tuple(self.B.step_keep(bst, b, cur) if SAB == "bprefix" else self.B.step_list(bst, b, cur))
        if not b2 and not self.comp:
            return []
        return [self.mk(a2, b2) for a2 in self.A.succ(a, b, cur)]

    def step_list(self, ths, b, cur):
        out, seen = [], set()
        for th in ths:
            for t2 in self.succ(th, b, cur):
                if t2[0] not in seen:
                    seen.add(t2[0])
                    out.append(t2)
        return out

    def step_keep(self, ths, b, cur):
        out, seen = [], set()
        for th in ths:
            for t2 in ([th] if self.accepts(th) is not None else self.succ(th, b, cur)):
                if t2[0] not in seen:
                    seen.add(t2[0])
                    out.append(t2)
        return out

    def accepts(self, th):
        _, a, bst = th
        va = self.A.accepts(a)
        if va is None or va == "ERR":
            return va
        if self.comp:
            hit = False
            for x in bst:
                r = self.B.accepts(x)
                if r == "ERR":
                    return "ERR"
                if r is not None:
                    hit = True
                    break
            if hit != (SAB == "compnoflip"):
                return None
            if SAB == "compleak" and bst and isinstance(self.B, RxM):
                return tuple(sorted(dict(va + bst[0][1]).items()))
            return va
        hits = []
        for x in bst:
            r = self.B.accepts(x)
            if r is not None:
                hits.append(r)
                if SAB != "blast":
                    break
        if not hits:
            return None
        r = hits[-1]
        if r == "ERR":
            return "ERR"
        return tuple(sorted(va + r))

    def mapv(self, th, f):
        key, a, bst = th
        return (key, self.A.mapv(a, f), tuple(self.B.mapv(x, f) for x in bst))

    def sets(self):
        return self.A.sets() + self.B.sets()


def build(tree, mode, tagged=True):
    if tree[0] == "rx":
        return RxM(tree[2], mode, tagged)
    a = build(tree[1], mode, tagged)
    if tree[2][0] == "comp":
        comp_tagged = SAB == "compleak" and tagged
        return AndM(a, build(tree[2][1], mode, comp_tagged), True)
    return AndM(a, build(tree[2], mode, tagged), False)


# ======================================================================
# 4. The search driver (one code path for the reference run and the TDFA)
# ======================================================================
class Top:
    """State: (alive, threads, acc). threads: ordered (start value, machine thread);
    alive: new starts may still be added (no accept yet: leftmost start);
    acc: (start, end, labels) of the accept made at this position, or None."""

    def __init__(self, M, whole):
        self.M, self.whole = M, whole

    def settle(self, threads, alive, cur):
        if alive:
            seen = set(t[1][0] for t in threads)
            for th in self.M.start(cur):
                if th[0] not in seen:
                    seen.add(th[0])
                    threads.append((cur, th))
        if self.whole:
            for sv, th in threads:
                r = self.M.accepts(th)
                if r == "ERR":
                    raise OperandContext()
                if r is not None:
                    return (alive, tuple(threads), (sv, cur, r))
            return (alive, tuple(threads), None)
        for k, (sv, th) in enumerate(threads):
            r = self.M.accepts(th)
            if r == "ERR":
                raise OperandContext()
            if r is not None:
                return (False, tuple(threads[:k]), (sv, cur, r))
        return (alive, tuple(threads), None)

    def init(self, cur):
        return self.settle([], True, cur)

    def advance(self, st, b, cur):
        alive, threads, _ = st
        out, seen = [], set()
        for sv, th in threads:
            for t2 in self.M.succ(th, b, cur):
                if t2[0] not in seen:
                    seen.add(t2[0])
                    out.append((sv, t2))
        return self.settle(out, alive and not self.whole, cur)

    def mapv(self, st, f):
        alive, threads, acc = st
        th2 = tuple((f(sv), self.M.mapv(th, f)) for sv, th in threads)
        acc2 = None if acc is None else (f(acc[0]), f(acc[1]), tuple((t, f(v)) for t, v in acc[2]))
        return (alive, th2, acc2)

    @staticmethod
    def dead(st):
        return not st[0] and not st[1]


def result(acc, gids, val=lambda v: v):
    if acc is None:
        return None
    tags = dict((t, val(v)) for t, v in acc[2])
    gs = []
    for g in gids:
        a, b = tags.get(2 * g), tags.get(2 * g + 1)
        gs.append(None if a is None or b is None else (a, b))
    return (val(acc[0]), val(acc[1]), tuple(gs))


def ref_run(M, s, gids, whole):
    """The reference run: concrete positions, the same driver."""
    T = Top(M, whole)
    st = T.init(0)
    best = st[2]
    for i, ch in enumerate(s.encode("latin-1")):
        if T.dead(st):
            break
        st = T.advance(st, ch, i + 1)
        if st[2] is not None:
            best = st[2]
    if whole:
        best = st[2] if (st[2] is not None and st[2][1] == len(s)) else None
    return result(best, gids)


# ======================================================================
# 5. The TDFA: subset construction over the driver's state, values -> classes
# ======================================================================
def byte_classes(M):
    sig = {}
    sets = M.sets()
    for b in range(256):
        sig.setdefault(tuple(b in S for S in sets), []).append(b)
    classes = list(sig.values())
    cmap = [0] * 256
    for ci, bs in enumerate(classes):
        for b in bs:
            cmap[b] = ci
    return classes, cmap


class TDFA:
    def __init__(self, M, whole, cap=DEFAULT_CAP):
        self.T = Top(M, whole)
        self.whole = whole
        self.classes, self.cmap = byte_classes(M)
        self.states, self.index, self.trans, self.cap = [], {}, {}, cap
        self.nregs = 0
        self.init, self.init_ops = self.intern(self.T.init("P"))
        todo = [self.init]
        seen = {self.init}
        while todo:
            s = todo.pop()
            for ci in range(len(self.classes)):
                d, _ = self.step(s, ci)
                if d not in seen:
                    seen.add(d)
                    todo.append(d)

    def intern(self, st):
        cls, srcs = {}, []

        def f(v):
            if v not in cls:
                cls[v] = len(srcs)
                srcs.append(v)
            return ("r", cls[v])
        canon = self.T.mapv(st, f)
        sid = self.index.get(canon)
        if sid is None:
            if len(self.states) >= self.cap:
                raise TooBig()
            sid = len(self.states)
            self.states.append(canon)
            self.index[canon] = sid
        self.nregs = max(self.nregs, len(srcs))
        ops = {}
        for c, v in enumerate(srcs):
            if v == ("r", c):
                continue
            if SAB == "nocopy" and v != "P":
                continue
            ops[c] = v
        return sid, ops

    def step(self, sid, ci):
        k = (sid, ci)
        if k not in self.trans:
            st = self.states[sid]
            if self.T.dead(st):
                self.trans[k] = (sid, {})
            else:
                self.trans[k] = self.intern(self.T.advance(st, self.classes[ci][0], "P"))
        return self.trans[k]

    def run(self, s, gids):
        regs = [None] * max(self.nregs, 1)

        def apply(ops, pos):
            old = list(regs)
            for d, v in ops.items():
                regs[d] = pos if v == "P" else old[v[1]]

        def val(v):
            return regs[v[1]]
        sid = self.init
        apply(self.init_ops, 0)
        acc = self.states[sid][2]
        best = result(acc, gids, val) if acc is not None else None
        for i, ch in enumerate(s.encode("latin-1")):
            if self.T.dead(self.states[sid]):
                break
            sid, ops = self.step(sid, self.cmap[ch])
            apply(ops, i + 1)
            acc = self.states[sid][2]
            if acc is not None:
                best = result(acc, gids, val)
        if self.whole:
            acc = self.states[sid][2]
            best = result(acc, gids, val) if acc is not None else None
            if best is not None and best[1] != len(s):
                best = None
        return best

    def stats(self):
        sets = copies = 0
        for (s, ci), (d, ops) in self.trans.items():
            for v in ops.values():
                if v == "P":
                    sets += 1
                else:
                    copies += 1
        live = sum(1 for st in self.states if not self.T.dead(st))
        return dict(states=live, regs=self.nregs, sets=sets, copies=copies, classes=len(self.classes))


# ======================================================================
# 6. BT: the definition, run (a CPS backtracker; shares only the parser)
# ======================================================================
class BTCtx:
    def __init__(self, s, lo, hi, lookhi, mode):
        self.s, self.lo, self.hi, self.lookhi, self.mode = s, lo, hi, lookhi, mode
        self.steps = 0


def bt(a, cx, pos, caps, z, k):
    cx.steps += 1
    if cx.steps > 2_000_000:
        raise TooBig("backtracker budget")
    t = a[0]
    if t == "set":
        if not z and pos < cx.hi and ord(cx.s[pos]) in a[1]:
            yield from k(pos + 1, caps, z)
    elif t == "cat":
        xs = a[1]

        def run(j, p, c, zz):
            if j == len(xs):
                yield from k(p, c, zz)
            else:
                yield from bt(xs[j], cx, p, c, zz, lambda p2, c2, z2: run(j + 1, p2, c2, z2))
        yield from run(0, pos, caps, z)
    elif t == "alt":
        for x in (a[1][::-1] if SAB == "btprio" else a[1]):
            yield from bt(x, cx, pos, caps, z, k)
    elif t == "cap":
        g = a[1]
        c2 = dict(caps)
        c2[("o", g)] = pos

        def close(p, c, zz):
            c3 = dict(c)
            c3[g] = (c[("o", g)], p)
            yield from k(p, c3, zz)
        yield from bt(a[2], cx, pos, c2, z, close)
    elif t == "bos":
        if pos == cx.lo:
            yield from k(pos, caps, z)
    elif t == "eos":
        yield from k(pos, caps, True)
    elif t == "look":
        sub = BTCtx(cx.s, cx.lo, cx.lookhi, cx.lookhi, cx.mode)
        first = None
        for p, c, zz in bt(a[2], sub, pos, caps, False, lambda p, c, zz: iter([(p, c, zz)])):
            first = c
            break
        cx.steps += sub.steps
        if a[1]:
            if first is None:
                yield from k(pos, caps, z)
        elif first is not None:
            yield from k(pos, first, z)
    elif t == "rep":
        _, sub, lo, hi, greedy = a
        gs = [x // 2 for x in ast_tags(sub) if x % 2 == 0]

        def reset(c):
            if cx.mode != "label":
                return c
            c = dict(c)
            for g in gs:
                c.pop(g, None)
                c.pop(("o", g), None)
            return c

        def copies(n, p, c, zz, kk):
            if n == 0:
                yield from kk(p, c, zz)
            else:
                yield from bt(sub, cx, p, reset(c), zz, lambda p2, c2, z2: copies(n - 1, p2, c2, z2, kk))

        if hi is None:
            def loop(p, c, zz):  # ENTER .. BACK (KET form): an empty iteration exits
                def back(p2, c2, z2):
                    if p2 == p:
                        yield from k(p2, c2, z2)
                    elif greedy:
                        yield from loop(p2, c2, z2)
                        yield from k(p2, c2, z2)
                    else:
                        yield from k(p2, c2, z2)
                        yield from loop(p2, c2, z2)
                yield from bt(sub, cx, p, reset(c), zz, back)

            def after_fixed(p, c, zz):
                if lo == 0:
                    if greedy:
                        yield from loop(p, c, zz)
                        yield from k(p, c, zz)
                    else:
                        yield from k(p, c, zz)
                        yield from loop(p, c, zz)
                else:
                    yield from loop(p, c, zz)
            yield from copies(max(lo - 1, 0), pos, caps, z, after_fixed)
        else:
            def opt(n, p, c, zz):  # (X(X(X)?)?)? : each optional exits straight to k
                if n == 0:
                    yield from k(p, c, zz)
                    return
                if greedy:
                    yield from bt(sub, cx, p, reset(c), zz, lambda p2, c2, z2: opt(n - 1, p2, c2, z2))
                    yield from k(p, c, zz)
                else:
                    yield from k(p, c, zz)
                    yield from bt(sub, cx, p, reset(c), zz, lambda p2, c2, z2: opt(n - 1, p2, c2, z2))
            yield from copies(lo, pos, caps, z, lambda p, c, zz: opt(hi - lo, p, c, zz))
    else:
        raise AssertionError(t)


def bt_prog(tree, s, i, hi, mode):
    """Yield (end, labels) for every path of the program from i, in its order:
    `A & B`: "P's first path with every path of Q, then P's next"."""
    if tree[0] == "rx":
        cx = BTCtx(s, i, hi, hi, mode)
        for p, c, z in bt(tree[2], cx, i, {}, False, lambda p, c, z: iter([(p, c, z)])):
            yield p, {g: v for g, v in c.items() if not isinstance(g, tuple)}
        return
    A, B = tree[1], tree[2]
    for p, ca in bt_prog(A, s, i, hi, mode):
        if B[0] == "comp":
            if next(bt_whole(B[1], s, i, p, mode), None) is None:
                yield p, ca
        else:
            for cb in bt_whole(B, s, i, p, mode):
                d = dict(ca)
                d.update(cb)
                yield p, d


def bt_whole(tree, s, i, p, mode):
    """B judged on the stretch s[i:p] as its whole world."""
    for e, c in bt_prog(tree, s, i, p, mode):
        if e == p:
            yield c


def bt_run(tree, s, gids, whole, mode):
    n = len(s)
    starts = [0] if whole else range(n + 1)
    for i in starts:
        for p, c in bt_prog(tree, s, i, n, mode):
            if whole and p != n:
                continue
            return (i, p, tuple(c.get(g) for g in gids))
    return None


# ======================================================================
# 7. libpcre2 oracles
# ======================================================================
_P2 = {}


def p2():
    if "mod" not in _P2:
        sys.path.insert(0, ANDSPIKE)
        import p2cb  # noqa: E402  (studies/andspike, read-only import)
        _P2["mod"] = p2cb
    return _P2["mod"]


def pcre_text(tree):
    """The WHOLE spelling and its group order (textual order of capturing groups)."""
    if tree[0] == "rx":
        return "(?:" + tree[1] + ")", list(tree[3])
    ta, ga = pcre_text(tree[1])
    if tree[2][0] == "comp":
        tb, gb = pcre_text(tree[2][1])
        return "(?!" + tb + "\\z)" + ta, gb + ga
    tb, gb = pcre_text(tree[2])
    return "(?=" + tb + "\\z)" + ta, gb + ga


_CODE = {}


def code(text, opts=0):
    k = (text, opts)
    if k not in _CODE:
        _CODE[k] = p2().Code(text, opts)
    return _CODE[k]


def p2_whole(tree, s, gids):
    t, order = pcre_text(tree)
    c = code("^(?:" + t + ")\\z")
    rc, ov = c.match(s.encode("latin-1"), 0, p2().ANCHORED)
    if rc == -1:
        return None
    if rc < 0:
        raise RuntimeError("pcre2 rc %d" % rc)
    pos = {g: k + 1 for k, g in enumerate(order)}
    gs = []
    for g in gids:
        k = pos[g]
        v = ov[k] if k < len(ov) else (None, None)
        gs.append(None if v[0] is None else tuple(v))
    return (0, len(s), tuple(gs))


def p2_searched_rx(tree, s, gids):
    c = code(tree[1])
    rc, ov = c.match(s.encode("latin-1"), 0, 0)
    if rc == -1:
        return None
    if rc < 0:
        raise RuntimeError("pcre2 rc %d" % rc)
    gs = []
    for k in range(1, len(gids) + 1):
        v = ov[k] if k < len(ov) else (None, None)
        gs.append(None if v[0] is None else tuple(v))
    return (ov[0][0], ov[0][1], tuple(gs))


def callout_able(tree):
    """`A & B` / `A & ~B` with rx operands and no operand anchors (the callout
    oracle runs A in the real subject, so `^`/`$` would mean the subject's ends)."""
    if tree[0] != "and" or tree[1][0] != "rx":
        return False
    b = tree[2][1] if tree[2][0] == "comp" else tree[2]
    if b[0] != "rx":
        return False
    return not (ast_has(tree[1][2], ("bos", "eos")) or ast_has(b[2], ("bos", "eos")))


def p2_searched_and(tree, s, gids):
    """A's ends in A's order by a callout; B judged by PCRE2 on s[i:p] alone."""
    P = p2()
    A = tree[1]
    comp = tree[2][0] == "comp"
    B = tree[2][1] if comp else tree[2]
    ca = code("(?:" + A[1] + ")(?C1)", P.NO_OPT)
    cb = code("(?:" + B[1] + ")\\z")
    sb = s.encode("latin-1")
    for i in range(len(sb) + 1):
        hit = []

        def co(blk):
            p = blk.current_position
            ac = P.caps_of(blk)
            rc, ov = cb.match(sb[i:p], 0, P.ANCHORED)
            if rc < -1:
                raise RuntimeError("pcre2 rc %d" % rc)
            ok = rc > 0
            if comp:
                ok = not ok
            if not ok:
                return 1
            lab = {}
            for k, g in enumerate(A[3]):
                v = ac[k] if k < len(ac) else None
                lab[g] = None if v is None else (v[0], v[1])
            if not comp:
                for k, g in enumerate(B[3]):
                    v = ov[k + 1] if k + 1 < len(ov) else (None, None)
                    lab[g] = None if v[0] is None else (v[0] + i, v[1] + i)
            hit.append((p, lab))
            return 0
        rc, _ = ca.match(sb, i, P.ANCHORED, callout=co)
        if hit:
            p, lab = hit[0]
            return (i, p, tuple(lab.get(g) for g in gids))
    return None


# ======================================================================
# 8. Tests
# ======================================================================
LOG, FAILS, CHECKED = [], [], []


def out(*a):
    line = " ".join(str(x) for x in a)
    LOG.append(line)
    print(line, flush=True)


def family(name):
    if name not in CHECKED:
        CHECKED.append(name)


def check(name, ok, detail=""):
    family(name)
    if not ok:
        FAILS.append(name)
        out("  FAIL " + name + (": " + detail if detail else ""))


def fmt(r, s=None):
    if r is None:
        return "no match"
    i, p, gs = r
    return "%r@%d %s" % ((s[i:p] if s is not None else (i, p)), i,
                         "{" + ", ".join("g%d=%s" % (k + 1, "unset" if v is None else "%d..%d" % v) for k, v in enumerate(gs)) + "}")


def subjects(rng, alpha="ab", maxlen=4, extra=10, xalpha="abc"):
    out_ = []
    for n in range(maxlen + 1):
        out_ += ["".join(t) for t in itertools.product(alpha, repeat=n)]
    for _ in range(extra):
        out_.append("".join(rng.choice(xalpha) for _ in range(rng.randint(maxlen + 1, maxlen + 3))))
    return out_


def gen_rx(rng, depth, ng, anchors, looks, inlook=False):
    """A random rx text over a/b: groups (capturing), alternation, quantifiers
    (greedy/lazy, counted), lookaheads with captures, operand anchors."""
    def atom(d):
        r = rng.random()
        if d <= 0 or r < 0.35:
            return rng.choice(["a", "b", "a", "b", ".", "[ab]"])
        if r < 0.62:
            ng[0] += 1
            return "(" + alt(d - 1) + ")"
        if r < 0.72:
            return "(?:" + alt(d - 1) + ")"
        if r < 0.82 and looks and not inlook:
            ng[0] += 0
            body = gen_rx(rng, 1, ng, False, False, inlook=True)
            return "(?" + rng.choice("==!") + body + ")"
        if r < 0.9 and anchors and not inlook:
            return rng.choice(["^", "$"])
        return rng.choice(["a", "b"])

    def piece(d):
        a = atom(d)
        if a in ("^", "$") or a.startswith("(?=") or a.startswith("(?!"):
            return a
        if rng.random() < 0.4:
            q = rng.choice(["*", "+", "?", "{0,2}", "{1,2}", "{2}"])
            if rng.random() < 0.3 and q != "{2}":
                q += "?"
            a += q
        return a

    def seq(d):
        return "".join(piece(d) for _ in range(rng.randint(1, 3)))

    def alt(d):
        if rng.random() < 0.3:
            return seq(d) + "|" + seq(d)
        return seq(d)
    return alt(depth)


PERMISSIVE = ["(.*)", "(.)(.*)", "(.*)(.)", "([ab]*?)(b*)", "(?:(a)|b)*", "(?:(a)|(b))+", "(a*)(.*)", ".*(a).*",
              "(.*?)(a?)(.*)", "(?:(a+)|(b+))*", "((a)|b)*c?", "(a|ab|b)*(b?)", "(.+?)(.*)", "((?:a|b)??)(.*)"]
PERMISSIVE_LOOK = ["(?:(?=(a|b.*?c))[ab])+c", "(?=(.))(.*)", "(?=(a|b))(.)(.*)", ".*?(?=(ab|a))(.*)", "(?=(a*))(a*)(.*)", "(?:(?=(a|ab))[ab])*", "(.*)(?=(b))b", "(?!(a)b).*", "(?=(.*)).*", "((?=(a))a|b)*",
                   "(?:a(?=(b|ba))|b)*"]
PERMISSIVE_ANCH = ["^(.*)$", "(^a|b)(.*)", "(.*)(a$|b)", "(.*?)$", "(^.|b)*"]


def gen_prog(rng, shape, anchors, looks):
    """Half the operands are random, half permissive (labelled, ambiguous): random
    operands alone rarely hold together, and a population that never holds checks
    nothing."""
    def rx():
        if SAB == "nopop":
            return ("rx", "(c)c{9}")
        if rng.random() < 0.5:
            pools = [PERMISSIVE] + ([PERMISSIVE_LOOK] if looks else []) + ([PERMISSIVE_ANCH] if anchors else [])
            return ("rx", rng.choice(rng.choice(pools)))
        ng = [0]
        return ("rx", gen_rx(rng, 2, ng, anchors, looks))
    if shape == "rx":
        return rx()
    if shape == "and":
        return ("and", rx(), rx())
    if shape == "andnot":
        return ("and", rx(), ("comp", rx()))
    if shape == "and3l":
        return ("and", ("and", rx(), rx()), rx())
    if shape == "and3r":
        return ("and", rx(), ("and", rx(), rx()))
    if shape == "andnot2":
        return ("and", rx(), ("comp", ("and", rx(), rx())))
    if shape == "and3c":
        return ("and", ("and", rx(), ("comp", rx())), rx())
    raise ValueError(shape)


SHAPES = ["and", "andnot", "and3l", "and3r", "andnot2", "and3c"]


def compile_prog(p, mode, cap=DEFAULT_CAP):
    """-> (Prog, machine, TDFA searched, TDFA whole) or raises Unsupported /
    OperandContext / TooBig (a refusal)."""
    P = Prog(p)
    M = build(P.tree, mode)
    WORK[0], WORK[1] = 0, 400_000
    try:
        ts = TDFA(M, False, cap)
        tw = TDFA(M, True, cap)
    finally:
        WORK[1] = None
    return P, M, ts, tw


def premise():
    out("== PREMISE")
    out("  libpcre2:", os.environ.get("ANDSPIKE_PCRE2"), "version", p2().version())
    env = dict(os.environ)
    if SAB == "premisebad":
        env["PGRAPH_SABOTAGE"] = "prodorder"
        env["CAPSPIKE_SABOTAGE"] = "fifo"
    pg = os.path.join(ROOT, "docs", "dev", "lanes", "predgraph1_evidence", "pgraph.py")
    r = subprocess.run([sys.executable, "-I", pg, "quick"], env=env, capture_output=True, text=True, timeout=900)
    last = (r.stdout.strip().splitlines() or ["(none)"])[-1]
    out("  predgraph1 pgraph.py quick:", last)
    check("PREMISE predgraph1 quick passes", last == "RESULT: PASS")
    capdir = os.path.join(ROOT, "studies", "dfacap_spike")
    code_ = ("import sys; sys.argv=['cases.py','3']\nimport oracle\noracle.pcrec_vm=lambda *a,**k:(None,'skipped')\n"
             "import cases; cases.main()")
    r = subprocess.run([sys.executable, "-c", code_], cwd=capdir, capture_output=True, text=True, timeout=1800, env=env)
    last = [l for l in r.stdout.splitlines() if l.startswith("# cases")]
    out("  capspike cases.py 3 (VM witness skipped: no make in this lane):", last[-1] if last else "(none)")
    check("PREMISE capspike cases pass", bool(last) and last[-1].endswith("fail 0"))


# The documents' printed answers (core/filters/and, core/filters/complement): (start, end) or False (FAILS).
PRINTED = {
    ("doc and", "1", True): (0, 1), ("doc and", "12", True): False, ("doc and", "a12 1", False): (1, 2),
    ("doc complement", "123", True): (0, 3), ("doc complement", "712", True): False,
    ("doc complement", "a7 12", False): (3, 5),
}


def hand():
    """Hand-picked witnesses: each printed answer is RUN (reference, TDFA, BT, libpcre2)."""
    out("== HAND (each line: reference = TDFA = BT; libpcre2 where it can spell the program)")
    cases = [
        ("predgraph1's lost label", ("and", ("rx", "(?<x>a+)(?<z>b?)"), ("rx", "(?<y>a)a*b?")), ["aab", "xaab"]),
        ("B ambiguous, greedy", ("and", ("rx", "(a+)"), ("rx", "(a*)(a*)")), ["aaa"]),
        ("B ambiguous, lazy", ("and", ("rx", "(a+)"), ("rx", "(a*?)(a*)")), ["aaa"]),
        ("left decides the stretch", ("and", ("rx", "(a+?)"), ("rx", "(a*)")), ["aaa"]),
        ("left decides, swapped", ("and", ("rx", "(a*)"), ("rx", "(a+?)")), ["aaa"]),
        ("doc and", ("and", ("rx", "\\d+"), ("rx", "^\\d$")), ["1", "12", "a12 1"]),
        ("doc complement", ("and", ("rx", "\\d+"), ("comp", ("rx", "7\\d*"))), ["123", "712", "a7 12"]),
        ("~ hides B's labels", ("and", ("rx", "(?<x>a)."), ("comp", ("rx", "(?<y>a)b"))), ["aa", "ab", "xab aa"]),
        ("~ over an &", ("and", ("rx", "(?<x>a+)"), ("comp", ("and", ("rx", "(?<y>a)a"), ("rx", "a(?<z>a)")))), ["aa", "aaa"]),
        ("nested right", ("and", ("rx", "(?<x>a+)"), ("and", ("rx", "(?<y>a)a*"), ("rx", "a*(?<z>a)"))), ["aaa"]),
        ("nested left", ("and", ("and", ("rx", "(?<x>a+)b?"), ("rx", "(?<y>a*)b")), ("rx", "a*(?<z>b)")), ["aab", "aabb"]),
        ("lookahead label in A", ("and", ("rx", "(?=(?<x>a|ab))a."), ("rx", "(?<y>.)b")), ["ab", "aab"]),
        ("lookahead label in B", ("and", ("rx", "a."), ("rx", "(?=(?<y>.))(?<z>..)")), ["ab"]),
        ("lookahead in a loop", ("and", ("rx", "(?:(?=(?<x>ab|a))a)+b"), ("rx", ".*")), ["aab", "aaab"]),
        ("lookahead resolving late (shadow)", ("and", ("rx", "(?:(?=(?<x>a|b.*?c))[ab])+c"), ("rx", ".*")), ["bac", "bbac", "abac"]),
        ("lookahead read past the stretch", ("and", ("rx", "(?=(?<x>a+))a"), ("rx", "a")), ["aa"]),
        ("the same lookahead, no label", ("and", ("rx", "(?=a+)a"), ("rx", "a")), ["aa", "ab"]),
        ("the same lookahead, under ~", ("and", ("rx", "a"), ("comp", ("rx", "(?=(?<x>a+))b"))), ["a"]),
        ("operand anchors", ("and", ("rx", "(?<x>^a|b)a"), ("rx", "(?<y>.)a$")), ["baa", "aa"]),
    ]
    for name, p, subs in cases:
        try:
            P, M, ts, tw = compile_prog(p, "capture")
        except (Unsupported, OperandContext, TooBig) as e:
            out("  %-32s %s: refused (%s: %s)" % (name, prog_text(p), type(e).__name__, e))
            if "past the stretch" not in name:
                check("HAND every hand program builds", False, "%s: %s" % (name, e))
                check("HAND %s" % name, False, "refused")
            else:
                check("HAND %s is the operand-context error" % name, isinstance(e, OperandContext))
            continue
        if "past the stretch" in name:
            check("HAND %s is the operand-context error" % name, False, "it built")
        else:
            check("HAND every hand program builds", True)
        g = P.visible()
        for s in subs:
            for whole in (True, False):
                r = ref_run(M, s, g, whole)
                d = (tw if whole else ts).run(s, g)
                b = bt_run(P.tree, s, g, whole, "capture")
                if whole:
                    o = p2_whole(P.tree, s, g)
                elif callout_able(P.tree):
                    o = p2_searched_and(P.tree, s, g)
                else:
                    o = "n/a"
                ok = r == d == b and (o == "n/a" or o == r)
                out("  %-32s %s %s %r: %s%s" % (name, prog_text(p), "WHOLE" if whole else "SEARCHED", s, fmt(r, s),
                                                "" if o != "n/a" else "  (libpcre2: no spelling)"))
                check("HAND %s" % name, ok, "ref %s tdfa %s bt %s pcre2 %s" % (fmt(r), fmt(d), fmt(b), fmt(o) if o != "n/a" else o))
                want = PRINTED.get((name, s, whole))
                if want is not None:
                    got = None if r is None else (r[0], r[1])
                    check("HAND printed line " + name, got == (want or None), "printed %s, got %s" % (want, got))
    # labels vs captures: the documents' line (core/labels/labels-vs-captures)
    p = ("rx", "(?:(?<h>\\d)?;)+")
    for mode in ("capture", "label"):
        P = Prog(p)
        M = build(P.tree, mode)
        ts = TDFA(M, False)
        s = "3;;"
        r, d, b = ref_run(M, s, P.visible(), False), ts.run(s, P.visible()), bt_run(P.tree, s, P.visible(), False, mode)
        o = p2_searched_rx(P.tree, s, P.visible())
        want = o if mode == "capture" else (0, 3, (None,))
        out("  %-32s %s %s SEARCHED %r: %s (libpcre2 capture: %s)" % ("labels vs captures", prog_text(p), mode, s, fmt(r, s), fmt(o, s)))
        check("HAND labels vs captures (%s)" % mode, r == d == b == want, "ref %s tdfa %s bt %s want %s" % (fmt(r), fmt(d), fmt(b), fmt(want)))


def diff_rx(seed, npat):
    """Plain regex (capture mode): reference, TDFA and BT against libpcre2, SEARCHED."""
    rng = random.Random(seed)
    out("== RX: plain regex (lookaheads with captures included), SEARCHED, against libpcre2 (seed %d)" % seed)
    st = dict(pats=0, refused=0, subj=0, ref=0, tdfa=0, bt=0)
    reasons = {}
    for _ in range(npat):
        ng = [0]
        p = ("rx", gen_rx(rng, 2, ng, False, True) if SAB != "nopop" else "(?=c)")
        try:
            P, M, ts, _tw = compile_prog(p, "capture")
        except (Unsupported, OperandContext, TooBig) as e:
            st["refused"] += 1
            reasons[type(e).__name__] = reasons.get(type(e).__name__, 0) + 1
            continue
        st["pats"] += 1
        g = P.visible()
        for s in subjects(rng):
            st["subj"] += 1
            o = p2_searched_rx(P.tree, s, g)
            r, d, b = ref_run(M, s, g, False), ts.run(s, g), bt_run(P.tree, s, g, False, "capture")
            for k, v in (("ref", r), ("tdfa", d), ("bt", b)):
                if v != o:
                    st[k] += 1
                    if st[k] <= 3:
                        out("    mismatch %s %s %r: pcre2 %s, %s %s" % (k, prog_text(p), s, fmt(o), k, fmt(v)))
    out("  RX: patterns=%d refused=%d (%s) subjects=%d mismatches: reference=%d tdfa=%d bt=%d" % (
        st["pats"], st["refused"], ", ".join("%s %d" % kv for kv in sorted(reasons.items())) or "-", st["subj"], st["ref"], st["tdfa"], st["bt"]))
    check("RX reference = libpcre2", st["ref"] == 0)
    check("RX tdfa = libpcre2", st["tdfa"] == 0)
    check("ORACLE bt = libpcre2 (plain regex)", st["bt"] == 0)
    check("RX population nonempty", st["pats"] >= npat // 2)


def diff_and(seed, nper, anchors, looks, tag):
    """`&` programs of every shape: reference and TDFA against libpcre2 WHOLE (the
    lookahead spelling), libpcre2 SEARCHED (callout; simple shapes, no anchors),
    and BT (both tag semantics, both modes); no label from under ~."""
    rng = random.Random(seed)
    out("== AND%s: & programs, shapes %s, anchors=%s lookaheads=%s (seed %d, %d per shape)" % (
        tag, ",".join(SHAPES), anchors, looks, seed, nper))
    st = dict(progs=0, refused=0, subj=0, w_ref=0, w_tdfa=0, s_runs=0, s_ref=0, s_tdfa=0,
              bt_runs=0, bt_bad=0, leak=0, holds=0, labelled=0, bset=0, lookset=0, labeldiff=0)
    reasons = {}
    sizes = []
    for shape in SHAPES:
        for _ in range(nper):
            p = gen_prog(rng, shape, anchors, looks)
            res = {}
            try:
                for mode in ("capture", "label"):
                    res[mode] = compile_prog(p, mode)
            except (Unsupported, OperandContext, TooBig) as e:
                st["refused"] += 1
                nm = type(e).__name__ + ("" if not isinstance(e, Unsupported) else ": " + str(e))
                reasons[nm] = reasons.get(nm, 0) + 1
                continue
            st["progs"] += 1
            P = res["capture"][0]
            g = P.visible()
            hidden = sorted(P.under_comp)
            lg = [k for k, gg in enumerate(g) if gg in prog_look_gids(P.tree)]
            gall = list(range(1, P.ng + 1))
            sizes.append(res["capture"][2].stats()["states"])
            for s in subjects(rng):
                st["subj"] += 1
                _, M, ts, tw = res["capture"]
                # WHOLE against libpcre2
                o = p2_whole(P.tree, s, g)
                r, d = ref_run(M, s, g, True), tw.run(s, g)
                if o is not None:
                    st["holds"] += 1
                    if any(v is not None for v in o[2]):
                        st["labelled"] += 1
                    bg = [k for k, gg in enumerate(g) if gg not in P.tree[1][3]] if P.tree[1][0] == "rx" else []
                    if any(o[2][k] is not None for k in bg):
                        st["bset"] += 1
                    if any(o[2][k] is not None for k in lg):
                        st["lookset"] += 1
                if r != o:
                    st["w_ref"] += 1
                    if st["w_ref"] <= 3:
                        out("    mismatch WHOLE ref %s %r: pcre2 %s ref %s" % (prog_text(p), s, fmt(o), fmt(r)))
                if d != o:
                    st["w_tdfa"] += 1
                    if st["w_tdfa"] <= 3:
                        out("    mismatch WHOLE tdfa %s %r: pcre2 %s tdfa %s" % (prog_text(p), s, fmt(o), fmt(d)))
                # SEARCHED against the callout oracle
                rs, ds = ref_run(M, s, g, False), ts.run(s, g)
                if callout_able(P.tree):
                    st["s_runs"] += 1
                    o2 = p2_searched_and(P.tree, s, g)
                    if rs != o2:
                        st["s_ref"] += 1
                        if st["s_ref"] <= 3:
                            out("    mismatch SEARCHED ref %s %r: pcre2 %s ref %s" % (prog_text(p), s, fmt(o2), fmt(rs)))
                    if ds != o2:
                        st["s_tdfa"] += 1
                        if st["s_tdfa"] <= 3:
                            out("    mismatch SEARCHED tdfa %s %r: pcre2 %s tdfa %s" % (prog_text(p), s, fmt(o2), fmt(ds)))
                if ref_run(res["label"][1], s, g, False) != rs:
                    st["labeldiff"] += 1
                # BT (the definition), both semantics, both modes; and no leak from under ~
                for mode in ("capture", "label"):
                    _, Mm, tsm, twm = res[mode]
                    for whole in (True, False):
                        st["bt_runs"] += 1
                        b = bt_run(P.tree, s, g, whole, mode)
                        rr = ref_run(Mm, s, g, whole)
                        dd = (twm if whole else tsm).run(s, g)
                        if not (b == rr == dd):
                            st["bt_bad"] += 1
                            if st["bt_bad"] <= 3:
                                out("    mismatch BT %s %s %s %r: bt %s ref %s tdfa %s" % (
                                    mode, "WHOLE" if whole else "SEARCHED", prog_text(p), s, fmt(b), fmt(rr), fmt(dd)))
                        if hidden:
                            rh = ref_run(Mm, s, gall, whole)
                            dh = (twm if whole else tsm).run(s, gall)
                            for x in (rh, dh):
                                if x is not None and any(x[2][gg - 1] is not None for gg in hidden):
                                    st["leak"] += 1
                                    if st["leak"] <= 3:
                                        out("    LEAK %s %r: %s" % (prog_text(p), s, fmt(x)))
    out("  AND%s: programs=%d refused=%d (%s) subjects=%d; held WHOLE %d (with a label set %d, with a right-side label set %d)" % (
        tag, st["progs"], st["refused"], "; ".join("%s %d" % kv for kv in sorted(reasons.items())) or "-",
        st["subj"], st["holds"], st["labelled"], st["bset"]))
    out("  AND%s: WHOLE answers with a lookahead-set label %d; SEARCHED answers where label and capture semantics differ %d" % (
        tag, st["lookset"], st["labeldiff"]))
    out("  AND%s WHOLE vs libpcre2: reference %d, tdfa %d mismatches" % (tag, st["w_ref"], st["w_tdfa"]))
    out("  AND%s SEARCHED vs libpcre2 callout (%d runs): reference %d, tdfa %d mismatches" % (tag, st["s_runs"], st["s_ref"], st["s_tdfa"]))
    out("  AND%s BT (definition; capture+label, WHOLE+SEARCHED; %d runs): %d mismatches; labels from under ~ seen: %d" % (
        tag, st["bt_runs"], st["bt_bad"], st["leak"]))
    if sizes:
        sizes.sort()
        out("  AND%s searched TDFA states: median %d, p90 %d, max %d" % (tag, sizes[len(sizes) // 2], sizes[int(len(sizes) * 0.9)], sizes[-1]))
    check("AND%s WHOLE reference = libpcre2" % tag, st["w_ref"] == 0)
    check("AND%s WHOLE tdfa = libpcre2" % tag, st["w_tdfa"] == 0)
    if not anchors:
        check("AND%s SEARCHED reference = libpcre2 callout" % tag, st["s_ref"] == 0 and st["s_runs"] > 0)
        check("AND%s SEARCHED tdfa = libpcre2 callout" % tag, st["s_tdfa"] == 0 and st["s_runs"] > 0)
    check("AND%s reference = tdfa = BT (capture and label)" % tag, st["bt_bad"] == 0)
    check("NOLEAK%s no label from under ~" % tag, st["leak"] == 0)
    check("AND%s population has right-side labels" % tag, st["bset"] > 0)
    if looks:
        check("AND%s population has lookahead-set labels" % tag, st["lookset"] > 0)
    check("AND%s population separates labels from captures" % tag, st["labeldiff"] > 0)
    return st


def growth():
    """Measured sizes: tagged vs untagged TDFA (searched), registers, ops."""
    out("== GROWTH (searched TDFA: states tagged/untagged, registers, set ops, copy ops; as-built allocation, no F4)")
    fams = [
        ("F1 right side ambiguous tail", lambda n: ("and", ("rx", "(?<x>[ab]*)"), ("rx", "(?<y>[ab]*)a(?<z>[ab]{%d})" % n)), [1, 2, 3, 4]),
        ("F2 k ambiguous splits on the right", lambda k: ("and", ("rx", "[ab]*"), ("rx", "([ab]*)" + "(a[ab]*)" * k)), [1, 2, 3, 4, 5]),
        ("F3 optional groups on the right", lambda k: ("and", ("rx", "[a-e]*"), ("rx", "".join("(%s)?" % c for c in "abcde"[:k]))), [1, 2, 3, 4, 5]),
        ("F4 k ambiguous splits on the left", lambda k: ("and", ("rx", "([ab]*)" + "(a[ab]*)" * k), ("rx", "[ab]*b")), [1, 2, 3, 4, 5]),
        ("F5 lookahead labels in a loop", lambda n: ("and", ("rx", "(?:(?=(?<x>a{1,%d}b?))a)+b" % n), ("rx", ".*")), [1, 2, 3, 4]),
        ("F6 complement, right side ambiguous", lambda n: ("and", ("rx", "(?<x>[ab]*)"), ("comp", ("rx", "(?<y>[ab]*)a(?<z>[ab]{%d})" % n))), [1, 2, 3, 4]),
    ]
    rows = []
    for name, mk, ns in fams:
        for n in ns:
            p = mk(n)
            try:
                P = Prog(p)
                t0 = time.time()
                dt = TDFA(build(P.tree, "capture"), False, cap=20000)
                du = TDFA(build(P.tree, "capture", tagged=False), False, cap=20000)
                a, b = dt.stats(), du.stats()
                split = ""
                if P.tree[2][0] == "rx":  # two-pass: the product carries A's tags only; B's labels by B's own anchored TDFA on the stretch
                    sp = TDFA(AndM(build(P.tree[1], "capture"), build(P.tree[2], "capture", tagged=False), False), False, cap=20000)
                    bw = TDFA(build(P.tree[2], "capture"), True, cap=20000)
                    split = "  | two-pass: product %d + B alone %d" % (sp.stats()["states"], bw.stats()["states"])
                out("  %-36s n=%d %-48s states %5d / untagged %5d  regs %2d  sets %5d  copies %6d%s" % (
                    name, n, prog_text(p), a["states"], b["states"], a["regs"], a["sets"], a["copies"], split))
                rows.append((name, n, a["states"], b["states"]))
            except TooBig:
                out("  %-36s n=%d %-48s over 20000 states" % (name, n, prog_text(p)))
    out("  (a measurement, not a check: %d rows)" % len(rows))


def run_sabotage():
    out("== SABOTAGE: each plant runs everything but this section; every check family must be turned red by some plant")
    red_by = {}
    fams = [c for c in CHECKED]
    from concurrent.futures import ThreadPoolExecutor

    def one(name):  # each plant is its own process; the pool only overlaps them
        envv = dict(os.environ, PTAGS_SABOTAGE=name)
        return subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "nosab"], env=envv,
                              capture_output=True, text=True, timeout=3600)
    with ThreadPoolExecutor(max_workers=min(len(SABOTAGES), max(1, (os.cpu_count() or 2) // 2))) as ex:
        runs = dict(zip(SABOTAGES, ex.map(one, list(SABOTAGES))))
    for name in SABOTAGES:
        r = runs[name]
        fails = [l[len("  FAIL "):] for l in r.stdout.splitlines() if l.startswith("  FAIL ")]
        got = sorted(set(c for c in fams for f in fails if f.split(":")[0] == c))
        crashed = "Traceback" in r.stderr or "Traceback" in r.stdout
        for c in got:
            red_by.setdefault(c, []).append(name)
        out("  %-10s (%s): rc %d, %d red lines, families: %s%s" % (name, SABOTAGES[name], r.returncode, len(fails),
                                                                   ", ".join(got) or "-", " CRASHED" if crashed else ""))
        if crashed:
            out("    " + (r.stderr.strip().splitlines() or ["?"])[-1])
        check("SABOTAGE %s turns something red without crashing" % name, bool(got) and r.returncode != 0 and not crashed)
    out("  coverage (check <- plants that turned it red):")
    for c in fams:
        if c.startswith("SABOTAGE"):
            continue
        out("    %-58s <- %s" % (c, ", ".join(red_by.get(c, [])) or "NONE"))
        check("SABOTAGE coverage " + c, c in red_by)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    t0 = time.time()
    out("ptags.py (lane predgraph2) mode=%s sabotage=%s" % (mode, SAB or "-"))
    if mode in ("all", "nosab"):
        premise()
    hand()
    n = 40 if mode == "quick" else 150
    diff_rx(2026, n)
    diff_and(1130, 8 if mode == "quick" else 30, False, False, "")
    diff_and(1131, 8 if mode == "quick" else 30, False, True, "-LOOK")
    diff_and(1132, 8 if mode == "quick" else 30, True, True, "-ANCH")
    if mode in ("all", "nosab"):
        growth()
    if mode == "all" and not SAB:
        run_sabotage()
    out("elapsed %d s" % (time.time() - t0))
    if FAILS:
        out("RESULT: FAIL (%d: %s)" % (len(FAILS), ", ".join(sorted(set(FAILS)))[:600]))
        sys.exit(1)
    out("RESULT: PASS")


if __name__ == "__main__":
    main()
