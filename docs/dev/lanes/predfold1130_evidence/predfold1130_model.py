#!/usr/bin/env python3
"""predfold1130_model.py: lane predfold1130's evidence, the successor of predfix114_model.py.

The fold of four owner rulings of 2026-11-28 (record docs/design/plan_row_bodies/COND-FAMILY.md, from
"2026-11-28 OWNER RULING — group-over-hole" to the end): group-over-hole, gate-beside-direct-branch,
reference-placed-twice, argument-level-names, and (rulings R-1, R-2) caller-reads-placed-part and last-placement-warning (a warning, off by default; no answer moves). DESIGN evidence only: nothing here rules; no check under `make` reads it.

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
  PLACED1130 caller-reads-placed-part (RULED "agree with lean and three statements", the lane's rulings R-1): the
            caller's name of an argument follows it to its placement; a caller read through it when the body never
            places the parameter, or places only a part by a path, is refused (statements 1 and 2), the second naming
            the labelled spelling `[y = date.year]`, `Y.y`.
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
    binds = [re.sub(r"__ref__(\w+)", lambda m: "(%s)" % ", ".join("=" + x for x in m.group(1).split("__")), b_)
             for b_ in binds]                                # the sweep's reference encoding read back (REF128)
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


# ================================================================== PLACED1130 (caller-reads-placed-part, R-1)
PLLOG1130 = []


def placed1130(expr, binds):
    """caller-reads-placed-part (RULED "agree with lean and three statements"): the caller's name of an argument (the
    bare name sent, or the label written on the whole argument) follows the argument to its placement in the body.
    A body that never places the parameter bare: a caller read through that name is a compile error; one that places
    only a PART of it by a path (`date.year`): the same error for now, naming the labelled spelling. Returns the
    refusal text, or None. Read from the text: a parameter placed bare is its name not followed by `.` or `(`."""
    if s1130("s14"):
        return None
    defs = _defs128(binds)                                   # noqa: F821
    for n, (head, body, _) in defs.items():
        if not head:
            continue
        ps = _params128(head)                                # noqa: F821
        for a_, b_, args in _calls128(expr, n):              # noqa: F821
            for (pn, pl), arg in zip(ps, args):
                if pl is not None or not pn:
                    continue
                arg = arg.strip()
                m_ = re.fullmatch(r"\[\s*([A-Za-z_]\w*)\s*=\s*([A-Za-z_]\w*)\s*\]", arg)
                cn = m_.group(1) if m_ else (arg if re.fullmatch(r"[A-Za-z_]\w*", arg) else None)
                if not cn:
                    continue
                rest = expr[:a_] + expr[b_:]
                if re.search(r"(?<![\w.$])%s(?![\w.(:])" % re.escape(cn), rest.replace("(%s:" % cn, "")):
                    continue                                 # the caller places that name itself: not this rule
                rd = re.search(r"\((%s(?:\.[A-Za-z_]\w*)*)\s*:" % re.escape(cn), rest)
                if not rd:
                    continue
                bare = re.search(r"(?<![\w.$])%s(?![\w.(])" % re.escape(pn), body)
                if bare:
                    continue
                part = re.search(r"(?<![\w.$])(%s(?:\.[A-Za-z_]\w*)+)" % re.escape(pn), body)
                if part:
                    return ("`%s`: %s's body places only a part of its argument (`%s`), not the argument, so `%s` "
                            "follows it nowhere (caller-reads-placed-part 2, for now): label the part to read it, "
                            "`[y = %s]` read as `%s.y`" % (rd.group(1), n, part.group(1), cn, part.group(1), n))
                return ("`%s`: %s never places its argument `%s`, so `%s` follows it nowhere: a read of it or its "
                        "labels is a compile error (caller-reads-placed-part 1)" % (rd.group(1), n, pn, cn))
    return None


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
        pm = placed1130(e2, binds)
        if pm:
            PLLOG1130.append((expr, pm))
            raise CompileError(pm)                           # noqa: F821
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


# ================================================================== the checks
REC1130 = "d95e8dc83"                                        # the record's last entry this lane applies (R-2's cherry-pick), PINNED
RECT1130 = _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC1130)   # noqa: F821
RECN1130 = re.sub(r"\s+", " ", RECT1130)
_i1130 = RECT1130.index("### 2026-11-28 OWNER RULING — group-over-hole")


def unit1130(name, what):
    print("== %s: %s" % (name, what))


AH = "A := /(?<h>\\d)/"
G = "A := [g = /\\d/]"
BP = "B(rx) := /${[p = rx]}xx/"
YC = 'Y := [c = B([a = A])] SEQ "!"'
PD = "P := /(?<d>\\d)/"
ISO = 'isodate := [year = /\\d{4}/] SEQ "-" SEQ [month = /\\d\\d/] SEQ "-" SEQ [day = /\\d\\d/]'
BF = "before2100((=year)) := (year: < 2100)"
T3 = [("3xx", "HOLDS"), ("7xx", "FAILS")]
T3b = [("3xx!", "HOLDS"), ("7xx!", "FAILS")]
T1 = [("3", "HOLDS"), ("7", "FAILS")]
TX1 = [("3x", "HOLDS"), ("7x", "FAILS")]
# RULE1130: verdicts and texts typed by hand from the RULED WORDS of the four entries (the asked statements, the
# table, the record's pasted answers), never from the walker or the documents: (ruling and line, program, binds,
# "legal"/"error", [(text, HOLDS/FAILS)], a phrase the refusal must carry).
RULE1130 = [
    ("group-over-hole: g.h legal", "/(?<g>${A})x/ & (g.h: <5)", [AH], "legal", TX1, ""),
    ("group-over-hole: g.A.h an error naming g.h", "/(?<g>${A})x/ & (g.A.h: <5)", [AH], "error", [], "`g.h`"),
    ("group-over-hole: A.h an error naming g.h", "/(?<g>${A})x/ & (A.h: <5)", [AH], "error", [], "`g.h`"),
    ("gate-beside-direct-branch: n.d an error naming n.P.d", "[n = (P | /a(?<d>\\d)/)] & (n.d: < 5)", [PD], "error", [],
     "`n.P.d`"),
    ("gate-beside-direct-branch: the writer's spelling as asked", "[n = ([(=) = P] | /a(?<d>\\d)/)] & (n.d: < 5)", [PD],
     "legal", [("3", "HOLDS"), ("7", "FAILS"), ("a3", "HOLDS"), ("a7", "FAILS")], ""),
    ("reference-placed-twice: the last placement, the record's run", 'isodate SEQ " " SEQ isodate & before2100(isodate)',
     [ISO, BF], "legal", [("2200-01-01 1999-01-01", "HOLDS"), ("1999-01-01 2200-01-01", "FAILS")], ""),
    ("argument-level-names row 1: [a = A], a.h", "[a = A] & (a.h: <5)", [AH], "legal", T1, ""),
    ("argument-level-names row 2: B(A), B.p.h", "B(A) & (B.p.h: <5)", [AH, BP], "legal", T3, ""),
    ("argument-level-names row 2: B(A), the caller's A.h", "B(A) & (A.h: <5)", [AH, BP], "legal", T3, ""),
    ("argument-level-names row 3: B([a = A]), B.p.h", "B([a = A]) & (B.p.h: <5)", [AH, BP], "legal", T3, ""),
    ("argument-level-names row 3: B([a = A]), the caller's a.h", "B([a = A]) & (a.h: <5)", [AH, BP], "legal", T3, ""),
    ("argument-level-names: B.p.a.h an error (no a there)", "B([a = A]) & (B.p.a.h: <5)", [AH, BP], "error", [], "`a`"),
    ("argument-level-names row 4: X := [a = A], [p = X], p.a.h", "[p = X] & (p.a.h: <5)", [AH, "X := [a = A]"], "legal", T1,
     ""),
    ("argument-level-names: B(X) sends two levels, the body reads p.a.h", "B(X)",
     [AH, "X := [a = A]", "B(rx) := /${[p = rx]}xx/ & (p.a.h: <5)"], "legal", T3, ""),
    ("argument-level-names: the body's rx.g in B([a = A]) is legal (r114 F14)", "B([a = A])",
     [G, "B(rx) := rx & (rx.g: < 5)"], "legal", T1, ""),
    ("argument-level-names: Y.c.p.a.h an error", "Y & (Y.c.p.a.h: <5)", [AH, BP, YC], "error", [], "`a`"),
    ("argument-level-names: Y.c.p.h the full path", "Y & (Y.c.p.h: <5)", [AH, BP, YC], "legal", T3b, ""),
    ("caller-reads-placed-part 2: the part placed, the caller's read an error naming the labelled spelling",
     "Y(isodate) & (isodate.year: < 2100)", ['Y(date) := date.year SEQ "!"', ISO], "error", [], "`[y = date.year]`"),
    ("caller-reads-placed-part 2: through a label on the whole argument, the same", "Y([d = isodate]) & (d.year: < 2100)",
     ['Y(date) := date.year SEQ "!"', ISO], "error", [], "`Y.y`"),
    ("caller-reads-placed-part 2: the labelled spelling, the lean's", "Y(isodate) & (Y.y: < 2100)",
     ['Y(date) := [y = date.year] SEQ "!"', ISO], "legal", [("2024!", "HOLDS"), ("2150!", "FAILS")], ""),
    ("caller-reads-placed-part 1: never placed, the caller's read an error", "Y(isodate) & (isodate.year: < 2100)",
     ["Y(date) := /x/", ISO], "error", [], "caller-reads-placed-part 1"),
    ("caller-reads-placed-part 1: never placed, through a label on the argument", "Y([d = isodate]) & (d.year: < 2100)",
     ["Y(date) := /x/", ISO], "error", [], "caller-reads-placed-part 1"),
    ("last-placement-warning: no answer changes, the asked example's told run", 'A SEQ "-" SEQ A & (A.h: < 5)', [AH],
     "legal", [("7-3", "HOLDS"), ("3-7", "FAILS")], ""),
    ("caller-reads-placed-part: placed, the caller's name follows it (labels are to placements)",
     "Y(isodate) & (isodate.year: < 2100)", ['Y(date) := date SEQ "!"', ISO], "legal",
     [("1999-01-01!", "HOLDS"), ("2200-01-01!", "FAILS")], ""),
]
# predfix114's RULE114 rows, re-run: those the rulings moved carry their new verdict (typed from the ruled words)
_r114 = _src114[_src114.index("RULE114 = ["):_src114.index("# the rulings of the seven that the correction did not move")]
_g114 = {"AH": AH, "G": G, "BP": BP, "YC": YC, "PX": "P := /(?<d>\\d)xx/", "XN": 'X := [n = [m = A]] SEQ "!"',
         "RS": "Rs(l:, v) := /${[l = [p = v]]}xx/", "B1B": "B1(rx) := /${[(=) = [p = rx]]}xx/",
         "BAB": "Ba(rx) := /${[a = [(=) = [p = rx]]]}xx/", "B3B": "B3(rx) := /${[p = [(=) = rx]]}xx/",
         "LOOP": "[n = rx.repeat([a = /(?<d>\\d)/] | [b = /x(?<d>\\d)/], min = 1, max = _)]", "T3": T3, "T3b": T3b}
exec(_r114, _g114)                                           # noqa: S102
MOVED_RULE1130 = {                                           # RULE114 row -> its verdict under argument-level-names
    "correction: Y.c.p.a.h the full path": ("error", []),
    "correction: Y.c.p.h skips the sender's a": ("legal", T3b),
    "correction: B.p.a.h, two steps": ("error", []),
}
for nm_, e_, b_, want, tx_ in _g114["RULE114"]:
    if nm_ in MOVED_RULE1130:
        want, tx_ = MOVED_RULE1130[nm_]
    RULE1130.append(("(RULE114) " + nm_, e_, b_, want, tx_, ""))
unit1130("RULE1130", "the four rulings on %d programs (the asked statements, the table's rows, the record's pasted "
         "runs), plus predfix114's RULE114 rows with the three the rulings moved re-typed, each verdict typed from the "
         "ruled words" % len(RULE1130))
if s1130("s5"):
    RULE1130[0] = RULE1130[0][:3] + ("error",) + RULE1130[0][4:]
rl_bad = []
for nm_, e_, b_, want, tx_, ph_ in RULE1130:
    Pg, err = run11(e_, b_)                                  # noqa: F821
    got = "legal" if Pg is not None else "error"
    bad_tx = [(t_, w_) for t_, w_ in tx_ if Pg is not None and ("HOLDS" if Pg.whole(t_) else "FAILS") != w_]
    if got != want or bad_tx or (err or "").startswith("CRASH") or (ph_ and ph_ not in (err or "")):
        rl_bad.append((nm_, want, got, bad_tx, (err or "")[:120]))
for x_ in rl_bad:
    print("   NOT AS RULED %s: want %s, got %s %s %s" % x_)
check("RULE1130", not rl_bad, "%d programs; not as ruled: %s" % (len(RULE1130), [x_[0] for x_ in rl_bad] or "none"))   # noqa: F821

unit1130("CENSUS1130", "every printed program of the six documents AT %s (before any edit), predfix114 against this "
         "model: each legality move is DECLARED (MOVES1130, a ruling each), each declared move seen; the reads the "
         "reader cannot parse counted" % START1130)
MOVES1130 = {   # program -> (move, the ruling that moves it)
    "/(?<g>${A})x/ & (g.h: <5)": ("error to legal", "group-over-hole"),
    "/(?<g>${A})x/ & (g.A.h: <5)": ("legal to error", "group-over-hole"),
    "/(?<g>${A})x/ & (A.h: <5)": ("legal to error", "group-over-hole"),
    "[n = (P | /a(?<d>\\d)/)] & (n.d: <5)": ("legal to error", "gate-beside-direct-branch"),
    'isodate SEQ " " SEQ isodate & before2100(isodate)': ("error to legal", "reference-placed-twice"),
    "B([a = A]) & (B.p.h: <5)": ("error to legal", "argument-level-names"),
    "Y & (Y.c.p.h: <5)": ("error to legal", "argument-level-names"),
    "X & (X.y.c.p.a.h: <5)": ("legal to error", "argument-level-names"),
    "B([a = A]) & (B.p.a.h: <5)": ("legal to error", "argument-level-names"),
    "Y & (Y.c.p.a.h: <5)": ("legal to error", "argument-level-names"),
    "[k = [c = B([a = A])]] & (c.p.a.h: <5)": ("legal to error", "argument-level-names"),
    "identity([a = A]) & (identity.a.h: <5)": ("legal to error", "argument-level-names"),
    "[pub = B([A = A])] & (pub.p.A.h: <5)": ("legal to error", "argument-level-names"),
}
if s1130("s11"):
    MOVES1130.pop("identity([a = A]) & (identity.a.h: <5)")
_cdocs = {f_: _git8("docs/design/predicates/" + f_, START1130) for f_ in DOCF}   # noqa: F821
cprogs, crows, cunp, csmv = census1130(_cdocs)
cnol = nolines1130(_cdocs, cprogs)
ce_bad, ce_seen = [], set()
for cls, f_, ln_, fld, kind, e_, b_, oe, ne in crows:
    d_ = MOVES1130.get(e_)
    if d_ is None or d_[0] != cls:
        ce_bad.append((f_, ln_, e_, cls, "UNDECLARED" if d_ is None else "DECLARED " + d_[0]))
    else:
        ce_seen.add(e_)
ce_unseen = sorted(set(MOVES1130) - ce_seen)
for x_ in ce_bad:
    print("   UNDECLARED MOVE %s:%d `%s` %s (%s)" % x_)
for x_ in ce_unseen:
    print("   DECLARED, NOT SEEN `%s`" % x_)
check("CENSUS1130", len(cprogs) >= 500 and not ce_bad and not ce_unseen,   # noqa: F821
      "%d printed programs (%d in base files); %d programs the evidence reader cannot parse (FALLBACK114 or a crash); "
      "%d three-mode or compile-error lines with no program read; %d legality moves (base %d, details %d), each "
      "declared; three-mode lines whose answers move %d; undeclared %s; declared and not seen %s" % (
          len(cprogs), sum(1 for p_ in cprogs if p_[5] == "base"), len(cunp), len(cnol), len(crows),
          sum(1 for r_ in crows if r_[3] == "base"), sum(1 for r_ in crows if r_[3] != "base"), len(csmv),
          ce_bad or "none", ce_unseen or "none"))

unit1130("SWEEP1130", "every printed three-mode line RUN under this model; the starting commit %s's lines under the "
         "control (X1130 off: predfix114 as merged) against these, keyed by the program; every key gone or moved "
         "DECLARED (GONE1130 below)" % START1130)
OLD1130 = {f_: _git8("docs/design/predicates/" + f_, START1130) for f_ in DOCF}   # noqa: F821
X1130[0] = False
OLD_T1130 = sw11(OLD1130)                                    # noqa: F821
X1130[0] = True
NOWS1130 = dict(NOWS)                                        # noqa: F821
if s1130("s6"):
    NOWS["core.md"] = NOWS["core.md"].replace("Both branches under one name: WHOLE `3` HOLDS",   # noqa: F821
                                              "Both branches under one name: WHOLE `3` FAILS", 1)
NEW_T1130 = sw11(NOWS)                                       # noqa: F821
NOWS.update(NOWS1130)                                        # noqa: F821
GO_, AL_, RT_ = "group-over-hole", "argument-level-names", "reference-placed-twice"
GONE1130 = {     # program -> why its three-mode line is gone (now a compile-error line)
    "/(?<g>${A})x/ & (g.A.h: <5)": GO_ + ": `g.A.h` names A under the group, an error naming `g.h`",
    "/(?<g>${A})x/ & (A.h: <5)": GO_ + ": `A.h`, the use is named `g`, an error naming `g.h`",
    "[n = (P | /a(?<d>\\d)/)] & (n.d: <5)": "gate-beside-direct-branch: `n.d` an error naming `n.P.d`",
    "X & (X.y.c.p.a.h: <5)": AL_ + ": the caller's `a` adds no level; `X.y.c.p.h` printed",
    "B([a = A]) & (B.p.a.h: <5)": AL_ + ": `B.p.a.h` an error; `B.p.h` printed",
    "Y & (Y.c.p.a.h: <5)": AL_ + ": `Y.c.p.a.h` an error; `Y.c.p.h` printed",
    "[k = [c = B([a = A])]] & (c.p.a.h: <5)": AL_ + ": `c.p.a.h` an error; `c.p.h` printed",
    "identity([a = A]) & (identity.a.h: <5)": AL_ + ": `identity.a.h` an error; `identity.h` printed",
    "[pub = B([A = A])] & (pub.p.A.h: <5)": AL_ + ": `pub.p.A.h` an error; `pub.p.h` printed",
}
MOVED1130 = {}
inh = set((k_, f_, st_) for k_, vs in OLD_T1130.items() for f_, _, st_, _, _ in vs if st_ != "same")
sw_bad, sw_moved, sw_gone, sw_new, sw_inh, cnt, used = [], [], [], [], [], {}, set()
for k_, vs in NEW_T1130.items():
    for f_, ln_, st_, got_, pr_ in vs:
        cnt[st_] = cnt.get(st_, 0) + 1
        if st_ != "same":
            (sw_inh if (k_, f_, st_) in inh else sw_bad).append((f_, ln_, st_, k_[0], got_[:160]))
for k_, vs0 in OLD_T1130.items():
    for f0 in sorted(set(v_[0] for v_ in vs0)):
        vs = [v_ for v_ in vs0 if v_[0] == f0]
        nk = [v_ for v_ in NEW_T1130.get(k_, []) if v_[0] == f0]
        if nk:
            po, pn = sorted(set(v_[4] for v_ in vs)), sorted(set(v_[4] for v_ in nk))
            if po != pn:
                if k_[0] in MOVED1130:
                    used.add(k_[0])
                    print("   MOVED BY A RULING %s `%s`: %s" % (f0, k_[0], MOVED1130[k_[0]]))
                else:
                    sw_moved.append((f0, k_[0], " || ".join(po)[:200], " || ".join(pn)[:200]))
            continue
        if k_[0] in GONE1130:
            used.add(k_[0])
            print("   GONE BY A RULING %s:%d `%s`: %s" % (vs[0][0], vs[0][1], k_[0], GONE1130[k_[0]]))
            continue
        sw_gone.append((vs[0][0], vs[0][1], k_[0], vs[0][2]))
stale = sorted(k_ for k_ in list(GONE1130) + list(MOVED1130) if k_ not in used)
for k_, vs in NEW_T1130.items():
    if k_ not in OLD_T1130:
        sw_new.append((vs[0][0], vs[0][1], k_[0], vs[0][3][:150]))
for x_ in sw_new:
    print("   ADDED %s:%d `%s`: %s" % x_)
for x_ in sw_gone:
    print("   GONE %s:%d %r (was %s)" % x_)
for x_ in sw_moved:
    print("   MOVED %s %r\n      old: %s\n      now: %s" % x_)
for x_ in sw_bad:
    print("   BAD %s:%d %s `%s`: %s" % x_)
for x_ in stale:
    print("   STALE DECLARATION %s" % x_)
check("SWEEP1130", OLD_T1130 and not sw_bad and not sw_moved and not sw_gone and not stale and len(sw_new) >= 10,   # noqa: F821
      "%d printed lines now (%s), %d keys at the starting commit; not same and not inherited %d (inherited %d); "
      "moved %d; gone %d; declared %d; added %d; stale %d" % (
          sum(len(v) for v in NEW_T1130.values()), ", ".join("%s %d" % kv for kv in sorted(cnt.items())),
          len(OLD_T1130), len(sw_bad), len(sw_inh), len(sw_moved), len(sw_gone), len(GONE1130) + len(MOVED1130),
          len(sw_new), len(stale)))

unit1130("ERRSWEEP1130", "every printed compile-error line of the base files refused under this model, no crash; the "
         "lines the rulings wrote carry the phrase their ruling gives (MSG1130); FALLBACK refusals counted")
MSG1130 = {
    "/(?<g>${A})x/ & (g.A.h: <5)": "write `g.h`",
    "/(?<g>${A})x/ & (A.h: <5)": "write `g.h`",
    "[n = (P | /a(?<d>\\d)/)] & (n.d: <5)": "write `n.P.d`",
    "B([a = A]) & (B.p.a.h: <5)": "no label `a` is reached from `B.p`",
    "Y & (Y.c.p.a.h: <5)": "no label `a` is reached from `Y.c.p`",
    "X & (X.y.c.p.a.h: <5)": "no label `a` is reached from `X.y.c.p`",
    "[k = [c = B([a = A])]] & (c.p.a.h: <5)": "no label `a` is reached from `c.p`",
    "identity([a = A]) & (identity.a.h: <5)": "no label `a` is reached from `identity`",
    "[pub = B([A = A])] & (pub.p.A.h: <5)": "no label `A` is reached from `pub.p`",
    "Y(isodate) & (isodate.year: < 2100)": "caller-reads-placed-part",
}
D8.clear()                                                   # noqa: F821
D8.update(NOWS)                                              # noqa: F821
if s1130("s7"):
    D8["core.md"] = D8["core.md"].replace("modes: a compile error (`/(?<g>${A})x/ & (A.h: <5)`",   # noqa: F821
                                          "modes: a compile error (`/(?<g>${A})x/ & (g.h: <5)`", 1)
es_now = [x_ for x_ in err_lines({f_: _enc_ref128(v_) for f_, v_ in D8.items()}) if not x_[0].endswith("_details.md")]   # noqa: F821
D8.clear()                                                   # noqa: F821
D8.update(NOWS)                                              # noqa: F821
es_bad, es_msg, es_fb, seen = [], [], 0, set()
for f_, ln_, e_, b_ in es_now:
    Pg, err = run11(e_, b_)                                  # noqa: F821
    if Pg is not None or (err or "").startswith("CRASH"):
        es_bad.append((f_, ln_, e_, "legal" if Pg is not None else err[:100]))
        continue
    es_fb += err.startswith("FALLBACK114")
    want = MSG1130.get(e_, "")
    if want:
        seen.add(e_)
        if want not in err:
            es_msg.append((f_, ln_, e_, want, err[:140]))
for x_ in es_bad:
    print("   BAD (printed a compile error, runs legal or crashes) %s" % (x_,))
for x_ in es_msg:
    print("   MESSAGE %s:%d `%s` lacks %r: %s" % x_)
unseen = sorted(set(MSG1130) - seen)
check("ERRSWEEP1130", es_now and not es_bad and not es_msg and not unseen,   # noqa: F821
      "%d compile-error lines read, each refused with no crash (FALLBACK114 refusals %d, the in-force engine's, "
      "loud): bad %s; ruled phrase missing %s; message rows with no line %s" % (
          len(es_now), es_fb, es_bad or "none", es_msg or "none", unseen or "none"))

BASES1130 = ("core.md", "library.md", "parked.md")
DETS1130 = ("core_details.md", "library_details.md", "parked_details.md")
JOIN1130 = {f_: re.sub(r"\n  +", " ", NOWS[f_]) for f_ in NOWS}   # noqa: F821
unit1130("QUOTES1130", "every bullet of the base files naming his words or his principle and one of the four rulings: each quoted "
         "span (12 characters or more, split at an elision `...`) a verbatim substring of the record at the PINNED "
         "commit %s, whitespace normalised" % REC1130)
SL1130 = ("last-placement-warning", "caller-reads-placed-part", "group-over-hole", "gate-beside-direct-branch", "reference-placed-twice", "argument-level-names",
          "one rule for a read")
qt_n, qt_bad, qt_b = 0, [], 0
for f_ in BASES1130:
    t_ = JOIN1130[f_]
    if s1130("s8") and f_ == "core.md":
        t_ = t_.replace('"gate-beside-direct-branch: error"', '"gate-beside-direct-branch: an error"', 1)
    for l_ in t_.split("\n"):
        if not l_.startswith("- ") or not re.search(r"(?i)his words|his principle", l_) or not any(s_ in l_ for s_ in SL1130):
            continue
        qt_b += 1
        for seg in l_.split('"')[1::2]:
            for sub in re.split(r" ?\.\.\. ?", seg):
                sub = re.sub(r"\s+", " ", sub).strip()
                if len(sub) < 12 or re.search(r"(?m)^%s(?:, [^:]*)?: " % re.escape(sub), t_):
                    continue
                qt_n += 1
                if sub not in RECN1130:
                    qt_bad.append((f_, sub[:80]))
for x_ in qt_bad:
    print("   NOT IN THE RECORD %s: %s" % x_)
check("QUOTES1130", qt_b >= 6 and qt_n >= 8 and not qt_bad, "%d bullets, %d quoted spans; not in the record: %s" % (   # noqa: F821
    qt_b, qt_n, qt_bad or "none"))

unit1130("STALE1130", "the retired wording, searched over all six documents with continuation lines joined: the "
         "record's own WITHDRAWN quote (taken mechanically from the group-over-hole entry at %s) and the printed "
         "phrases the census found moving (taken from the documents AT %s, never from the edited text); a base hit "
         "is stale; a details hit only in slugs/rejected/readings/history or a marked item" % (REC1130, START1130))
_t1130 = re.sub(r"\s+", " ", RECT1130[_i1130:])
ST1130 = []
for m_ in re.finditer(r"\b(WITHDRAWN|REVISES|REVERSES|IN DOUBT)\b", _t1130):
    seg = _t1130[max(0, m_.start() - 200):m_.start()]
    qs = re.findall(r'"([^"]{12,})"', seg)
    if qs:
        ST1130.append((m_.group(1), qs[-1]))
_old_core = re.sub(r"\n  +", " ", OLD1130["core.md"])
for ph_ in ("write `Y.c.p.a.h`", "write `B.p.a.h`", "write `c.p.a.h`", "write `pub.p.A.h`", "write `X.y.c.p.a.h`",
            "`isodate` is placed twice: label the uses", "the reading printed (gate-beside-direct-branch)",
            "is read as a group over rx text holding A's use"):
    assert ph_ in _old_core, ph_                             # each phrase is printed AT the start commit
    ST1130.append(("printed at %s" % START1130, ph_))
if s1130("s9"):
    NOWS["core.md"] = NOWS["core.md"] + "\n- planted: write `B.p.a.h` here.\n"   # noqa: F821
DETF1130 = ("slugs:", "rulings:", "rejected:", "readings:", "evidence:", "history:")
st_hits, st_ok = [], 0
for k_, p_ in ST1130:
    pn_ = re.sub(r"\s+", " ", p_)
    for f_ in BASES1130 + DETS1130:
        cur = None
        for l_ in re.sub(r"\n  +", " ", NOWS[f_]).split("\n"):   # noqa: F821
            if l_.startswith(DETF1130):
                cur = l_.split(":")[0]
            elif l_.startswith("## "):
                cur = None
            if pn_ not in re.sub(r"\s+", " ", l_):
                continue
            if f_ in BASES1130:
                ok_ = False
            else:
                ok_ = cur in ("slugs", "rejected", "readings", "history") or (cur == "rulings" and l_.startswith("- ["))
            if ok_:
                st_ok += 1
            else:
                st_hits.append((f_, k_, pn_[:50], l_[:90]))
if s1130("s9"):
    NOWS["core.md"] = NOWS["core.md"].rsplit("\n- planted:", 1)[0] + "\n"   # noqa: F821
for x_ in st_hits:
    print("   STALE %s [%s] %r: %s" % x_)
check("STALE1130", len(ST1130) >= 9 and not st_hits, "%d search strings (%d from the record); hits allowed %d; stale %s" % (   # noqa: F821
    len(ST1130), sum(1 for k_, _ in ST1130 if not k_.startswith("printed")), st_ok,
    [x_[:3] for x_ in st_hits] or "none"))

unit1130("TAGS1130", "every piece in the `tags:` line of each record entry this lane folds (from \"group-over-hole\" to "
         "the end, at %s) has a details entry whose rulings field cites that entry's title" % REC1130)
tg_bad, tg_n = [], 0
_dets = "\n".join(NOWS[f_] for f_ in DETS1130)               # noqa: F821
if s1130("s10"):
    _dets = _dets.replace('(record: "2026-11-28 OWNER RULING — gate-beside-direct-branch', '(record: "planted', 1)
_ents = {}
for e_ in re.split(r"\n(?=## )", _dets):
    mm = re.match(r"## (\S+) — ", e_)
    if mm:
        _ents[mm.group(1)] = e_.split("\nrejected:")[0]
_ntit = 0
for ent in re.split(r"\n(?=### )", RECT1130[_i1130:]):
    title = ent.split("\n", 1)[0][4:]
    _ntit += 1
    tm = re.search(r"^tags: (.*)$", ent, re.M)
    for tg in (tm.group(1).split() if tm else []):
        tg_n += 1
        if '(record: "%s")' % title not in _ents.get(tg, ""):
            tg_bad.append((tg, title[:60]))
for x_ in tg_bad:
    print("   NO RULINGS ITEM %s for %s" % x_)
check("TAGS1130", _ntit == 10 and tg_n >= 20 and not tg_bad, "%d entries, %d tagged pieces; missing %s" % (   # noqa: F821
    _ntit, tg_n, tg_bad or "none"))

unit1130("READINGS1130", "each manager's reading the brief names, RUN against a verdict and texts typed from the "
         "reading's words; each reading the rulings retired or leave open, BOTH sides run (the printed one and the "
         "other by its switch or its own spelling)")
ISOT = [("1999-01-01", "HOLDS"), ("2200-01-01", "FAILS")]
READ1130 = [   # (reading, program, binds, verdict, texts, switch or None)
    ("(a) a group holding more than the hole: g.A.h", "/(?<g>a${A})x/ & (g.A.h: <5)", [AH], "legal",
     [("a3x", "HOLDS"), ("a7x", "FAILS")], None),
    ("(a) a group holding more than the hole: g.h", "/(?<g>a${A})x/ & (g.h: <5)", [AH], "error", [], None),
    ("(a) hits' hit, a group exactly around the hole: the walker's verdict on H.hit.g", "WALK:H.hit.g",
     ["H(r) := /\\A(?>(?:(?s:.*?)(?<hit>${[(=) = r]}))*[\\s\\S]*)\\z/"], "legal", [], None),
    ("(b) Y.a.h stays legal", "Y & (Y.a.h: <5)", [AH, BP, YC], "legal", T3b, None),
    ("(b) a label inside a larger argument is structure: rx.a.g", 'B([a = A] SEQ "x")',
     [G, "B(rx) := rx & (rx.a.g: < 5)"], "legal", [("3x", "HOLDS"), ("7x", "FAILS")], None),
    ("(b) a label inside a larger argument: rx.g skips the gate a", 'B([a = A] SEQ "x")',
     [G, "B(rx) := rx & (rx.g: < 5)"], "error", [], None),
    ("(b) M([x = [date = isodate]]): rx.date.year", "M([x = [date = isodate]])",
     [ISO, "M(rx) := rx & (rx.date.year: < 2100)"], "legal", ISOT, None),
    ("(b) M([x = [date = isodate]]): rx.x.date.year, no x there", "M([x = [date = isodate]])",
     [ISO, "M(rx) := rx & (rx.x.date.year: < 2100)"], "error", [], None),
    ("(b) D := [date = isodate], M(D): rx.date.year", "M(D)",
     [ISO, "D := [date = isodate]", "M(rx) := rx & (rx.date.year: < 2100)"], "legal", ISOT, None),
    ("(b) identity([a = A]): identity.h through the list", "identity([a = A]) & (identity.h: <5)",
     [AH, "identity(x) := /${[(=) = x]}/"], "legal", T1, None),
    ("(b) pair([x = A]): the caller's x.d stands", "pair([x = A]) & (x.d: <5)",
     ["A := /(?<d>\\d)/", "pair(p) := /${[(=) = p]},${[(=) = p]}/"], "legal",
     [("7,3", "HOLDS"), ("3,7", "FAILS")], None),
    ("a label over a literal as the whole argument: B.p.d", "B([f = /(?<d>\\d)/]) & (B.p.d: <5)", [BP], "legal", T3, None),
    ("a label over a literal as the whole argument: B.p.f.d", "B([f = /(?<d>\\d)/]) & (B.p.f.d: <5)", [BP], "error", [],
     None),
    ("sent-over-body-label re-derived: x.p.h", "Rs(x:, A) & (x.p.h: <5)", [AH, "Rs(l:, v) := /${[l = [p = v]]}xx/"],
     "legal", T3, None),
    ("sent-over-body-label re-derived: x.h", "Rs(x:, A) & (x.h: <5)", [AH, "Rs(l:, v) := /${[l = [p = v]]}xx/"],
     "error", [], None),
    ("sent-over-body-label, the other reading's spelling (x the caller's name): x.h", "B([x = A]) & (x.h: <5)",
     [AH, BP], "legal", T3, None),
    ("group-over-hole, the retired printed reading (predfix114's engine): g.A.h", "/(?<g>${A})x/ & (g.A.h: <5)", [AH],
     "legal", TX1, "X1130"),
    ("gate-beside-direct-branch, the retired printed reading (BR1130 off): n.d", "[n = (P | /a(?<d>\\d)/)] & (n.d: <5)",
     [PD], "legal", [("3", "HOLDS"), ("a3", "HOLDS"), ("7", "FAILS")], "BR1130"),
    ("reference-placed-twice, the retired reading (predfix114's engine): an error",
     'isodate SEQ " " SEQ isodate & before2100(isodate)', [ISO, BF], "error", [], "X1130"),
    ("argument-level-names, the retired reading (predfix114's engine): B.p.a.h", "B([a = A]) & (B.p.a.h: <5)", [AH, BP],
     "legal", T3, "X1130"),
]
if s1130("s12"):
    READ1130[0] = READ1130[0][:3] + ("error",) + READ1130[0][4:]
rd_bad = []
for nm_, e_, b_, want, tx_, sw in READ1130:
    old_ = None
    if sw == "X1130":
        X1130[0] = False
    elif sw == "BR1130":
        old_, BR1130[0] = BR1130[0], ""
    try:
        if e_.startswith("WALK:"):
            pre_ = Pre129("H(/a(?<g>x)?/)", b_)              # noqa: F821
            try:
                walk129(pre_, e_[5:].split("."))             # noqa: F821
                Pg, err = True, None
            except Refused129 as x_:                         # noqa: F821
                Pg, err = None, str(x_)
        else:
            Pg, err = run11(e_, b_)                          # noqa: F821
    finally:
        X1130[0] = True
        if old_ is not None:
            BR1130[0] = old_
    got = "legal" if Pg is not None else "error"
    line_ = "   %s: %s" % (nm_, got)
    bad_tx = []
    if Pg is not None and Pg is not True:
        ws = [("HOLDS" if Pg.whole(t_) else "FAILS") for t_, _ in tx_]
        bad_tx = [(t_, w_) for (t_, w_), g_ in zip(tx_, ws) if g_ != w_]
        line_ += " " + "; ".join("%s %s" % (t_, g_) for (t_, _), g_ in zip(tx_, ws))
    elif Pg is None:
        line_ += " (%s)" % (err or "")[:110]
    print(line_)
    if got != want or bad_tx or (err or "").startswith("CRASH"):
        rd_bad.append((nm_, want, got, bad_tx))
check("READINGS1130", not rd_bad, "%d readings run; not as stated: %s" % (len(READ1130), rd_bad or "none"))   # noqa: F821

unit1130("SUCCESSOR1130", "every in-force model re-run: predfix114 in full (its SUCCESSOR114 re-runs predfold1129 and "
         "the 23 before it, their outputs dumped beside it); each red DECLARED in predfold1130_succ_decl.tsv by "
         "predfix90's `red_key10` key (the red's own FAIL line, no document line numbers), every list literal in it "
         "read as a set (CANON1130); a traceback never")
P90_1130 = os.path.join(LANES1130, "predfix90_evidence", "predfix90_model.py")
_src90_1130 = builtins.open(P90_1130, encoding="utf-8").read()
exec(compile(_src90_1130[_src90_1130.index("CRASH10 = re.compile("):_src90_1130.index("succ_bad, succ_n, succ_t, succ_seen = ")],   # noqa: S102
             P90_1130, "exec"), globals())                   # predfix90's red key, verbatim


def _list_end1130(t, i):
    """t[i] is `[`: the index after its matching `]`, quotes (python repr) respected; -1 if none."""
    d, q, j = 0, None, i
    while j < len(t):
        ch = t[j]
        if q:
            if ch == "\\":
                j += 2
                continue
            if ch == q:
                q = None
        elif ch in "'\"":
            q = ch
        elif ch in "[(":
            d += 1
        elif ch in "])":
            d -= 1
            if d == 0:
                return j + 1
        j += 1
    return -1


def canon1130(k):
    """CANON1130: a key with every python list literal in it read as a SET: its items sorted. predfix113's
    SPECLINES113 prints a list built from a set, and `python3 -I` ignores PYTHONHASHSEED, so its order changes
    between runs (the premise run of this lane: one red key changed by the order of two items only)."""
    import ast
    out, i = [], 0
    while True:
        j = k.find("[", i)
        if j < 0:
            break
        e = _list_end1130(k, j)
        if e < 0:
            break
        try:
            v = ast.literal_eval(k[j:e])
        except (ValueError, SyntaxError):
            out.append(k[i:j + 1])
            i = j + 1
            continue
        if isinstance(v, list):
            out.append(k[i:j] + repr(sorted(repr(x) for x in v)))
        else:
            out.append(k[i:e])
        i = e
    out.append(k[i:])
    return "".join(out)


DECLF1130 = os.path.join(HERE1130, "predfold1130_succ_decl.tsv")
SD1130 = {}
if os.path.exists(DECLF1130):
    for l_ in builtins.open(DECLF1130, encoding="utf-8").read().split("\n"):
        if l_ and not l_.startswith("#"):
            m_, r_, cls_, why_, key_ = l_.split("\t", 4)
            SD1130.setdefault(m_, {})[r_] = (cls_, key_, why_)
if s1130("s13") and SD1130:
    _pm = sorted(SD1130)[0]
    _pr = sorted(SD1130[_pm])[0]
    SD1130[_pm][_pr] = (SD1130[_pm][_pr][0], SD1130[_pm][_pr][1] + " planted", SD1130[_pm][_pr][2])
SCR1130 = os.environ.get("PREDFOLD1130_SUCCDIR", "")
RD1130 = os.environ.get("PREDFOLD1130_READDUMP") == "1"
sc_bad, sc_seen, sc_outs, cn_n = [], [], {}, [0]
import ast
if not LIGHT1130 or RD1130:
    SUB1130 = os.path.join(SCR1130, "p114")
    if not SCR1130 or not os.path.isdir(SCR1130):
        sc_bad.append(("PREDFOLD1130_SUCCDIR", SCR1130, "NOT A DIRECTORY"))
    elif not RD1130 and os.listdir(SCR1130):
        sc_bad.append(("PREDFOLD1130_SUCCDIR", SCR1130, "NOT EMPTY (a stale dump is read as a model)"))
    elif not RD1130:
        os.mkdir(SUB1130)
        env = {k: v for k, v in os.environ.items() if not k.startswith(PREFIX1130 + ("PREDFOLD1130_",))}
        env["PREDFIX114_SUCCDIR"] = SUB1130
        o_ = subprocess.run([sys.executable, "-I", "-B", P114], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=13000).stdout
        builtins.open(os.path.join(SCR1130, "predfix114.out"), "w", encoding="utf-8").write(o_)
    for d_ in (SCR1130, SUB1130, os.path.join(SUB1130, "p1129")):
        if d_ and os.path.isdir(d_):
            for f_ in sorted(os.listdir(d_)):
                if f_.endswith(".out"):
                    sc_outs[f_[:-4]] = builtins.open(os.path.join(d_, f_), encoding="utf-8").read()
    for mname, out in sorted(sc_outs.items()):
        lines_ = out.rstrip("\n").split("\n")
        last = lines_[-1]
        mm = re.match(r"%s_model: (\d+) checks, (\d+) failed(?: \(([^)]*)\))?$" % mname, last)
        reds = {}
        if mm and not any(x_.startswith("Traceback") for x_ in lines_):
            for r in [x_.strip() for x_ in (mm.group(3) or "").split(",") if x_.strip()]:
                fl_ = next((l_ for l_ in lines_ if l_.startswith("FAIL %s:" % r) or
                            re.match(r"%s\s+FAIL\b" % re.escape(r), l_)), "")
                c_, k_ = red_key10(r, lines_, fl_)           # noqa: F821
                if s1130("s15") and (mname, r) == ("predfix113", "SPECLINES113"):
                    k_ = k_.replace("['", "['X", 1)          # a real change INSIDE a list item, not an order change
                reds[r] = (c_, canon1130(k_))
                if "[" in k_:                                # CANON1130's own control: the key with its first list
                    j_ = k_.find("[")                        # literal reversed canonicalises to the same text
                    e_ = _list_end1130(k_, j_)
                    try:
                        v_ = ast.literal_eval(k_[j_:e_]) if e_ > 0 else None
                    except (ValueError, SyntaxError):
                        v_ = None
                    if isinstance(v_, list) and len(v_) > 1:
                        cn_n[0] += 1
                        if canon1130(k_[:j_] + repr(v_[::-1]) + k_[e_:]) != canon1130(k_):
                            sc_bad.append((mname, r, "CANON1130 NOT ORDER-BLIND"))
        else:
            reds["TRACEBACK"] = ("TRACEBACK", last)
        decl = SD1130.get(mname, {})
        print("   %-13s last line: %s" % (mname, last[:150]))
        for r, (cls_, key_) in sorted(reds.items()):
            sc_seen.append((mname, r, cls_, key_))
            d_ = decl.get(r)
            if cls_ == "TRACEBACK" or d_ is None or d_[1] != key_:
                sc_bad.append((mname, r, "UNDECLARED" if d_ is None else ("KEY CHANGED" if cls_ != "TRACEBACK" else cls_)))
        for r in sorted(set(decl) - set(reds)):
            sc_bad.append((mname, r, "DECLARED, NOW GREEN"))
    WD1130 = os.environ.get("PREDFOLD1130_WRITEDECL", "")
    if WD1130:
        with builtins.open(WD1130, "w", encoding="utf-8") as fh:
            fh.write("# model\tred\tclass\twhy\tkey (red_key10 under CANON1130: the red's own FAIL line text, no "
                     "document line numbers, list literals sorted)\n")
            for mname, r, cls_, key_ in sc_seen:
                fh.write("%s\t%s\t%s\t%s\t%s\n" % (mname, r, cls_, SD1130.get(mname, {}).get(r, ("", "", "WHY?"))[2], key_))
    for x_ in sc_bad:
        print("   NOT AS DECLARED %s %s: %s" % x_)
    check("SUCCESSOR1130", len(sc_outs) >= 25 and cn_n[0] >= 5 and not sc_bad, "%d models read, %d reds, each against "   # noqa: F821
          "its declared key (%d declared); CANON1130 order-blind on %d keys with a list (each reversed): %s" % (
              len(sc_outs), len(sc_seen), sum(len(v) for v in SD1130.values()), cn_n[0], sc_bad or "all as declared"))
else:
    print("   LIGHT: SUCCESSOR1130 not run")

PLANTS1130 = {"s1": "RULE1130", "s2": "RULE1130", "s3": "RULE1130", "s4": "RULE1130", "s5": "RULE1130",
              "s6": "SWEEP1130", "s7": "ERRSWEEP1130", "s8": "QUOTES1130", "s9": "STALE1130", "s10": "TAGS1130",
              "s11": "CENSUS1130", "s12": "READINGS1130", "s13": "SUCCESSOR1130", "s14": "RULE1130",
              "s15": "SUCCESSOR1130"}
if SAB1130 == "all":
    caught = []
    for q_, tgt in sorted(PLANTS1130.items(), key=lambda kv: int(kv[0][1:])):
        env = dict(os.environ, PREDFOLD1130_SABOTAGE=q_, PREDFOLD1130_LIGHT="1")
        if q_ in ("s13", "s15"):
            env["PREDFOLD1130_READDUMP"] = "1"
        o_ = subprocess.run([sys.executable, "-I", "-B", MY1130], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=3000)
        fl = [l_ for l_ in o_.stdout.split("\n") if l_.startswith("FAIL ")]
        ok_ = o_.returncode != 0 and any(l_.startswith("FAIL %s:" % tgt) for l_ in fl) and "Traceback" not in o_.stdout
        caught.append((q_, tgt, ok_))
        print("   PLANT %s -> %s: %s; FAIL lines: %s" % (q_, tgt, "CAUGHT" if ok_ else "NOT CAUGHT",
                                                       [l_[:90] for l_ in fl]))
    check("PLANTS1130", all(c_[2] for c_ in caught), "%d plants, caught %d" % (len(caught), sum(c_[2] for c_ in caught)))   # noqa: F821

failed1130 = [n_ for n_, ok_ in RESULTS if not ok_]          # noqa: F821
print("predfold1130_model: %d checks, %d failed%s" % (len(RESULTS), len(failed1130),   # noqa: F821
                                                    (" (%s)" % ", ".join(failed1130)) if failed1130 else ""))
sys.exit(1 if failed1130 else 0)
