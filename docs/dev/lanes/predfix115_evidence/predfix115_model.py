#!/usr/bin/env python3
"""predfix115_model.py: lane predfix115's evidence, the successor of predfold1131_model.py.

Review r115 (the two 2026-11-28 folds, lanes predfold1130 and predfold1131) and the manager's RULED dispositions
(record docs/design/plan_row_bodies/COND-FAMILY.md, "2026-11-28 MANAGER — after review r115 (the two evening folds):
the dispositions; no owner words", and before it "... sent-over-body-label is decided by his words ..."). DESIGN
evidence only: nothing here rules; no check under `make` reads it.

It LOADS predfold1131's model unchanged up to its checks (the line `if CENSUS1131:`; the older models load through
it), then puts a FRONT END before its entry `prog`, switched by X115[0] (off: predfold1131 as merged, the control):
  HITGATE115    group-over-hole with list-over-label: a provided body whose named group stands exactly around a
                hole (`(?<:hit>${[(=) = r]})`) makes that group the label on the use, a gate; a read through the
                call's name (or a label on the call) that does not name it is refused, naming the full path
                (`hits.g` -> `hits.hit.g`). The gate names are read MECHANICALLY from library.md's pieces.
  CALLERLABEL115  argument-level-names: a caller's label written on a WHOLE argument names the place only in the
                caller's own text, never a step through the call: `pair.x.d` over `pair([x = A])` is refused.
  SYMCALL115    symbol-through-call (RULED, rulings file R-1): a read through the call by a symbol parameter's own
                name (`S.a`, `W.l.h`) is refused, sent or declined, naming the symbol sent (`x`, `x.h`); the
                parameter's name is read from the head.
  two-caller-names (RULED "both legal", R-2) needs no front end: the in-force engine reads `x.h` and `A.h`.
  GATEOPT115    gate-beside-optional (RULED "the sentence", R-3): a read that skips a gate `P` to a name set both
                by P and by an optional (`?`) or a loop (`*`) beside it is refused, naming `n.P.d` (where the
                optional is not taken only the gated setting is in view); across `&` the direct setting is read,
                which the in-force engine cannot build (it refuses the ambiguous reference): HAND115.
The checks: RULE115, CENSUS115, SWEEP115, ERRSWEEP115, HAND115, READINGS115, SPELL115, QUOTES115, TAGS115,
SUCCESSOR115, PLANTS115 (one plant per check at least).
The verdict is the last line, `predfix115_model: N checks, F failed`; it exits non-zero iff that line reports a
failure. PINNED COMMITS: this model reads git ONLY by commit id (START115, REC115).
`PREDFIX115_LIGHT=1` skips SUCCESSOR115; `PREDFIX115_SUCCDIR=DIR` an existing EMPTY scratch directory for the
successor outputs; `PREDFIX115_READDUMP=1` reads DIR instead of re-running; `PREDFIX115_WRITEDECL=F` writes the seen
reds as a declaration draft; `PREDFIX115_SABOTAGE=sN` plants one wrong rule, fact or text (PLANTS115); `=all` runs
each plant in its own LIGHT subprocess.
Run: `timeout 3000 python3 -I -B <this dir>/predfix115_model.py` from the worktree root.
"""
import builtins
import os
import re
import subprocess
import sys

MY115 = os.path.abspath(__file__)
HERE115 = os.path.dirname(MY115)
LANES115 = os.path.normpath(os.path.join(HERE115, ".."))
P1131 = os.path.join(LANES115, "predfold1131_evidence", "predfold1131_model.py")
START115 = "7fd1c4f03"                                       # this lane's starting commit (lane/predfix115), PINNED
REC115 = "99f837801"                                         # the record's last entry applied (R-3, gate-beside-optional), PINNED
SAB115 = os.environ.get("PREDFIX115_SABOTAGE", "")
LIGHT115 = os.environ.get("PREDFIX115_LIGHT") == "1"
PREFIX115 = ("PREDFOLD1131_", "PREDFOLD1130_", "PREDFIX114_", "PREDFOLD1129_", "PREDFIX113_", "PREDFOLD1128_",
             "PREDFIX112_", "PREDFOLD1127_", "PREDFIX111_", "PREDFOLD1125_", "PREDFIX90_")
_src1131 = builtins.open(P1131, encoding="utf-8").read()
_a115 = _src1131.index("\nif CENSUS1131:\n") + 1
_sav115 = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith(PREFIX115)}
__file__ = P1131
exec(compile(_src1131[:_a115], P1131, "exec"), globals())   # noqa: S102  predfold1131's engines and sweep, unchanged
__file__ = MY115
os.environ.update(_sav115)
_nk_a = _src1131.index("def nkey1131(k):")
exec(compile(_src1131[_nk_a:_src1131.index("\n\n\nunit1131(\"SWEEP1131\"", _nk_a)], P1131, "exec"), globals())   # noqa: S102
for _l1131 in ("ISO = ", "BASES1131 = ", "DETS1131 = "):         # predfold1131's constants, verbatim
    _i1131 = _src1131.index("\n" + _l1131) + 1
    exec(compile(_src1131[_i1131:_src1131.index("\n", _i1131)], P1131, "exec"), globals())   # noqa: S102
X115 = [True]
NM115 = r"[A-Za-z_]\w*"


def s115(q):
    return SAB115 == q


# ================================================================== HITGATE115: the gate names, read from library.md
def gates115(lib):
    """{provided name: the group written exactly around a hole in its body} from library.md's pieces: the group
    `(?<g>${..})` or `(?<:g>${..})` whose whole content is one hole (group-over-hole: "the hole alone")."""
    out = {}
    for piece in re.split(r"\n(?=### )", lib):
        hm = re.match(r"### (%s)   \[lib/" % NM115, piece)
        if not hm:
            continue
        for span in re.findall(r"`([^`]*)`", piece):
            if "/" not in span:
                continue
            for g in re.findall(r"\(\?<:?(%s)>\$\{[^{}]*\}\)" % NM115, span):
                out.setdefault(hm.group(1), g)
    return out


GATES115 = gates115(NOWS["library.md"])                     # noqa: F821
if s115("s1"):
    GATES115.pop("hits", None)


def _reads_through115(expr, pre):
    """every read `pre.STEP` (a condition's path, a group question's `@pre.STEP`, a value `$pre.STEP`): STEP."""
    return [m.group(1) for m in re.finditer(r"(?<![\w.])[@$]?%s\.(%s)" % (re.escape(pre), NM115), expr)]


def hitgate115(expr):
    called = set(c[0] for c in _calls1131(expr))            # noqa: F821
    for name, g in sorted(GATES115.items()):
        if name not in called:
            continue
        pres = {name} | set(re.findall(r"\[\s*(%s)\s*=\s*%s\(" % (NM115, re.escape(name)), expr))
        for pre in sorted(pres):
            if pre == name and re.search(r"\[\s*%s\s*=(?!\s*%s\()" % (re.escape(name), re.escape(name)), expr):
                continue                                     # a part label named like the macro wins (call-prefix)
            for st in _reads_through115(expr, pre):
                if st != g:
                    raise CompileError("`%s.%s`: a `%s` sits behind a gate, which is never skipped: `%s`, the group "   # noqa: F821
                                       "exactly around the hole, is the label on that use (group-over-hole) and the "
                                       "list under it opens one step (list-over-label): write `%s.%s.%s`" % (
                                           pre, st, st, g, pre, g, st))


# ================================================================== CALLERLABEL115
def callerlabel115(expr):
    for name, a, b in _calls1131(expr):                      # noqa: F821
        if name in ("some", "all", "count", "none") or name.startswith("occurs."):
            continue
        pres = {name} | set(re.findall(r"\[\s*(%s)\s*=\s*%s\(" % (NM115, re.escape(name)), expr))
        for arg in _split1131(expr[a:b]):                    # noqa: F821
            s = arg.strip()
            m = re.match(r"\[\s*(%s)\s*=(?!=)" % NM115, s)
            if not m or not s.endswith("]") or _close1131(s) != len(s) - 1:
                continue
            lab = m.group(1)
            for pre in sorted(pres):
                if re.search(r"(?<![\w.])[@$]?%s\.%s(?![\w])" % (re.escape(pre), re.escape(lab)), expr) and not s115("s2"):
                    raise CompileError("`%s.%s`: no label `%s` is reached from `%s`: the caller's `%s` adds no level "   # noqa: F821
                                       "(argument-level-names)" % (pre, lab, lab, pre, lab))


def _close1131(s):
    """the index of the `]` closing the `[` at 0."""
    depth = 0
    for i, ch in enumerate(s):
        depth += {"[": 1, "]": -1}.get(ch, 0)
        if depth == 0:
            return i
    return -1


# ================================================================== the undecided cells
class _F115:
    n = 0


def _heads115(binds):
    out = {}
    for b in binds:
        h = _head1131(b)                                     # noqa: F821
        if h and h[1] is not None:
            out[h[0]] = h
    return out


def symcall115(expr, binds):
    heads = _heads115(binds)
    for name, a, b in _calls1131(expr):                      # noqa: F821
        if name not in heads:
            continue
        ps = heads[name][1]
        args = _split1131(expr[a:b])                         # noqa: F821
        if len(args) != len(ps):
            continue
        for i, p in enumerate(ps):
            k = kind1131(p)                                  # noqa: F821
            if k[0] != "sym":
                continue
            m = re.search(r"(?<![\w.])[@$]?%s\.%s((?:\.%s)*)(?![\w])" % (re.escape(name), re.escape(k[1]), NM115), expr)
            if not m or s115("s16"):
                continue
            mm = re.fullmatch(r"\s*(?:%s\s*=\s*)?(%s)\s*=\s*" % (NM115, NM115), args[i])
            cn = mm.group(1) if mm else "_"
            tail = ("declined, its label is read by nobody outside the body" if cn == "_" else
                    "read `%s%s`" % (cn, m.group(1)))
            raise CompileError("`%s.%s`: the symbol's name `%s` is internal to `%s`, no step of a path through the "   # noqa: F821
                               "call (symbol-through-call): %s" % (name, k[1], k[1], name, tail))


def gateopt115(expr, binds):
    heads = {}
    for b_ in binds:
        m = re.match(r"\s*(%s)\s*:=\s*(.*)$" % NM115, b_, re.S)
        if m:
            heads[m.group(1)] = m.group(2)
    for m in re.finditer(r"\[\s*(%s)\s*=\s*\(\s*(%s)\s+(SEQ|&)\s+(.+?)\)\s*\]" % (NM115, NM115), expr):
        n, P, op, other = m.groups()
        if P not in heads:
            continue
        for d in re.findall(r"\(\?<(%s)>" % NM115, heads[P]):
            if "(?<%s>" % d not in other:
                continue
            if op == "SEQ" and not re.fullmatch(r"(?:\(.*\)|\[.*\])[?*]", other.strip()):
                continue
            if not re.search(r"(?<![\w.])[@$]?%s\.%s(?![\w.])" % (re.escape(n), re.escape(d)), expr):
                continue
            if op == "SEQ" and not s115("s8"):
                raise CompileError("`%s.%s`: where the optional part is not taken only the gated `%s` is in view, and "   # noqa: F821
                                   "a read never passes a gate (gate-beside-optional): write `%s.%s.%s`" % (n, d, d, n, P, d))
            if op == "&":
                raise CompileError("GATEOPT115: the `&` legal reading is not modelled (the evidence engine builds no "   # noqa: F821
                                   "`&` between patterns): HAND115")


_PROG115 = prog                                              # noqa: F821  predfold1131's entry


def prog(expr, binds=(), **opts):                            # noqa: F811
    if not X115[0]:
        return _PROG115(expr, list(binds), **opts)
    binds = list(binds)
    if not s115("s3"):
        hitgate115(expr)
    callerlabel115(expr)
    gateopt115(expr, binds)
    symcall115(expr, binds)
    return _PROG115(expr, binds, **opts)


# ================================================================== helpers for the checks
UND115 = re.compile(r"(?!x)x")    # no undecided cell whose legality is at stake is left (R-1..R-3); warning-count's
#                                      line prints the answers of both its readings and is swept like any line
HANDM115 = "run by hand translation"


def blank115(docs, keep):
    """docs with every line for which keep(line) is False blanked (line numbers kept)."""
    return {f: "\n".join(l_ if keep(l_) else "" for l_ in t.split("\n")) for f, t in docs.items()}


def swept115(docs):
    """the docs the sweeps read: the hand-run lines left to HAND115 (and any undecided cell, none since R-3)."""
    return blank115(docs, lambda l_: not UND115.search(l_) and HANDM115 not in l_)


def err115(docs, base_only=True):
    return [x_ for x_ in err_lines({f_: _enc_ref128(enc1131(v_)) for f_, v_ in docs.items()})   # noqa: F821
            if not (base_only and x_[0].endswith("_details.md"))]


def unit115(name, what):
    print("== %s: %s" % (name, what))


AH = "A := /(?<h>\\d)/"
AD = "A := /(?<d>\\d)/"
PAIRL = "pair(p) := /${[(=) = p]},${[(=) = p]}/"
S1 = "S(a=) := [a = /\\d/] & (a: < 5)"
RS = "Rs(l=, v) := /${[l = [p = v]]}xx/"
WL = "W(l=, v) := /<${[l = v]}>/"
PD = "P := /(?<d>\\d)/"
# ================================================================== RULE115
# verdicts and texts typed from the RULED WORDS and the record's pasted runs (never from the engine or the documents'
# answers): (ruling, program, binds, "legal"/"error", [(text, HOLDS/FAILS)], a phrase the refusal must carry,
# [(searched subject, found, at)], [(find-all subject, [(found, at)])]).
RULE115 = [
    ("group-over-hole + list-over-label: `hits.g` skips the gate `hit`", 'hits(/a(?<g>x)?/) & (hits.g: "x")', [], "error",
     [], "`hits.hit.g`", [], []),
    ("group-over-hole + list-over-label: `occurrences.n` skips the gate `hit`", 'occurrences(/(?<n>\\d+)/) & (occurrences.n: "3")',
     [], "error", [], "`occurrences.hit.n`", [], []),
    ("the same rule through a label on the call", '[h = hits(/a(?<g>x)?/)] & (h.g: "x")', [], "error", [], "`h.hit.g`", [], []),
    ("the legal spelling `hits.hit.g` (the last hit's g; `hit` the gate named)", 'hits(/a(?<g>x)?/) & (hits.hit.g: "x")', [],
     "legal", [("aax", "HOLDS"), ("axa", "FAILS")], "", [], []),
    ("the legal spelling `occurrences.hit.n`", 'occurrences(/(?<n>\\d+)/) & (occurrences.hit.n: "3")', [], "legal",
     [("a1b3", "HOLDS"), ("a3b1", "HOLDS"), ("ab", "FAILS")], "", [], []),
    ("hits-through-hit: `hits.hit` itself", "hits(/\\d+/) & (hits.hit: 3)", [], "legal", [("a1b3", "HOLDS"), ("a3b1", "FAILS")],
     "", [], []),
    ("argument-level-names: the caller's label adds no level through the call", "pair([x = A]) & (pair.x.d: <5)", [AD, PAIRL],
     "error", [], "no label `x` is reached from `pair`", [], []),
    ("argument-level-names: `identity.a.h`", "identity([a = A]) & (identity.a.h: <5)", [AH, "identity(x) := /${[(=) = x]}/"],
     "error", [], "", [], []),
    ("same-path-last 1: `pair.d` one full path twice, the last", "pair(A) & (pair.d: <5)", [AD, PAIRL], "legal",
     [("7,3", "HOLDS"), ("3,7", "FAILS"), ("3,3", "HOLDS")], "", [], []),
    ("argument-level-names: the caller's `x.d`, the last", "pair([x = A]) & (x.d: <5)", [AD, PAIRL], "legal",
     [("7,3", "HOLDS"), ("3,7", "FAILS")], "", [], []),
    ("group-over-hole, the record's run", "/(?<g>${A})x/ & (g.h: < 5)", [AH], "legal", [("3x", "HOLDS"), ("7x", "FAILS")],
     "", [], [("3x 7x 4x", [("3x", 0), ("4x", 6)])]),
    ("sent-over-body-label decided by his words: `x.p.h`", "Rs(x=, A) & (x.p.h: <5)", [AH, RS], "legal",
     [("3xx", "HOLDS"), ("7xx", "FAILS")], "", [], []),
    ("sent-over-body-label decided by his words: `x.h` skips the gate `p`", "Rs(x=, A) & (x.h: <5)", [AH, RS], "error", [],
     "", [], []),
    ("symbol-two-names: the body reads its symbol, declined", "S(_=)", [S1], "legal", [("3", "HOLDS"), ("7", "FAILS")], "",
     [], []),
    ("R-1 symbol-through-call: `S.a` sent, naming `x`", "S(x=) & (S.a: 3)", [S1], "error", [], "read `x`", [], []),
    ("R-1 symbol-through-call: `S.a` declined", "S(_=) & (S.a: 3)", [S1], "error", [], "read by nobody outside", [], []),
    ("R-1 symbol-through-call: `W.l.h` sent, naming `x.h`", "W(x=, A) & (W.l.h: <5)", [AH, WL], "error", [],
     "read `x.h`", [], []),
    ("R-1 symbol-through-call: `W.l.h` declined", "W(_=, A) & (W.l.h: <5)", [AH, WL], "error", [], "", [], []),
    ("R-1 symbol-through-call: the caller reads by the symbol it sent", "S(x=) & (x: 3)", [S1], "legal",
     [("3", "HOLDS"), ("4", "FAILS"), ("7", "FAILS")], "", [], []),
    ("R-2 two-caller-names: `x.h`, the record's pasted run", "W(x=, A) & (x.h: <5)", [AH, WL], "legal",
     [("<3>", "HOLDS"), ("<7>", "FAILS")], "", [("<7> <3>", "<3>", 4)], [("<3> <7> <4>", [("<3>", 0), ("<4>", 8)])]),
    ("R-2 two-caller-names: `A.h`, the record's pasted run", "W(x=, A) & (A.h: <5)", [AH, WL], "legal",
     [("<3>", "HOLDS"), ("<7>", "FAILS")], "", [("<7> <3>", "<3>", 4)], [("<3> <7> <4>", [("<3>", 0), ("<4>", 8)])]),
    ("R-2 the manager's reading: `x.h` beside a caller's label", "W(x=, [a = A]) & (x.h: <5)", [AH, WL], "legal",
     [("<3>", "HOLDS"), ("<7>", "FAILS")], "", [], []),
    ("R-2 the manager's reading: `a.h` beside a caller's label", "W(x=, [a = A]) & (a.h: <5)", [AH, WL], "legal",
     [("<3>", "HOLDS"), ("<7>", "FAILS")], "", [], []),
    ("R-2 the manager's reading: `A.h` under a caller's label, the error it already is", "W(x=, [a = A]) & (A.h: <5)",
     [AH, WL], "error", [], "", [], []),
    ("R-3 the sentence: the sequence, the direct `d`", "[n = (P SEQ /,(?<d>\\d)/)] & (n.d: <5)", [PD], "legal",
     [("7,3", "HOLDS"), ("3,7", "FAILS")], "", [], []),
    ("R-3 the sentence: the alternation, an error", "[n = (P | /a(?<d>\\d)/)] & (n.d: <5)", [PD], "error", [], "", [], []),
    ("R-3 the sentence: the optional, an error naming `n.P.d`", "[n = (P SEQ (/,(?<d>\\d)/)?)] & (n.d: <5)", [PD],
     "error", [], "`n.P.d`", [], []),
    ("R-3 the record's OPT run, now the labelled optional (the manager's reading)",
     "[n = (P SEQ [o = /,(?<d>\\d)/]?)] & (n.o.d: <5)", [PD], "legal", [("3", "FAILS"), ("7,3", "HOLDS"), ("3,7", "FAILS")],
     "", [("3 7,7 7,3", "7,3", 6)], [("3 7,3 1,2 9", [("7,3", 2), ("1,2", 6)])]),
    ("R-3 the gate's `d` through the gate", "[n = (P SEQ (/,(?<d>\\d)/)?)] & (n.P.d: <5)", [PD], "legal",
     [("3", "HOLDS"), ("7,3", "FAILS")], "", [], []),
    ("R-3 the manager's reading: a loop is the optional's case", "[n = (P SEQ (/,(?<d>\\d)/)*)] & (n.d: <5)", [PD],
     "error", [], "`n.P.d`", [], []),
    ("argument-kinds 8: `$n` reads a reference as any label", "[d = /\\d/] & small2(d)", ["small2(=n) := ($n: < 5)"],
     "legal", [("3", "HOLDS"), ("7", "FAILS")], "", [], []),
    ("argument-kinds 8: `@n`, the record's run", '[d = /\\d/] SEQ "," SEQ [d = /\\d/] & anysmall(d)',
     ["anysmall(=n) := some(@n, < 5)"], "legal", [("7,3", "HOLDS"), ("3,7", "HOLDS"), ("7,7", "FAILS")], "",
     [("5,3", "5,3", 0)], [("7,3 7,7 1,2", [("7,3", 0), ("1,2", 8)])]),
]
unit115("RULE115", "the rulings on %d programs (the ruled words, the record's pasted runs), each verdict, text and "
        "position typed by hand" % len(RULE115))
if s115("s4"):
    RULE115[6] = RULE115[6][:3] + ("legal",) + RULE115[6][4:]
rl_bad = []
for nm_, e_, b_, want, tx_, ph_, srs, fas in RULE115:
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
    if got != want or bad_tx or (err or "").startswith(("CRASH", "FALLBACK")) and want == "legal" or \
            (ph_ and ph_ not in (err or "")):
        rl_bad.append((nm_, want, got, bad_tx, (err or "")[:160]))
for x_ in rl_bad:
    print("   NOT AS RULED %s: want %s, got %s %s %s" % x_)
check("RULE115", not rl_bad, "%d programs; not as ruled: %s" % (len(RULE115), [x_[0] for x_ in rl_bad] or "none"))   # noqa: F821

# ================================================================== CENSUS115: the four constructs
CONS115 = {
    "(a) a group written exactly around a hole": re.compile(r"\(\?<:?[A-Za-z_]\w*>\$\{[^{}]*\}\)|(?<![\w.])(hits|occurrences)\("),
    "(b) a caller's label on a whole argument": re.compile(r"(?<![\w.])[A-Za-z_]\w*\((?:[^()]*,\s*)?\[\s*[A-Za-z_]\w*\s*=(?!=)"),
    "(c) a symbol `x=`": re.compile(r"(?<![\w.])[A-Za-z_]\w*\((?:[^()]*,\s*)?(?:[A-Za-z_]\w*\s*=\s*)?[A-Za-z_]\w*=\s*[,)]"),
    "(d) a reference argument": re.compile(r"(?<![\w.])[A-Za-z_]\w*\((?:[^()]*,\s*)?=\s*(?:[A-Za-z_]\w*|\()"),
}
unit115("CENSUS115", "every printed program of the BASE files using one of the four constructs the review's lesson "
        "names, at HEAD: judged by this model (a three-mode line run, a compile-error line refused, with no crash and "
        "no FALLBACK114), or an undecided cell or hand-run line, or in the declared unmodelled list UNMOD115; counts at "
        "%s and now, per construct and file" % START115)
OLDDOCS115 = {f_: _git8("docs/design/predicates/" + f_, START115) for f_ in DOCF}   # noqa: F821


def census_counts115(docs):
    out = {}
    for k, rx in CONS115.items():
        for f in DOCF:                                       # noqa: F821
            n = sum(1 for l_ in docs[f].split("\n") if rx.search(l_))
            out[(k, f)] = n
    return out


cc_old, cc_new = census_counts115(OLDDOCS115), census_counts115(NOWS)   # noqa: F821
for k in CONS115:
    print("   %s: %s" % (k, "; ".join("%s %d -> %d" % (f, cc_old[(k, f)], cc_new[(k, f)]) for f in DOCF)))   # noqa: F821
# each construct line's judge: the walker (GATE129/MECH129), the in-force engine's fallback (FALLBACK114: a verdict
# and answers still, SWEEP115 runs them), or a hand translation (HAND115); a crash or
# a front-end "not modelled" refusal is unjudged and must be declared in UNMOD115 (program: why).
UNMOD115 = {}
_cprogs = printed129({f_: v_ for f_, v_ in NOWS.items()})   # noqa: F821
cs_n, cs_by, cs_unmod, cs_seen = 0, {}, [], set()
for f_, ln_, kind_115, e_, b_, fld in _cprogs:
    if f_.endswith("_details.md"):
        continue
    line_ = NOWS[f_].split("\n")[ln_ - 1]                    # noqa: F821
    if not any(rx.search(line_) for rx in CONS115.values()):
        continue
    cs_n += 1
    if UND115.search(line_) or HANDM115 in line_:
        cs_by["undecided or hand"] = cs_by.get("undecided or hand", 0) + 1
        continue
    FALLLOG114.clear()                                       # noqa: F821
    Pg, err = run11(e_, b_)                                  # noqa: F821
    if s115("s15") and e_ == "pair([x = A]) & (pair.x.d: <5)":
        err = "CRASH planted"
    if (err or "").startswith("CRASH") or "not modelled" in (err or ""):
        if e_ in UNMOD115:
            cs_seen.add(e_)
        else:
            cs_unmod.append((f_, ln_, e_[:100], (err or "")[:110]))
        continue
    j_ = "fallback" if FALLLOG114 or (err or "").startswith("FALLBACK114") else "walker"   # noqa: F821
    cs_by[j_] = cs_by.get(j_, 0) + 1
for x_ in cs_unmod:
    print("   UNJUDGED %s:%d `%s`: %s" % x_)
check("CENSUS115", cs_n >= 100 and not cs_unmod and set(UNMOD115) == cs_seen,   # noqa: F821
      "%d construct programs in base files (%s); unjudged and undeclared %d; declared and not seen %s" % (
          cs_n, ", ".join("%s %d" % kv for kv in sorted(cs_by.items())), len(cs_unmod),
          sorted(set(UNMOD115) - cs_seen) or "none"))

# ================================================================== SWEEP115
unit115("SWEEP115", "every printed three-mode line RUN under this model (the hand-run lines left "
        "to HAND115); the starting commit %s's lines under the control (X115 off: predfold1131 as merged) "
        "against these, keyed as predfold1131 keys them; every key gone or moved DECLARED" % START115)
GONE115 = {'occurrences(/(?<n>\\d+)/) & (occurrences.n: "3")': "EXAMPLES-1: now a compile error (group-over-hole)",
           'hits(/a(?<g>x)?/) & (hits.g: "x")': "EXAMPLES-1: now a compile error (group-over-hole)"}
if s115("s5"):
    GONE115.clear()
X115[0] = False
OLD_T115 = sw11(swept115(OLDDOCS115))                        # noqa: F821
X115[0] = True
NOWD115 = swept115(NOWS)                                     # noqa: F821
if s115("s6"):
    NOWD115["core.md"] = NOWD115["core.md"].replace("Read with `$`: WHOLE `3` HOLDS", "Read with `$`: WHOLE `3` FAILS", 1)
NEW_T115 = sw11(NOWD115)                                     # noqa: F821
OLDK, NEWK = {}, {}
for k_, vs in OLD_T115.items():
    OLDK.setdefault(nkey1131(k_), []).extend(vs)             # noqa: F821
for k_, vs in NEW_T115.items():
    NEWK.setdefault(nkey1131(k_), []).extend(vs)             # noqa: F821
inh = set((k_, f_, st_) for k_, vs in OLDK.items() for f_, _, st_, _, _ in vs if st_ != "same")
sw_bad, sw_moved, sw_gone, sw_new, sw_inh, cnt115 = [], [], [], [], [], {}
for k_, vs in NEWK.items():
    for f_, ln_, st_, got_, pr_ in vs:
        cnt115[st_] = cnt115.get(st_, 0) + 1
        if st_ != "same":
            (sw_inh if (k_, f_, st_) in inh else sw_bad).append((f_, ln_, st_, k_[0], got_[:160]))
gone_seen = set()
for k_, vs0 in OLDK.items():
    for f0 in sorted(set(v_[0] for v_ in vs0)):
        vs = [v_ for v_ in vs0 if v_[0] == f0]
        nk = [v_ for v_ in NEWK.get(k_, []) if v_[0] == f0]
        if nk:
            po, pn = sorted(set(v_[4] for v_ in vs)), sorted(set(v_[4] for v_ in nk))
            if po != pn:
                sw_moved.append((f0, k_[0], " || ".join(po)[:200], " || ".join(pn)[:200]))
            continue
        if k_[0] in GONE115:
            gone_seen.add(k_[0])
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
gone_unseen = sorted(set(GONE115) - gone_seen)
check("SWEEP115", OLD_T115 and not sw_bad and not sw_moved and not sw_gone and not gone_unseen and len(sw_new) >= 1,   # noqa: F821
      "%d printed lines now (%s), %d keys at the starting commit; not same and not inherited %d (inherited %d); "
      "moved %d; gone %d undeclared, %d declared (unseen %s); added %d" % (
          sum(len(v) for v in NEW_T115.values()), ", ".join("%s %d" % kv for kv in sorted(cnt115.items())),
          len(OLD_T115), len(sw_bad), len(sw_inh), len(sw_moved), len(sw_gone), len(gone_seen), gone_unseen or "none",
          len(sw_new)))

# ================================================================== ERRSWEEP115
unit115("ERRSWEEP115", "every printed compile-error line of the base files refused under this model, no crash (the "
        "hand-run lines left to HAND115); the lines this lane moved or added carry the phrase their rule gives "
        "(MSG115), and each is LEGAL under the control (X115 off): the front end is what refuses it")
MSG115 = {
    'occurrences(/(?<n>\\d+)/) & (occurrences.n: "3")': "`occurrences.hit.n`",
    'hits(/a(?<g>x)?/) & (hits.g: "x")': "`hits.hit.g`",
    "pair([x = A]) & (pair.x.d: <5)": "no label `x` is reached from `pair`",
    "S(x=) & (S.a: 3)": "the symbol's name `a` is internal to `S`, no step of a path through the call",
    "S(_=) & (S.a: 3)": "the symbol's name `a` is internal to `S`, no step of a path through the call",
    "W(x=, A) & (W.l.h: <5)": "read `x.h`",
    "W(_=, A) & (W.l.h: <5)": "the symbol's name `l` is internal to `W`, no step of a path through the call",
    "[n = (P SEQ (/,(?<d>\\d)/)?)] & (n.d: <5)": "write `n.P.d`",
    "[n = (P SEQ (/,(?<d>\\d)/)*)] & (n.d: <5)": "write `n.P.d`",
}
MOVED115 = {'occurrences(/(?<n>\\d+)/) & (occurrences.n: "3")', 'hits(/a(?<g>x)?/) & (hits.g: "x")',
            "pair([x = A]) & (pair.x.d: <5)", "[n = (P SEQ (/,(?<d>\\d)/)?)] & (n.d: <5)",
            "[n = (P SEQ (/,(?<d>\\d)/)*)] & (n.d: <5)"}         # the lines this lane MOVED: legal under the control
ED115 = swept115(NOWS)                                       # noqa: F821
if s115("s7"):
    ED115["library.md"] = ED115["library.md"].replace("(`hits(/a(?<g>x)?/) & (hits.g: \"x\")`: `hits.g`",
                                                      "(`hits(/a(?<g>x)?/) & (hits.hit.g: \"x\")`: `hits.g`", 1)
es_now = err115(ED115)
es_bad, es_msg, es_fb, es_ctl, seen = [], [], 0, [], set()
for f_, ln_, e_, b_ in es_now:
    Pg, err = run11(e_, b_)                                  # noqa: F821
    if Pg is not None or (err or "").startswith("CRASH"):
        es_bad.append((f_, ln_, e_, "legal" if Pg is not None else err[:100]))
        continue
    es_fb += err.startswith("FALLBACK114")
    want = MSG115.get(e_, "")
    if want:
        seen.add(e_)
        if want not in err:
            es_msg.append((f_, ln_, e_, want, err[:140]))
        X115[0] = False
        try:
            Pc, _ = run11(e_, b_)                            # noqa: F821
        finally:
            X115[0] = True
        if Pc is None and e_ in MOVED115:
            es_ctl.append(e_)
for x_ in es_bad:
    print("   BAD (printed a compile error, runs legal or crashes) %s" % (x_,))
for x_ in es_msg:
    print("   MESSAGE %s:%d `%s` lacks %r: %s" % x_)
for x_ in es_ctl:
    print("   CONTROL refuses it too (the front end is not what refuses): `%s`" % x_)
unseen = sorted(set(MSG115) - seen)
check("ERRSWEEP115", es_now and not es_bad and not es_msg and not unseen and not es_ctl,   # noqa: F821
      "%d compile-error lines read, each refused with no crash (FALLBACK114 refusals %d): bad %s; ruled phrase "
      "missing %s; message rows with no line %s; control refusing %s" % (
          len(es_now), es_fb, es_bad or "none", es_msg or "none", unseen or "none", es_ctl or "none"))

# ================================================================== HAND115: the lines run by hand translation
unit115("HAND115", "every line marked \"%s\": its printed WHOLE, SEARCHED and FIND-ALL answers against python `re` "
        "on a translation TYPED BY HAND from the program (HANDT115; the walker cannot build it)" % HANDM115)
HANDT115 = {
    "[n = (P & /\\d(?<d>\\d)/)] & (n.d: <5)": r"(?=(?P<p>\d)\d(?!\d))\d(?P<d>[0-4])",   # P := (?<d>\d)\d, both sides one span
    "S3(x=) & (x: 3)": r"(?P<a>3)",                          # [a = \d] with ($a: < 5) and the caller's x: 3
}
if s115("s9"):
    HANDT115["S3(x=) & (x: 3)"] = r"(?P<a>[0-4])"


def parse_modes115(line_):
    """the printed (WHOLE list, SEARCHED (subject, found or None, at), FIND-ALL (subject, [(found, at)]))."""
    w = re.search(r"WHOLE (.*?) / SEARCHED", line_).group(1)
    wh115 = re.findall(r"`([^`]*)` (HOLDS|FAILS)", w)
    s = re.search(r"/ SEARCHED `([^`]*)` (?:`([^`]*)`@(\d+)|FAILS) / FIND-ALL", line_)
    fa = re.search(r"/ FIND-ALL `([^`]*)` \[(.*?)\]", line_)
    fl115 = [(x, int(y)) for x, y in re.findall(r"`([^`]*)`@(\d+)", fa.group(2))]
    return wh115, (s.group(1), s.group(2), int(s.group(3)) if s.group(3) else None), (fa.group(1), fl115)


hd_bad, hd_n = [], 0
for f_ in BASES1131:                                         # noqa: F821
    for ln_, l_ in enumerate(NOWS[f_].split("\n"), 1):       # noqa: F821
        if HANDM115 not in l_ or "WHOLE " not in l_:
            continue
        hd_n += 1
        pm = re.search(r"\(`([^`]*)`(?:, |\))", l_[l_.index(" / FIND-ALL "):])
        prog_ = pm.group(1) if pm else ""
        rx_ = HANDT115.get(prog_)
        if rx_ is None:
            hd_bad.append((f_, ln_, prog_, "no hand translation"))
            continue
        c_ = re.compile(rx_)
        wh115, (ss115, sf115, sat), (fs, fl115) = parse_modes115(l_)
        for t_, w_ in wh115:
            if ("HOLDS" if c_.fullmatch(t_) else "FAILS") != w_:
                hd_bad.append((f_, ln_, prog_, "WHOLE %s %s" % (t_, w_)))
        m_ = c_.search(ss115)
        if ((m_.group(0), m_.start()) if m_ else (None, None)) != (sf115, sat):
            hd_bad.append((f_, ln_, prog_, "SEARCHED %s" % ss115))
        if [(x.group(0), x.start()) for x in c_.finditer(fs)] != fl115:
            hd_bad.append((f_, ln_, prog_, "FIND-ALL %s" % fs))
for x_ in hd_bad:
    print("   HAND %s:%d `%s`: %s" % x_)
check("HAND115", hd_n == len(HANDT115) and not hd_bad, "%d hand-run lines, %d translations; bad %s" % (   # noqa: F821
    hd_n, len(HANDT115), hd_bad or "none"))

# ================================================================== READINGS115
unit115("READINGS115", "the open cells of the reference argument (review r115 GRID-3, GRID-4): the evidence engine's "
        "verdict on each as stated, and the reading's answers RUN where a spelling the engine reads states it")
READ115 = [   # (reading, program, binds, verdict, texts)
    ("GRID-3 (a) a path as the argument: the front end refuses it (unmodelled)", "[d = isodate] & small(d.year)",
     [ISO, "small(=n) := (n: < 2100)"], "error", []),                              # noqa: F821
    ("GRID-3 (a) its reading, the body's `n` the caller's `d.year`, spelled as the read", "[d = isodate] & (d.year: < 2100)",
     [ISO], "legal", [("1999-01-02", "HOLDS"), ("2200-01-02", "FAILS")]),         # noqa: F821
    ("GRID-3 (b) a forwarded reference: the front end refuses it as a placing (unmodelled)", "[d = /\\d/] & R2(d)",
     ["R2(=n) := big(n)", "big(=n) := (n: > 1)"], "error", []),
    ("GRID-3 (b) its reading, inlined", "[d = /\\d/] & big(d)", ["big(=n) := (n: > 1)"], "legal",
     [("3", "HOLDS"), ("1", "FAILS")]),
    ("GRID-3 (c) a symbol's caller name as the argument", "S(x=) & big(x)", [S1, "big(=n) := (n: > 1)"], "legal",
     [("3", "HOLDS"), ("1", "FAILS"), ("7", "FAILS")]),
    ("GRID-4 `$n` in a value hole, the read reading", '[d = /\\d/] SEQ E(d)', ["E(=n) := /,${$n}/"], "legal",
     [("3,3", "HOLDS"), ("3,4", "FAILS")]),
]
if s115("s10"):
    READ115[4] = READ115[4][:3] + ("error",) + READ115[4][4:]
rd_bad = []
for nm_, e_, b_, want, tx_ in READ115:
    Pg, err = run11(e_, b_)                                  # noqa: F821
    got = "legal" if Pg is not None else "error"
    ws115 = [("HOLDS" if Pg.whole(t_) else "FAILS") for t_, _ in tx_] if Pg is not None else []
    bad_tx = [(t_, w_) for (t_, w_), g_ in zip(tx_, ws115) if g_ != w_]
    print("   %s: %s %s" % (nm_, got, "; ".join("%s %s" % (t_, g_) for (t_, _), g_ in zip(tx_, ws115)) or (err or "")[:120]))
    if got != want or bad_tx or (err or "").startswith("CRASH"):
        rd_bad.append((nm_, want, got, bad_tx))
check("READINGS115", not rd_bad, "%d readings run; not as stated: %s" % (len(READ115), rd_bad or "none"))   # noqa: F821

# ================================================================== SPELL115: every non-quote, non-history line
unit115("SPELL115", "no old spelling (a call or head argument `x:` as `x:)`/`x:,`, `l = x:`, a list head `((=`) on ANY "
        "line of the six documents outside a quote or a history: double-quoted spans and his own backticked text "
        "(`his `...``) removed; in details files the rulings, rejected and history fields skipped, and a readings "
        "item's evidence citation of an older lane's run (the text after an em-dash naming a `_model.py` or a PART) "
        "skipped; its control: the same search at %s" % START115)
OLDSP115 = re.compile(r"(?<![\w$@])[A-Za-z_][\w.]*\((?:[^()`]|\([^()`]*\))*?(?<![\w.$])[A-Za-z_][\w.]*\s*:\s*[,)]|\(\(=|"
                      r"\b[A-Za-z_]\w*\s*=\s*[A-Za-z_]\w*:\s*[,)]")


def spell115(docs):
    hits = []
    for f_ in DOCF:                                          # noqa: F821
        fld = None
        logical, cur = [], None                            # a bullet's wrapped lines (two-space indent) joined
        for ln0, l0 in enumerate(docs[f_].split("\n"), 1):
            if cur is not None and l0.startswith("  ") and l0.strip():
                cur[1] += " " + l0.strip()
            else:
                cur = [ln0, l0]
                logical.append(cur)
        for ln_, l_ in logical:
            if f_.endswith("_details.md"):
                mf = re.match(r"(slugs|rulings|rejected|readings|evidence|history):", l_)
                if mf:
                    fld = mf.group(1)
                if l_.startswith("## "):
                    fld = None
                if fld in ("rulings", "rejected", "history"):
                    continue
                if fld == "readings":
                    l_ = re.split(r" — (?=.*(?:_model\.py|PART |run\b|RUN\b|SUPPORTED|UNTESTED))", l_)[0]
                    l_ = re.sub(r"^- \[[A-Z][A-Z ]+ \d{4}-\d\d-\d\d[^\]]*\]", "- ", l_)
            s_ = re.sub(r"\"[^\"]*\"", "\"\"", l_)
            s_ = re.sub(r"(?i)\bhis `[^`]*`", "his ``", s_)
            if OLDSP115.search(s_):
                hits.append((f_, ln_, OLDSP115.search(s_).group(0)[:60]))
    return hits


SPD115 = dict(NOWS)                                          # noqa: F821
if s115("s11"):
    SPD115["core.md"] = SPD115["core.md"] + "\n| planted | a symbol | `x:` in `A(x:)` |\n"
sp_now, sp_old = spell115(SPD115), spell115(OLDDOCS115)
for x_ in sp_now:
    print("   OLD SPELLING %s:%d `%s`" % x_)
check("SPELL115", not sp_now and len(sp_old) >= 3, "old spellings on non-quote, non-history lines now %d (%s); the same "   # noqa: F821
      "search at %s finds %d (its control: %s)" % (len(sp_now), sp_now[:3] or "none", START115, len(sp_old),
                                                    sorted(set(x_[0] for x_ in sp_old))))

# ================================================================== QUOTES115
unit115("QUOTES115", "every base line this lane added or changed (against %s): each double-quoted span of 12 "
        "characters or more (split at an elision `...`) a verbatim substring of the record at %s or of the documents "
        "at the start (a printed line's name), whitespace normalised" % (START115, REC115))
RECN115 = re.sub(r"\s+", " ", _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC115))   # noqa: F821
OLDN115 = re.sub(r"\s+", " ", "\n".join(OLDDOCS115.values()))
qt_n, qt_bad, qt_l = 0, [], 0
for f_ in BASES1131:                                         # noqa: F821
    old_set = set(re.sub(r"\n  +", " ", OLDDOCS115[f_]).split("\n"))
    t_ = re.sub(r"\n  +", " ", NOWS[f_])                    # noqa: F821
    if s115("s12") and f_ == "core.md":
        t_ = t_.replace("then set for nobody outside the body.", "then set for no one outside the body.", 1)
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
                if sub not in RECN115 and sub not in OLDN115 and not re.search(r"(?m)^%s(?:, [^:]*)?: " % re.escape(sub), t_):
                    qt_bad.append((f_, sub[:80]))
for x_ in qt_bad:
    print("   NOT IN THE RECORD %s: %s" % x_)
check("QUOTES115", qt_l >= 20 and qt_n >= 10 and not qt_bad, "%d changed base lines, %d quoted spans; not found: %s" % (   # noqa: F821
    qt_l, qt_n, qt_bad or "none"))

# ================================================================== TAGS115
unit115("TAGS115", "every piece in the `tags:` line of the five record entries this lane applies (two MANAGER, three OWNER RULING via R-1..R-3) (at %s) has a details "
        "entry citing that entry's title" % REC115)
RECT115 = _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC115)   # noqa: F821
TITLES115 = ["2026-11-28 MANAGER — after lanes predfold1130 and predfold1131: sent-over-body-label is decided by his "
             "words; no owner words",
             "2026-11-28 MANAGER — after review r115 (the two evening folds): the dispositions; no owner words",
             "2026-11-28 OWNER RULING — symbol-through-call: \"a symbol arg can be an internal implicit label just like a "
             "binding can\"; \"the caller has the symbol to access the internals with\"",
             "2026-11-28 OWNER RULING — two-caller-names: \"both legal\"",
             "2026-11-28 OWNER RULING — gate-beside-optional: \"the sentence\" (a read never reaches a setting by passing a "
             "gate, per match)"]
_dets115 = "\n".join(NOWS[f_] for f_ in DETS1131)            # noqa: F821
if s115("s13"):
    _dets115 = _dets115.replace(TITLES115[0], "planted", 1)
_ents115 = {}
for e_ in re.split(r"\n(?=## )", _dets115):
    mm = re.match(r"## (\S+) — ", e_)
    if mm:
        _ents115[mm.group(1)] = e_
tg_bad, tg_n = [], 0
for title in TITLES115:
    i_ = RECT115.index("### " + title)
    ent = RECT115[i_:].split("\n### ", 1)[0]
    tm = re.search(r"^tags: (.*)$", ent, re.M)
    for tg in (tm.group(1).split() if tm else []):
        tg_n += 1
        if title not in _ents115.get(tg, ""):
            tg_bad.append((tg, title[:50]))
for x_ in tg_bad:
    print("   NO CITATION %s for %s" % x_)
check("TAGS115", tg_n >= 18 and not tg_bad, "%d entries, %d tagged pieces; missing %s" % (len(TITLES115), tg_n,   # noqa: F821
                                                                                        tg_bad or "none"))

# ================================================================== SUCCESSOR115
unit115("SUCCESSOR115", "every in-force model re-run: predfold1131 in full (its SUCCESSOR1131 re-runs predfold1130 and "
        "the 25 before it); each red DECLARED in predfix115_succ_decl.tsv by predfix90's `red_key10` key (the red's "
        "own FAIL line), list literals read as sets (predfold1130's CANON1130); a traceback never")
P90_115 = os.path.join(LANES115, "predfix90_evidence", "predfix90_model.py")
_src90_115 = builtins.open(P90_115, encoding="utf-8").read()
exec(compile(_src90_115[_src90_115.index("CRASH10 = re.compile("):_src90_115.index("succ_bad, succ_n, succ_t, succ_seen = ")],   # noqa: S102
             P90_115, "exec"), globals())                    # predfix90's red key, verbatim
P1130_115 = os.path.join(LANES115, "predfold1130_evidence", "predfold1130_model.py")
_src1130_115 = builtins.open(P1130_115, encoding="utf-8").read()
exec(compile(_src1130_115[_src1130_115.index("def _list_end1130(t, i):"):_src1130_115.index('DECLF1130 = os.path.join(')],   # noqa: S102
             P1130_115, "exec"), globals())                  # predfold1130's CANON1130, verbatim
DECLF115 = os.path.join(HERE115, "predfix115_succ_decl.tsv")
SD115 = {}
if os.path.exists(DECLF115):
    for l_ in builtins.open(DECLF115, encoding="utf-8").read().split("\n"):
        if l_ and not l_.startswith("#"):
            m_, r_, cls_, why_, key_ = l_.split("\t", 4)
            SD115.setdefault(m_, {})[r_] = (cls_, key_, why_)
if s115("s14") and SD115:
    _pm = sorted(SD115)[0]
    _pr = sorted(SD115[_pm])[0]
    SD115[_pm][_pr] = (SD115[_pm][_pr][0], SD115[_pm][_pr][1] + " planted", SD115[_pm][_pr][2])
SCR115 = os.environ.get("PREDFIX115_SUCCDIR", "")
RD115 = os.environ.get("PREDFIX115_READDUMP") == "1"
sc_bad, sc_seen, sc_outs = [], [], {}
if not LIGHT115 or RD115:
    SUB115 = os.path.join(SCR115, "p1131")
    if not SCR115 or not os.path.isdir(SCR115):
        sc_bad.append(("PREDFIX115_SUCCDIR", SCR115, "NOT A DIRECTORY"))
    elif not RD115 and os.listdir(SCR115):
        sc_bad.append(("PREDFIX115_SUCCDIR", SCR115, "NOT EMPTY (a stale dump is read as a model)"))
    elif not RD115:
        os.mkdir(SUB115)
        env = {k: v for k, v in os.environ.items() if not k.startswith(PREFIX115 + ("PREDFIX115_",))}
        env["PREDFOLD1131_SUCCDIR"] = SUB115
        o_ = subprocess.run([sys.executable, "-I", "-B", P1131], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=13500).stdout
        builtins.open(os.path.join(SCR115, "predfold1131.out"), "w", encoding="utf-8").write(o_)
    if os.path.isdir(SCR115) and os.path.exists(os.path.join(SCR115, "predfold1131.out")):
        sc_outs["predfold1131"] = builtins.open(os.path.join(SCR115, "predfold1131.out"), encoding="utf-8").read()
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
        decl = SD115.get(mname, {})
        print("   %-13s last line: %s" % (mname, last[:150]))
        for r, (cls_, key_) in sorted(reds.items()):
            sc_seen.append((mname, r, cls_, key_))
            d_ = decl.get(r)
            if cls_ == "TRACEBACK" or d_ is None or d_[1] != key_:
                sc_bad.append((mname, r, "UNDECLARED" if d_ is None else ("KEY CHANGED" if cls_ != "TRACEBACK" else cls_)))
        for r in sorted(set(decl) - set(reds)):
            sc_bad.append((mname, r, "DECLARED, NOW GREEN"))
    WD115 = os.environ.get("PREDFIX115_WRITEDECL", "")
    if WD115:
        with builtins.open(WD115, "w", encoding="utf-8") as fh:
            fh.write("# model\tred\tclass\twhy\tkey (red_key10 under CANON1130: the red's own FAIL line text, list "
                     "literals sorted)\n")
            for mname, r, cls_, key_ in sc_seen:
                fh.write("%s\t%s\t%s\t%s\t%s\n" % (mname, r, cls_, SD115.get(mname, {}).get(r, ("", "", "WHY?"))[2], key_))
    for x_ in sc_bad:
        print("   NOT AS DECLARED %s %s: %s" % x_)
    check("SUCCESSOR115", len(sc_outs) == 1 and not sc_bad, "%d model read (predfold1131, which reads the 26 "   # noqa: F821
          "before it), %d reds, each against its declared key (%d declared): %s" % (
              len(sc_outs), len(sc_seen), sum(len(v) for v in SD115.values()), sc_bad or "all as declared"))
else:
    print("   LIGHT: SUCCESSOR115 not run")

PLANTS115 = {"s1": "RULE115", "s2": "RULE115", "s3": "RULE115", "s4": "RULE115", "s5": "SWEEP115", "s6": "SWEEP115",
             "s7": "ERRSWEEP115", "s8": "RULE115", "s9": "HAND115", "s10": "READINGS115", "s11": "SPELL115",
             "s12": "QUOTES115", "s13": "TAGS115", "s14": "SUCCESSOR115", "s15": "CENSUS115", "s16": "RULE115"}
if SAB115 == "all":
    caught = []
    for q_, tgt in sorted(PLANTS115.items(), key=lambda kv: int(kv[0][1:])):
        env = dict(os.environ, PREDFIX115_SABOTAGE=q_, PREDFIX115_LIGHT="1")
        if q_ == "s14":
            env["PREDFIX115_READDUMP"] = "1"
        o_ = subprocess.run([sys.executable, "-I", "-B", MY115], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=3000)
        fl115 = [l_ for l_ in o_.stdout.split("\n") if l_.startswith("FAIL ")]
        ok_ = o_.returncode != 0 and any(l_.startswith("FAIL %s:" % tgt) for l_ in fl115) and "Traceback" not in o_.stdout
        caught.append((q_, tgt, ok_))
        print("   PLANT %s -> %s: %s; FAIL lines: %s" % (q_, tgt, "CAUGHT" if ok_ else "NOT CAUGHT",
                                                       [l_[:90] for l_ in fl115]))
    check("PLANTS115", all(c_[2] for c_ in caught), "%d plants, caught %d" % (len(caught), sum(c_[2] for c_ in caught)))   # noqa: F821

failed115 = [n_ for n_, ok_ in RESULTS if not ok_]           # noqa: F821
print("predfix115_model: %d checks, %d failed%s" % (len(RESULTS), len(failed115),   # noqa: F821
                                                   (" (%s)" % ", ".join(failed115)) if failed115 else ""))
sys.exit(1 if failed115 else 0)
