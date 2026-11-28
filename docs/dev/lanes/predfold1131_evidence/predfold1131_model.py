#!/usr/bin/env python3
"""predfold1131_model.py: lane predfold1131's evidence, the successor of predfold1130_model.py.

The fold of the owner's 2026-11-28 rulings on the kinds of macro argument (record
docs/design/plan_row_bodies/COND-FAMILY.md, from "2026-11-28 OWNER, DISCUSSION and a PROPOSAL on reference-call-mark"
to the end): argument-kinds ("agree all 8"; its line 3 withdrawn the same day), symbol-two-names ("yes I like that
solution. Drop chain until we find a use case"), chain-setting (ruled, then dropped: parked). DESIGN evidence only:
nothing here rules; no check under `make` reads it.

It LOADS predfold1130's model unchanged up to its checks (`# ==== CHECKS1130`; the older models load through it),
then puts a FRONT END before its entry `prog`, switched by X1131[0] (off: predfold1130 as merged, the control of the
census and of SWEEP1131). The front end reads the RULED spellings and hands the in-force engine its own:
  OLD1131    the old spellings are refused (a head or call argument `x:`, `l = x:`; a head list `((=year))`): the
             ruling replaces them (argument-kinds lines 2 and 6).
  SYM1131    a symbol (argument-kinds line 2): `a=` in a head, `x=` at a call (`l = x=` by name; `_=` declines, line
             4). A mark at one end without the other is refused (a manager's reading). Handed on as `a:` / `x:`.
  TWO1131    symbol-two-names: one label, two names. Built mechanically per call: a declined symbol the body reads
             is a fresh private name (`_=` -> `_sym1131N:`, set for nobody outside the body); a caller name sent to
             two or more symbols of one call, which the body reads, keeps the body's own name inside: the body's
             placement `[a = X]` is written `[a = [_a1131N = X]]` and its reads of `a` read `_a1131N` (the caller
             sees its name set at each placement and reads the last, the in-force engine's rule).
  REFW1131   a label reference (argument-kinds line 5): `=date` in a head. At the call: a pattern written in
             place, a name not placed, or a read before the match is refused (line 7); a binding placed bare twice
             reads its last placement (reference-placed-twice; predfold1130's explicit-label spelling) unless the
             body asks the group question `@date` (every setting visible at the call: a manager's reading). At the
             definition: a body that places or sets the reference is refused. The call is inlined, the body's
             `date` read as the caller's argument name (its path rules, `$date`, `@date` alike).
  LIST1131   a label reference with a list (line 6): `=(=year)` in a head, handed on as the in-force `((=year))`.
The checks: RULE1131, CENSUS1131, SWEEP1131, ERRSWEEP1131, SPELL1131, QUOTES1131, TAGS1131, READINGS1131,
SUCCESSOR1131, PLANTS1131 (one plant per check at least).
The verdict is the last line, `predfold1131_model: N checks, F failed`; it exits non-zero iff that line reports a
failure. PINNED COMMITS: this model reads git ONLY by commit id (START1131, REC1131).
`PREDFOLD1131_CENSUS=1` prints the census of the documents at START1131 (every printed program respelled, the
control on the old text against this model on the respelled) and exits 0. `PREDFOLD1131_LIGHT=1` skips SUCCESSOR1131;
`PREDFOLD1131_SUCCDIR=DIR` an existing EMPTY scratch directory for the successor outputs; `PREDFOLD1131_READDUMP=1`
reads DIR instead of re-running; `PREDFOLD1131_WRITEDECL=F` writes the seen reds as a declaration draft;
`PREDFOLD1131_SABOTAGE=sN` plants one wrong rule, fact or text (PLANTS1131); `=all` runs each plant in its own LIGHT
subprocess.
Run: `timeout 14000 python3 -I -B <this dir>/predfold1131_model.py` from the worktree root.
"""
import builtins
import os
import re
import subprocess
import sys

MY1131 = os.path.abspath(__file__)
HERE1131 = os.path.dirname(MY1131)
LANES1131 = os.path.normpath(os.path.join(HERE1131, ".."))
P1130 = os.path.join(LANES1131, "predfold1130_evidence", "predfold1130_model.py")
START1131 = "10cc6fde1"                                      # this lane's starting commit (lane/predfold1131), PINNED
SAB1131 = os.environ.get("PREDFOLD1131_SABOTAGE", "")
LIGHT1131 = os.environ.get("PREDFOLD1131_LIGHT") == "1"
CENSUS1131 = os.environ.get("PREDFOLD1131_CENSUS") == "1"
PREFIX1131 = ("PREDFOLD1130_", "PREDFIX114_", "PREDFOLD1129_", "PREDFIX113_", "PREDFOLD1128_", "PREDFIX112_",
              "PREDFOLD1127_", "PREDFIX111_", "PREDFOLD1125_", "PREDFIX90_")
_src1130 = builtins.open(P1130, encoding="utf-8").read()
_a1131 = _src1130.index("\n# ==== CHECKS1130 (a probe loads the model up to this line)") + 1
_sav1131 = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith(PREFIX1131)}
__file__ = P1130
exec(compile(_src1130[:_a1131], P1130, "exec"), globals())   # noqa: S102  predfold1130's engines, unchanged
__file__ = MY1131
os.environ.update(_sav1131)
X1131 = [True]
NM = r"[A-Za-z_]\w*"


def s1131(q):
    return SAB1131 == q


# ================================================================== the spellings: splitting, reading, respelling
def _split1131(inner):
    """top-level comma split (parentheses, brackets, braces and quotes respected)."""
    out, depth, cur, q = [], 0, "", None
    for ch in inner:
        if q:
            cur += ch
            if ch == q:
                q = None
            continue
        if ch in "\"`":
            q = ch
        elif ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
        else:
            cur += ch
    out.append(cur)
    return out


def _calls1131(e):
    """every call `name(` in e that is a macro call or head (an identifier right before the parenthesis, not a
    group-question word's operand list): (start of args, end of args)."""
    out = []
    for m in re.finditer(r"(?<![\w$@])([A-Za-z_][\w.]*)\(", e):
        i = m.end()
        depth, j, q = 1, i, None
        while j < len(e) and depth:
            ch = e[j]
            if q:
                if ch == q:
                    q = None
            elif ch in "\"":
                q = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            j += 1
        if depth == 0:
            out.append((m.group(1), i, j - 1))
    return out


def _map_args1131(e, fn):
    """e with every call's (or head's) top-level arguments passed through fn(argtext) -> argtext, innermost first
    (the text is rebuilt once per call, from the right)."""
    calls = sorted(_calls1131(e), key=lambda c: -c[1])
    for name, a, b in calls:
        if name.startswith(("rx.", "some", "all", "count")) and False:
            continue
        inner = e[a:b]
        parts = _split1131(inner)
        new = ",".join(fn(p) for p in parts)
        if new != inner:
            e = e[:a] + new + e[b:]
    return e


def respell_arg1131(p, head=False):
    """the OLD spelling of one argument or head parameter respelled (argument-kinds lines 2 and 6): `x:` -> `x=`,
    `l = x:` -> `l = x=`; in a head a list `(=year)` / `(y1 = year)` -> `=(=year)` / `=(y1 = year)`."""
    lead = p[:len(p) - len(p.lstrip())]
    trail = p[len(p.rstrip()):]
    s = p.strip()
    m = re.fullmatch(r"(%s(?:\.%s)*)\s*:" % (NM, NM), s)
    if m:
        return lead + m.group(1) + "=" + trail
    m = re.fullmatch(r"(%s)(\s*=\s*)(%s)\s*:" % (NM, NM), s)
    if m:
        return lead + m.group(1) + m.group(2) + m.group(3) + "=" + trail
    if head and re.fullmatch(r"\(\s*=?%s(\s*=\s*%s)?(\s*,\s*=?%s(\s*=\s*%s)?)*\s*\)" % (NM, NM, NM, NM), s) and "=" in s:
        return lead + "=" + s + trail
    return p


def respell1131(e, head=False):
    """a program's or a body's text in the RULED spellings (calls only: a head is respelled by respell_bind1131)."""
    return _map_args1131(e, lambda p: respell_arg1131(p, head))


def respell_bind1131(b):
    """`NAME(params) := body` respelled: the head's parameters (lists included), the body's calls."""
    m = re.match(r"(\s*%s)(\((.*?)\))?(\s*:=\s*)(.*)$" % NM, b, re.S)
    if not m or not m.group(2):
        if m:
            return m.group(1) + m.group(4) + respell1131(m.group(5))
        return respell1131(b)
    hm = re.match(r"(\s*%s)\(" % NM, b)
    i = hm.end()
    depth, j = 1, i
    while j < len(b) and depth:
        depth += {"(": 1, ")": -1}.get(b[j], 0)
        j += 1
    head_in = b[i:j - 1]
    rest = b[j:]
    mm = re.match(r"(\s*:=\s*)(.*)$", rest, re.S)
    if not mm:
        return b
    newh = ",".join(respell_arg1131(p, True) for p in _split1131(head_in))
    return b[:i] + newh + ")" + mm.group(1) + respell1131(mm.group(2))


# ================================================================== the front end: OLD1131, SYM1131, TWO1131, REFW1131, LIST1131
def _head1131(b):
    """(name, [param texts], body) of a binding text, or None."""
    hm = re.match(r"\s*(%s)\(" % NM, b)
    if not hm:
        m = re.match(r"\s*(%s)\s*:=\s*(.*)$" % NM, b, re.S)
        return (m.group(1), None, m.group(2).strip()) if m else None
    i = hm.end()
    depth, j = 1, i
    while j < len(b) and depth:
        depth += {"(": 1, ")": -1}.get(b[j], 0)
        j += 1
    mm = re.match(r"\s*:=\s*(.*)$", b[j:], re.S)
    if not mm:
        return None
    return hm.group(1), [p.strip() for p in _split1131(b[i:j - 1])], mm.group(1).strip()


def kind1131(p):
    """a head parameter's kind: ('sym', name) `a=` or `a = _=`; ('list', '(...)') `=(=year)`; ('ref', name) `=date`;
    ('old', why); ('plain', name)."""
    if re.fullmatch(r"%s\s*:" % NM, p) or re.fullmatch(r"%s\s*=\s*%s\s*:" % (NM, NM), p):
        return ("old", "`%s`: a symbol is written `%s` in the head (argument-kinds line 2)" % (p, respell_arg1131(p)))
    if p.startswith("(") or p.startswith("__ref__"):
        return ("old", "`%s`: a list reference is written `=%s` in the head (argument-kinds line 6)" % (p, p))
    m = re.fullmatch(r"(%s)\s*=" % NM, p)
    if m:
        return ("sym", m.group(1))
    m = re.fullmatch(r"(%s)\s*=\s*(%s)\s*=" % (NM, NM), p)
    if m:
        return ("sym", m.group(1))
    if p.startswith("=("):
        return ("list", p[1:])
    m = re.fullmatch(r"=\s*(%s)" % NM, p)
    if m:
        return ("ref", m.group(1))
    return ("plain", p.split("=")[0].strip())


def _reads1131(body, n):
    """the body reads n (a condition `(n:` or `(n.`, a group question `@n`, a value `$n`, an index `n[`)."""
    return bool(re.search(r"\(\s*%s\s*[:.\[]|[@$]%s(?![\w])" % (re.escape(n), re.escape(n)), body))


def _places1131(body, n):
    """the body places or sets n: a label `[n =`, a hole `${n}` or `${[... = n]}`, a group name `${n}>`, or the
    bare name in pattern position (outside a condition, not `$n`/`@n`, not followed by `.`, `:` or `(`)."""
    if re.search(r"\[\s*%s\s*=|\$\{\s*%s\s*\}|=\s*%s\s*\]" % ((re.escape(n),) * 3), body):
        return True
    pat = re.sub(r"\([^()]*:[^()]*\)", "", body)
    pat = re.sub(r"(?<![\w.])(some|all|count|none)\([^()]*\)", "", pat)
    return bool(re.search(r"(?<![\w.$@])%s(?![\w.:(\[])" % re.escape(n), pat))


class _Fresh1131:
    n = 0


def _fresh1131(base):
    _Fresh1131.n += 1
    return "_%s1131n%d" % (base.lstrip("_") or "s", _Fresh1131.n)


def front1131(expr, binds):
    """(expr, binds) in the in-force engine's spelling, or CompileError (the OLD1131, SYM1131, TWO1131, REFW1131,
    LIST1131 rules above)."""
    binds = [re.sub(r"__nref__(\w+)", lambda m: "=(%s)" % ", ".join(
        ("%s = %s" % tuple(x.split("_EQ_")) if "_EQ_" in x else "=" + x) for x in m.group(1).split("__")), b_)
        for b_ in binds]                                    # the sweep's encoding of a list head read back
    heads = {}
    for b in binds:
        h = _head1131(b)
        if h and h[1] is not None:
            heads[h[0]] = h
    # OLD1131: an old spelling anywhere is refused
    for n, ps, body in heads.values():
        for p in ps:
            k = kind1131(p)
            if k[0] == "old" and not s1131("s1"):
                raise CompileError("at %s's head: %s" % (n, k[1]))              # noqa: F821
    for t in [expr] + [h[2] for h in heads.values()]:
        for name, a, b in _calls1131(t):
            for p in _split1131(t[a:b]):
                if (re.fullmatch(r"\s*%s(?:\.%s)*\s*:\s*" % (NM, NM), p) or re.fullmatch(r"\s*%s\s*=\s*%s\s*:\s*" % (NM, NM), p)) \
                        and not s1131("s1"):
                    raise CompileError("at `%s(...)`: `%s`: a symbol is sent as `%s` (argument-kinds line 2)" % (   # noqa: F821
                        name, p.strip(), respell_arg1131(p).strip()))
    # REFW1131 at the definition: a reference is never placed or set
    for n, ps, body in heads.values():
        for p in ps:
            k = kind1131(p)
            if k[0] == "ref" and _places1131(body, k[1]) and not s1131("s2"):
                raise CompileError("at %s's definition: the body places or sets its reference `%s`; a label "   # noqa: F821
                                   "reference is read, never placed or set (argument-kinds line 5)" % (n, k[1]))
    # the calls, in the program and in the bodies (a body passing its symbol on)
    newb = {}

    def do_calls(t, owner):
        calls = sorted([c for c in _calls1131(t) if c[0] in heads], key=lambda c: -c[1])
        for name, a, b in calls:
            hn, ps, body = heads[name]
            args = _split1131(t[a:b])
            if len(args) != len(ps):
                continue                                     # the in-force engine's own arity rules
            kinds = [kind1131(p) for p in ps]
            sent = {}
            for (k, arg) in zip(kinds, args):
                s = arg.strip()
                mm = re.fullmatch(r"(?:%s\s*=\s*)?(%s)\s*=" % (NM, NM), s)
                if k[0] == "sym":
                    if re.fullmatch(r"%s(?:\.%s)+\s*=" % (NM, NM), s):
                        raise CompileError("at `%s(%s)`: `%s`: a symbol sent is ONE new name, never a path "   # noqa: F821
                                           "(label-kinds)" % (name, t[a:b], s))
                    if not mm and not s1131("s3"):
                        raise CompileError("at `%s(%s)`: `%s` for the symbol `%s=` of %s: a symbol is sent marked, "   # noqa: F821
                                           "`x=` (or `_=` to decline): a mark at one end without the other (a "
                                           "manager's reading)" % (name, t[a:b], s, k[1], name))
                    if mm and mm.group(1) != "_":
                        sent.setdefault(mm.group(1), []).append(k[1])
                elif mm and not re.fullmatch(r"%s\s*=\s*%s\s*=" % (NM, NM), s) and not s1131("s3"):
                    raise CompileError("at `%s(%s)`: `%s` is sent as a symbol, but %s's parameter `%s` is not one "   # noqa: F821
                                       "(`%s=` in the head): a mark at one end without the other (a manager's reading)" % (
                                           name, t[a:b], s, name, ps[kinds.index(k)], k[1] if k[0] == "plain" else "a"))
            # TWO1131: the body's own names where the caller's would not be its own
            new_args = list(args)
            nbody = body
            special = False
            for idx, (k, arg) in enumerate(zip(kinds, args)):
                if k[0] != "sym":
                    continue
                s = arg.strip()
                mm = re.fullmatch(r"(?:(%s)\s*=\s*)?(%s)\s*=" % (NM, NM), s)
                cn = mm.group(2)
                if not _reads1131(body, k[1]) or s1131("s4"):
                    continue
                if cn == "_":
                    f = _fresh1131("sym")
                    new_args[idx] = arg.replace("_=", f + "=", 1)
                elif len(sent.get(cn, [])) > 1:
                    f = _fresh1131(k[1])
                    if not re.search(r"\[\s*%s\s*=" % re.escape(k[1]), nbody):
                        raise CompileError("TWO1131: only a `[%s = X]` placement is modelled for a shared caller name" % k[1])   # noqa: F821
                    nbody = re.sub(r"\[\s*%s\s*=\s*" % re.escape(k[1]), "[%s = [%s = " % (k[1], f), nbody)
                    nbody = _close_label1131(nbody, f)
                    nbody = re.sub(r"(\(\s*)%s(\s*[:.\[])" % re.escape(k[1]), r"\g<1>%s\2" % f, nbody)
                    nbody = re.sub(r"([@$])%s(?![\w])" % re.escape(k[1]), r"\g<1>%s" % f, nbody)
                    special = True
            name2 = name
            if special:
                name2 = "%s__two1131n%d" % (name, len(newb) + 1)
                newb[name2] = "%s(%s) := %s" % (name2, ", ".join(ps), nbody)
            # REFW1131 at the call: inline
            refs = [(i, k[1]) for i, k in enumerate(kinds) if k[0] == "ref"]
            if refs:
                rest = t[:a] + t[b:]
                ib = body if not special else nbody
                for i, rn in refs:
                    arg = new_args[i].strip()
                    if not re.fullmatch(NM, arg) and not s1131("s5"):
                        raise CompileError("at `%s(%s)`: a label reference names a label set where the call is "   # noqa: F821
                                           "written, not a pattern (argument-kinds line 7)" % (name, t[a:b]))
                    if t is expr:
                        placed = _placed_names1131(rest)
                        if arg not in placed and not s1131("s5"):
                            raise CompileError("at `%s(%s)`: `%s` is not a label set where the call is written "   # noqa: F821
                                               "(argument-kinds lines 5 and 7)" % (name, t[a:b], arg))
                        if _inside_seq128(t, a) and rest.find(arg, a) >= a:   # noqa: F821
                            raise CompileError("at `%s(%s)`: a read before the match: `%s` is matched after the call "   # noqa: F821
                                               "(argument-kinds line 7)" % (name, t[a:b], arg))
                    ib = re.sub(r"(?<![\w.])([$@]?)%s(?![\w])" % re.escape(rn), r"\g<1>%s" % arg, ib)
                if any(k[0] != "ref" for k in kinds):
                    raise CompileError("REFW1131: a label reference beside another parameter kind is not modelled")   # noqa: F821
                t = t[:a - len(name) - 1] + "(" + ib + ")" + t[b + 1:]
                continue
            t = t[:a] + ",".join(new_args) + t[b:]
            if name2 != name:
                t = t[:a - len(name) - 1] + name2 + t[a - 1:]
        return t

    expr = do_calls(expr, None)
    out = []
    for bb in binds + list(newb.values()):
        h = _head1131(bb)
        if h and h[1] is not None and any(kind1131(p)[0] == "ref" for p in h[1]):
            continue                                         # inlined at every call
        if h and h[1] is not None:
            body = do_calls(h[2], h[0])
            ps = []
            for p in h[1]:
                k = kind1131(p)
                if k[0] == "sym":
                    ps.append(re.sub(r"=\s*$", ":", p))
                elif k[0] == "list":
                    ps.append(k[1])
                else:
                    ps.append(p)
            out.append("%s(%s) := %s" % (h[0], ", ".join(ps), body))
        else:
            out.append(bb)
    expr = _map_args1131(expr, _sym_to_engine1131)
    out = [_bind_args1131(b_) for b_ in out]
    return reftwice_ref1131(expr, out), out


def _close_label1131(body, f):
    """after `[a = [f = X` was written for `[a = X]`: close the inner label where the outer closes."""
    i = body.index("[%s = " % f) + len("[%s = " % f)
    depth = 1
    j = i
    while j < len(body) and depth:
        depth += {"[": 1, "]": -1}.get(body[j], 0)
        j += 1
    return body[:j - 1] + "]]" + body[j:]


def _sym_to_engine1131(p):
    s = p.strip()
    if re.fullmatch(r"%s\s*=" % NM, s):
        return p.replace("=", ":", 1) if p.count("=") == 1 else p
    m = re.fullmatch(r"(\s*%s\s*=\s*%s)\s*=(\s*)" % (NM, NM), p)
    if m:
        return m.group(1) + ":" + m.group(2)
    return p


def _bind_args1131(b):
    h = _head1131(b)
    if not h or h[1] is None:
        return b
    return "%s(%s) := %s" % (h[0], ", ".join(h[1]), _map_args1131(h[2], _sym_to_engine1131))


def _placed_names1131(rest):
    """the names set where the call is written: explicit labels `[n =`, groups `(?<n>`, and bare binding names in
    pattern position (the automatic label of a placement)."""
    out = set(re.findall(r"\[\s*(%s)\s*=" % NM, rest)) | set(re.findall(r"\(\?<(%s)>" % NM, rest))
    pat = re.sub(r"\([^()]*:[^()]*\)", "", rest)
    for m in re.finditer(r"(?<![\w.$@])(%s)(?![\w.(:])" % NM, pat):
        if m.group(1) not in ("SEQ",):
            out.add(m.group(1))
    return out


def reftwice_ref1131(expr, binds):
    return expr


def _msg1131(m):
    """the in-force engine's messages in the ruled spellings."""
    m = re.sub(r"`(%s):`" % NM, r"`\1=`", m)
    m = m.replace("((=", "=(=").replace("marked `l:`", "marked `l=`")
    m = re.sub(r"(\w)\(\(", r"\1(=(", m)
    m = re.sub(r"\((_?%s):\)" % NM, r"(\1=)", m)
    return m


_PROG1131 = prog                                             # noqa: F821  predfold1130's entry
FRLOG1131 = []


def prog(expr, binds=(), **opts):                            # noqa: F811
    if not X1131[0]:
        return _PROG1131(expr, list(binds), **opts)
    e2, b2 = front1131(expr, list(binds))
    if (e2, b2) != (expr, list(binds)):
        FRLOG1131.append((expr, e2))
    try:
        return _PROG1131(e2, b2, **opts)
    except CompileError as e:                                # noqa: F821
        raise CompileError(_msg1131(str(e)))                 # noqa: F821


def enc1131(t):
    """the sweep's binding reader takes one level of parentheses: a list head `NAME(=(=a, =b)) :=` is encoded
    `NAME(__nref__a__b) :=` (front1131 reads it back). An OLD list head is left to predfold1128's encoder (and
    refused by OLD1131)."""
    def one(m):
        parts = _split1131(m.group(2))
        res = []
        for p in parts:
            s = p.strip()
            if s.startswith("=("):
                items = [x.strip() for x in s[2:-1].split(",")]
                res.append("__nref__" + "__".join(
                    (x.lstrip("=") if x.startswith("=") else "_EQ_".join(y.strip() for y in x.split("="))) for x in items))
            else:
                res.append(s)
        return "%s(%s) :=" % (m.group(1), ", ".join(res))
    return re.sub(r"(\w+)\(((?:[^()]|\([^()]*\))*=\((?:[^()]|\([^()]*\))*)\) :=", one, t)


# ================================================================== the census: every printed program, respelled
def census1131(docs):
    """(progs, rows, unparsed, respelled): every program printed on a three-mode or compile-error line of the six
    documents (printed129's reader), its respelling (respell1131 on the program, respell_bind1131 on each binding),
    the control on the OLD text (X1131 off: predfold1130) against this model on the RESPELLED text; a legality move
    is a row. 'unparsed' = the programs the evidence reader cannot read (FALLBACK114 or a crash) under either."""
    progs = printed129(docs)                                 # noqa: F821
    rows, unparsed, resp = [], [], []
    for f, ln, kind, e, binds, fld in progs:
        b0 = [re.sub(r"__ref__(\w+)", lambda m: "(%s)" % ", ".join("=" + x for x in m.group(1).split("__")), x)
              for x in binds]
        e1 = respell1131(e)
        b1 = [respell_bind1131(x) for x in b0]
        if (e1, b1) != (e, b0):
            resp.append((f, ln, fld, e, e1, b0, b1))
        X1131[0] = False
        FALLLOG114.clear()                                   # noqa: F821
        try:
            o = run11(e, binds)                              # noqa: F821
        finally:
            X1131[0] = True
        ofb = bool(FALLLOG114) or _fallback1130(o[1])        # noqa: F821
        FALLLOG114.clear()                                   # noqa: F821
        n = run11(e1, b1)                                    # noqa: F821
        nfb = bool(FALLLOG114) or _fallback1130(n[1])        # noqa: F821
        if ofb or nfb:
            unparsed.append((f, ln, fld, kind, e, (o[1] or n[1] or "a legal fallback answer")[:110]))
        ov = "legal" if o[0] is not None else "error"
        nv = "legal" if n[0] is not None else "error"
        if ov != nv:
            rows.append(("%s to %s" % (ov, nv), f, ln, fld, kind, e1, b1, o[1] or "", n[1] or ""))
    return progs, rows, unparsed, resp


# ==== CHECKS1131 (a probe loads the model up to this line)
_sw_a = _src128.index('exec(compile(_src11[_src11.index("def sw11(docs):")')   # noqa: F821
_sw_b = _src128.index("OLD128 = {f_: _git8(")             # noqa: F821
exec(compile(_src128[_sw_a:_sw_b], P128, "exec"), globals())     # noqa: S102,F821
RESULTS.clear()                                              # noqa: F821
_SWEEP_ONE1131 = sweep_one                                   # noqa: F821


def sweep_one(line_, a, pt, tail):                           # noqa: F811
    if X1131[0]:
        tail = enc1131(tail)
    return _SWEEP_ONE1131(line_, a, pt, tail)


if CENSUS1131:
    _docs = {f_: _git8("docs/design/predicates/" + f_, START1131) for f_ in DOCF}   # noqa: F821
    progs_, rows_, unp_, resp_ = census1131(_docs)
    nol_ = nolines1130(_docs, progs_)                       # noqa: F821
    nb_ = sum(1 for p_ in progs_ if p_[5] == "base")
    by_ = {}
    for r_ in rows_:
        by_.setdefault((r_[0], r_[3] == "base"), []).append(r_)
    print("predfold1131 census at %s: %d printed programs on three-mode and compile-error lines of the six documents "
          "(%d in base files); %d of them respelled (%d in base files); the evidence reader could not parse %d of them "
          "(%d in base files: the in-force engine's FALLBACK114 or a crash, under either engine). Programs whose "
          "legality moves (predfold1130 on the old text -> predfold1131 on the respelled): %s" % (
              START1131, len(progs_), nb_, len(resp_), sum(1 for r_ in resp_ if r_[2] == "base"), len(unp_),
              sum(1 for u_ in unp_ if u_[2] == "base"),
              ", ".join("%s%s %d" % (k_[0], " (base)" if k_[1] else " (details)", len(v_))
                        for k_, v_ in sorted(by_.items())) or "none"))
    print("and %d three-mode or compile-error lines on which the reader found no program with a read (listed last)" % (
        len(nol_)))
    for k_ in sorted(by_, key=lambda k: (not k[1], k[0])):
        print("\n== %s, %s (%d)" % (k_[0], "base files" if k_[1] else "details files", len(by_[k_])))
        for cls, f, ln, fld, kind, e, binds, oe, ne in by_[k_]:
            print("%s:%d [%s%s] `%s`   %s" % (f, ln, kind, "" if fld == "base" else ", field " + fld, e, "; ".join(binds)))
            print("      predfold1130 (old text): %s" % ("legal" if not oe else "refused: " + oe[:220]))
            print("      predfold1131 (respelled): %s" % ("legal" if not ne else "refused: " + ne[:220]))
    print("\n== respelled programs (%d)" % len(resp_))
    for f, ln, fld, e, e1, b0, b1 in resp_:
        print("%s:%d [%s] `%s` -> `%s`" % (f, ln, fld, e, e1))
        for x_, y_ in zip(b0, b1):
            if x_ != y_:
                print("      %s  ->  %s" % (x_, y_))
    print("\n== not parsed by the evidence reader (%d)" % len(unp_))
    for f, ln, fld, kind, e, why in unp_:
        print("%s:%d [%s, %s] `%s`: %s" % (f, ln, fld, kind, e[:120], why))
    print("\n== lines with no program read (%d)" % len(nol_))
    for x_ in nol_:
        print("%s:%d %s" % x_)
    sys.exit(0)
