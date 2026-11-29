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
    elif re.match(r"\(\?-?i:", pre) and post.endswith(")"):   # _lit1132's scoping of a leading `(?i)` / `(?-i)`
        k_ = pre.index(":") + 1
        flag, pre, post = ("-i" if pre[2] == "-" else "i"), pre[k_:], post[:-1]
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


def resolve_class1132(pt, tail, bs):
    """a place RESOLVE1132 judges: `any_case(`, a flagged `&`/`~` place (a flag line), or a hole under a leading explicit
    flag holding an expression written in place (`/(?i)${/x(?!ab)../}/`)."""
    return (re.search(r"any_case\(", pt) is not None) or (
        FLAGTAIL.search(tail) is not None and _amp_place1132([pt] + [b for _, b in bs], bs)) or (   # noqa: F821
        re.fullmatch(r"/\(\?-?i\)\$\{\s*[/~\[(\"].*\}/", pt) is not None)


def judge1132(f, ln, kind, pt, bs, tail, line_, mode_new=True):
    """(verdict, text) of one printed program under this model (mode_new) or the control."""
    if resolve_class1132(pt, tail, bs):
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


# ================================================================== the checks
RESULTS.clear()                                              # noqa: F821
DOCS1132 = dict(NOWS)                                        # noqa: F821  the documents at the worktree (the fold)
OLDDOCS1132 = {f_: _git8("docs/design/predicates/" + f_, START1132) for f_ in DOCF}   # noqa: F821


def unit1132(name, what):
    print("== %s: %s" % (name, what))




def resolve_lines1132(docs):
    return [r for r in printed_lines1132(docs) if resolve_class1132(r[3], r[5], r[4])]


def run_resolve1132(p_, binds, prog_i, mode="result"):
    try:
        return place1132(p_, binds, prog_i, mode), None
    except Resolve1132Error as e:
        return None, e.args


# ================================================================== RULE1132
# verdicts and texts typed from the RULED WORDS, the record's pasted runs and the manager's readings (never from the
# documents' answers or the engines): (name, engine, program, binds, "legal"/"error", [(text, HOLDS/FAILS)], a phrase
# the refusal must carry, (searched subject, found, at) or None, (find-all subject, [(found, at)]) or None).
TW = ["twice(rx) := rx SEQ \",\" SEQ rx", "A := /(?<d>\\d)/"]
DX = ["D(l=) := /(?<:${l}>\\d),(?<:${l}>\\d)/"]
SM1132 = "small(=n) := (n: < 2100)"
BIG1132 = "big(=n) := (n: > 1)"
S1_1132 = "S(a=) := [a = /\\d/] & (a: < 5)"
RULE1132 = [
    ("R1 the plain read, the record's pasted run", "E", "twice(A) & (A.d: <5)", TW, "legal",
     [("7,3", "HOLDS"), ("3,7", "FAILS")], "", ("3,7 7,3", "7,3", 4), ("7,3 3,7 1,2", [("7,3", 0), ("1,2", 8)])),
    ("R1 the group question, both settings, the record's pasted run", "E", "twice(A) & some(@A.d, <5)", TW, "legal",
     [("7,3", "HOLDS"), ("3,7", "HOLDS"), ("7,7", "FAILS")], "", ("7,7 5,3", "5,3", 4),
     ("7,3 8,9 1,2", [("7,3", 0), ("1,2", 8)])),
    ("R1 the manager's reading: `A.d[2]` the second placement", "E", "twice(A) & (A.d[2]: <5)", TW, "legal",
     [("7,3", "HOLDS"), ("3,7", "FAILS")], "", None, None),
    ("R1 the index counts both: `A.d[1]` the first", "E", "twice(A) & (A.d[1]: <5)", TW, "legal",
     [("7,3", "FAILS"), ("3,7", "HOLDS")], "", None, None),
    ("R1 the manager's reading: a symbol placed twice, the plain read the last", "E", "D(x=) & (x: <5)", DX, "legal",
     [("7,3", "HOLDS"), ("3,7", "FAILS")], "", None, None),
    ("R1 the manager's reading: a symbol placed twice, the group question both", "E", "D(x=) & some(@x, <5)", DX,
     "legal", [("7,3", "HOLDS"), ("3,7", "HOLDS"), ("7,7", "FAILS")], "", None, None),
    ("R1+R2 the manager's reading: `@n` of a reference sees the settings where set", "E", "twice(A) & anysmall(A.d)",
     TW + ["anysmall(=n) := some(@n, < 5)"], "legal", [("7,3", "HOLDS"), ("3,7", "HOLDS"), ("7,7", "FAILS")], "", None,
     None),
    ("R2 line 1 a path, the record's pasted run (GRID-3 (a))", "E", "[d = isodate] & small(d.year)", [ISO, SM1132],   # noqa: F821
     "legal", [("1999-01-02", "HOLDS"), ("2200-01-02", "FAILS")], "", ("2200-01-02 1999-01-02", "1999-01-02", 11),
     ("1999-01-02 2200-01-02 2024-05-06", [("1999-01-02", 0), ("2024-05-06", 22)])),
    ("R2 line 1 a path that is an error as a read, the same error", "E", "[d = isodate] & small(d.yr)", [ISO, SM1132],   # noqa: F821
     "error", [], "no label `yr` is reached from `d`", None, None),
    ("R2 line 2 passed on, the record's pasted FWD run", "E", "[d = digit] & fwd(d)",
     ["digit := /\\d/", "fwd(=n) := big(n)", BIG1132], "legal", [("3", "HOLDS"), ("1", "FAILS")], "", ("1 3", "3", 2),
     ("3 1 2", [("3", 0), ("2", 4)])),
    ("R2 line 3 a symbol's name, the record's pasted SYM run", "E", "S(x=) & big(x)", [S1_1132, BIG1132], "legal",
     [("3", "HOLDS"), ("1", "FAILS"), ("7", "FAILS")], "", ("1 7 3", "3", 4), ("3 1 2 7", [("3", 0), ("2", 4)])),
    ("R2 line 3 a declined symbol has no name to send", "E", "S(_=) & big(a)", [S1_1132, BIG1132], "error", [],
     "not a label set where the call is written", None, None),
    ("R3 row three, result-first (the record's pasted run)", "R", "/(?i)${C}/", [("C", "/[a-z]x/ & /[A-Z]x/", False)],
     "legal", [("ax", "FAILS"), ("AX", "FAILS"), ("Ax", "FAILS")], "", None, None),
    ("R3 row three through any_case (line 5: the body IS the definition)", "R", "any_case(/[a-z]x/ & /[A-Z]x/)", [],
     "legal", [("ax", "FAILS"), ("AX", "FAILS")], "", None, None),
    ("R3 row two, result-first (the record's pasted run)", "R", "any_case(/[abAB]{2}/ & ~/ab/)", [], "legal",
     [("aB", "HOLDS"), ("ab", "HOLDS"), ("AB", "HOLDS"), ("aa", "HOLDS")], "", None, None),
    ("R3 row one, the flag the pattern writes wins (the record's pasted run)", "R", "any_case(/(?-i)ho/)", [], "legal",
     [("ho", "HOLDS"), ("HO", "FAILS"), ("Ho", "FAILS")], "", None, None),
    ("R3 told: regex text keeps PCRE's rule, `(?i)` over `/x(?!ab)../` refuses `xab`", "R", "/(?i)${/x(?!ab)../}/",
     [], "legal", [("xab", "FAILS"), ("xAb", "FAILS"), ("xcd", "HOLDS")], "", None, None),
    ("R3 told: a complement resolved case-sensitively, widened back", "R", "/(?i)${/[abAB]{2}/ & ~/ab/}/", [], "legal",
     [("ab", "HOLDS")], "", None, None),
    ("R3 told: the flag inside the complement excludes every case", "R", "/(?i)${/[abAB]{2}/ & ~/(?i)ab/}/", [],
     "legal", [("ab", "FAILS"), ("AB", "FAILS"), ("aa", "HOLDS")], "", None, None),
    ("R3 line 4: a side not regular under an explicit `i`, a compile error", "R", "/(?i)${/([a-z])\\1/ & /[a-z]{2}/}/",
     [], "error", [], "not regular", None, None),
    ("R3 the manager's reading: the line-4 error only under an explicit flag", "R", "/${/([a-z])\\1/ & /[a-z]{2}/}/",
     [], "legal", [("aa", "HOLDS"), ("ab", "FAILS")], "", None, None),
    ("R3 not ruled: an explicit `-i` over a resolved `&`", "R", "/(?-i)${C}/", [("C", "/[a-z]x/ & /Ax/", True)],
     "error", [], "not ruled", None, None),
    ("R3 the manager's reading: a binding of an `&` bound in a library", "R", "/id-${C}/",
     [("C", "/[a-z]+/ & /b.*/", False)], "legal", [("id-blah", "HOLDS"), ("id-BLAH", "FAILS")], "", None, None),
]
unit1132("RULE1132", "the rulings on %d programs (the ruled words, the record's pasted runs, the manager's readings), "
         "each verdict, text and position typed by hand; E = the in-force engine behind REF1132, R = RESOLVE1132" % len(RULE1132))
if s1132("s1"):
    RULE1132[12] = RULE1132[12][:5] + ([("ax", "HOLDS"), ("AX", "HOLDS"), ("Ax", "HOLDS")],) + RULE1132[12][6:]
rl_bad = []
for nm_, en_, e_, b_, want, tx_, ph_, sr_, fa_ in RULE1132:
    if en_ == "E":
        Pg, err = run11(e_, b_)                              # noqa: F821
        W_ = (lambda t, P=Pg: bool(P.whole(t))) if Pg is not None else None
        S_ = (lambda t, P=Pg: (lambda m: (t[m[0]:m[1]], m[0]) if m else None)(P.search(t))) if Pg is not None else None
        F_ = (lambda t, P=Pg: [tuple(x[:2]) for x in P.findall(t)]) if Pg is not None else None
    else:
        Pg, ea = run_resolve1132(e_, b_, False)
        err = "" if ea is None else "%s: %s" % ea
        W_ = (lambda t, P=Pg: P.whole(t)) if Pg is not None else None
        S_ = (lambda t, P=Pg: (lambda r: (t[r[0]:r[1]], r[0]) if r else None)(P.search(t))) if Pg is not None else None
        F_ = (lambda t, P=Pg: P.findall(t)) if Pg is not None else None
    got = "legal" if Pg is not None else "error"
    bad_tx = [(t_, w_) for t_, w_ in tx_ if Pg is not None and ("HOLDS" if W_(t_) else "FAILS") != w_]
    if sr_ and Pg is not None and S_(sr_[0]) != (sr_[1], sr_[2]):
        bad_tx.append(("SEARCHED " + sr_[0], S_(sr_[0])))
    if fa_ and Pg is not None and F_(fa_[0]) != fa_[1]:
        bad_tx.append(("FIND-ALL " + fa_[0], F_(fa_[0])))
    if got != want or bad_tx or (ph_ and ph_ not in (err or "")) or (err or "").startswith(("CRASH", "FALLBACK")) and want == "legal":
        rl_bad.append((nm_, want, got, bad_tx, (err or "")[:160]))
for x_ in rl_bad:
    print("   NOT AS RULED %s: want %s, got %s %s %s" % x_)
check("RULE1132", not rl_bad, "%d programs; not as ruled: %s" % (len(RULE1132), [x_[0] for x_ in rl_bad] or "none"))   # noqa: F821

# ================================================================== RECORD1132: the manager's brute-force runs, re-run
unit1132("RECORD1132", "the record's pasted result-first / sides-first table (resolve-then-insert), re-run by RESOLVE1132 "
         "in both modes under `(?i)` (texts and truth values typed from the record), and the four flag-in-text vs "
         "widened-result counts over the 781 texts of `xaAbB` to length 4 (patterns of this lane's choosing except the "
         "negative lookahead, whose four texts the record names); and the old any_case count (16 of 820 texts of "
         "`aAbBxXzZ7` to length 3 under sides-first) against 0 under result-first")
REC_T1132 = [   # (expression in the hole, [(text, result-first, sides-first)]) as pasted
    ("/[a-z]x/ & /[A-Z]x/", [("ax", False, True), ("AX", False, True), ("Ax", False, True)]),
    ("/[abAB]{2}/ & ~/ab/", [("aB", True, False), ("ab", True, False), ("AB", True, False), ("aa", True, True)]),
    ("/[a-z]+/ & ~/[A-Z]+/", [("blah", True, False), ("BLAH", True, False), ("Blah", True, False)]),
    ("/[a-z]+/ & /b.*/", [("blah", True, True), ("BLAH", True, True), ("xlah", False, False)]),
]
if s1132("s5"):
    REC_T1132[0] = (REC_T1132[0][0], [("ax", True, True)] + REC_T1132[0][1][1:])
rc_bad = []
for ex_, rows_ in REC_T1132:
    pr_ = place1132("/(?i)${%s}/" % ex_, [], False, "result")
    ps_ = place1132("/(?i)${%s}/" % ex_, [], False, "sides")
    for t_, wr, ws in rows_:
        got = (pr_.whole(t_), ps_.whole(t_))
        print("   %-22s %-5s result-first %-5s sides-first %s" % (ex_, t_, got[0], got[1]))
        if got != (wr, ws):
            rc_bad.append((ex_, t_, got))
r1 = re.compile(r"(?i:(?-i:ho))")
row1 = [(t_, bool(r1.fullmatch(t_))) for t_ in ("ho", "HO", "Ho")]
print("   row1 (?i:(?-i:ho)) %s" % row1)
if row1 != [("ho", True), ("HO", False), ("Ho", False)]:
    rc_bad.append(("row1", row1))


def texts1132(alpha, n):
    for k in range(n + 1):
        for t in itertools.product(alpha, repeat=k):
            yield "".join(t)


COST1132 = [("concat/alt/star/class", r"(?:ab|b)*a[ab]", 0, None), ("backreference", r"([ab])\1x", 0, None),
            ("negative lookahead", r"x(?!ab)..", 4, ["xab", "xaB", "xAb", "xAB"]),
            ("positive lookahead", r"x(?=ab)..", 0, None)]
TX781 = list(texts1132("xaAbB", 4))
for nm_, rx_, want_n, want_l in COST1132:
    flag_ = re.compile("(?i:%s)" % rx_)
    plain_ = re.compile(rx_)
    diff = [t_ for t_ in TX781 if bool(flag_.fullmatch(t_)) != any(plain_.fullmatch(r) for r in recasings1132(t_))]
    print("   %-22s texts %d, flag-in-text differs from widened-result on %d %s" % (nm_, len(TX781), len(diff), diff[:6]))
    if len(TX781) != 781 or len(diff) != want_n or (want_l is not None and diff != want_l):
        rc_bad.append((nm_, len(diff), diff[:6]))
TX820 = [t_ for t_ in texts1132("aAbBxXzZ7", 3)]
pr3 = place1132("any_case(/[a-z]x/ & /[A-Z]x/)", [], False, "result")
ps3 = place1132("any_case(/[a-z]x/ & /[A-Z]x/)", [], False, "sides")
n_r, n_s = sum(1 for t_ in TX820 if pr3.whole(t_)), sum(1 for t_ in TX820 if ps3.whole(t_))
print("   any_case row three over %d texts of `aAbBxXzZ7` to length 3: result-first %d, sides-first %d (the old documents' "
      "count 16)" % (len(TX820), n_r, n_s))
if (len(TX820), n_r, n_s) != (820, 0, 16):
    rc_bad.append(("820", n_r, n_s))
check("RECORD1132", not rc_bad, "%d pasted rows, 4 cost counts, the 820-text count; not as pasted: %s" % (   # noqa: F821
    sum(len(r_) for _, r_ in REC_T1132), rc_bad or "none"))

# ================================================================== CENSUS1132 + SWEEP1132 + ERRSWEEP1132
# the programs whose answers the rulings move, and the printed programs the fold removes, TYPED from the rulings and
# the fold's own list (never derived from a sweep): a move is a printed program at START1132 whose printed answers the
# rulings change; a removal is a printed program at START1132 no line prints at the fold.
MOVES1132 = {"/(?i)${C}/", "any_case(/[a-z]x/ & /[A-Z]x/)"}
GONE1132 = {}   # no printed program is removed: the dropped line "Native" (library.md:286 at START1132) named no
                # program (the census's three-mode lines naming none; its answers, typed: WHOLE `ax` FAILS, `AX` FAILS,
                # are the new line "Sides differing only in case"'s, RULE1132), and `/(?-i)${C}/` was prose, never a line
OK3_1132 = ("engine same", "RESOLVE same")
OKE_1132 = ("engine refused", "RESOLVE refused (compile)", "RESOLVE refused (unruled)")


def unrun1132(v):
    return v[0] in ("engine REFUSED", "engine unparsed") or v[0].startswith("RESOLVE refused (unparsed")


unit1132("CENSUS1132", "the census at START1132 re-run: every printed program judged under the rules before this "
         "fold (the control: REF1132 off, RESOLVE1132 sides-first) and under the rulings; the programs whose verdict "
         "or answers differ are the moves, against MOVES1132 (typed from the rulings)")
rows_old, cons_old = census1132(OLDDOCS1132)
if s1132("s6"):
    MOVES1132 = MOVES1132 - {"/(?i)${C}/"}
mv_old = sorted({r[4] for r in rows_old if r[7] != r[8]})
cn_n = len(rows_old)
cn_c = sum(1 for r in rows_old if r[6])
print("   START1132: %d printed programs, %d with a reclassified construct, moved under the rulings: %s" % (
    cn_n, cn_c, mv_old))
check("CENSUS1132", cn_n >= 700 and cn_c >= 40 and set(mv_old) == MOVES1132, "%d programs, %d with a construct; moves "   # noqa: F821
      "%s against the typed %s" % (cn_n, cn_c, mv_old, sorted(MOVES1132)))


def keyed1132(docs, rows):
    return {(r[2], r[4], docs[r[0]].split("\n")[r[1] - 1]): r for r in rows}


unit1132("SWEEP1132", "every printed three-mode line of the six documents at the fold, re-run under the rulings "
         "(the in-force engine behind REF1132, or RESOLVE1132 for a flagged place or `any_case`): a line kept "
         "verbatim from START1132 keeps its START1132 control verdict (the predecessors' sweeps own a line this "
         "evidence cannot run or reads otherwise: a ratchet), a moved program excepted; a new or changed line gives "
         "its printed answers in every mode; every START1132 program no line prints any more is declared (GONE1132)")
rows_now, cons_now = census1132(DOCS1132)
if s1132("s7"):
    i_ = next(i for i, r in enumerate(rows_now) if r[4] == "/(?i)${C}/")
    rows_now[i_] = rows_now[i_][:8] + (("RESOLVE MOVES", "planted"),)
K_OLD1132 = keyed1132(OLDDOCS1132, rows_old)
sw_bad, sw_new, sw_kept, sw_n = [], [], 0, 0
for r in rows_now:
    f, ln, kind, field, pt, bs, cl, vo, vn = r
    if kind != "three-mode":
        continue
    sw_n += 1
    old = K_OLD1132.get((kind, pt, DOCS1132[f].split("\n")[ln - 1]))
    if old is not None and pt not in MOVES1132:
        sw_kept += 1
        if vn != old[7]:
            sw_bad.append((f, ln, pt[:80], "KEPT LINE, VERDICT MOVED", "%s -> %s" % (old[7][0], vn[0])))
        continue
    sw_new.append((f, ln, pt))
    if vn[0] not in OK3_1132:
        sw_bad.append((f, ln, pt[:80], vn[0], vn[1][:120]))
now_p = {r[4] for r in rows_now}
gone = {r[4] for r in rows_old} - now_p
gone_bad = sorted(gone ^ set(GONE1132))
for x_ in sw_bad:
    print("   SWEEP BAD %s:%d `%s` %s %s" % x_)
for x_ in sw_new:
    print("   NEW OR CHANGED %s:%d `%s`" % x_)
print("   %d three-mode lines (%d kept verbatim, %d new or changed, each run); gone from the documents: %s" % (
    sw_n, sw_kept, len(sw_new), sorted(gone)))
check("SWEEP1132", sw_n >= 550 and len(sw_new) >= 15 and not sw_bad and not gone_bad, "%d three-mode lines, %d new or "   # noqa: F821
      "changed; bad %s; gone undeclared or declared but printed %s" % (sw_n, len(sw_new), sw_bad[:3] or "none",
                                                                      gone_bad or "none"))

unit1132("ERRSWEEP1132", "every printed compile-error line at the fold: a line kept verbatim keeps its START1132 "
         "control verdict (a ratchet); a new or changed one is refused under the rulings, by the kind the ruling names "
         "(RESOLVE: compile or unruled; the engine: its refusal)")
es_bad, es_n, es_new = [], 0, []
if s1132("s8"):
    i_ = next(i for i, r in enumerate(rows_now) if r[4] == "S(_=) & big(a)")
    rows_now[i_] = rows_now[i_][:8] + (("engine LEGAL", ""),)
for r in rows_now:
    f, ln, kind, field, pt, bs, cl, vo, vn = r
    if kind != "compile error":
        continue
    es_n += 1
    old = K_OLD1132.get((kind, pt, DOCS1132[f].split("\n")[ln - 1]))
    if old is not None:
        if vn != old[7]:
            es_bad.append((f, ln, pt[:80], "KEPT LINE, VERDICT MOVED", "%s -> %s" % (old[7][0], vn[0])))
        continue
    es_new.append((f, ln, pt[:80], vn[0], vn[1][:110]))
    if vn[0] not in OKE_1132:
        es_bad.append((f, ln, pt[:80], vn[0], vn[1][:120]))
for x_ in es_new:
    print("   NEW OR CHANGED ERROR LINE %s:%d `%s` %s %s" % x_)
for x_ in es_bad:
    print("   ERRSWEEP BAD %s:%d `%s` %s %s" % x_)
check("ERRSWEEP1132", es_n >= 50 and len(es_new) >= 3 and not es_bad, "%d compile-error lines (%d new or changed); "   # noqa: F821
      "bad %s" % (es_n, len(es_new), es_bad[:3] or "none"))

# ================================================================== RESOLVESWEEP1132: the control and the rulings
unit1132("RESOLVESWEEP1132", "every printed line RESOLVE1132 judges (a flagged `&`/`~` place, `any_case`, an explicit "
         "flag over an expression written in a hole): at START1132 under sides-first (the CONTROL: it must reproduce "
         "every such line as printed then, MOVES1132 included), at the fold under result-first (every such line as "
         "printed now)")


def rs_run1132(docs, mode, plant=False):
    out = []
    for f, ln, kind, pt, bs, tail, field in printed_lines1132(docs):
        if not resolve_class1132(pt, tail, bs):
            continue
        line_ = docs[f].split("\n")[ln - 1]
        try:
            p_, b_, pi_ = place_line1132(tail if kind == "three-mode" else tail[len("modes: a compile error "):])
            P = place1132(p_, b_, pi_, mode)
        except Resolve1132Error as e:
            out.append((f, ln, pt, kind, "refused " + e.args[0]))
            continue
        if kind == "compile error":
            out.append((f, ln, pt, kind, "legal"))
            continue
        pr, got = modes_line1132(P, line_)
        if plant:
            got = (got[0][:1] + [(got[0][0][0], "HOLDS" if got[0][0][1] == "FAILS" else "FAILS")] if got[0] else got[0],) + got[1:]
            plant = False
        out.append((f, ln, pt, kind, "same" if pr == got else "MOVES " + fmt1132(got)))
    return out


rs_old = rs_run1132(OLDDOCS1132, "sides", s1132("s13"))
rs_now = rs_run1132(DOCS1132, "result")
rs_bad = [x_ for x_ in rs_old if not (x_[4] == "same" or (x_[3] == "compile error" and x_[4] == "refused compile"))]
rs_bad += [x_ for x_ in rs_now if not (x_[4] == "same" or (x_[3] == "compile error" and x_[4] in ("refused compile",
                                                                                                  "refused unruled")))]
for x_ in rs_old:
    print("   START1132 sides-first %s:%d `%s` %s" % (x_[0], x_[1], x_[2][:70], x_[4][:120]))
for x_ in rs_now:
    print("   fold result-first     %s:%d `%s` %s" % (x_[0], x_[1], x_[2][:70], x_[4][:120]))
check("RESOLVESWEEP1132", len(rs_old) >= 5 and len(rs_now) >= 10 and not rs_bad, "%d lines at START1132 (sides-first), "   # noqa: F821
      "%d at the fold (result-first); not as printed %s" % (len(rs_old), len(rs_now), [x_[:2] for x_ in rs_bad] or "none"))

# ================================================================== SPELL1132
BASES1132 = ("core.md", "library.md", "parked.md")
DETS1132 = ("core_details.md", "library_details.md", "parked_details.md")
OLDSP1132 = re.compile(r"pcrec\.flags\.filter|tak(?:es?|ing) (?:the|an explicit) (?:hole's )?(?:explicit )?(?:`i` |flag )"
                       r"first|counted in the TEXT|[Cc]ounted in the text|candidate body|open any-case-body|"
                       r"open warning-count")
unit1132("SPELL1132", "every non-quote, non-history line (predfix115's reader, verbatim: rulings, rejected and history "
         "skipped, a reading's evidence tail and every double-quoted span dropped; a reading marked SUPERSEDED skipped) "
         "carries none of the retired forms (the warning's name, \"the flag first\", the count in the text, the "
         "candidate body, the two open cells) nor predfix115's old spellings; the control: the same "
         "reader at START1132 finds the retired forms")


def spell1132(docs, rx):
    global OLDSP115
    sav = OLDSP115                                           # noqa: F821
    OLDSP115 = rx
    try:
        hits = spell115(docs)                                # noqa: F821
    finally:
        OLDSP115 = sav
    return [h for h in hits if "SUPERSEDED" not in docs[h[0]].split("\n")[h[1] - 1]]


SPD1132 = dict(DOCS1132)
if s1132("s9"):
    SPD1132["core.md"] = SPD1132["core.md"].replace("hole-flags STANDS", "hole-flags STANDS", 1) + \
        "\n- planted: the sides take the flag first.\n"
    SPD1132["core.md"] = SPD1132["core.md"].replace("- planted: the sides take the flag first.",
                                                    "- planted: each side takes the flag first.", 1)
sp_now, sp_old = spell1132(SPD1132, OLDSP1132), spell1132(OLDDOCS1132, OLDSP1132)
sp_115 = spell1132(SPD1132, OLDSP115)                        # noqa: F821
for x_ in sp_now + sp_115:
    print("   RETIRED FORM %s:%d `%s`" % x_)
print("   control at START1132: %d hits (%s)" % (len(sp_old), sorted(set((x_[0], x_[2]) for x_ in sp_old))[:8]))
check("SPELL1132", not sp_now and not sp_115 and len(sp_old) >= 3, "retired forms now %d, predfix115's old spellings "   # noqa: F821
      "now %d; the control at START1132 finds %d" % (len(sp_now), len(sp_115), len(sp_old)))

# ================================================================== QUOTES1132
unit1132("QUOTES1132", "every base line this lane added or changed (against START1132): each double-quoted span of 12 "
         "characters or more (split at an elision `...`) a verbatim substring of the record at REC1132 or of the "
         "documents at START1132 (a printed line's name), whitespace normalised")
RECN1132 = re.sub(r"\s+", " ", _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC1132))   # noqa: F821
OLDN1132 = re.sub(r"\s+", " ", "\n".join(OLDDOCS1132.values()))
qt_n, qt_bad, qt_l = 0, [], 0
for f_ in BASES1132:
    old_set = set(re.sub(r"\n  +", " ", OLDDOCS1132[f_]).split("\n"))
    t_ = re.sub(r"\n  +", " ", DOCS1132[f_])
    if s1132("s10") and f_ == "core.md":
        t_ = t_.replace("agree counted where set", "agreed: counted where set", 1)
    for l_ in t_.split("\n"):
        if l_ in old_set:
            continue
        qt_l += 1
        for seg in l_.split('"')[1::2]:
            for sub in re.split(r" ?\.\.\. ?", seg):
                sub = re.sub(r"\s+", " ", sub).strip()
                if len(sub) < 12:
                    continue
                qt_n += 1
                if sub not in RECN1132 and sub not in OLDN1132 and not re.search(
                        r"(?m)^%s(?:, [^:]*)?: " % re.escape(sub), t_):
                    qt_bad.append((f_, sub[:80]))
for x_ in qt_bad:
    print("   NOT IN THE RECORD %s: %s" % x_)
check("QUOTES1132", qt_l >= 20 and qt_n >= 10 and not qt_bad, "%d changed base lines, %d quoted spans; not found: %s" % (   # noqa: F821
    qt_l, qt_n, qt_bad or "none"))

# ================================================================== TAGS1132
TITLES1132 = [T_ for T_ in re.findall(r"(?m)^### (.*)$", _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC1132))   # noqa: F821
              if T_.startswith("2026-11-28 OWNER") and (
                  "settings-counted-where-set" in T_ or "reference-forms" in T_ or "any-case-body" in T_
                  or "resolve" in T_.lower())]
unit1132("TAGS1132", "every piece in the `tags:` line of the %d record entries this lane applies (three OWNER "
         "RULING, their LEAN, PROPOSAL and STATEMENT entries) has a details entry citing that entry's title" % len(TITLES1132))
RECT1132 = _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC1132)   # noqa: F821
_dets1132 = "\n".join(DOCS1132[f_] for f_ in DETS1132)
if s1132("s11"):
    _dets1132 = _dets1132.replace(TITLES1132[0], "planted")
_ents1132 = {}
for e_ in re.split(r"\n(?=## )", _dets1132):
    mm = re.match(r"## (\S+) — ", e_)
    if mm:
        _ents1132[mm.group(1)] = e_
tg_bad, tg_n = [], 0
for title in TITLES1132:
    i_ = RECT1132.index("### " + title)
    ent = RECT1132[i_:].split("\n### ", 1)[0]
    tm = re.search(r"^tags: (.*)$", ent, re.M)
    for tg in (tm.group(1).split() if tm else []):
        tg_n += 1
        if title not in _ents1132.get(tg, ""):
            tg_bad.append((tg, title[:60]))
for x_ in tg_bad:
    print("   NO CITATION %s for %s" % x_)
print("   entries: %s" % [t_[:70] for t_ in TITLES1132])
check("TAGS1132", len(TITLES1132) == 8 and tg_n >= 35 and not tg_bad and "core/holes/resolve" in _ents1132,   # noqa: F821
      "%d entries, %d tagged pieces; missing %s" % (len(TITLES1132), tg_n, tg_bad or "none"))

# ================================================================== SUCCESSOR1132
unit1132("SUCCESSOR1132", "every in-force model re-run: predfix115 in full (its SUCCESSOR115 re-runs predfold1131 and "
         "the 26 before it); each red DECLARED in predfold1132_succ_decl.tsv by predfix90's `red_key10` key under "
         "predfold1130's CANON1130; a traceback never")
P90_1132 = os.path.join(LANES1132, "predfix90_evidence", "predfix90_model.py")
_src90_1132 = builtins.open(P90_1132, encoding="utf-8").read()
exec(compile(_src90_1132[_src90_1132.index("CRASH10 = re.compile("):_src90_1132.index("succ_bad, succ_n, succ_t, succ_seen = ")],   # noqa: S102
             P90_1132, "exec"), globals())                   # predfix90's red key, verbatim
P1130_1132 = os.path.join(LANES1132, "predfold1130_evidence", "predfold1130_model.py")
_src1130_1132 = builtins.open(P1130_1132, encoding="utf-8").read()
exec(compile(_src1130_1132[_src1130_1132.index("def _list_end1130(t, i):"):_src1130_1132.index('DECLF1130 = os.path.join(')],   # noqa: S102
             P1130_1132, "exec"), globals())                 # predfold1130's CANON1130, verbatim
DECLF1132 = os.path.join(HERE1132, "predfold1132_succ_decl.tsv")
SD1132 = {}
if os.path.exists(DECLF1132):
    for l_ in builtins.open(DECLF1132, encoding="utf-8").read().split("\n"):
        if l_ and not l_.startswith("#"):
            m_, r_, cls_, why_, key_ = l_.split("\t", 4)
            SD1132.setdefault(m_, {})[r_] = (cls_, key_, why_)
if s1132("s12"):
    SD1132.setdefault("predfix115", {})["PLANTED"] = ("planted", "planted", "planted")
SCR1132 = os.environ.get("PREDFOLD1132_SUCCDIR", "")
RD1132 = os.environ.get("PREDFOLD1132_READDUMP") == "1"
sc_bad, sc_seen, sc_outs = [], [], {}
if not LIGHT1132 or RD1132:
    SUB1132 = os.path.join(SCR1132, "p115")
    if not SCR1132 or not os.path.isdir(SCR1132):
        sc_bad.append(("PREDFOLD1132_SUCCDIR", SCR1132, "NOT A DIRECTORY"))
    elif not RD1132 and os.listdir(SCR1132):
        sc_bad.append(("PREDFOLD1132_SUCCDIR", SCR1132, "NOT EMPTY (a stale dump is read as a model)"))
    elif not RD1132:
        os.mkdir(SUB1132)
        env = {k: v for k, v in os.environ.items() if not k.startswith(PREFIX1132 + ("PREDFOLD1132_",))}
        env["PREDFIX115_SUCCDIR"] = SUB1132
        o_ = subprocess.run([sys.executable, "-I", "-B", P115], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=14000).stdout
        builtins.open(os.path.join(SCR1132, "predfix115.out"), "w", encoding="utf-8").write(o_)
    if os.path.isdir(SCR1132) and os.path.exists(os.path.join(SCR1132, "predfix115.out")):
        sc_outs["predfix115"] = builtins.open(os.path.join(SCR1132, "predfix115.out"), encoding="utf-8").read()
    for mname, out in sorted(sc_outs.items()):
        lines_ = out.rstrip("\n").split("\n")
        last = lines_[-1]
        mm = re.match(r"%s_model: (\d+) checks, (\d+) failed(?: \(([^)]*)\))?$" % mname, last)
        reds = {}
        if mm and not any(x_.startswith("Traceback") for x_ in lines_):
            for r in [x_.strip() for x_ in (mm.group(3) or "").split(",") if x_.strip()]:
                fl_ = next((l_ for l_ in lines_ if l_.startswith("FAIL %s:" % r)), "")
                c_, k_ = red_key10(r, lines_, fl_)           # noqa: F821
                reds[r] = (c_, canon1130(k_))                # noqa: F821
        else:
            reds["TRACEBACK"] = ("TRACEBACK", last)
        decl = SD1132.get(mname, {})
        print("   %-13s last line: %s" % (mname, last[:150]))
        for r, (cls_, key_) in sorted(reds.items()):
            sc_seen.append((mname, r, cls_, key_))
            d_ = decl.get(r)
            if cls_ == "TRACEBACK" or d_ is None or d_[1] != key_:
                sc_bad.append((mname, r, "UNDECLARED" if d_ is None else ("KEY CHANGED" if cls_ != "TRACEBACK" else cls_)))
        for r in sorted(set(decl) - set(reds)):
            sc_bad.append((mname, r, "DECLARED, NOW GREEN"))
    WD1132 = os.environ.get("PREDFOLD1132_WRITEDECL", "")
    if WD1132:
        with builtins.open(WD1132, "w", encoding="utf-8") as fh:
            fh.write("# model\tred\tclass\twhy\tkey (red_key10 under CANON1130: the red's own FAIL line text, list "
                     "literals sorted)\n")
            for mname, r, cls_, key_ in sc_seen:
                fh.write("%s\t%s\t%s\t%s\t%s\n" % (mname, r, cls_, SD1132.get(mname, {}).get(r, ("", "", "WHY?"))[2], key_))
    for x_ in sc_bad:
        print("   NOT AS DECLARED %s %s: %s" % x_)
    check("SUCCESSOR1132", len(sc_outs) == 1 and not sc_bad, "%d model read (predfix115, which reads the 27 before "   # noqa: F821
          "it), %d reds, each against its declared key (%d declared): %s" % (
              len(sc_outs), len(sc_seen), sum(len(v) for v in SD1132.values()), sc_bad or "all as declared"))
else:
    print("   LIGHT: SUCCESSOR1132 not run")

PLANTS1132 = {"s1": "RULE1132", "s2": "RULE1132", "s3": "RULE1132", "s4": "RULE1132", "s5": "RECORD1132",
              "s6": "CENSUS1132", "s7": "SWEEP1132", "s8": "ERRSWEEP1132", "s9": "SPELL1132", "s10": "QUOTES1132",
              "s11": "TAGS1132", "s12": "SUCCESSOR1132", "s13": "RESOLVESWEEP1132"}
if SAB1132 == "all":
    caught = []
    for q_, tgt in sorted(PLANTS1132.items(), key=lambda kv: int(kv[0][1:])):
        env = dict(os.environ, PREDFOLD1132_SABOTAGE=q_, PREDFOLD1132_LIGHT="1")
        if q_ == "s12":
            env["PREDFOLD1132_READDUMP"] = "1"
        o_ = subprocess.run([sys.executable, "-I", "-B", MY1132], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=3000)
        fl1132 = [l_ for l_ in o_.stdout.split("\n") if l_.startswith("FAIL ")]
        ok_ = o_.returncode != 0 and any(l_.startswith("FAIL %s:" % tgt) for l_ in fl1132) and "Traceback" not in o_.stdout
        caught.append((q_, tgt, ok_))
        print("   PLANT %s -> %s: %s; FAIL lines: %s" % (q_, tgt, "CAUGHT" if ok_ else "NOT CAUGHT",
                                                       [l_[:90] for l_ in fl1132]))
    check("PLANTS1132", all(c_[2] for c_ in caught), "%d plants, caught %d" % (len(caught), sum(c_[2] for c_ in caught)))   # noqa: F821

failed1132 = [n_ for n_, ok_ in RESULTS if not ok_]          # noqa: F821
print("predfold1132_model: %d checks, %d failed%s" % (len(RESULTS), len(failed1132),   # noqa: F821
                                                     (" (%s)" % ", ".join(failed1132)) if failed1132 else ""))
sys.exit(1 if failed1132 else 0)
