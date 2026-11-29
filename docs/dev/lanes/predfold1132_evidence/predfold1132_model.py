#!/usr/bin/env python3
"""predfold1132_model.py: lane predfold1132's evidence, the successor of predfix115_model.py.

The fold of three owner rulings of 2026-11-28 (night) into the predicate documents (record
docs/design/plan_row_bodies/COND-FAMILY.md, from "### 2026-11-28 OWNER RULING — settings-counted-where-set" to the
end): settings-counted-where-set, reference-forms, resolve-then-insert; with review r115's GENERAL-3 + GRID-5 and
GENERAL-6 (one defining sentence, pointers; no answer moves). DESIGN evidence only: nothing here rules; no check under
`make` reads it.

It LOADS predfix115's model unchanged up to its checks (the line `RULE115 = [`; the older models load through it),
then adds:
  REF1132       reference-forms (RULED): a FRONT END before the entry `prog`, switched by X1132[0] (off: predfix115 as
                merged, the control). A call of a macro whose head is one label reference `=n` is INLINED (the body,
                each read of `n` replaced by the argument's text) where the argument is a PATH or the body passes `n`
                on to another call: THE SENTENCE "a reference argument is anything a plain read could name at that
                point" made mechanical (the body's read of `n` IS the caller's plain read of the argument, at the
                call). A plain name argument is left to the in-force engine (unchanged).
  RESOLVE1132   resolve-then-insert (RULED): a brute-force engine for a place holding the result of `&` or `~` (a hole,
                or `any_case`'s argument through its body `/(?i:${[(=) = rx]})/`). The expression is resolved ONCE in
                its own environment (each literal under its own file's defaults; a flag it writes for itself wins);
                under an explicit `i` around the place a text holds iff SOME RE-CASING of it (every letter both ways,
                exhaustive) is a member of the resolved result (mode "result", the ruled reading); mode "sides" is the
                reversed rule (each side takes the flag first: flags-in-filter as it stood, the CONTROL that must
                reproduce the starting commit's printed lines). Regex text in a place keeps PCRE's rule (python `re`
                with a scoped flag). An `&`/`~` side that is not regular (a backreference) under an explicit flag is
                the compile error of line 4. An explicit `-i` over a result is NOT RULED: refused as such.
The checks: RULE1132, RECORD1132, CENSUS1132, SWEEP1132, RESOLVESWEEP1132, ERRSWEEP1132, SPELL1132, QUOTES1132,
TAGS1132, SUCCESSOR1132, PLANTS1132.
The verdict is the last line, `predfold1132_model: N checks, F failed`; it exits non-zero iff that line reports a
failure. PINNED COMMITS: this model reads git ONLY by commit id (START1132, REC1132).
`PREDFOLD1132_LIGHT=1` skips SUCCESSOR1132; `PREDFOLD1132_SUCCDIR=DIR` an existing EMPTY scratch directory for the
successor outputs; `PREDFOLD1132_READDUMP=1` reads DIR instead of re-running; `PREDFOLD1132_WRITEDECL=F` writes the
seen reds as a declaration draft; `PREDFOLD1132_CENSUS=1` prints the census of the documents at START1132 and exits 0;
`PREDFOLD1132_SABOTAGE=sN` plants one wrong rule, fact or text (PLANTS1132); `=all` runs each plant in its own LIGHT
subprocess.
Run: `timeout 3000 python3 -I -B <this dir>/predfold1132_model.py` from the worktree root.
"""
import builtins
import itertools
import os
import re
import subprocess
import sys

MY1132 = os.path.abspath(__file__)
HERE1132 = os.path.dirname(MY1132)
LANES1132 = os.path.normpath(os.path.join(HERE1132, ".."))
P115 = os.path.join(LANES1132, "predfix115_evidence", "predfix115_model.py")
START1132 = "af66eb13a"                                      # this lane's starting commit (lane/predfold1132), PINNED
REC1132 = "af66eb13a"                                        # the record's last entry applied (resolve-then-insert), PINNED
SAB1132 = os.environ.get("PREDFOLD1132_SABOTAGE", "")
LIGHT1132 = os.environ.get("PREDFOLD1132_LIGHT") == "1"
CENSUS1132 = os.environ.get("PREDFOLD1132_CENSUS") == "1"
PREFIX1132 = ("PREDFIX115_", "PREDFOLD1131_", "PREDFOLD1130_", "PREDFIX114_", "PREDFOLD1129_", "PREDFIX113_",
              "PREDFOLD1128_", "PREDFIX112_", "PREDFOLD1127_", "PREDFIX111_", "PREDFOLD1125_", "PREDFIX90_")
_src115 = builtins.open(P115, encoding="utf-8").read()
_a1132 = _src115.index("\nRULE115 = [\n") + 1
_sav1132 = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith(PREFIX1132)}
__file__ = P115
exec(compile(_src115[:_a1132], P115, "exec"), globals())     # noqa: S102  predfix115's engines and helpers, unchanged
__file__ = MY1132
os.environ.update(_sav1132)
for _f1132 in ("def parse_modes115(", "def spell115("):     # predfix115's two readers, verbatim
    _i1132 = _src115.index(_f1132)
    exec(compile(_src115[_i1132:_src115.index("\n\n\n", _i1132)], P115, "exec"), globals())   # noqa: S102
_i1132 = _src115.index("OLDSP115 = re.compile(")
exec(compile(_src115[_i1132:_src115.index("\n\n\n", _i1132)], P115, "exec"), globals())       # noqa: S102
X1132 = [True]
NM1132 = r"[A-Za-z_]\w*"


def s1132(q):
    return SAB1132 == q


# ================================================================== REF1132: reference-forms, the front end
def _bal1132(s, i):
    """the index just past the `)` closing the `(` at s[i]."""
    depth = 0
    for j in range(i, len(s)):
        depth += {"(": 1, ")": -1}.get(s[j], 0)
        if depth == 0:
            return j + 1
    return -1


def _refheads1132(binds):
    """{name: (param, body)} of every macro whose head is ONE label reference `=n`."""
    out = {}
    for b in binds:
        m = re.match(r"\s*(%s)\(\s*=\s*(%s)\s*\)\s*:=\s*(.*)$" % (NM1132, NM1132), b, re.S)
        if m:
            out[m.group(1)] = (m.group(2), m.group(3).strip())
    return out


INLINED1132 = set()


def ref1132(expr, binds):
    """inline each call `f(ARG)` of a one-reference macro where ARG is a path or f's body passes its reference on."""
    heads = _refheads1132(binds)
    for _ in range(4):
        changed = False
        for name, (p, body) in sorted(heads.items()):
            for m in list(re.finditer(r"(?<![\w.$@])%s\(" % re.escape(name), expr)):
                j = _bal1132(expr, m.end() - 1)
                arg = expr[m.end():j - 1].strip()
                if not re.fullmatch(r"%s(?:\.%s)*" % (NM1132, NM1132), arg):
                    continue                                 # a pattern in place: the in-force error stands
                fwd = any(re.search(r"(?<![\w.$@])%s\(\s*%s\s*\)" % (re.escape(g), re.escape(p)), body) for g in heads)
                if "." not in arg and not fwd:
                    continue
                if s1132("s2") and fwd:
                    continue
                new = re.sub(r"(?<![\w.])([@$]?)%s(?![\w(])" % re.escape(p), lambda mm: mm.group(1) + arg, body)
                expr = expr[:m.start()] + new + expr[j:]
                INLINED1132.add(name)
                changed = True
                break
            if changed:
                break
        if not changed:
            break
    return expr


_PROG1132 = prog                                             # noqa: F821  predfix115's entry


def prog(expr, binds=(), **opts):                            # noqa: F811
    if not X1132[0]:
        return _PROG1132(expr, list(binds), **opts)
    INLINED1132.clear()
    e2 = ref1132(expr, list(binds))
    keep = [b for b in binds if not (_refheads1132([b]) and list(_refheads1132([b]))[0] in INLINED1132
                                     and not re.search(r"(?<![\w.$@])%s\(" % re.escape(list(_refheads1132([b]))[0]), e2))]
    return _PROG1132(e2, keep, **opts)


# ================================================================== RESOLVE1132: resolve-then-insert
class Resolve1132Error(Exception):
    """the engine refuses: (kind, message); kind 'compile' = the ruled compile error, 'unruled', 'unparsed'."""


def _err1132(kind, msg):
    return Resolve1132Error(kind, msg)


BACKREF1132 = re.compile(r"\\[1-9]|\\k<|\\g\{?-?\d|\(\?P=")


class Pat1132:
    """a resolved pattern: ('text', src, file_i) regex text, or ('set', sides) the result of `&` with a complement
    allowed: sides = [(positive, src, file_i)]."""

    def __init__(self, kind, **kw):
        self.kind = kind
        self.__dict__.update(kw)

    def regular(self):
        return all(not BACKREF1132.search(s[1]) for s in self.sides)


def _side_rx1132(src, file_i, flag):
    """python regex text for one literal: its file default, or the flag `flag` taken FIRST ('sides' mode)."""
    f = flag if flag is not None else ("i" if file_i else None)
    return "(?%s:%s)" % ({"i": "i", "-i": "-i"}[f], src) if f else "(?:%s)" % src


def _lit1132(t):
    t = t.strip()
    m = re.fullmatch(r"/(.*)/", t, re.S)
    if m:
        src = m.group(1)
        mm = re.match(r"\(\?(-?i)\)", src)
        if mm and "(?" not in src[mm.end():]:         # a leading flag of the literal's own: scoped to the literal
            src = "(?%s:%s)" % (mm.group(1), src[mm.end():])
        return src
    m = re.fullmatch(r'"((?:[^"\\]|\\.)*)"', t)
    if m:
        return re.escape(m.group(1))
    return None


def _split_amp1132(e):
    """the top-level `&` operands of e (brackets, braces and slashes respected)."""
    out, depth, cur, i, in_rx = [], 0, "", 0, False
    while i < len(e):
        c = e[i]
        if c == "/" and depth == 0:
            in_rx = not in_rx
        elif not in_rx and c in "([{":
            depth += 1
        elif not in_rx and c in ")]}":
            depth -= 1
        elif c == "\\" and in_rx:
            cur += e[i:i + 2]
            i += 2
            continue
        if c == "&" and depth == 0 and not in_rx:
            out.append(cur.strip())
            cur = ""
        else:
            cur += c
        i += 1
    out.append(cur.strip())
    return out


def resolve1132(expr, file_i, env):
    """expr resolved in its own environment: env = {name: (body, file_i)}."""
    expr = expr.strip()
    m = re.fullmatch(r"\[\s*\(=\)\s*=\s*(.*)\]", expr, re.S)
    if m:
        return resolve1132(m.group(1), file_i, env)
    parts = _split_amp1132(expr)
    if len(parts) > 1:
        sides = []
        for p in parts:
            pos = not p.startswith("~")
            q = p if pos else p[1:].strip()
            r = resolve1132(q, file_i, env)
            if r.kind != "text":
                raise _err1132("unparsed", "a nested `&` as an operand: %s" % p)
            sides.append((pos, r.src, r.file_i))
        if not sides[0][0]:
            raise _err1132("unparsed", "a complement as the left operand")
        return Pat1132("set", sides=sides)
    if expr.startswith("~"):
        raise _err1132("compile", "a lone complement cannot be placed (filter-only)")
    lt = _lit1132(expr)
    if lt is not None:
        return Pat1132("text", src=lt, file_i=file_i)
    if expr in env:
        body, fi = env[expr]
        return resolve1132(body, fi, env)
    raise _err1132("unparsed", "not a literal, a binding or an `&`: %s" % expr)


def recasings1132(t, bound=18):
    letters = [i for i, c in enumerate(t) if c.lower() != c.upper()]
    if len(letters) > bound:
        raise _err1132("unparsed", "over the brute-force bound (%d letters)" % len(letters))
    for bits in itertools.product((0, 1), repeat=len(letters)):
        s = list(t)
        for k, i in enumerate(letters):
            s[i] = s[i].upper() if bits[k] else s[i].lower()
        yield "".join(s)


class Place1132:
    """a literal `/PRE${EXPR}POST/` (or `any_case(ARG)` as its body) with its place's flag, compiled for the modes."""

    def __init__(self, pre, post, pat, flag, outer_i, mode):
        self.pat, self.flag, self.mode = pat, flag, mode
        f = "(?i:%s)" if outer_i else "(?:%s)"
        self.pre = re.compile(f % pre if pre else "")
        self.post = re.compile(f % post if post else "")
        if pat.kind == "text":
            inner = _side_rx1132(pat.src, pat.file_i, flag)
            self.rx = re.compile((f % pre if pre else "") + inner + (f % post if post else ""))
            return
        self.rx = None
        if flag is not None and not pat.regular():
            raise _err1132("compile", "an `&` under an explicit `i` whose sides are not regular (a backreference) "
                                      "cannot be formed into one pattern: a limitation, a compile error")
        if flag == "-i" and mode == "result":
            raise _err1132("unruled", "an explicit `-i` over the result of `&` or `~` is not ruled")
        sides = pat.sides
        if mode == "sides" and flag is not None:
            self.sides = [(pos, re.compile(_side_rx1132(src, fi, flag))) for pos, src, fi in sides]
            self.widen = False
        else:
            self.sides = [(pos, re.compile(_side_rx1132(src, fi, None))) for pos, src, fi in sides]
            self.widen = (flag == "i") and not s1132("s3")
        self.prefilter = [re.compile("(?i:%s)" % src) for pos, src, fi in sides if pos and not fi and not BACKREF1132.search(src)] \
            if self.widen else []

    def member(self, s):
        if self.widen:
            if any(not p.fullmatch(s) for p in self.prefilter):
                return False
            return any(self._mem(r) for r in recasings1132(s))
        return self._mem(s)

    def _mem(self, s):
        return all(bool(rx.fullmatch(s)) == pos for pos, rx in self.sides)

    def ends(self, t, i):
        """every end j of a match starting at i, longest first (the left operand greedy)."""
        if self.rx is not None:
            m = self.rx.match(t, i)
            return [m.end()] if m else []
        out = []
        for a in range(i, len(t) + 1):
            if not self.pre.fullmatch(t, i, a):
                continue
            for b in range(len(t), a - 1, -1):
                if self.member(t[a:b]):
                    for c in range(len(t), b - 1, -1):
                        if self.post.fullmatch(t, b, c):
                            out.append(c)
        return sorted(set(out), reverse=True)

    def whole(self, t):
        if self.rx is not None:
            return bool(self.rx.fullmatch(t))
        return len(t) in self.ends(t, 0)

    def search(self, t, start=0):
        if self.rx is not None:
            m = self.rx.search(t, start)
            return (m.start(), m.end()) if m else None
        for i in range(start, len(t) + 1):
            e = self.ends(t, i)
            if e:
                return (i, e[0])
        return None

    def findall(self, t):
        out, pos = [], 0
        while pos <= len(t):
            r = self.search(t, pos)
            if not r:
                break
            out.append((t[r[0]:r[1]], r[0]))
            pos = r[1] if r[1] > r[0] else r[1] + 1
        return out


def place1132(prog_, binds, prog_i, mode):
    """the program `/PRE${EXPR}POST/` or `any_case(ARG)`: binds = [(name, body, file_i)]; prog_i: the program file's
    default `i`."""
    env = {n: (b, fi) for n, b, fi in binds}
    m = re.fullmatch(r"any_case\((.*)\)", prog_.strip(), re.S)
    if m:                                                    # resolve-then-insert line 5: the body IS the definition
        if s1132("s4"):
            return Place1132("", "", resolve1132(m.group(1), prog_i, env), None, False, mode)
        return Place1132("", "", resolve1132(m.group(1), prog_i, env), "i", False, mode)
    lt = _lit1132(prog_)
    if lt is None or lt.count("${") != 1:
        raise _err1132("unparsed", "not one literal with one hole: %s" % prog_)
    a = lt.index("${")
    depth, j = 0, a + 1
    while j < len(lt):
        depth += {"{": 1, "}": -1}.get(lt[j], 0)
        if depth == 0:
            break
        j += 1
    pre, inner, post = lt[:a], lt[a + 2:j], lt[j + 1:]
    flag = None
    mm = re.match(r"\(\?(-?)i\)", pre)
    if mm:
        flag = "-i" if mm.group(1) else "i"
        pre = pre[mm.end():]
    elif pre.endswith("(?i:") and post.startswith(")"):
        flag, pre, post = "i", pre[:-4], post[1:]
    if "(?" in pre or "(?" in post:
        raise _err1132("unparsed", "a flag group elsewhere in the literal: %s" % prog_)
    outer_i = prog_i or flag == "i"
    return Place1132(pre, post, resolve1132(inner, prog_i, env), flag, outer_i, mode)


def place_line1132(tail):
    """(program, binds, prog_i) from a printed line's tail: `PROG` [in a program file opening `@options(i)`],
    NAME := `BODY` [in a library file that sets nothing | in a weakly insensitive library]."""
    m = re.match(r"\s*\((?:the (?:candidate )?body on )?`([^`]*)`", tail)
    if not m:
        raise _err1132("unparsed", "no program")
    rest = tail[m.end():]
    prog_i = bool(re.match(r"\s*in a program file opening `@options\(i\)`", rest))
    binds = []
    for b in re.finditer(r"(%s) := `([^`]*)`([^`]*)" % NM1132, rest):
        fi = bool(re.match(r"\s*in a (?:weakly insensitive library|library file opening `@options\(i\)`)", b.group(3)))
        if not fi and re.match(r"\s*in", b.group(3)) and not re.match(r"\s*in a library file that sets nothing", b.group(3)):
            fi = prog_i                                      # written in the program file
        if not re.match(r"\s*in", b.group(3)):
            fi = prog_i
        binds.append((b.group(1), b.group(2), fi))
    return m.group(1), binds, prog_i


def modes_line1132(P, line_):
    """(printed, run) three-mode answers of a printed line under P."""
    wh, (ss, sf, sat), (fs, fl) = parse_modes115(line_)      # noqa: F821
    got_w = [(t_, "HOLDS" if P.whole(_unesc1132(t_)) else "FAILS") for t_, _ in wh]
    r = P.search(_unesc1132(ss))
    got_s = (ss, _unesc1132(ss)[r[0]:r[1]] if r else None, r[0] if r else None)
    got_f = (fs, [(x, i) for x, i in P.findall(_unesc1132(fs))])
    pw = [(t_, w_) for t_, w_ in wh]
    ps = (ss, _unesc1132(sf) if sf is not None else None, sat)
    pf = (fs, [(_unesc1132(x), i) for x, i in fl])
    return (pw, ps, pf), (got_w, got_s, got_f)


def _unesc1132(t):
    return t.replace("\\n", "\n") if t is not None else t


def fmt1132(ans):
    w, s, f = ans
    return "WHOLE %s / SEARCHED `%s` %s / FIND-ALL `%s` [%s]" % (
        ", ".join("`%s` %s" % x for x in w), s[0], ("`%s`@%d" % (s[1], s[2])) if s[1] is not None else "FAILS",
        f[0], ", ".join("`%s`@%d" % x for x in f[1]))


# ================================================================== the census (CENSUS1132; committed before any edit)
CONS1132 = {
    "(1) an `&` or `~` inside a hole or an argument": None,   # judged by _amp_place1132 (balanced reading)
    "(2) `any_case(`": re.compile(r"any_case\("),
    "(3) an argument a body places more than once": None,     # judged by _twice1132 (the body's own text)
    "(4) a reference argument": None,                        # judged by _refarg1132 (a head `=n` or `=(..)`)
}
GQ1132 = ("some", "all", "count", "none")


def _calls_in1132(s):
    """(name, arg text) of every call `name(` in s, brackets balanced."""
    out = []
    for m in re.finditer(r"(?<![\w.$@!])(%s(?:\.%s)*)\(" % (NM1132, NM1132), s):
        j = _bal1132(s, m.end() - 1)
        if j > 0:
            out.append((m.group(1), s[m.end():j - 1]))
    return out


def _holes_in1132(s):
    out, i = [], 0
    while True:
        a = s.find("${", i)
        if a < 0:
            return out
        depth, j = 0, a + 1
        while j < len(s):
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            if depth == 0:
                break
            j += 1
        out.append(s[a + 2:j])
        i = a + 2


def _has_amp1132(x):
    return len(_split_amp1132(x)) > 1 or re.search(r"(?<![\w(:?])~\s*[/\[(\"A-Za-z]", x) is not None


def _amp_place1132(spans, binds):
    """an `&`/`~` in a hole or a pattern argument, directly or through a binding's name."""
    amp_names = {n for n, b in binds if _has_amp1132(b) and not n.endswith(")")}
    for s in spans:
        for h in _holes_in1132(s):
            if _has_amp1132(h) or h.strip() in amp_names:
                return True
        for name, arg in _calls_in1132(s):
            if name in GQ1132 or name.startswith("occurrences.") or name in ("when",):
                continue
            for a in _split1131(arg):                        # noqa: F821
                if _has_amp1132(a) or a.strip() in amp_names:
                    return True
    return False


def _heads_of1132(binds):
    out = {}
    for n, b in binds:
        h = _head1131("%s := %s" % (n, b))                   # noqa: F821
        if h and h[1] is not None:
            out[h[0]] = (h[1], h[2])
    return out


def _twice1132(spans, binds):
    """a call whose macro body places one of its pattern or symbol parameters more than once."""
    heads = _heads_of1132(binds)
    for s in spans:
        for name, arg in _calls_in1132(s):
            if name not in heads:
                continue
            ps, body = heads[name]
            for p in ps:
                k = kind1131(p)                              # noqa: F821
                if k[0] == "plain":
                    nm = k[1]
                    n = len(re.findall(r"(?<![\w.@$])%s(?![\w.])" % re.escape(nm), re.sub(r"\(\s*[\w.]+\s*:[^()]*\)", "", body)))
                elif k[0] == "sym":
                    n = len(re.findall(r"\$\{%s\}" % re.escape(k[1]), body))
                else:
                    continue
                if n >= 2:
                    return True
    return False


def _refarg1132(spans, binds):
    heads = _heads_of1132(binds)
    for s in spans:
        for name, arg in _calls_in1132(s):
            if name in heads and any(kind1131(p)[0] in ("ref", "list") for p in heads[name][0]):   # noqa: F821
                return True
    return False


def classes1132(spans, binds):
    out = []
    if _amp_place1132(spans, binds):
        out.append("(1)")
    if any("any_case(" in s for s in spans) or any("any_case(" in b for _, b in binds):
        out.append("(2)")
    if _twice1132(spans, binds):
        out.append("(3)")
    if _refarg1132(spans, binds):
        out.append("(4)")
    return out


def printed_lines1132(docs):
    """(file, line, kind, program, binds [(name, body)], tail, field) of every three-mode and compile-error line."""
    out = []
    for f, ln, line_, a, pt, tail, field in sweep_lines84(docs):   # noqa: F821
        bs = [(n, b) for n, b in BIND129.findall(line_)]     # noqa: F821
        bs += [tuple(x.split(" := ", 1)) for x in _piece_binds129(docs[f].split("\n"), ln - 1, line_, [])   # noqa: F821
               if tuple(x.split(" := ", 1)) not in bs]
        out.append((f, ln, "three-mode", pt, bs, tail, field))
    for f in DOCF:                                           # noqa: F821
        field = None
        for ln, line_ in enumerate(docs[f].split("\n"), 1):
            if line_.startswith("## "):
                field = None
            mf = re.match(r"(%s):" % "|".join(FIELDS), line_)   # noqa: F821
            if mf and f.endswith("_details.md"):
                field = mf.group(1)
            for mm in re.finditer(r"modes: a compile error \(`([^`]*)`", line_):
                bs = [(n, b) for n, b in BIND129.findall(line_[mm.end():])]   # noqa: F821
                bs += [tuple(x.split(" := ", 1)) for x in _piece_binds129(docs[f].split("\n"), ln - 1, line_, [])   # noqa: F821
                       if tuple(x.split(" := ", 1)) not in bs]
                out.append((f, ln, "compile error", mm.group(1), bs, line_[mm.start():], field))
    return out


def judge1132(f, ln, kind, pt, bs, tail, line_, mode_new=True):
    """(verdict, text) of one printed program under this model (mode_new) or the control."""
    use_resolve = (re.search(r"any_case\(", pt) is not None) or (
        FLAGTAIL.search(tail) is not None and _amp_place1132([pt] + [b for _, b in bs], bs))   # noqa: F821
    if use_resolve:
        try:
            p_, b_, pi_ = place_line1132(tail if kind == "three-mode" else tail[len("modes: a compile error "):])
            P = place1132(p_, b_, pi_, "result" if mode_new else "sides")
        except Resolve1132Error as e:
            return ("RESOLVE refused (%s)" % e.args[0], e.args[1])
        if kind == "compile error":
            return ("RESOLVE legal", "printed a compile error")
        pr, got = modes_line1132(P, line_)
        return ("RESOLVE same" if pr == got else "RESOLVE MOVES", fmt1132(got))
    X1132[0] = mode_new
    try:
        if kind == "three-mode":
            a = answer_part(line_)                           # noqa: F821
            st, got = sweep_one(line_, a, pt, tail)          # noqa: F821
            return ("engine " + st, got[:200])
        Pg, err = run11(pt, ["%s := %s" % b for b in bs])    # noqa: F821
        return ("engine refused" if Pg is None else "engine LEGAL", (err or "")[:200])
    finally:
        X1132[0] = True


def census1132(docs):
    rows, cons = [], {k: {f: [0, 0] for f in DOCF} for k in ("(1)", "(2)", "(3)", "(4)")}   # noqa: F821
    for f, ln, kind, pt, bs, tail, field in printed_lines1132(docs):
        line_ = docs[f].split("\n")[ln - 1]
        cl = classes1132([pt] + [b for _, b in bs], bs)
        for c in cl:
            cons[c][f][0] += 1
        v_new = judge1132(f, ln, kind, pt, bs, tail, line_, True)
        v_old = judge1132(f, ln, kind, pt, bs, tail, line_, False) if cl else v_new
        rows.append((f, ln, kind, field, pt, bs, cl, v_old, v_new))
    for f in DOCF:                                           # noqa: F821  every line, prose included (a grep)
        for line_ in docs[f].split("\n"):
            spans = re.findall(r"`([^`]*)`", line_)
            bs = BIND129.findall(line_)                      # noqa: F821
            for c in classes1132(spans, bs):
                cons[c][f][1] += 1
    return rows, cons


def census_print1132(docs, label):
    rows, cons = census1132(docs)
    unrun = [r for r in rows if r[8][0] in ("engine REFUSED", "engine unparsed") or r[8][0].startswith("RESOLVE refused (unparsed")]
    crow = [r for r in rows if r[6]]
    print("predfold1132 census at %s: %d printed programs on three-mode and compile-error lines of the six documents "
          "(%d in base files); the evidence reader could not run %d of them (%d in base files: the in-force engine "
          "refuses or cannot read a three-mode line, or RESOLVE1132 cannot parse it), listed last. %d programs use one "
          "of the four constructs the rulings reclassify (%d in base files)." % (
              label, len(rows), sum(1 for r in rows if not r[0].endswith("_details.md")), len(unrun),
              sum(1 for r in unrun if not r[0].endswith("_details.md")), len(crow),
              sum(1 for r in crow if not r[0].endswith("_details.md"))))
    print("\n== per-construct grep (printed programs / every line holding the construct in a backticked span), "
          "per document")
    names = {"(1)": "an `&` or `~` inside a hole or an argument", "(2)": "`any_case(`",
             "(3)": "an argument a body places more than once", "(4)": "a reference argument"}
    for c in ("(1)", "(2)", "(3)", "(4)"):
        print("%s %s: %s; total %d printed, %d lines" % (
            c, names[c], "; ".join("%s %d/%d" % (f, cons[c][f][0], cons[c][f][1]) for f in DOCF),   # noqa: F821
            sum(cons[c][f][0] for f in DOCF), sum(cons[c][f][1] for f in DOCF)))   # noqa: F821
    for c in ("(1)", "(2)", "(3)", "(4)"):
        rs = [r for r in crow if c in r[6]]
        print("\n== construct %s %s: %d printed programs, each re-derived (control = the rule before this fold; "
              "now = the three rulings)" % (c, names[c], len(rs)))
        for f, ln, kind, field, pt, bs, cl, vo, vn in rs:
            mv = "MOVES" if (vn[0] != vo[0] or vn[0].endswith("MOVES") or vn[0] == "engine LEGAL") else "holds"
            print("%s:%d [%s%s] %s `%s`   %s" % (f, ln, kind, "" if not field else ", " + field, mv, pt,
                                              "; ".join("%s := %s" % b for b in bs)[:300]))
            print("      control: %s %s" % (vo[0], vo[1][:220]))
            print("      now:     %s %s" % (vn[0], vn[1][:220]))
    nop = [(f, ln) for f in DOCF for ln, l_ in enumerate(docs[f].split("\n"), 1)   # noqa: F821
           if "WHOLE " in l_ and " / FIND-ALL " in l_ and answer_part(l_)   # noqa: F821
           and not re.search(r"`", l_[l_.index(answer_part(l_)) + len(answer_part(l_)):])]   # noqa: F821
    print("\n== three-mode lines naming no program after their answers (%d): %s" % (len(nop), nop))
    print("\n== not run by the evidence reader (%d)" % len(unrun))
    for f, ln, kind, field, pt, bs, cl, vo, vn in unrun:
        print("%s:%d [%s] `%s`: %s %s" % (f, ln, kind, pt[:110], vn[0], vn[1][:120]))
    return rows, cons


if CENSUS1132:
    _cd1132 = {f_: _git8("docs/design/predicates/" + f_, START1132) for f_ in DOCF}   # noqa: F821
    census_print1132(_cd1132, START1132)
    sys.exit(0)
