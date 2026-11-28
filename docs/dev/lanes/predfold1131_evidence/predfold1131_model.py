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
            args = _split1131(t[a:b]) if t[a:b].strip() else []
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
                t = t[:a - len(name) - 1] + ib + t[b + 1:]          # inlined bare, as REF128 does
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
    return re.sub(r"(\w+)\(((?:[^()]|\([^()]*\))*)\) :=", lambda m: one(m) if "=(" in m.group(2) else m.group(0), t)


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


# ================================================================== the checks
REC1131 = "10cc6fde1"                                        # the record's last entry this lane applies (no R-n), PINNED
RECT1131 = _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC1131)   # noqa: F821
RECN1131 = re.sub(r"\s+", " ", RECT1131)
_i1131 = RECT1131.index("### 2026-11-28 OWNER, DISCUSSION and a PROPOSAL on reference-call-mark")


def unit1131(name, what):
    print("== %s: %s" % (name, what))


AH = "A := /(?<h>\\d)/"
ISO = 'isodate := [year = /\\d{4}/] SEQ "-" SEQ [month = /\\d\\d/] SEQ "-" SEQ [day = /\\d\\d/]'
S1 = "S(a=) := [a = /\\d/] & (a: < 5)"
B2 = 'B(a=, b=) := [a = /\\d/] SEQ "," SEQ [b = /\\d/] & (a: < 5)'
RD = "R(=date) := (date.year: < 2100)"
LY = "L(=(=year)) := (year: < 2100)"
BF = "before2100(=(=year)) := (year: < 2100)"
AL = "A(l=) := /(?<:${l}>\\d+)/"
D12 = [("1999-01-02", "HOLDS"), ("2200-01-02", "FAILS")]
# RULE1131: verdicts and texts typed by hand from the RULED WORDS (the asked lines, the asked model of
# symbol-two-names) and the record's pasted runs, never from the engine or the documents:
# (ruling and line, program, binds, "legal"/"error", [(text, HOLDS/FAILS)], a phrase the refusal must carry,
#  [(searched subject, found text, at)], [(find-all subject, [(text, at)])]).
RULE1131 = [
    ("argument-kinds 2 + symbol-two-names: the symbol read by its body and by the caller, the record's run",
     "S(x=) & (x: 3)", [S1], "legal", [("3", "HOLDS"), ("4", "FAILS"), ("7", "FAILS")], "", [], []),
    ("symbol-two-names: the body reads its symbol, declined", "S(_=)", [S1], "legal", [("3", "HOLDS"), ("7", "FAILS")],
     "", [], []),
    ("argument-kinds 4: declined, the label is set for nobody outside the body", "S(_=) & (x: 3)", [S1], "error", [],
     "`x`", [], []),
    ("symbol-two-names: the caller reads only the name it sent", "S(y=) & (x: 3)", [S1], "error", [], "`x`", [], []),
    ("symbol-two-names: two symbols sent one name stay separate inside, the caller reads the last",
     "B(x=, x=) & (x: 5)", [B2], "legal", [("3,5", "HOLDS"), ("7,5", "FAILS"), ("3,7", "FAILS")], "", [], []),
    ("symbol-two-names: the body's declined read, the rx-text form", "C(_=)", ["C(l=) := /(?<:${l}>\\d)/ & (l: <5)"],
     "legal", [("3", "HOLDS"), ("7", "FAILS")], "", [], []),
    ("argument-kinds 5: the label reference over an explicit label, the record's run", "[d = isodate] & R(d)", [ISO, RD],
     "legal", D12, "", [("2200-01-02 1999-01-02", "1999-01-02", 11)],
     [("1999-01-02 2200-01-02 2024-05-06", [("1999-01-02", 0), ("2024-05-06", 22)])]),
    ("argument-kinds 5: over a placement's automatic label", "isodate & R(isodate)", [ISO, RD], "legal", D12, "", [], []),
    ("argument-kinds 5: the body reads the reference as itself", "[d = /\\d/] & small(d)", ["small(=n) := (n: < 5)"],
     "legal", [("3", "HOLDS"), ("7", "FAILS")], "", [], []),
    ("argument-kinds 5: the body never places or sets it", "[d = isodate] & P(d)", [ISO, 'P(=date) := date SEQ "!"'],
     "error", [], "never placed or set", [], []),
    ("argument-kinds 6: the list respelled, the asked example", "[d = isodate] & L(d)", [ISO, LY], "legal", D12, "", [], []),
    ("argument-kinds 6: the body reads the listed names bare and nothing else", "isodate & jan(isodate)",
     [ISO, 'jan(=(=year)) := (month: "01")'], "error", [], "`month`", [], []),
    ("argument-kinds 6 / param-reference: the list over a label lacking it, an error at the call", "yr & before2100(yr)",
     ["yr := /(?<y>\\d{4})/", BF], "error", [], "`year`", [], []),
    ("argument-kinds 7: a pattern written in place", "isodate & R(/(?<year>\\d{4})/)", [ISO, RD], "error", [],
     "not a pattern", [], []),
    ("argument-kinds 7: a name not placed", "R(isodate)", [ISO, RD], "error", [], "`isodate`", [], []),
    ("argument-kinds 7: a read before the match", '(isodate & R(d2)) SEQ " " SEQ d2', [ISO, RD, "d2 := isodate"],
     "error", [], "read before the match", [], []),
    ("argument-kinds 7 + reference-placed-twice: a reference over a label set twice reads the last",
     '[d = isodate] SEQ " " SEQ [d = isodate] & R(d)', [ISO, RD], "legal",
     [("2200-01-01 1999-01-01", "HOLDS"), ("1999-01-01 2200-01-01", "FAILS")], "", [], []),
    ("argument-kinds 8: @n of a reference over a label set twice, the record's run",
     '[d = /\\d/] SEQ "," SEQ [d = /\\d/] & anysmall(d)', ["anysmall(=n) := some(@n, < 5)"], "legal",
     [("7,3", "HOLDS"), ("3,7", "HOLDS"), ("7,7", "FAILS")], "", [("7,7 5,3", "5,3", 4)],
     [("7,3 7,7 1,2", [("7,3", 0), ("1,2", 8)])]),
    ("argument-kinds 2: the old head spelling `l:` is replaced (refused)", "A(x=) & (x: 5)",
     ["A(l:) := /(?<:${l}>\\d+)/"], "error", [], "`l=`", [], []),
    ("argument-kinds 2: the old call spelling `x:` is replaced (refused)", "A(x:) & (x: 5)", [AL], "error", [], "`x=`",
     [], []),
    ("argument-kinds 6: the old list head `((=year))` is replaced (refused)", "isodate & before2100(isodate)",
     [ISO, "before2100((=year)) := (year: < 2100)"], "error", [], "`=(=year)`", [], []),
    ("a mark at one end without the other (a manager's reading): the head only", "A(x) & (x: 5)", [AL], "error", [],
     "a mark at one end", [], []),
    ("a mark at one end without the other (a manager's reading): the call only", "A(x=) & (x: 5)",
     ["A(l) := /(?<h>\\d+)/"], "error", [], "a mark at one end", [], []),
    ("argument-kinds 2: label-needs-mark carries over", "R(x, A)", [AH, "R(l, v) := /${[l = v]}xx/"], "error", [],
     "`l=`", [], []),
    ("label-kinds: a symbol sent is one new name, never a path", "A(x.d=)", ["A(l=) := /(?<:${l}>\\d)/"], "error", [],
     "never a path", [], []),
    ("his example, respelled", "A(x=) & (x: 5)", [AL], "legal", [("5", "HOLDS"), ("55", "FAILS"), ("7", "FAILS")], "",
     [], []),
]
unit1131("RULE1131", "the rulings on %d programs (the asked lines, the asked model, the record's pasted runs), each "
         "verdict, text and position typed from the ruled words" % len(RULE1131))
if s1131("s6"):
    RULE1131[0] = RULE1131[0][:3] + ("error",) + RULE1131[0][4:]
rl_bad = []
for nm_, e_, b_, want, tx_, ph_, srs, fas in RULE1131:
    Pg, err = run11(e_, b_)                                  # noqa: F821
    got = "legal" if Pg is not None else "error"
    bad_tx = [(t_, w_) for t_, w_ in tx_ if Pg is not None and ("HOLDS" if Pg.whole(t_) else "FAILS") != w_]
    for s_, ft, at in srs:
        m_ = Pg.search(s_) if Pg is not None else None
        if not m_ or (s_[m_[0]:m_[1]], m_[0]) != (ft, at):
            bad_tx.append(("SEARCHED " + s_, m_ and (s_[m_[0]:m_[1]], m_[0])))
    for s_, want_fa in fas:
        r_ = [tuple(x[:2]) for x in Pg.findall(s_)] if Pg is not None else None
        if r_ != want_fa:
            bad_tx.append(("FIND-ALL " + s_, r_))
    if got != want or bad_tx or (err or "").startswith("CRASH") or (ph_ and ph_ not in (err or "")):
        rl_bad.append((nm_, want, got, bad_tx, (err or "")[:160]))
for x_ in rl_bad:
    print("   NOT AS RULED %s: want %s, got %s %s %s" % x_)
check("RULE1131", not rl_bad, "%d programs; not as ruled: %s" % (len(RULE1131), [x_[0] for x_ in rl_bad] or "none"))   # noqa: F821

unit1131("CENSUS1131", "every printed program of the six documents AT %s (before any edit), the control on its old "
         "text against this model on its respelling: each legality move DECLARED (a ruling each), each declared move "
         "seen; the respelled and the unparsed counted" % START1131)
MOVES1131 = {"C(_=)": ("error to legal", "symbol-two-names: the body reads its symbol, declined or not")}
if s1131("s7"):
    MOVES1131.clear()
_cdocs = {f_: _git8("docs/design/predicates/" + f_, START1131) for f_ in DOCF}   # noqa: F821
cprogs, crows, cunp, cresp = census1131(_cdocs)
ce_bad, ce_seen = [], set()
for cls, f_, ln_, fld, kind, e_, b_, oe, ne in crows:
    d_ = MOVES1131.get(e_)
    if d_ is None or d_[0] != cls:
        ce_bad.append((f_, ln_, e_, cls))
    else:
        ce_seen.add(e_)
ce_unseen = sorted(set(MOVES1131) - ce_seen)
for x_ in ce_bad:
    print("   UNDECLARED MOVE %s:%d `%s` %s" % x_)
check("CENSUS1131", len(cprogs) >= 550 and len(cresp) >= 50 and not ce_bad and not ce_unseen,   # noqa: F821
      "%d printed programs (%d in base files); %d respelled (%d in base files); %d the evidence reader cannot parse "
      "(FALLBACK114 or a crash); %d legality moves, each declared; undeclared %s; declared and not seen %s" % (
          len(cprogs), sum(1 for p_ in cprogs if p_[5] == "base"), len(cresp), sum(1 for r_ in cresp if r_[2] == "base"),
          len(cunp), len(crows), ce_bad or "none", ce_unseen or "none"))


def nkey1131(k):
    """a sweep key read in the ruled spellings: the program respelled, the bindings whose heads the key reader
    keeps (a symbol or reference head is one it now keeps, the old `l:` head one it never kept) dropped when marked,
    the others respelled; the three texts kept."""
    pt, binds = k[0], k[1]
    nb = tuple((h, respell1131(b)) for h, b in binds if "=" not in h and ":" not in h)
    return (respell1131(pt), nb) + tuple(k[2:])


unit1131("SWEEP1131", "every printed three-mode line RUN under this model; the starting commit %s's lines under the "
         "control (X1131 off: predfold1130 as merged) against these, keyed by the program respelled (nkey1131); "
         "every key gone or moved DECLARED" % START1131)
OLD1131 = {f_: _git8("docs/design/predicates/" + f_, START1131) for f_ in DOCF}   # noqa: F821
X1131[0] = False
OLD_T1131 = sw11(OLD1131)                                    # noqa: F821
X1131[0] = True
NOWS1131 = dict(NOWS)                                        # noqa: F821
if s1131("s8"):
    NOWS["core.md"] = NOWS["core.md"].replace("Read by its body and by the caller: WHOLE `3` HOLDS",   # noqa: F821
                                              "Read by its body and by the caller: WHOLE `3` FAILS", 1)
NEW_T1131 = sw11(NOWS)                                       # noqa: F821
NOWS.update(NOWS1131)                                        # noqa: F821
GONE1131 = {}
OLDK = {}
for k_, vs in OLD_T1131.items():
    OLDK.setdefault(nkey1131(k_), []).extend(vs)
NEWK = {}
for k_, vs in NEW_T1131.items():
    NEWK.setdefault(nkey1131(k_), []).extend(vs)
inh = set((k_, f_, st_) for k_, vs in OLDK.items() for f_, _, st_, _, _ in vs if st_ != "same")
sw_bad, sw_moved, sw_gone, sw_new, sw_inh, cnt = [], [], [], [], [], {}
for k_, vs in NEWK.items():
    for f_, ln_, st_, got_, pr_ in vs:
        cnt[st_] = cnt.get(st_, 0) + 1
        if st_ != "same":
            (sw_inh if (k_, f_, st_) in inh else sw_bad).append((f_, ln_, st_, k_[0], got_[:160]))
for k_, vs0 in OLDK.items():
    for f0 in sorted(set(v_[0] for v_ in vs0)):
        vs = [v_ for v_ in vs0 if v_[0] == f0]
        nk = [v_ for v_ in NEWK.get(k_, []) if v_[0] == f0]
        if nk:
            po, pn = sorted(set(v_[4] for v_ in vs)), sorted(set(v_[4] for v_ in nk))
            if po != pn:
                sw_moved.append((f0, k_[0], " || ".join(po)[:200], " || ".join(pn)[:200]))
            continue
        if k_[0] in GONE1131:
            continue
        sw_gone.append((vs[0][0], vs[0][1], k_[0], vs[0][2]))
for k_, vs in NEWK.items():
    if k_ not in OLDK:
        sw_new.append((vs[0][0], vs[0][1], k_[0], vs[0][3][:150]))
for x_ in sw_new:
    print("   ADDED %s:%d `%s`: %s" % x_)
for x_ in sw_gone:
    print("   GONE %s:%d %r (was %s)" % x_)
for x_ in sw_moved:
    print("   MOVED %s %r\n      old: %s\n      now: %s" % x_)
for x_ in sw_bad:
    print("   BAD %s:%d %s `%s`: %s" % x_)
check("SWEEP1131", OLD_T1131 and not sw_bad and not sw_moved and not sw_gone and len(sw_new) >= 10,   # noqa: F821
      "%d printed lines now (%s), %d keys at the starting commit; not same and not inherited %d (inherited %d); "
      "moved %d; gone %d; added %d" % (
          sum(len(v) for v in NEW_T1131.values()), ", ".join("%s %d" % kv for kv in sorted(cnt.items())),
          len(OLD_T1131), len(sw_bad), len(sw_inh), len(sw_moved), len(sw_gone), len(sw_new)))

unit1131("ERRSWEEP1131", "every printed compile-error line of the base files refused under this model, no crash; "
         "the lines this fold wrote carry the phrase their ruling gives (MSG1131)")
MSG1131 = {
    "A(x) & (x: 5)": "a mark at one end",
    "A(x=) & (x: 5)": "a mark at one end",
    "S(_=) & (x: 3)": "`x`",
    "[d = isodate] & P(d)": "never placed or set",
    "R(isodate)": "not a label set where the call is written",
    "isodate & R(/(?<year>\\d{4})/)": "not a pattern",
    '(isodate & R(d2)) SEQ " " SEQ d2': "read before the match",
    "A(x.d=)": "never a path",
}
D8.clear()                                                   # noqa: F821
D8.update(NOWS)                                              # noqa: F821
if s1131("s9"):
    D8["core.md"] = D8["core.md"].replace("modes: a compile error (`S(_=) & (x: 3)`",   # noqa: F821
                                          "modes: a compile error (`S(x=) & (x: 3)`", 1)
es_now = [x_ for x_ in err_lines({f_: _enc_ref128(enc1131(v_)) for f_, v_ in D8.items()})   # noqa: F821
          if not x_[0].endswith("_details.md")]
D8.clear()                                                   # noqa: F821
D8.update(NOWS)                                              # noqa: F821
es_bad, es_msg, es_fb, seen = [], [], 0, set()
for f_, ln_, e_, b_ in es_now:
    Pg, err = run11(e_, b_)                                  # noqa: F821
    if Pg is not None or (err or "").startswith("CRASH"):
        es_bad.append((f_, ln_, e_, "legal" if Pg is not None else err[:100]))
        continue
    es_fb += err.startswith("FALLBACK114")
    want = MSG1131.get(e_, "")
    if want:
        seen.add(e_)
        if want not in err:
            es_msg.append((f_, ln_, e_, want, err[:140]))
for x_ in es_bad:
    print("   BAD (printed a compile error, runs legal or crashes) %s" % (x_,))
for x_ in es_msg:
    print("   MESSAGE %s:%d `%s` lacks %r: %s" % x_)
unseen = sorted(set(MSG1131) - seen)
check("ERRSWEEP1131", es_now and not es_bad and not es_msg and not unseen,   # noqa: F821
      "%d compile-error lines read, each refused with no crash (FALLBACK114 refusals %d): bad %s; ruled phrase "
      "missing %s; message rows with no line %s" % (len(es_now), es_fb, es_bad or "none", es_msg or "none",
                                                     unseen or "none"))

BASES1131 = ("core.md", "library.md", "parked.md")
DETS1131 = ("core_details.md", "library_details.md", "parked_details.md")
unit1131("SPELL1131", "no current printed program keeps the old spelling: every backticked span of the base files "
         "(a bullet giving his words verbatim aside: its quoted spans only) and every three-mode or compile-error "
         "line of a details file outside rulings/rejected/history, searched for a call or head argument `x:` "
         "(`x:)`, `x:,`) or a list head `((=`; the search's own control: the same search finds every old spelling "
         "the census respelled AT %s" % START1131)
OLDSP = re.compile(r"(?<![\w$@])[A-Za-z_][\w.]*\((?:[^()`]|\([^()`]*\))*?(?<![\w.$])[A-Za-z_][\w.]*\s*:\s*[,)]|\(\(=")


def spell_hits1131(docs):
    hits = []
    for f_ in BASES1131:
        t_ = re.sub(r"\n  +", " ", docs[f_])               # a bullet's continuation lines joined
        if s1131("s10") and f_ == "core.md" and docs is NOWS:   # noqa: F821
            t_ = t_ + "\n- planted: `A(x:) & (x: 5)`\n"
        for ln_, l_ in enumerate(t_.split("\n"), 1):
            spans = re.findall(r"`([^`]*)`", l_)
            if re.search(r"(?i)his words|his `|his spelling|\(his ", l_):
                qs = set()
                for q_ in l_.split('"')[1::2]:
                    qs |= set(re.findall(r"`([^`]*)`", "`" + q_ + "`")) | set(re.findall(r"`([^`]*)`", q_))
                spans = [s_ for s_ in spans if not any(s_ in q_ for q_ in l_.split('"')[1::2])]
            mine = set(m_.group(1) for m_ in re.finditer(r"(?i)\bhis `([^`]*)`", l_))   # his text, spelled as he wrote it
            for s_ in spans:
                if OLDSP.search(s_) and s_ not in mine:
                    hits.append((f_, ln_, s_[:80]))
    for f_ in DETS1131:
        fld = None
        for ln_, l_ in enumerate(docs[f_].split("\n"), 1):
            mf = re.match(r"(slugs|rulings|rejected|readings|evidence|history):", l_)
            if mf:
                fld = mf.group(1)
            if l_.startswith("## "):
                fld = None
            if fld in ("rulings", "rejected", "history"):
                continue
            if ("WHOLE " in l_ and " / FIND-ALL " in l_) or "modes: a compile error (`" in l_:
                for s_ in re.findall(r"`([^`]*)`", l_):
                    if OLDSP.search(s_):
                        hits.append((f_, ln_, s_[:80]))
    return hits


sp_now = spell_hits1131(NOWS)                                # noqa: F821
sp_old = spell_hits1131(OLD1131)
for x_ in sp_now:
    print("   OLD SPELLING %s:%d `%s`" % x_)
check("SPELL1131", not sp_now and len(sp_old) >= 40, "old spellings in current printed programs now %d (%s); the "
      "same search at %s finds %d (its control)" % (len(sp_now), sp_now[:3] or "none", START1131, len(sp_old)))   # noqa: F821

JOIN1131 = {f_: re.sub(r"\n  +", " ", NOWS[f_]) for f_ in NOWS}   # noqa: F821
unit1131("QUOTES1131", "every bullet of the base files naming his words and one of the folded slugs: each quoted span "
         "(12 characters or more, split at an elision `...`) a verbatim substring of the record at the PINNED commit "
         "%s, whitespace normalised" % REC1131)
SL1131 = ("argument-kinds", "symbol-two-names", "chain-setting", "Drop chain", "most interested")
qt_n, qt_bad, qt_b = 0, [], 0
for f_ in BASES1131:
    t_ = JOIN1131[f_]
    if s1131("s11") and f_ == "core.md":
        t_ = t_.replace("A symbol lets the caller get a label set in the callee.", "A symbol lets the caller set a label in the callee.", 1)
    for l_ in t_.split("\n"):
        if not l_.startswith("- ") or not re.search(r"(?i)his words|his use|his reason|as asked", l_) or \
                not any(s_ in l_ for s_ in SL1131 + ("**Sent plain.**", "**Label reference.**")):
            continue
        qt_b += 1
        for seg in l_.split('"')[1::2]:
            for sub in re.split(r" ?\.\.\. ?", seg):
                sub = re.sub(r"\s+", " ", sub).strip()
                if len(sub) < 12 or re.search(r"(?m)^%s(?:, [^:]*)?: " % re.escape(sub), t_):
                    continue                                 # a printed line's name, not a quote
                qt_n += 1
                if sub not in RECN1131:
                    qt_bad.append((f_, sub[:80]))
for x_ in qt_bad:
    print("   NOT IN THE RECORD %s: %s" % x_)
check("QUOTES1131", qt_b >= 8 and qt_n >= 12 and not qt_bad, "%d bullets, %d quoted spans; not in the record: %s" % (   # noqa: F821
    qt_b, qt_n, qt_bad or "none"))

unit1131("TAGS1131", "every piece in the `tags:` line of each record entry this lane folds (from reference-call-mark's "
         "discussion to the end, at %s) has a details entry whose rulings field cites that entry's title" % REC1131)
tg_bad, tg_n = [], 0
_dets = "\n".join(NOWS[f_] for f_ in DETS1131)               # noqa: F821
if s1131("s12"):
    _dets = _dets.replace('(record: "2026-11-28 OWNER RULING — chain-setting', '(record: "planted', 1)
_ents = {}
for e_ in re.split(r"\n(?=## )", _dets):
    mm = re.match(r"## (\S+) — ", e_)
    if mm:
        _ents[mm.group(1)] = e_.split("\nrejected:")[0].split("\nreadings:")[0]
_ntit = 0
for ent in re.split(r"\n(?=### )", RECT1131[_i1131:]):
    title = ent.split("\n", 1)[0][4:]
    _ntit += 1
    tm = re.search(r"^tags: (.*)$", ent, re.M)
    for tg in (tm.group(1).split() if tm else []):
        tg_n += 1
        if '(record: "%s")' % title not in _ents.get(tg, ""):
            tg_bad.append((tg, title[:60]))
for x_ in tg_bad:
    print("   NO RULINGS ITEM %s for %s" % x_)
check("TAGS1131", _ntit == 7 and tg_n >= 30 and not tg_bad, "%d entries, %d tagged pieces; missing %s" % (   # noqa: F821
    _ntit, tg_n, tg_bad or "none"))

unit1131("READINGS1131", "each manager's reading the brief names, RUN against a verdict and texts typed from the "
         "reading's words; a reading left open, BOTH sides run")
READ1131 = [   # (reading, program, binds, verdict, texts, switch or None)
    ("the rx-text form `(?<:${a}>...)`: the body's `a` inside, the caller's `x` outside", "Q(x=) & (x: 3)",
     ["Q(a=) := /(?<:${a}>\\d)/ & (a: < 5)"], "legal", [("3", "HOLDS"), ("4", "FAILS"), ("7", "FAILS")], None),
    ("\"Placed twice\" keeps its answers (the plain read)", 'A(x=) SEQ "," SEQ A(x=) & (x: 5)', [AL], "legal",
     [("7,5", "HOLDS"), ("5,7", "FAILS"), ("5,5", "HOLDS")], None),
    ("across `&`, two calls sending one name: the ambiguous reference for the caller's read",
     "S(x=) & S(x=) & (x: 3)", [S1], "error", [], None),
    ("a path through the call uses the body's name (`S.a`): UNTESTED, the evidence engine's verdict printed",
     "S(x=) & (S.a: 3)", [S1], "error", [], None),
    ("a reference's path reads follow argument-level-names: `date.month`", "[d = isodate] & R2(d)",
     [ISO, 'R2(=date) := (date.month: "01")'], "legal", [("1999-01-02", "HOLDS"), ("1999-02-02", "FAILS")], None),
    ("@n reads every setting visible where the CALL is written (two placements, both read)",
     '[d = /\\d/] SEQ "," SEQ [d = /\\d/] & anysmall(d)', ["anysmall(=n) := some(@n, < 5)"], "legal",
     [("7,3", "HOLDS"), ("7,7", "FAILS")], None),
    ("omission of a symbol argument with no declared default is not defined: the evidence engine refuses it",
     "S()", [S1], "error", [], None),
    ("a declared head default stays legal (label-default)", "A2()", ["A2(l = _=) := /(?<:${l}>\\d+)/"], "legal",
     [("5", "HOLDS"), ("x", "FAILS")], None),
    ("sent-over-body-label under symbol-two-names (x the outside name of `l`, over the gate p): x.p.h",
     "Rs(x=, A) & (x.p.h: <5)", [AH, "Rs(l=, v) := /${[l = [p = v]]}xx/"], "legal", [("3xx", "HOLDS"), ("7xx", "FAILS")],
     None),
    ("sent-over-body-label under symbol-two-names: x.h skips the gate p", "Rs(x=, A) & (x.h: <5)",
     [AH, "Rs(l=, v) := /${[l = [p = v]]}xx/"], "error", [], None),
    ("sent-over-body-label, the other reading's spelling (x the caller's name of the place's level): x.h",
     "B([x = A]) & (x.h: <5)", [AH, "B(rx) := /${[p = rx]}xx/"], "legal", [("3xx", "HOLDS"), ("7xx", "FAILS")], None),
    ("argument-kinds line 3 (withdrawn), its control: the predfold1130 engine on the old spelling refused the "
     "declined read", "C(_:)", ["C(l:) := /(?<:${l}>\\d)/ & (l: <5)"], "error", [], "X1131"),
]
if s1131("s13"):
    READ1131[0] = READ1131[0][:3] + ("error",) + READ1131[0][4:]
rd_bad = []
for nm_, e_, b_, want, tx_, sw in READ1131:
    if sw == "X1131":
        X1131[0] = False
    try:
        Pg, err = run11(e_, b_)                              # noqa: F821
    finally:
        X1131[0] = True
    got = "legal" if Pg is not None else "error"
    line_ = "   %s: %s" % (nm_, got)
    bad_tx = []
    if Pg is not None:
        ws = [("HOLDS" if Pg.whole(t_) else "FAILS") for t_, _ in tx_]
        bad_tx = [(t_, w_) for (t_, w_), g_ in zip(tx_, ws) if g_ != w_]
        line_ += " " + "; ".join("%s %s" % (t_, g_) for (t_, _), g_ in zip(tx_, ws))
    else:
        line_ += " (%s)" % (err or "")[:130]
    print(line_)
    if got != want or bad_tx or (err or "").startswith("CRASH"):
        rd_bad.append((nm_, want, got, bad_tx))
check("READINGS1131", not rd_bad, "%d readings run; not as stated: %s" % (len(READ1131), rd_bad or "none"))   # noqa: F821

unit1131("SUCCESSOR1131", "every in-force model re-run: predfold1130 in full (its SUCCESSOR1130 re-runs predfix114 "
         "and the 24 before it); each red DECLARED in predfold1131_succ_decl.tsv by predfix90's `red_key10` key (the "
         "red's own FAIL line), list literals read as sets (predfold1130's CANON1130); a traceback never")
P90_1131 = os.path.join(LANES1131, "predfix90_evidence", "predfix90_model.py")
_src90_1131 = builtins.open(P90_1131, encoding="utf-8").read()
exec(compile(_src90_1131[_src90_1131.index("CRASH10 = re.compile("):_src90_1131.index("succ_bad, succ_n, succ_t, succ_seen = ")],   # noqa: S102
             P90_1131, "exec"), globals())                   # predfix90's red key, verbatim
exec(compile(_src1130[_src1130.index("def _list_end1130(t, i):"):_src1130.index('DECLF1130 = os.path.join(')],   # noqa: S102
             P1130, "exec"), globals())                      # predfold1130's CANON1130, verbatim
DECLF1131 = os.path.join(HERE1131, "predfold1131_succ_decl.tsv")
SD1131 = {}
if os.path.exists(DECLF1131):
    for l_ in builtins.open(DECLF1131, encoding="utf-8").read().split("\n"):
        if l_ and not l_.startswith("#"):
            m_, r_, cls_, why_, key_ = l_.split("\t", 4)
            SD1131.setdefault(m_, {})[r_] = (cls_, key_, why_)
if s1131("s14") and SD1131:
    _pm = sorted(SD1131)[0]
    _pr = sorted(SD1131[_pm])[0]
    SD1131[_pm][_pr] = (SD1131[_pm][_pr][0], SD1131[_pm][_pr][1] + " planted", SD1131[_pm][_pr][2])
SCR1131 = os.environ.get("PREDFOLD1131_SUCCDIR", "")
RD1131 = os.environ.get("PREDFOLD1131_READDUMP") == "1"
sc_bad, sc_seen, sc_outs = [], [], {}
if not LIGHT1131 or RD1131:
    SUB1131 = os.path.join(SCR1131, "p1130")
    if not SCR1131 or not os.path.isdir(SCR1131):
        sc_bad.append(("PREDFOLD1131_SUCCDIR", SCR1131, "NOT A DIRECTORY"))
    elif not RD1131 and os.listdir(SCR1131):
        sc_bad.append(("PREDFOLD1131_SUCCDIR", SCR1131, "NOT EMPTY (a stale dump is read as a model)"))
    elif not RD1131:
        os.mkdir(SUB1131)
        env = {k: v for k, v in os.environ.items() if not k.startswith(PREFIX1131 + ("PREDFOLD1131_",))}
        env["PREDFOLD1130_SUCCDIR"] = SUB1131
        o_ = subprocess.run([sys.executable, "-I", "-B", P1130], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=13500).stdout
        builtins.open(os.path.join(SCR1131, "predfold1130.out"), "w", encoding="utf-8").write(o_)
    if os.path.isdir(SCR1131) and os.path.exists(os.path.join(SCR1131, "predfold1130.out")):
        sc_outs["predfold1130"] = builtins.open(os.path.join(SCR1131, "predfold1130.out"), encoding="utf-8").read()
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
        decl = SD1131.get(mname, {})
        print("   %-13s last line: %s" % (mname, last[:150]))
        for r, (cls_, key_) in sorted(reds.items()):
            sc_seen.append((mname, r, cls_, key_))
            d_ = decl.get(r)
            if cls_ == "TRACEBACK" or d_ is None or d_[1] != key_:
                sc_bad.append((mname, r, "UNDECLARED" if d_ is None else ("KEY CHANGED" if cls_ != "TRACEBACK" else cls_)))
        for r in sorted(set(decl) - set(reds)):
            sc_bad.append((mname, r, "DECLARED, NOW GREEN"))
    WD1131 = os.environ.get("PREDFOLD1131_WRITEDECL", "")
    if WD1131:
        with builtins.open(WD1131, "w", encoding="utf-8") as fh:
            fh.write("# model\tred\tclass\twhy\tkey (red_key10 under CANON1130: the red's own FAIL line text, list "
                     "literals sorted)\n")
            for mname, r, cls_, key_ in sc_seen:
                fh.write("%s\t%s\t%s\t%s\t%s\n" % (mname, r, cls_, SD1131.get(mname, {}).get(r, ("", "", "WHY?"))[2], key_))
    for x_ in sc_bad:
        print("   NOT AS DECLARED %s %s: %s" % x_)
    check("SUCCESSOR1131", len(sc_outs) == 1 and not sc_bad, "%d model read (predfold1130, which reads the 25 "   # noqa: F821
          "before it), %d reds, each against its declared key (%d declared): %s" % (
              len(sc_outs), len(sc_seen), sum(len(v) for v in SD1131.values()), sc_bad or "all as declared"))
else:
    print("   LIGHT: SUCCESSOR1131 not run")

PLANTS1131 = {"s1": "RULE1131", "s2": "RULE1131", "s3": "RULE1131", "s4": "RULE1131", "s5": "RULE1131",
              "s6": "RULE1131", "s7": "CENSUS1131", "s8": "SWEEP1131", "s9": "ERRSWEEP1131", "s10": "SPELL1131",
              "s11": "QUOTES1131", "s12": "TAGS1131", "s13": "READINGS1131", "s14": "SUCCESSOR1131"}
if SAB1131 == "all":
    caught = []
    for q_, tgt in sorted(PLANTS1131.items(), key=lambda kv: int(kv[0][1:])):
        env = dict(os.environ, PREDFOLD1131_SABOTAGE=q_, PREDFOLD1131_LIGHT="1")
        if q_ == "s14":
            env["PREDFOLD1131_READDUMP"] = "1"
        o_ = subprocess.run([sys.executable, "-I", "-B", MY1131], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=3000)
        fl = [l_ for l_ in o_.stdout.split("\n") if l_.startswith("FAIL ")]
        ok_ = o_.returncode != 0 and any(l_.startswith("FAIL %s:" % tgt) for l_ in fl) and "Traceback" not in o_.stdout
        caught.append((q_, tgt, ok_))
        print("   PLANT %s -> %s: %s; FAIL lines: %s" % (q_, tgt, "CAUGHT" if ok_ else "NOT CAUGHT",
                                                       [l_[:90] for l_ in fl]))
    check("PLANTS1131", all(c_[2] for c_ in caught), "%d plants, caught %d" % (len(caught), sum(c_[2] for c_ in caught)))   # noqa: F821

failed1131 = [n_ for n_, ok_ in RESULTS if not ok_]          # noqa: F821
print("predfold1131_model: %d checks, %d failed%s" % (len(RESULTS), len(failed1131),   # noqa: F821
                                                    (" (%s)" % ", ".join(failed1131)) if failed1131 else ""))
sys.exit(1 if failed1131 else 0)
