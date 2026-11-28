#!/usr/bin/env python3
"""predfold1130_model.py: lane predfold1130's evidence, the successor of predfix114_model.py.

The fold of four owner rulings of 2026-11-28 (record docs/design/plan_row_bodies/COND-FAMILY.md, from
"2026-11-28 OWNER RULING — group-over-hole" to the end): group-over-hole, gate-beside-direct-branch,
reference-placed-twice, argument-level-names. DESIGN evidence only: nothing here rules; no check under `make` reads it.

It LOADS predfix114's model unchanged up to its checks (`# ==== CHECKS114`; the older models load through it), then
amends its walker and its entry, switched by X1130[0] (off: predfix114 as merged, the control of the census and of
SWEEP1130):
  GROUPHOLE1130 group-over-hole (RULED "agree with lean"): a named group written exactly around a hole (the hole
            alone, parentheses aside) is the label written directly on that use: `(?<g>${X})` is read as
            `${[g = X]}`, built mechanically from the text; a read `g.X.y` or `X.y` over it that the rules refuse is
            refused naming `g.y`. A group holding more than the hole is untouched (a label over text).
  BRANCH1130 gate-beside-direct-branch (RULED "error"): predfix114's switch BRANCH114 set to "error" (a direct target
            in one branch of `|` does not hide a gate in another; the gate is never skipped).
  REFTWICE1130 reference-placed-twice (RULED "last placement"): a reference argument naming a binding the caller
            placed bare twice or more reads its LAST placement written before the call; built mechanically as the
            explicit-label spelling (that placement written `[rfN = N]`, the argument `rfN`), "one rule for a read
            whichever way it is spelled" (his principle).
  LEVEL1130 argument-level-names (RULED "yes to the table"): a label written directly on a use of a binding, a macro
            call or a parameter sets that level's name and never adds a level. A label written as a WHOLE argument
            `B([a = A])` is the caller's name of the place's one level: on a path through the call (the body's place
            reached from the body, or from outside through the call's gate) it is no step (never named, never a
            gate); in the caller's own text it is an ordinary label (`a.h`, `Y.a.h`).
The checks: RULE1130, CENSUS1130, SWEEP1130, ERRSWEEP1130, QUOTES1130, STALE1130, TAGS1130, READINGS1130,
SUCCESSOR1130, PLANTS1130 (one plant per check at least).
The verdict is the last line, `predfold1130_model: N checks, F failed`; it exits non-zero iff that line reports a
failure. PINNED COMMITS: this model reads git ONLY by commit id (START1130).
`PREDFOLD1130_CENSUS=1` prints the census of the documents at START1130 (every printed program, predfix114's engine
against this one) and exits 0. `PREDFOLD1130_LIGHT=1` skips SUCCESSOR1130; `PREDFOLD1130_SUCCDIR=DIR` an existing
EMPTY scratch directory for the successor outputs; `PREDFOLD1130_READDUMP=1` reads DIR instead of re-running;
`PREDFOLD1130_WRITEDECL=F` writes the seen reds as a declaration draft; `PREDFOLD1130_SABOTAGE=sN` plants one wrong
rule, fact or text (PLANTS1130); `=all` runs each plant in its own LIGHT subprocess.
Run: `timeout 14000 python3 -I -B <this dir>/predfold1130_model.py` from the worktree root.
"""
import builtins
import os
import re
import subprocess
import sys

MY1130 = os.path.abspath(__file__)
HERE1130 = os.path.dirname(MY1130)
LANES1130 = os.path.normpath(os.path.join(HERE1130, ".."))
P114 = os.path.join(LANES1130, "predfix114_evidence", "predfix114_model.py")
START1130 = "8354e1746"                                      # this lane's starting commit (lane/predfold1130), PINNED
SAB1130 = os.environ.get("PREDFOLD1130_SABOTAGE", "")
LIGHT1130 = os.environ.get("PREDFOLD1130_LIGHT") == "1"
CENSUS1130 = os.environ.get("PREDFOLD1130_CENSUS") == "1"
PREFIX1130 = ("PREDFIX114_", "PREDFOLD1129_", "PREDFIX113_", "PREDFOLD1128_", "PREDFIX112_", "PREDFOLD1127_",
              "PREDFIX111_", "PREDFOLD1125_", "PREDFIX90_")
_src114 = builtins.open(P114, encoding="utf-8").read()
_a1130 = _src114.index("\n# ==== CHECKS114 (a probe loads the model up to this line)") + 1
_sav1130 = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith(PREFIX1130)}
__file__ = P114
exec(compile(_src114[:_a1130], P114, "exec"), globals())     # noqa: S102  predfix114's engines, unchanged
__file__ = MY1130
os.environ.update(_sav1130)
X1130 = [True]


def s1130(q):
    return SAB1130 == q


# ================================================================== LEVEL1130: predfix114's classifier, one clause added
# _classify129 (predfix114's ORDER114/INCALL114 version) re-compiled with one mechanical insertion (asserted present):
# before its label clause, a label written as a whole argument reached through the place is no step.
_c_a = _src114.index("def _classify129(P, chain, rtid, named):")
_c_b = _src114.index("def _gname129(P, g, rtid):")
_c_src = _src114[_c_a:_c_b]
_c_old = "        if n.k == \"label\":\n            if n.name == \"_\" or n.name.startswith(\"_\"):\n"
_c_new = ("        if n.k == \"label\" and X1130[0] and _arglevel1130(n, chain, i, named_ids):\n"
          "            if id(n) in named_ids:\n"
          "                walls.append(n)                      # LEVEL1130: no `a` there\n"
          "            continue\n" + _c_old)
assert _c_src.count(_c_old) == 1
_c_src = _c_src.replace(_c_old, _c_new)
exec(compile(_c_src, P114 + " (_classify129, LEVEL1130)", "exec"), globals())   # noqa: S102
_CLASSIFY1130 = _classify129                                 # noqa: F821


def _classify129(P, chain, rtid, named):                     # noqa: F811
    """LEVEL1130 on the step's own node too: a path that NAMES the argument's label through the place has no such
    step (`B.p.a.h`: no `a` there)."""
    walls, gates, skips, full = _CLASSIFY1130(P, chain, rtid, named)
    t = chain[-1]
    if X1130[0] and len(chain) > 1 and getattr(t, "k", None) == "label" and \
            _arglevel1130(t, chain, len(chain) - 1, set(id(n) for n in named)):
        walls = walls + [t]
    return walls, gates, skips, full


def _arglevel1130(n, chain, i, named_ids):
    """n is a label written as a WHOLE argument (directly under the argument's place node) and the chain reaches it
    through the place: from the body's place node, or from the call by R2 with the call's gate named (a path through
    the call). Then the label is the caller's name of the place's one level, never a step of this path."""
    if s1130("s1"):
        return False
    a = n.parent
    if a is None or a.k != "arg" or not a.kids or a.kids[0] is not n:
        return False
    p = chain[i - 1]
    if p is a:
        return True
    if isinstance(p, R2129) and p.argn is a:                 # noqa: F821
        g = _call_gate114(p.call)                            # noqa: F821
        return id(g) in named_ids or id(p.call) in named_ids or g is chain[0]
    return False


# ================================================================== GROUPHOLE1130: a group exactly around a hole
def _hole_end1130(t, i):
    """t[i:] starts `${`: the index after its closing `}` (braces balanced)."""
    d = 0
    for j in range(i + 1, len(t)):
        d += {"{": 1, "}": -1}.get(t[j], 0)
        if d == 0:
            return j + 1
    return -1


GHRX1130 = re.compile(r"\(\?<([A-Za-z_]\w*)>((?:\((?:\?:)?)*)\$\{")


def grouphole1130(t):
    """every `(?<g>${X})` (parentheses aside: `(?<g>(${X}))`, `(?<g>(?:${X}))`) rewritten `${[g = X]}`;
    returns (text, [(g, X)])."""
    out, did, i = [], [], 0
    if s1130("s2"):
        return t, did
    for m in GHRX1130.finditer(t):
        if m.start() < i:
            continue
        h = m.end() - 2
        e = _hole_end1130(t, h)
        if e < 0:
            continue
        opens = len(re.findall(r"\(", m.group(2)))
        close = ")" * (opens + 1)
        if not t.startswith(close, e):
            continue
        x = t[h + 2:e - 1].strip()
        out.append(t[i:m.start()])
        out.append("${[%s = %s]}" % (m.group(1), x))
        did.append((m.group(1), x))
        i = e + len(close)
    out.append(t[i:])
    return "".join(out), did


def _say1130(msg, gh):
    """a refusal of a read `g.X.y` or `X.y` over a group exactly around the hole X: name `g.y` (group-over-hole)."""
    m = re.search(r"`([A-Za-z_][\w.]*)`", msg)
    if not m:
        return msg
    path = m.group(1).split(".")
    for g, x in gh:
        if not re.fullmatch(r"[A-Za-z_]\w*", x):
            continue
        rest = None
        if len(path) > 2 and path[0] == g and path[1] == x:
            rest = path[2:]
        elif len(path) > 1 and path[0] == x:
            rest = path[1:]
        if rest is not None:
            return "%s: the group `%s` is the label written directly on the use of `%s` (group-over-hole): write `%s`" % (
                msg, g, x, ".".join([g] + rest))
    return msg


# ================================================================== REFTWICE1130: a reference argument placed twice
def reftwice1130(expr, binds):
    """a call to a macro with a declared reference parameter whose argument is a bare name N placed bare two or more
    times in the caller's text before the call: the LAST of those placements written `[rfN = N]`, the argument `rfN`
    (the explicit-label spelling of "reads the last placement")."""
    if s1130("s3"):
        return expr
    defs = _defs128(binds)                                   # noqa: F821
    for n, (head, body, _) in defs.items():
        if not head:
            continue
        ps = _params128(head)                                # noqa: F821
        if not any(p[1] is not None for p in ps):
            continue
        for a_, b_, args in reversed(_calls128(expr, n)):    # noqa: F821
            for k, (p, arg) in enumerate(zip(ps, args)):
                nm = arg.strip()
                if p[1] is None or not re.fullmatch(r"[A-Za-z_]\w*", nm):
                    continue
                pl = _placements114(expr, nm)                # noqa: F821
                if not pl:
                    continue
                pl = [x for x in pl if x[1] <= a_ and x[2] == "bare"]
                if len(pl) < 2:
                    continue
                la, lb, _ = pl[-1]
                rf = "rf" + nm
                inner = expr[a_:b_]
                new_inner = re.sub(r"(?<=[(,])\s*%s\s*(?=[,)])" % re.escape(nm), rf, inner, count=1)
                expr = expr[:la] + "[%s = %s]" % (rf, nm) + expr[lb:a_] + new_inner + expr[b_:]
                break
    return expr


# ================================================================== the entry: prog with the four in front
_PROG1130 = prog                                             # noqa: F821  predfix114's entry
BR1130 = ["error"]                                           # gate-beside-direct-branch RULED "error"; "" = the
                                                             # withdrawn printed reading (READINGS1130's control)
GHLOG1130, RFLOG1130 = [], []


def prog(expr, binds=(), **opts):                            # noqa: F811
    if not X1130[0]:
        BRANCH114[0] = ""                                    # noqa: F821
        return _PROG1130(expr, binds, **opts)
    binds = list(binds)
    BRANCH114[0] = "" if s1130("s4") else BR1130[0]          # noqa: F821
    try:
        gh = []
        expr, d_ = grouphole1130(expr)
        gh += d_
        nb = []
        for b in binds:
            if ":=" in b:
                h, body = b.split(":=", 1)
                body, d_ = grouphole1130(body)
                gh += d_
                b = h + ":=" + body
            nb.append(b)
        binds = nb
        if gh:
            GHLOG1130.append((expr, gh))
        e2 = reftwice1130(expr, binds)
        if e2 != expr:
            RFLOG1130.append((expr, e2))
        try:
            return _PROG1130(e2, binds, **opts)
        except CompileError as e:                            # noqa: F821
            m = str(e).replace("gate-beside-direct-branch's other reading", "gate-beside-direct-branch")
            raise CompileError(_say1130(m, gh))              # noqa: F821
    finally:
        BRANCH114[0] = ""                                    # noqa: F821


# ================================================================== the census: every printed program, predfix114 against this
def _fallback1130(err):
    return (err or "").startswith(("FALLBACK114", "CRASH"))


BIND129 = re.compile(r"([\w.]+(?:\((?:[^()`]|\([^()`]*\))*\))?) := `([^`]*)`")   # noqa: F811  a reference head's
#                                    one nested parenthesis (`before2100((=year))`) is read too: printed129's own
#                                    pattern skipped the reference lines, whose only read is in such a body


def nolines1130(docs, progs):
    """the three-mode and compile-error lines on which printed129 found no program: (file, line, text)."""
    have = set((p[0], p[1]) for p in progs)
    out = []
    for f in DOCF:                                           # noqa: F821
        for ln, line in enumerate(docs[f].split("\n"), 1):
            if ("WHOLE " in line and " / FIND-ALL " in line) or "modes: a compile error (`" in line:
                if (f, ln) not in have:
                    out.append((f, ln, line.strip()[:110]))
    return out


def census1130(docs):
    """(rows, unparsed, total, sweep moves): every program printed on a three-mode or compile-error line of the six
    documents (printed129's reader), run under predfix114 (X1130 off) and under this model; a legality move is a row;
    a three-mode line whose run answers move (sw11 status under each) is a sweep move. 'unparsed' = the programs the
    evidence reader cannot read (the in-force engine's FALLBACK114, or a crash) under either."""
    progs = printed129(docs)                                 # noqa: F821
    rows, unparsed = [], []
    for f, ln, kind, e, binds, fld in progs:
        X1130[0] = False
        FALLLOG114.clear()                                   # noqa: F821
        try:
            o = run11(e, binds)                              # noqa: F821
        finally:
            X1130[0] = True
        ofb = bool(FALLLOG114) or _fallback1130(o[1])        # noqa: F821
        FALLLOG114.clear()                                   # noqa: F821
        n = run11(e, binds)                                  # noqa: F821
        nfb = bool(FALLLOG114) or _fallback1130(n[1])        # noqa: F821
        if ofb or nfb:
            unparsed.append((f, ln, fld, kind, e, (o[1] or n[1] or "a legal fallback answer")[:110]))
        ov = "legal" if o[0] is not None else "error"
        nv = "legal" if n[0] is not None else "error"
        if ov != nv:
            rows.append(("%s to %s" % (ov, nv), f, ln, fld, kind, e, binds, o[1] or "", n[1] or ""))
    X1130[0] = False
    try:
        so = sw11(docs)                                      # noqa: F821
    finally:
        X1130[0] = True
    sn = sw11(docs)                                          # noqa: F821
    smoves = []
    for k, vs in sn.items():
        for (f, ln, st, got, pr), (f0, ln0, st0, got0, pr0) in zip(vs, so.get(k, [])):
            if st != st0 or got != got0:
                smoves.append((f, ln, k[0], st0, st, got0[:120], got[:120]))
    return progs, rows, unparsed, smoves


# ==== CHECKS1130 (a probe loads the model up to this line)
# the sweep and error-line readers (predfold1128's, verbatim), needed by the census and the sweeps
_sw_a = _src128.index('exec(compile(_src11[_src11.index("def sw11(docs):")')   # noqa: F821
_sw_b = _src128.index("OLD128 = {f_: _git8(")             # noqa: F821
exec(compile(_src128[_sw_a:_sw_b], P128, "exec"), globals())     # noqa: S102,F821
RESULTS.clear()                                              # noqa: F821

if CENSUS1130:
    _docs = {f_: _git8("docs/design/predicates/" + f_, START1130) for f_ in DOCF}   # noqa: F821
    progs_, rows_, unp_, smv_ = census1130(_docs)
    nol_ = nolines1130(_docs, progs_)
    nb_ = sum(1 for p_ in progs_ if p_[5] == "base")
    by_ = {}
    for r_ in rows_:
        by_.setdefault((r_[0], r_[3] == "base"), []).append(r_)
    print("predfold1130 census at %s: %d printed programs on three-mode and compile-error lines of the six documents "
          "(%d in base files); the evidence reader could not parse %d of them (%d in base files: the in-force engine's "
          "FALLBACK114 or a crash, under either engine). Programs whose legality moves (predfix114 -> predfold1130): "
          "%s; three-mode lines whose run answers move: %d" % (
              START1130, len(progs_), nb_, len(unp_), sum(1 for u_ in unp_ if u_[2] == "base"),
              ", ".join("%s%s %d" % (k_[0], " (base)" if k_[1] else " (details)", len(v_))
                        for k_, v_ in sorted(by_.items())) or "none", len(smv_)))
    print("and %d three-mode or compile-error lines on which the reader found no program with a read (listed last)" % (
        len(nol_)))
    for k_ in sorted(by_, key=lambda k: (not k[1], k[0])):
        print("\n== %s, %s (%d)" % (k_[0], "base files" if k_[1] else "details files", len(by_[k_])))
        for cls, f, ln, fld, kind, e, binds, oe, ne in by_[k_]:
            print("%s:%d [%s%s] `%s`   %s" % (f, ln, kind, "" if fld == "base" else ", field " + fld, e, "; ".join(binds)))
            print("      predfix114: %s" % ("legal" if not oe else "refused: " + oe[:220]))
            print("      predfold1130: %s" % ("legal" if not ne else "refused: " + ne[:220]))
    print("\n== three-mode lines whose run answers or status move (%d)" % len(smv_))
    for x_ in smv_:
        print("%s:%d `%s`: %s -> %s\n      was: %s\n      now: %s" % x_)
    print("\n== not parsed by the evidence reader (%d)" % len(unp_))
    for f, ln, fld, kind, e, why in unp_:
        print("%s:%d [%s, %s] `%s`: %s" % (f, ln, fld, kind, e[:120], why))
    print("\n== lines with no program read (%d)" % len(nol_))
    for x_ in nol_:
        print("%s:%d %s" % x_)
    sys.exit(0)
