#!/usr/bin/env python3
"""tests/memfn/rows_check.py — [MEMFN-ROWCON] N4's checks on the kit's ROWS
(docs/design/memfn/row_contracts.md rev 4.1 §4). Run by run_rows.sh
(`make test-memfn-rows`); prints `checks passed:` / `checks failed:`.

    rows_check.py --root TREE --cc CC --tmp DIR

WHAT IT CONTROLS, AND AGAINST WHAT (each control shares no source with its
subject):

  A. THE ROW SET. tests/memfn/rows.tsv (hand-written) against the kit's
     actual rows, which this script derives by BUILDING the kit with
     -DMF_TRACE (every .c under memfn/src, found by `find`, short list
     fatal) and running C5's fixture driver: the trace prints every row of
     every selection table at exit (`MFTRACE REACH table=T row=R`, walked
     off compose.c's `arms[]`, runcmp.c's rows and, since R4e'.0,
     ofsskip.c's `fn_rows[]`). A row in either and not
     the other is red, as is a duplicate, a REACH_DROPPED count, or fewer
     than ROWS_FLOOR rows (a literal in run_rows.sh). The runcmp rows are
     also held to the two caller-visible statements of them, which share no
     source with the manifest: `pcrec --list-axes`'s `run-overlap` rows and
     docs/spec/tuning.md §2.38's row table.
  B. THE REASONS. Every row's reach is from the closed set (pcrec,
     total-fallback, pending-site:<trigger>, contract-reach:<G2 family>,
     instrument:<unit> (an UNPICKED measuring instrument, D197: no pcrec
     site will reach it, only the test-only lever and its fixtures),
     the family read from memfn/tests/run_g2.sh's FAM_FLOORS; `pcrec:trace-only`
     is `pcrec` for a row whose text equals its fallback's, so only the trace
     observes it, span_pick 1e review F12); a `pcrec`
     row's witness is a pcrec compile and every other row's a fixture.
     Whether a `pcrec` row IS reached, and a closed-reason row is NOT, over
     the whole corpus is the census's (n2_report.py --floors): this check
     sees one witness, the census the population.
  C. THE SIGNATURES. For each row: its witness's artifact CONTAINS the
     signature and the trace CHOSE the row there; its control's artifact
     (a deny, another flag or another witness) does NOT contain it and the
     trace did NOT choose the row. The text (the artifact) and the selection
     (the kit's own trace) are two observations; the check requires they
     agree. Then every signature is held to EVERY artifact and fixture this
     run produced: wherever a signature appears, its row was chosen there
     (the sibling exclusion). Every pcrec compile is made twice, by the
     traced pcrec and by build/pcrec, and the artifacts must be identical
     byte for byte: the trace build moves nothing, and the text checked is
     the shipped compiler's.
  D. THE FLOOR FILE. tests/memfn/row_floors.tsv names exactly rows.tsv's
     rows; a pcrec floor is a positive integer or PLACEHOLDER, a non-pcrec
     row's is `-`; a g2 floor is a positive integer or PLACEHOLDER.
     PLACEHOLDER cells are counted and printed as UNREACHED (the manager's
     census pins them), never as a pass.

  E. THE ADVANCE HOOK CLASSES (R4h prep, G3). The kit's lexical class of
     each ADVANCE hook text (`more` CONJ, `peek` POSTFIX, `step` EXPR_STMT,
     else OTHER) against CLASS_EXPECT below, a table written HERE (not
     derived from fields.def or gate.c): each of arm_fixtures' `adv-cls-*`
     gate cases runs ALONE (`--gate --gate-only CASE`) under the traced kit,
     and its `MFTRACE REACH ... row=generic field=F class=C` lines are its
     hooks' classes as the gate read them. The two counter cases hold the
     caller-owned counter's CONDITIONAL use (MF_SITE_ABI 5): `count` is a
     used field of the caller-owned site and not of the kit-owned one. K35:
     at least CLASS_CASE_FLOOR cases (a literal in run_rows.sh), each narrow
     class expected at least twice and OTHER at least twice per field.

  THE FINDER TABLE (R17-b' B1, lane fdb1; table `fd`, memfn/src/finder.c):
     a `fd` row's decision is read from the traced compile's records: a FIND
     row's `MFTRACE FDROUTE` (row and arm; its pick renders the text its
     pre-table arm did, so the artifact cannot tell it apart) and a PRES
     row's `MFTRACE FD ... slot=PRES`; the trace must show the row chosen
     there (its END record). B4' (lane b4p) retired the trace-only shadow, so
     no unrouted decision is recorded. A `fd` row no site can reach (it reads
     E, H, a W64 pick or a fast terminal) has witness kind `-` and prints
     UNREACHED with its step, never a pass.

  THE ASK (lane b3breach, the kit manager's ruling): a row DECIDED AT THE
     ASK is reached when asked, and its rows.tsv signature carries ` phase=ask`
     (the `MFTRACE FD` record's mark; P2 today). The kit counts those
     selections in the REACH line's `asked=N`, never in `chosen`. Two
     controls, each sharing no source with the counter it controls:
     (1) such a row's witness is ASKED (asked >= 1) and its control is not;
     (2) in EVERY traced process this run makes, each `fd` row's `asked`
     EQUALS the number of `MFTRACE FD ... phase=ask` records naming it
     (`row=` split on `+`, so P4 counts from `P3+P4`): the records are
     printed at the ask's own decision point (finder.c `fd_pres`), the
     counter in gate.c, so a count no ask stands behind is red. A floor:
     at least one process with a nonzero `asked`.
     And the census JUDGE (n2_report.py's floors_verdict) is planted here
     against the real rows.tsv/row_floors.tsv: an ask-decided row with
     asked 0 must read UNREACHED (even with `chosen` > 0), a row whose
     `asked` no ask record stands behind must read ASK MISMATCH, and the
     consistent aggregate must read neither.

  THE ROW MAP (M; span_pick 1e, lane sp1e): tests/memfn/row_map.tsv
     declares each row that MOVED between tables (window.c's `wfD`/D-hors to
     `fd`/D-hors; `wfD`/D-one dissolved), parsed by row_map.py, which
     reach_equal.py shares. Its old (table, row) must be no row of the derived
     set nor of rows.tsv, its target a row of both, and no traced compile of
     this run may name a mapped-away table in any record (at least one traced
     compile read). The map's lines are held to a literal pin (run_rows.sh
     ROW_MAP_PIN), so a deleted and an invented line are both red here;
     reach_equal.py --map is the map's other reader (REACH equality through
     it, and the map held to BASE's own trace).

  THE RENDERER ROWS (R; span_pick 1e review F4, re-keyed at plan_frame.md
     3.0a): the text of a FIND site is keyed by (frame row, method row,
     renderer row), and `MFTRACE FDROUTE` prints all three (`frame=`, `row=`,
     and `ren=` the renderer row: E-find's search or fused row, the E-stmt
     row's arm for the composer). tests/memfn/renderer_rows.tsv declares the
     triples: every triple any traced compile of the run prints is a declared
     one (a one-line plant that changes which renderer renders a pick prints
     an undeclared triple), and a declared triple with a witness is printed
     by it (without one: UNREACHED). A witness compile REFUSED with a T-FIND
     row's routed pick or Table S's refusal named is red with its own message
     (the refusal invariant, plan_frame.md §5 row R; it reads build/pcrec's
     stderr, and the composer's ask path names no kit reason, so a refusal
     there reads "does not compile"). Rows B and C are SILENT MOVES (review
     2026-11-09 r1 s30a F8): the TRIPLE SET is their detector (§P).

  THE SUPPORT PIN (S; plan_frame.md 3.0a §2.5.2): tests/memfn/stream_support.tsv
     against `arm_fixtures --streams` (window.c's support table): every row and
     cell equal, each search ONE line on each side (a duplicate is red wherever
     it stands), and a RULING row's quoted sentence present in the WORKING-TREE
     ledger file the row names, one of LEDGERS (the kit's ledger, the decision
     log: never the pin itself or another table; read as a file; a sha is a
     record, never looked up; a D-number narrows the read to that entry). Its
     source names the decision record and whose words the line is: the LIBC
     rows' line is the kit's, which D190 files (`RULING (D190, kit-stated
     line)`), so the expectation is a ruled line, not the table read twice,
     but it shares an author with the table (review 2026-11-09 r1 s30a F14).

  THE PLANTS (P; review 2026-11-09 r1 s30a F9): plan_frame.md §5 rows B
     (S2983: an (E-stmt, PAIR) search row with no arm), C (S2984: the
     renderability gate removed from fd_holds) and M (S2988: LIBC admits
     MASK), whose only detectors are §R's triples and §S, planted HERE (no
     mech arm runs this script): the planted kit source recompiled, relinked,
     and its detector run, which must go red; each witness's class printed.

WHAT IT DOES NOT SEE: whether the floors hold (the full census does, in a
slot: n2_report.py --floors); G2's per-row reach (G2 prints form ids, not
rows); a row whose witness stops being chosen in the corpus but stays chosen
for its own witness pattern (the census's floor is that control).
"""
import argparse
import collections
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import row_map   # the ONE parser of row_map.tsv (reach_equal.py reads it too)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib"))
import list_files  # noqa: E402  (D209 item 4: the EXACT population pins, tests/lib/populations.tsv)

REASONS = ("pcrec", "pcrec:trace-only", "total-fallback", "pending-site:", "contract-reach:", "instrument:")
PCREC_REASONS = ("pcrec", "pcrec:trace-only")    # a pcrec compile is the witness and a census floor holds the row
ASK_MARK = " phase=ask"     # a signature carrying it: the row is decided at the ask
passed = failed = 0
unreached = []


def ok(msg=None):
    global passed
    passed += 1
    if msg and os.environ.get("VERBOSE"):
        print("ok: " + msg)


def bad(msg):
    global failed
    failed += 1
    print("FAIL: " + msg)


def run(argv, **kw):
    return subprocess.run(argv, capture_output=True, timeout=120, **kw)


def read_tsv(path, ncol):
    rows = []
    with open(path) as f:
        for i, ln in enumerate(f, 1):
            ln = ln.rstrip("\n")
            if not ln or ln.startswith("#"):
                continue
            c = ln.split("\t")
            if len(c) != ncol:
                bad("%s:%d has %d columns, not %d" % (os.path.basename(path), i, len(c), ncol))
                continue
            rows.append(c)
    return rows


def unesc(s):
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", "\\": "\\"}.get(m.group(1), m.group(0)), s)


def trace_chosen(err):
    """(table, row) chosen at define/run phases, from END records."""
    out = set()
    for ln in err.decode("utf-8", "replace").splitlines():
        if not ln.startswith("MFTRACE END "):
            continue
        d = dict(t.partition("=")[::2] for t in ln.split()[2:])
        if d.get("chosen", "-") != "-" and d.get("phase") != "use":
            out.add((d.get("table"), d["chosen"]))
    return out


def reach_rows(err):
    rows, dropped = [], None
    for ln in err.decode("utf-8", "replace").splitlines():
        if ln.startswith("MFTRACE REACH ") and " field=" not in ln:
            d = dict(t.partition("=")[::2] for t in ln.split()[2:])
            rows.append((d.get("table"), d.get("row")))
        elif ln.startswith("MFTRACE REACH_DROPPED "):
            dropped = int(ln.split("n=")[1])
    return rows, dropped


def reach_asked(err):
    """{(table, row): asked} from the REACH lines; a REACH line without the
    column is None (a kit older than b3breach), never a 0."""
    out = {}
    for ln in err.decode("utf-8", "replace").splitlines():
        if ln.startswith("MFTRACE REACH ") and " field=" not in ln:
            d = dict(t.partition("=")[::2] for t in ln.split()[2:])
            a = d.get("asked")
            out[(d.get("table"), d.get("row"))] = int(a) if a is not None and a.isdigit() else None
    return out


def ask_records(err):
    """{("fd", row): n}: the `MFTRACE FD ... phase=ask` records, `row=` split on
    `+` (the order row rides its terminal: `P3+P4`)."""
    out = {}
    for ln in err.decode("utf-8", "replace").splitlines():
        if not ln.startswith("MFTRACE FD ") or " phase=ask" not in ln:
            continue
        d = dict(t.partition("=")[::2] for t in ln.split()[2:])
        for r in d.get("row", "?").split("+"):
            out[("fd", r)] = out.get(("fd", r), 0) + 1
    return out


BUILT = {}     # build()'s traced kit objects and kit-less library (the plants relink them)


def build(root, cc, tmp):
    """The traced kit objects, the traced fixture driver and a traced pcrec
    (build/libpcrec.a with its kit members swapped for traced ones). Returns
    (fx, tpcrec) or exits."""
    srcs = sorted(os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(root, "memfn/src"))
                  for f in fs if f.endswith(".c"))
    if len(srcs) < int(os.environ["KIT_SRC_FLOOR"]):
        bad("memfn/src holds %d .c files, under KIT_SRC_FLOOR %s" % (len(srcs), os.environ["KIT_SRC_FLOOR"]))
        return None, None
    pm = list_files.mismatch("kit_src_c", len(srcs))
    if pm:
        bad("memfn/src walk: " + pm)
        return None, None
    od = os.path.join(tmp, "kit")
    os.makedirs(od, exist_ok=True)
    objs = []
    for s in srcs:
        o = os.path.join(od, os.path.basename(s)[:-2] + ".o")
        r = run([cc, "-std=gnu11", "-O1", "-DMF_TRACE", "-c", "-o", o, s])
        if r.returncode:
            bad("%s does not compile with -DMF_TRACE: %s" % (s, r.stderr.decode()[:300]))
            return None, None
        objs.append(o)
    fx = os.path.join(tmp, "fx_trace")
    r = run([cc, "-std=gnu11", "-O1", "-I" + os.path.join(root, "memfn/include"),
             os.path.join(root, "tests/memfn/arm_fixtures.c")] + objs + ["-o", fx])
    if r.returncode:
        bad("the traced fixture driver does not build: " + r.stderr.decode()[:300])
        return None, None
    lib = os.path.join(root, "build/libpcrec.a")
    lc = os.path.join(tmp, "lib_nokit.a")
    shutil.copy(lib, lc)
    members = run(["ar", "t", lc]).stdout.decode().split()
    for o in objs:
        m = os.path.basename(o)
        if members.count(m) != 1:
            bad("build/libpcrec.a holds %d members named %s (need exactly 1)" % (members.count(m), m))
            return fx, None
    if run(["ar", "d", lc] + [os.path.basename(o) for o in objs]).returncode:
        bad("ar d failed on the library copy")
        return fx, None
    tp = os.path.join(tmp, "pcrec_trace")
    # -DPCREC_HARNESS: a row's `--harness=` lever ([FLAG-DEMOTE]) is a
    # harness spelling, so the traced pcrec is the harness build and its
    # untraced twin is build/pcrec-harness (compile_pattern)
    r = run([cc, "-std=gnu11", "-O1", "-DPCREC_HARNESS", "-I" + os.path.join(root, "lib"),
             "-I" + os.path.join(root, "src"),
             os.path.join(root, "cli/main.c")] + objs + [lc, "-o", tp])
    if r.returncode:
        bad("the traced pcrec does not link: " + r.stderr.decode()[:300])
        return fx, None
    BUILT.update(objs=objs, lib=lc, cc=cc)
    return fx, tp


def fd_records(err):
    """The finder table's trace records: the PRES decisions' `MFTRACE FD` and the
    FIND decisions' `MFTRACE FDROUTE` (row and the arm that rendered it). A `fd`
    row's signature is read from these: a decided row's pick renders the text
    its pre-table arm would (zero movers, §1.6), so the artifact cannot tell it
    apart, and the record is its observation."""
    return "\n".join(ln for ln in err.decode("utf-8", "replace").splitlines()
                     if ln.startswith(("MFTRACE FD ", "MFTRACE FDROUTE ", "MFTRACE PCTX ")))


class Art:
    def __init__(self, label, text, chosen, fdtext="", err=b""):
        self.label, self.text, self.chosen, self.fdtext = label, text, chosen, fdtext
        self.asked, self.askrec = reach_asked(err), ask_records(err)
        # every table a trace record names (section M: a mapped-away table)
        self.tables = set(re.findall(r"^MFTRACE \S+ table=(\S+)", err.decode("utf-8", "replace"), re.M))
        # every (method row, renderer row) a FDROUTE record prints (section R); a
        # record without `ren=` is (row, None)
        self.routes = []
        for ln in err.decode("utf-8", "replace").splitlines():
            if ln.startswith("MFTRACE FDROUTE "):
                d = dict(t.partition("=")[::2] for t in ln.split()[2:])
                self.routes.append((d.get("frame"), d.get("row"), d.get("ren")))


def refusal_named(msg):
    """THE REFUSAL INVARIANT (plan_frame.md §5 row R): the T-FIND row or the
    Table S refusal a compile's refusal text names, or None. (Rows B and C
    are SILENT MOVES, review 2026-11-09 r1 s30a F8: the triple set sees
    them, not this.)"""
    m = re.search(r"the finder row (\S+)'s routed pick|Table S'?s? (?:answers )?ST-many", msg)
    return (m.group(1) or "Table S's ST-many refusal") if m else None


def compile_pattern(root, tp, flags, pat, label):
    # `@ROOT@` in a flag is the checked tree
    flags = [f.replace("@ROOT@", root) for f in flags]
    argv_tail = ["-p", "rx", "--features", "all"] + flags + ["-o", "-", "--pattern", pat]
    rt = run([tp] + argv_tail)
    # the lever rule (tests/lib/lever_bin.sh): a `--harness=` flag runs on
    # build/pcrec-harness, which the shipped build/pcrec refuses
    plain = "build/pcrec-harness" if any(f.startswith("--harness=") for f in flags) else "build/pcrec"
    rp = run([os.path.join(root, plain)] + argv_tail)
    if rt.returncode or rp.returncode or not rp.stdout:
        # build/pcrec's stderr: both binaries come from one tree, so either names it
        msg = rp.stderr.decode("utf-8", "replace")
        named = refusal_named(msg)
        if named:
            bad("%s: REFUSED naming %s: a T-FIND pick its frame does not render (the "
                "renderable set or Table S): %s" % (label, named, msg[:200]))
            return None
        bad("%s: does not compile (traced rc %d, plain rc %d): %s"
            % (label, rt.returncode, rp.returncode, msg[:200]))
        return None
    if rt.stdout != rp.stdout:
        bad("%s: the MF_TRACE pcrec's artifact differs from build/pcrec's" % label)
        return None
    return Art(label, rp.stdout.decode("utf-8", "replace"), trace_chosen(rt.stderr),
               fd_records(rt.stderr), rt.stderr)


def render_fixture(fx, tmp, name, label, shadow=False):
    d = os.path.join(tmp, "fx_" + re.sub(r"\W", "_", name))
    os.makedirs(d, exist_ok=True)
    r = run([fx, d, "--only", name])
    if r.returncode:
        bad("%s: fixture %s does not render (rc %d)" % (label, name, r.returncode))
        return None
    if shadow:
        # a finder row's rendering is its trace record
        text = fd_records(r.stderr)
        return Art(label, text, trace_chosen(r.stderr), text, r.stderr)
    text = ""
    for part in ("def", "use"):
        p = os.path.join(d, "%s.%s" % (name, part))
        if os.path.exists(p):
            text += open(p, encoding="utf-8", errors="replace").read()
    return Art(label, text, trace_chosen(r.stderr), fd_records(r.stderr), r.stderr)


def spec_runcmp_rows(root):
    """docs/spec/tuning.md §2.38's row table: the first column of each
    `| \\`name\\` |` line between the §2.38 heading and the next heading."""
    names, on = [], False
    for ln in open(os.path.join(root, "docs/spec/tuning.md"), encoding="utf-8"):
        if ln.startswith("### "):
            on = ln.startswith("### 2.38 ")
            continue
        m = on and re.match(r"^\| `([a-z]+)` \|", ln)
        if m:
            names.append(m.group(1))
    return names


def axes_runcmp_rows(root):
    r = run([os.path.join(root, "build/pcrec"), "--list-axes"])
    names = []
    for ln in r.stdout.decode().splitlines():
        if ln.startswith("#section"):
            break
        c = ln.split("\t")
        if len(c) > 2 and c[0] == "run-overlap":
            names.append(c[2])
    return names


# The official CPU classes PER SIMD LEVEL, declared once (§R4.9.5's table; D147
# add. 8.1 for q16: Mac P-core readings are verdict-grade, E-core runs refused).
# Check F reads this; a level absent from both tables is a FAIL. Same table as
# simd_accept.tsv's header.
SIMD_LEVEL_CLASSES = {
    "w16": ("zen1", "zen4"),
    "w32": ("zen1", "zen4"),
}
# The q16 level's official class is keyed by (ROW, level), not by level: D147 add. 8.1 grants
# the Mac P-core reading to NEON V's own cells only, so a future vrun/mfind/vany row at q16
# is a FAIL here until its own entry (and its own grant) exists.
SIMD_ROW_LEVEL_CLASSES = {
    ("span-vector-q16", "q16"): ("m1max-p",),
    # the walk's q16 level (R-64 U3, lane r64u3; the kit's rulings R-2, R-3): DECLARED, NOT GRANTED. Whether
    # the Mac P-core may give its official verdict is OPEN, the item `vector-loop-mac-verdict` (D147 add.
    # 8.1, the owner's, through main). This entry is removed or confirmed by that ruling; until then
    # GRANT_OPEN below holds every line of the row at CANDIDATE and check F prints it as OPEN.
    ("walk-vector-q16", "q16"): ("m1max-p",),
}
# (row, level) -> the open item: a class declared so check F can hold the row, never a grant
GRANT_OPEN = {("walk-vector-q16", "q16"): "vector-loop-mac-verdict"}


def grant_open_lifted(acc):
    """[(row, level, item, states)]: each GRANT_OPEN (row, level) with a simd_accept line past CANDIDATE
    (R-2: a declared, not granted class holds every line of its row at CANDIDATE)."""
    out = []
    for (r, l), item in sorted(GRANT_OPEN.items()):
        past = sorted({c[3] for c in acc if c[0] == r and c[1] == l and c[3] != "CANDIDATE"})
        if past:
            out.append((r, l, item, past))
    return out


def official_classes(row, level):
    """The official CPU classes of (row, level), or None when neither table declares them."""
    return SIMD_ROW_LEVEL_CLASSES.get((row, level), SIMD_LEVEL_CLASSES.get(level))


def axes_simd_rows(root):
    """The `simd`-layer rows of --list-axes' memfn section (name, layer)."""
    r = run([os.path.join(root, "build/pcrec"), "--list-axes"])
    rows, inside = [], False
    for ln in r.stdout.decode().splitlines():
        if ln.startswith("#section"):
            inside = ln.split()[1:2] == ["memfn"]
            continue
        c = ln.split("\t")
        if inside and not ln.startswith("#") and len(c) > 3 and c[3] == "simd":
            rows.append(c[0])
    return rows


# E's expectations: case -> {field: class}; a field absent from a case's dict
# must NOT be a used field there (None marks one explicitly). Written by hand
# from memfn.h's class definitions, sharing no code with gate.c.
CLASS_EXPECT = {
    "adv-cls-fwd":    {"more": "CONJ", "peek": "POSTFIX", "step": "EXPR_STMT"},
    "adv-cls-view":   {"more": "CONJ", "peek": "POSTFIX", "step": "EXPR_STMT"},
    "adv-cls-rev":    {"more": "CONJ", "peek": "POSTFIX", "step": "EXPR_STMT"},
    "adv-cls-vm":     {"more": "CONJ", "peek": "POSTFIX", "step": "EXPR_STMT"},
    "adv-cls-edge2":  {"more": "CONJ", "peek": "POSTFIX", "step": "EXPR_STMT"},
    "adv-cls-arrow":  {"more": "CONJ", "peek": "POSTFIX", "step": "EXPR_STMT"},
    "adv-cls-or":     {"more": "OTHER", "peek": "OTHER", "step": "OTHER"},
    "adv-cls-assign": {"more": "OTHER", "peek": "OTHER", "step": "OTHER"},
    "adv-cls-shift":  {"more": "OTHER", "peek": "OTHER", "step": "OTHER"},
    "adv-cls-tern":   {"more": "OTHER", "peek": "OTHER", "step": "OTHER"},
    "adv-cls-call":   {"more": "OTHER", "peek": "OTHER", "step": "OTHER"},
    "adv-cls-comma":  {"more": "OTHER", "peek": "OTHER", "step": "OTHER"},
    "adv-cls-trail":  {"more": "OTHER", "peek": "OTHER", "step": "OTHER"},
    "adv-caller-count": {"more": "CONJ", "count": "OTHER"},
    "adv-kit-count":    {"more": "CONJ", "count": None},
}
NARROW = {"more": "CONJ", "peek": "POSTFIX", "step": "EXPR_STMT"}


def reach_classes(err, row):
    """{field: set(classes)} of `row`'s REACH cells (table arms)."""
    out = {}
    for ln in err.decode("utf-8", "replace").splitlines():
        if not ln.startswith("MFTRACE REACH ") or " field=" not in ln:
            continue
        d = dict(t.partition("=")[::2] for t in ln.split()[2:])
        if d.get("table") == "arms" and d.get("row") == row:
            out.setdefault(d["field"], set()).add(d["class"])
    return out


def g2_families(root):
    txt = open(os.path.join(root, "memfn/tests/run_g2.sh"), encoding="utf-8").read()
    m = re.search(r'^FAM_FLOORS="([^"]*)"', txt, re.M)
    return [f.split(":")[0] for f in m.group(1).split()] if m else None


def judge_plants(root):
    """The census judge (n2_report.py floors_verdict) over a synthetic FULL
    aggregate against the real rows.tsv/row_floors.tsv: consistent, then
    planted (an ask-decided row asked 0; an `asked` with no record)."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.path.join(root, "docs/design/memfn/probes/rowcon"))
    try:
        import n2_report
    finally:
        sys.path.pop(0)
    fpath = os.path.join(root, "tests/memfn/row_floors.tsv")
    mrows = read_tsv(os.path.join(root, "tests/memfn/rows.tsv"), 9)
    at_ask = [(c[0], c[1]) for c in mrows if ASK_MARK in unesc(c[6])]
    if not at_ask:
        bad("rows.tsv names no row decided at the ask (no ` phase=ask` signature): "
            "the ask judge has no population")
        return
    pc = [(c[0], c[1]) for c in mrows if c[2] in PCREC_REASONS]
    meta = {"limit": 0, "explicit patterns": 0, "arms run": 1, "arms in table": 1}

    def agg(asked_of, rec_of, chosen_ask=0):
        g = n2_report.Agg()
        for k in pc:
            if k in at_ask:
                g.reach_chosen[k] = chosen_ask
                g.reach_asked[k] = asked_of(k)
                g.ask_records[k] = rec_of(k)
            else:
                g.reach_chosen[k] = 10 ** 6
        return g

    def verdicts(g):
        lines, summ = n2_report.floors_verdict(g, meta, fpath, False)
        v = {}
        for ln in lines:
            c = [x.strip() for x in ln.strip("|").split("|")]
            if len(c) == 8 and c[0] in ("arms", "runcmp", "fn", "fd"):
                v[(c[0], c[1])] = c[7]
        return v, summ

    v, summ = verdicts(agg(lambda k: 10 ** 6, lambda k: 10 ** 6))
    for k in at_ask:
        if v.get(k, "").startswith(("UNREACHED", "ASK MISMATCH")) or k not in v:
            bad("judge, consistent aggregate: %s/%s reads %r" % (k + (v.get(k),)))
        else:
            ok()
    if " ask_mismatch=0" not in summ:
        bad("judge, consistent aggregate: %r" % summ)
    for k in at_ask:
        # plant 1: never asked (chosen > 0 must not stand in for it)
        v, summ = verdicts(agg(lambda j: 0 if j == k else 10 ** 6,
                               lambda j: 0 if j == k else 10 ** 6, chosen_ask=10 ** 6))
        if v.get(k, "").startswith("UNREACHED") and "asked 0" in v[k]:
            ok()
        else:
            bad("judge plant asked=0: %s/%s reads %r, not UNREACHED" % (k + (v.get(k),)))
        # plant 2: an `asked` count with no ask record behind it
        v, summ = verdicts(agg(lambda j: 10 ** 6, lambda j: 0 if j == k else 10 ** 6))
        if v.get(k, "").startswith("ASK MISMATCH") and " ask_mismatch=0" not in summ:
            ok()
        else:
            bad("judge plant asked-without-record: %s/%s reads %r (%s)" % (k + (v.get(k), summ)))
    print("ask judge: %d row(s) decided at the ask: %s" % (len(at_ask), " ".join("%s/%s" % k for k in at_ask)))


# The ledger files a RULING row may quote (review 2026-11-09 r1 s30a F12): the
# kit's ledger and the decision log, never a pin or a table read twice.
LEDGERS = ("memfn/docs/responses.md", "docs/dev/decisions.md")
# A RULING row's source names its decision record and whose words the
# sentence is (F14: a line the kit wrote is not the owner's text).
RULING_SOURCE = re.compile(r"^RULING \((D[0-9]+), (owner's words|kit-stated line)\)$")


def support_faults(root, pin, kit):
    """§S's verdict: the faults of pin rows `pin` against the kit's printed
    support rows `kit`, and the number of ledgers read. A search is ONE line
    on each side (a duplicate is a fault, wherever it stands)."""
    faults, ledgers = [], {}
    for side, rows in (("stream_support.tsv", pin), ("the kit's support table", kit)):
        names = [c[0] for c in rows]
        for k in sorted(set(names)):
            if names.count(k) > 1:
                faults.append("%s declares search %s %d times" % (side, k, names.count(k)))
    kmap = {c[0]: c[1:4] for c in kit if len(c) == 4}
    pmap = {c[0]: c for c in pin}
    for k in sorted(set(pmap) - set(kmap)):
        faults.append("stream_support.tsv row %s: the kit's support table has no such search" % k)
    for k in sorted(set(kmap) - set(pmap)):
        faults.append("the kit's support table row %s is no stream_support.tsv row" % k)
    for c in pin:
        k = c[0]
        if k in kmap and c[1:4] != kmap[k]:
            faults.append("support row %s: the pin says RESTART/MASK/SHIFT %s, the kit's table %s"
                          % (k, "/".join(c[1:4]), "/".join(kmap[k])))
        if c[4] == "DERIVED":
            continue
        if not RULING_SOURCE.match(c[4]):
            faults.append("support row %s: source %r is neither DERIVED nor `RULING (Dn, owner's words"
                          "|kit-stated line)`" % (k, c[4]))
            continue
        m = re.match(r'^"([^"]+)" @ (\S+) (D[0-9]+|[0-9a-f]{7,40})$', c[5])
        if not m:
            faults.append("support row %s: a RULING basis is `\"SENTENCE\" @ LEDGER PROVENANCE`, not %r"
                          % (k, c[5]))
            continue
        sent, key, prov = m.groups()
        if key not in LEDGERS:
            faults.append("support row %s: its ledger %s is not an allowed ledger %s" % (k, key, LEDGERS))
            continue
        if key not in ledgers:
            try:
                with open(os.path.join(root, key), encoding="utf-8", errors="replace") as lf:
                    ledgers[key] = lf.read()
            except OSError:
                ledgers[key] = None
        text = ledgers[key]
        if text is not None and prov.startswith("D"):
            # a decision id: the sentence must lie inside that entry
            e = re.search(r"^## %s\b.*?(?=^## D[0-9]|\Z)" % prov, text, re.M | re.S)
            text = e.group(0) if e else None
        if text is None:
            faults.append("support row %s: its ledger %s%s is not readable" % (k, key,
                          " (entry %s)" % prov if prov.startswith("D") else ""))
        elif sent not in text:
            faults.append("support row %s: the ruling's sentence %r is absent from %s" % (k, sent, key))
    return faults, len(ledgers)


# THE PLANTS (§P): each a kit fault that only this script's §R triples or §S
# see, planted in a copy of one kit source, the copy recompiled with the
# traced flags and relinked; measured by hand at the r1 s30a fixes (lane
# s30arev; docs/dev/lanes/s30arev_report.md "Plants measured"), the class per
# witness printed here (SAME; SILENT-MOVE: rc 0 and the text differs; LOUD:
# refused). Each anchor must occur exactly once.
#   id, row, file, detector, [(before, after), ...]
PLANTS = (
    ("S2983", "B", "window_ren.c", "triples", [
        ("       RB_ST_WALK_B, RB_N };", "       RB_ST_WALK_B, RB_ST_PAIR, RB_N };"),
        ('                         .arm = &pf_walk_bounded_arm, .basis = "WALK, end_back 1: the bounded walk" },',
         '                         .arm = &pf_walk_bounded_arm, .basis = "WALK, end_back 1: the bounded walk" },\n'
         '    [RB_ST_PAIR]     = { .k = { E_STMT, REN_PICK(FF_PAIR), "pf_pair", NULL },\n'
         '                         .basis = "PLANT S2983: an (E-stmt, PAIR) search row with no arm" },'),
    ]),
    ("S2984", "C", "finder.c", "triples", [
        ("    if (r->slot == FD_FIND && wf_renders(q->frame, fd_pick_of(r, q), q->site) == WF_RENDERS_NOT) return 0;",
         "    /* PLANT S2984: the renderability gate removed */"),
    ]),
    ("S2988", "M", "window_ren.c", "support", [
        ('    { "LIBC",      FF_LIBC,      WF_ST_RESTART,',
         '    { "LIBC",      FF_LIBC,      WF_ST_RESTART | WF_ST_MASK,'),
    ]),
)


def traced(tp, root, flags, pat):
    flags = [f.replace("@ROOT@", root) for f in flags]
    return run([tp, "-p", "rx", "--features", "all"] + flags + ["-o", "-", "--pattern", pat])


def routes_of(err):
    out = []
    for ln in err.decode("utf-8", "replace").splitlines():
        if ln.startswith("MFTRACE FDROUTE "):
            d = dict(x.partition("=")[::2] for x in ln.split()[2:])
            out.append((d.get("frame"), d.get("row"), d.get("ren")))
    return out


def run_plants(root, tmp, tp, rr, declared, pin):
    """§P: every PLANTS row planted, rebuilt and its detector run (red, or a
    failure); each witness's class printed."""
    if not BUILT:
        bad("the plants have no build to relink (the reader is blind)")
        return
    cc, objs, lib = BUILT["cc"], BUILT["objs"], BUILT["lib"]
    for pid, row, fname, det, edits in PLANTS:
        with open(os.path.join(root, "memfn/src", fname)) as fh:
            text = fh.read()
        why = None
        for before, after in edits:
            if text.count(before) != 1:
                why = "anchor occurs %d times (not 1): %r" % (text.count(before), before[:60])
                break
            text = text.replace(before, after)
        if why:
            bad("plant %s (row %s): %s" % (pid, row, why))
            continue
        d = os.path.join(tmp, "plant_" + pid)
        os.makedirs(d, exist_ok=True)
        psrc = os.path.join(d, fname)
        with open(psrc, "w") as fh:
            fh.write(text)
        po = os.path.join(d, fname[:-2] + ".o")
        # the copy compiled against the kit's own headers
        r = run([cc, "-std=gnu11", "-O1", "-DMF_TRACE", "-iquote", os.path.join(root, "memfn/src"),
                 "-c", "-o", po, psrc])
        if r.returncode:
            bad("plant %s (row %s): the planted %s does not compile: %s"
                % (pid, row, fname, r.stderr.decode()[:200]))
            continue
        pobjs = [po if os.path.basename(o) == os.path.basename(po) else o for o in objs]
        if det == "support":
            pfx = os.path.join(d, "fx")
            r = run([cc, "-std=gnu11", "-O1", "-I" + os.path.join(root, "memfn/include"),
                     os.path.join(root, "tests/memfn/arm_fixtures.c")] + pobjs + ["-o", pfx])
            if r.returncode:
                bad("plant %s (row %s): the planted fixture driver does not build" % (pid, row))
                continue
            k = [ln.split("\t") for ln in run([pfx, "--streams"]).stdout.decode().splitlines()
                 if ln and not ln.startswith("#")]
            faults, _ = support_faults(root, pin, k)
            (ok() if faults else bad("plant %s (row %s, %s): §S stayed green" % (pid, row, fname)))
            print("plant %s (row %s): §S %s%s" % (pid, row, "RED" if faults else "green",
                                                  (": " + faults[0]) if faults else ""))
            continue
        ptp = os.path.join(d, "pcrec_trace")
        r = run([cc, "-std=gnu11", "-O1", "-DPCREC_HARNESS", "-I" + os.path.join(root, "lib"),
                 "-I" + os.path.join(root, "src"),
                 os.path.join(root, "cli/main.c")] + pobjs + [lib, "-o", ptp])
        if r.returncode:
            bad("plant %s (row %s): the planted pcrec does not link" % (pid, row))
            continue
        faults, classes = [], collections.Counter()
        for rw, ren, frame, wf, wit, fused in rr:
            if wit == "-":
                continue
            fl = [] if wf == "-" else wf.split()
            c, q = traced(tp, root, fl, wit), traced(ptp, root, fl, wit)
            cls = ("LOUD" if q.returncode or not q.stdout else
                   "SAME" if q.stdout == c.stdout else "SILENT-MOVE")
            classes[cls] += 1
            got = routes_of(q.stderr)
            if cls == "LOUD":
                faults.append("%s refused (%s)" % (wit, refusal_named(q.stderr.decode("utf-8", "replace"))
                                                   or "unnamed"))
            elif (frame, rw, ren) not in got or any(x not in declared for x in got):
                faults.append("witness %r printed %s, not (%s, %s, %s)"
                              % (wit, sorted(set(got), key=str), frame, rw, ren))
            if cls != "SAME":
                print("plant %s (row %s): witness %r %s" % (pid, row, wit, cls))
        (ok() if faults else bad("plant %s (row %s, %s): §R's triples stayed green" % (pid, row, fname)))
        print("plant %s (row %s): §R %s, witnesses %s%s" % (pid, row, "RED" if faults else "green",
              dict(sorted(classes.items())), (": " + faults[0]) if faults else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--cc", default="cc")
    ap.add_argument("--tmp", required=True)
    a = ap.parse_args()
    root = a.root
    manifest = os.path.join(root, os.environ.get("ROWS_TSV", "tests/memfn/rows.tsv"))
    rows = read_tsv(manifest, 9)
    floors = read_tsv(os.path.join(root, os.environ.get("FLOORS_TSV", "tests/memfn/row_floors.tsv")), 4)

    fx, tp = build(root, a.cc, a.tmp)
    if not fx or not tp:
        return

    # ---- A. the row set -------------------------------------------------
    os.makedirs(os.path.join(a.tmp, "all"))
    r = run([fx, os.path.join(a.tmp, "all")])
    if r.returncode:
        bad("the traced fixture driver failed (rc %d)" % r.returncode)
    kit, dropped = reach_rows(r.stderr)
    floor = int(os.environ["ROWS_FLOOR"])
    if len(kit) < floor:
        bad("the kit's trace lists %d rows, under ROWS_FLOOR %d" % (len(kit), floor))
    else:
        ok()
    if dropped != 0:
        bad("the trace's REACH_DROPPED is %r (the reach registry is full or absent)" % dropped)
    else:
        ok()
    for k in sorted(set(kit)):
        if kit.count(k) > 1:
            bad("the kit has %d rows named %s/%s" % (kit.count(k), k[0], k[1]))
    man = [(c[0], c[1]) for c in rows]
    for k in sorted(set(man)):
        if man.count(k) > 1:
            bad("rows.tsv has %d lines for %s/%s" % (man.count(k), k[0], k[1]))
    for k in kit:
        if k in man:
            ok()
        else:
            bad("the kit has row %s/%s and rows.tsv does not" % k)
    for k in man:
        if k not in kit:
            bad("rows.tsv names %s/%s and the kit has no such row" % k)
    mrc = [k[1] for k in man if k[0] == "runcmp"]
    for src, names in (("pcrec --list-axes run-overlap", axes_runcmp_rows(root)),
                       ("docs/spec/tuning.md §2.38", spec_runcmp_rows(root))):
        if not names:
            bad("%s: no runcmp rows found (the reader is blind)" % src)
        elif sorted(names) != sorted(mrc):
            bad("%s lists the run compare's rows %s, rows.tsv %s" % (src, sorted(names), sorted(mrc)))
        else:
            ok()

    # ---- F. the SIMD acceptance record (R-13, §R4.9.6) ---------------------
    # Every `simd`-layer row of --list-axes' memfn section has a line per
    # level and that level's official CPU classes (SIMD_LEVEL_CLASSES) in simd_accept.tsv; states
    # from the closed set; a line past CANDIDATE needs a bench tier and a
    # transcript that exists (C19's binding; its digest half is UNREACHED
    # until a timing run writes one).
    simd_rows = axes_simd_rows(root)
    # a finder ROW's deny is no SIMD FORM: it has no level (R17-b' B1's fd-r8,
    # whose row picked W64 at the SIMD layers, was the one such row until
    # span_pick 1f deleted it). The finder rows' denies are read off the kit's
    # own listing (arm_fixtures --finder-rows).
    fdl = run([fx, "--finder-rows"]).stdout.decode().splitlines()
    fd_denies = {ln.split("\t")[5] for ln in fdl if ln and not ln.startswith(("#", "OPTION"))}
    if not fd_denies:
        bad("arm_fixtures --finder-rows listed no finder row (the reader is blind)")
    simd_rows = [r for r in simd_rows if r not in fd_denies]
    acc = read_tsv(os.path.join(root, "tests/memfn/simd_accept.tsv"), 18)
    if not simd_rows:
        bad("pcrec --list-axes: no simd-layer row in the memfn section (the reader is blind)")
    states = ("CANDIDATE", "ACCEPTED", "STALE", "REJECTED")
    for r in simd_rows:
        lines = [c for c in acc if c[0] == r]
        lv = sorted({c[1] for c in lines})
        cls = {(c[1], c[2]) for c in lines}
        miss = []
        for l in lv:
            off = official_classes(r, l)
            if off is None:
                bad("simd_accept.tsv: SIMD row %s has level %s, which SIMD_LEVEL_CLASSES "
                    "and SIMD_ROW_LEVEL_CLASSES do not declare for it (a row's official "
                    "classes are declared, never assumed)" % (r, l))
                miss = None
                break
            miss += [(l, k) for k in off if (l, k) not in cls]
            miss += [(l, k) for (l2, k) in sorted(cls) if l2 == l and k not in off]
        if miss is None:
            continue
        if not lv or miss:
            bad("simd_accept.tsv: SIMD row %s lacks a line per level x that level's official "
                "classes %s, or has a line for a non-official class (off: %s)"
                % (r, {l: official_classes(r, l) for l in lv}, miss))
        else:
            ok()
    lifted = {(r, l): (item, past) for r, l, item, past in grant_open_lifted(acc)}
    for (r, l), item in sorted(GRANT_OPEN.items()):
        if (r, l) in lifted:
            bad("simd_accept.tsv: %s at %s is past CANDIDATE (%s) while its official class is OPEN (%s): "
                "no line may be lifted until that item is ruled" % (r, l, lifted[r, l][1], item))
        else:
            ok()
        print("OPEN: simd_accept.tsv: %s at %s, class %s DECLARED, NOT GRANTED (%s): held at CANDIDATE"
              % (r, l, "/".join(official_classes(r, l) or ()), item))
    # the hold's own control (r424 CHECKS-2 (i)): each GRANT_OPEN key's real lines, ONE lifted to
    # ACCEPTED, must be refused; it shares no source with simd_accept.tsv's states (mech S5983)
    for (r, l) in sorted(GRANT_OPEN):
        real = [c for c in acc if c[0] == r and c[1] == l]
        if not real:
            bad("GRANT_OPEN %s at %s: simd_accept.tsv has no line to hold (the control is blind)" % (r, l))
            continue
        planted = [list(c) for c in real]
        planted[0][3] = "ACCEPTED"
        if any(x[:2] == (r, l) for x in grant_open_lifted(planted)):
            ok()
        else:
            bad("GRANT_OPEN control: %s at %s with a line lifted to ACCEPTED is NOT refused by the hold" % (r, l))
    nonc = 0
    for c in acc:
        if c[0] not in simd_rows:
            bad("simd_accept.tsv names %s, which is no simd-layer row" % c[0])
        if c[3] not in states:
            bad("simd_accept.tsv %s/%s/%s: state %r" % (c[0], c[1], c[2], c[3]))
        elif c[3] != "CANDIDATE":
            nonc += 1
            if c[4] != "bench" or c[17] == "-" or not os.path.exists(os.path.join(root, c[17])):
                bad("simd_accept.tsv %s/%s/%s: %s without a bench tier and an existing "
                    "transcript (C19)" % (c[0], c[1], c[2], c[3]))
    if not nonc:
        unreached.append("C19: simd_accept.tsv holds CANDIDATE lines only (%d); the digest "
                         "check is born with the first timing transcript" % len(acc))

    # ---- B. the reasons ---------------------------------------------------
    fams = g2_families(root)
    if not fams:
        bad("memfn/tests/run_g2.sh: no FAM_FLOORS line (the family list is unreadable)")
        fams = []
    for c in rows:
        t, rw, why, wk = c[0], c[1], c[2], c[3]
        if why in PCREC_REASONS or why == "total-fallback":
            good = True
        elif why.startswith("pending-site:"):
            good = len(why) > len("pending-site:")
        elif why.startswith("contract-reach:"):
            good = why[len("contract-reach:"):] in fams
        elif why.startswith("instrument:"):
            good = len(why) > len("instrument:")
        else:
            good = False
        if not good:
            bad("%s/%s: reach %r is not in the closed set (pcrec, pcrec:trace-only, total-fallback, "
                "pending-site:<trigger>, contract-reach:<G2 family %s>, instrument:<unit>)" % (t, rw, why, ",".join(fams)))
            continue
        want = "pattern" if why in PCREC_REASONS else "fixture"
        if t == "fd" and wk == "-" and why.startswith("pending-site:"):
            unreached.append("fd/%s: no B1 site can reach it (its witness arrives with %s)"
                             % (rw, why[len("pending-site:"):]))
            ok()
            continue
        if wk != want:
            bad("%s/%s: reach %s needs a %s witness, not %s" % (t, rw, why, want, wk))
        else:
            ok()
    n_total_fb = sum(1 for c in rows if c[2] == "total-fallback")
    if n_total_fb != len({c[0] for c in rows if c[2] == "total-fallback"}):
        bad("more than one total-fallback row in one table")

    # ---- C. the signatures ------------------------------------------------
    arts = []
    for c in rows:
        t, rw, why, wk, wf, wit, sig, cf, ctl = c
        sig = unesc(sig)
        key = (t, rw)
        if t == "fd" and wk == "-":
            continue                    # UNREACHED at B1 (check B printed it)
        if len(sig) < 4:
            bad("%s/%s: signature %r is too short to mean anything" % (t, rw, sig))
            continue
        flags = [] if wf == "-" else wf.split()
        cflags = [] if cf == "-" else cf.split()
        if wk == "pattern":
            w = compile_pattern(root, tp, flags, wit, "%s/%s witness" % key)
            cpat = wit if ctl == "=" else ctl
            k = compile_pattern(root, tp, cflags, cpat, "%s/%s control" % key)
        else:
            sh = t == "fd"
            w = render_fixture(fx, a.tmp, wit, "%s/%s witness" % key, sh)
            k = render_fixture(fx, a.tmp, ctl, "%s/%s control" % key, sh) if ctl not in ("=", "-") else None
            if k is None and ctl in ("=", "-"):
                bad("%s/%s: a fixture witness needs another fixture as its control" % key)
        for art, want in ((w, True), (k, False)):
            if art is None:
                continue
            arts.append(art)
            # a `pc` row's observation is its PCTX record (R-55 LC-1b): PC2 is, by
            # definition, the text of a site stating no context
            has, chose = sig in (art.fdtext if t in ("fd", "pc") else art.text), key in art.chosen
            if has == want and chose == want:
                ok()
            else:
                bad("%s: signature %s, row %s chosen (want %s for both)"
                    % (art.label, "present" if has else "absent", "IS" if chose else "NOT",
                       "present/chosen" if want else "absent/not chosen"))
        if w and k and w.text == k.text:
            bad("%s/%s: the control's artifact is the witness's (the control changed nothing)" % key)
        if ASK_MARK in sig:
            # control (1): an ask-decided row's witness is ASKED, its control is not
            for art, want in ((w, True), (k, False)):
                if art is None:
                    continue
                n = art.asked.get(key)
                if n is None:
                    bad("%s: no `asked=` on %s/%s's REACH line (the kit's column is absent)"
                        % ((art.label,) + key))
                elif (n > 0) == want:
                    ok()
                else:
                    bad("%s: %s/%s asked %d (want %s): a row decided at the ask must be "
                        "reached when asked" % ((art.label,) + key + (n, ">= 1" if want else "0")))
    # every fixture, rendered alone, joins the exclusion population
    os.makedirs(os.path.join(a.tmp, "ids"))
    ids = run([fx, os.path.join(a.tmp, "ids")])
    fixtures = [ln.split("\t")[0] for ln in ids.stdout.decode().splitlines() if ln]
    if len(fixtures) < int(os.environ["FIXTURE_FLOOR"]):
        bad("the fixture driver listed %d fixtures, under FIXTURE_FLOOR %s"
            % (len(fixtures), os.environ["FIXTURE_FLOOR"]))
    for f in fixtures:
        art = render_fixture(fx, a.tmp, f, "fixture " + f)
        if art:
            arts.append(art)
    excl = 0
    for c in rows:
        key, sig = (c[0], c[1]), unesc(c[6])
        if c[0] == "fd" and c[3] == "-":
            continue
        for art in arts:
            if sig in (art.fdtext if c[0] in ("fd", "pc") else art.text) and key not in art.chosen:
                bad("signature of %s/%s appears in %s, where the trace did not choose it"
                    % (key[0], key[1], art.label))
            else:
                excl += 1
    if excl:
        ok()
    print("sibling exclusion: %d (signature, artifact) pairs over %d artifacts" % (excl, len(arts)))

    # ---- C'. the ask count against the ask's own records (control 2) -------
    nask = ncmp = 0
    for art in arts:
        fdkeys = {k for k in art.asked if k[0] == "fd"} | set(art.askrec)
        if not art.asked:
            continue                    # a process with no REACH lines (bad elsewhere if wrong)
        for k in sorted(fdkeys):
            n, m = art.asked.get(k), art.askrec.get(k, 0)
            ncmp += 1
            if n is None:
                bad("%s: %s/%s has %d ask records and no `asked=` count" % ((art.label,) + k + (m,)))
            elif n != m:
                bad("%s: %s/%s asked=%d but %d `phase=ask` FD records: an ask count no ask "
                    "stands behind (or an ask not counted)" % ((art.label,) + k + (n, m)))
            else:
                nask += n > 0
    if nask == 0:
        bad("no traced process this run counted an `asked` selection (the ask control is vacuous)")
    else:
        ok()
    print("ask count vs ask records: %d (row, process) comparisons, %d nonzero" % (ncmp, nask))
    judge_plants(root)

    # ---- M. the declared row map (span_pick 1e: tests/memfn/row_map.tsv) ----
    # A row that moved between tables: its old (table, row) is no row of the
    # kit's derived set nor of rows.tsv; its target is in both; and no traced
    # compile of this run names the old table in any record. The map is held to
    # a PIN written in run_rows.sh (ROW_MAP_PIN: the `table:row` of every line,
    # a literal sharing no source with the file), so a deleted line and an
    # invented one are both red; reach_equal.py --map holds the map to BASE's
    # own trace, which this check never sees.
    try:
        rmap = row_map.read_map(os.path.join(root, os.environ.get("ROW_MAP_TSV", "tests/memfn/row_map.tsv")))
    except row_map.MapError as e:
        bad(str(e))
        rmap = []
    if not rmap:
        bad("row_map.tsv declares no line (the map's reader is blind)")
    pin = sorted(os.environ.get("ROW_MAP_PIN", "").split())
    got = sorted("%s:%s" % (c[0], c[1]) for c in rmap)
    if not pin:
        bad("ROW_MAP_PIN is empty (the map's pin is absent)")
    elif pin != got:
        bad("row_map.tsv declares %s, the pin (run_rows.sh ROW_MAP_PIN) %s: lost %s, new %s"
            % (got, pin, sorted(set(pin) - set(got)), sorted(set(got) - set(pin))))
    else:
        ok()
    for ft, fr, tt, tr, unit in rmap:
        if (ft, fr) in kit or (ft, fr) in man:
            bad("row map (%s): %s/%s moved away but is still a row (kit %s, rows.tsv %s)"
                % (unit, ft, fr, (ft, fr) in kit, (ft, fr) in man))
        else:
            ok()
        if tt != "-" and ((tt, tr) not in kit or (tt, tr) not in man):
            bad("row map (%s): target %s/%s missing (kit %s, rows.tsv %s)"
                % (unit, tt, tr, (tt, tr) in kit, (tt, tr) in man))
        elif tt != "-":
            ok()
    gone_tables = {c[0] for c in rmap} - {k[0] for k in kit}
    ntr = 0
    for art in arts:
        if not art.tables:
            continue
        ntr += 1
        hit = gone_tables & art.tables
        if hit:
            bad("%s: a trace record names the mapped-away table(s) %s" % (art.label, sorted(hit)))
    if ntr == 0:
        bad("no traced compile named any table (section M's trace control is vacuous)")
    else:
        ok()
    print("row map: %d lines, mapped-away tables %s, %d traced compiles read"
          % (len(rmap), sorted(gone_tables), ntr))

    # ---- R. the renderer rows (span_pick 1e review F4: tests/memfn/renderer_rows.tsv) ----
    # The text of a FIND site is keyed by (frame row, method row, renderer row);
    # the trace's FDROUTE prints the third. Every (row, ren) pair any traced
    # compile of this run prints is a declared renderer pair; every declared
    # pair with a witness is printed by it (a pair with none is UNREACHED).
    rr = read_tsv(os.path.join(root, os.environ.get("RENDERER_ROWS_TSV", "tests/memfn/renderer_rows.tsv")), 6)
    if not rr:
        bad("renderer_rows.tsv declares no line (the reader is blind)")
    declared = {(c[2], c[0], c[1]) for c in rr}
    if len(declared) != len(rr):
        bad("renderer_rows.tsv declares a (frame, row, ren) triple twice")
    wit_arts = []
    for rw, ren, frame, wf, wit, fused in rr:
        if frame not in ("E-find", "E-stmt"):
            bad("renderer_rows.tsv %s/%s: frame %r is neither E-find nor E-stmt" % (rw, ren, frame))
        if fused not in ("YES", "NO") or (fused == "YES") != (frame == "E-find" and ren == "B-fn"):
            bad("renderer_rows.tsv %s/%s: fused %r (B-fn on E-find is the one fused row)" % (rw, ren, fused))
        if wit == "-":
            unreached.append("renderer pair %s/%s (%s): no witness pattern is declared for it" % (rw, ren, frame))
            continue
        art = compile_pattern(root, tp, [] if wf == "-" else wf.split(), wit, "renderer %s/%s witness" % (rw, ren))
        if art is None:
            continue
        wit_arts.append(art)
        if (frame, rw, ren) in art.routes:
            ok()
        else:
            bad("renderer %s/%s/%s: its witness %r printed FDROUTE triples %s, not the declared one"
                % (frame, rw, ren, wit, sorted(set(art.routes), key=str)))
    seen = collections.Counter()
    for art in arts + wit_arts:
        for rt in art.routes:
            seen[rt] += 1
            if rt[2] is None or rt[0] is None:
                bad("%s: a FDROUTE record for row %s carries no `ren=` or no `frame=`"
                    % (art.label, rt[1]))
            elif rt not in declared:
                bad("%s: FDROUTE triple (%s, %s, %s) is no declared renderer row (renderer_rows.tsv)"
                    % ((art.label,) + rt))
    if not seen:
        bad("no traced compile printed a FDROUTE record (section R's trace control is vacuous)")
    else:
        ok()
    print("renderer rows: %d declared triples, %d witnessed, %d FDROUTE records over %d distinct triples"
          % (len(declared), len(wit_arts), sum(seen.values()), len(seen)))

    # ---- S. the support pin (plan_frame.md 3.0a §2.5.2: tests/memfn/stream_support.tsv) ----
    # Each pin row's cells against the kit's table as arm_fixtures prints it;
    # a RULING row's quoted sentence must be in the allowed working-tree ledger
    # file it names (support_faults).
    pin = read_tsv(os.path.join(root, os.environ.get("STREAM_SUPPORT_TSV", "tests/memfn/stream_support.tsv")), 6)
    r = run([fx, "--streams"])
    kit = [ln.split("\t") for ln in r.stdout.decode().splitlines() if ln and not ln.startswith("#")]
    if r.returncode or not kit:
        bad("arm_fixtures --streams printed no support row (rc %d): the reader is blind" % r.returncode)
    if not pin:
        bad("stream_support.tsv declares no row (the reader is blind)")
    faults, nled = support_faults(root, pin, kit)
    for f in faults:
        bad(f)
    if not faults:
        ok()
    print("support pin: %d lines, %d rows in the kit's table, %d ruling ledger(s) read"
          % (len(pin), len(kit), nled))

    # ---- P. the plants of the rows only §R's triples and §S see (plan_frame.md
    # §5 rows B, C, M; review 2026-11-09 r1 s30a F8, F9) ----
    run_plants(root, a.tmp, tp, rr, declared, pin)

    # ---- D. the floor file -------------------------------------------------
    why = {(c[0], c[1]): c[2] for c in rows}
    fk = [(c[0], c[1]) for c in floors]
    for k in sorted(set(why) - set(fk)):
        bad("rows.tsv names %s/%s and row_floors.tsv has no line for it" % k)
    for k in sorted(set(fk) - set(why)):
        bad("row_floors.tsv names %s/%s and rows.tsv does not" % k)
    for k in sorted(set(fk)):
        if fk.count(k) > 1:
            bad("row_floors.tsv has %d lines for %s/%s" % ((fk.count(k),) + k))
    ph = 0
    for c in floors:
        key, pf, gf = (c[0], c[1]), c[2], c[3]
        if key not in why:
            continue
        good_p = (pf == "-") if why[key] not in PCREC_REASONS else (pf == "PLACEHOLDER" or (pf.isdigit() and int(pf) > 0))
        good_g = gf == "PLACEHOLDER" or (gf.isdigit() and int(gf) > 0)
        if not (good_p and good_g):
            bad("row_floors.tsv %s/%s: pcrec %r, g2 %r (pcrec: a positive integer or PLACEHOLDER, "
                "`-` iff reach is not pcrec; g2: a positive integer or PLACEHOLDER)" % (key + (pf, gf)))
        else:
            ok()
        ph += (pf == "PLACEHOLDER") + (gf == "PLACEHOLDER")
    # ---- E. the ADVANCE hook classes ----------------------------------------
    ncase = 0
    for case, want in sorted(CLASS_EXPECT.items()):
        r = run([fx, "--gate", "--gate-only", case])
        line = r.stdout.decode("utf-8", "replace").strip()
        if r.returncode or not line.startswith(case + "\tRENDER\tgeneric"):
            bad("class case %s did not render through generic (rc %d): %r" % (case, r.returncode, line))
            continue
        ncase += 1
        got = reach_classes(r.stderr, "generic")
        for f, c in sorted(want.items()):
            if c is None:
                if f in got:
                    bad("class case %s: `%s` is a used field (classes %s); it must not be"
                        % (case, f, sorted(got[f])))
                else:
                    ok()
            elif got.get(f) == {c}:
                ok()
            else:
                bad("class case %s: `%s` classified %s, expected %s"
                    % (case, f, sorted(got.get(f, set())) or "nothing (not a used field?)", c))
    if ncase < int(os.environ["CLASS_CASE_FLOOR"]):
        bad("only %d ADVANCE class cases ran, under CLASS_CASE_FLOOR %s"
            % (ncase, os.environ["CLASS_CASE_FLOOR"]))
    else:
        ok()
    for f, c in sorted(NARROW.items()):
        npos = sum(1 for w in CLASS_EXPECT.values() if w.get(f) == c)
        nneg = sum(1 for w in CLASS_EXPECT.values() if w.get(f) == "OTHER")
        if npos < 2 or nneg < 2:
            bad("CLASS_EXPECT holds %d %s and %d OTHER cases for `%s` (2 of each at least)"
                % (npos, c, nneg, f))
        else:
            ok()
    print("ADVANCE class cases: %d" % ncase)

    if ph:
        unreached.append("%d floor cells in row_floors.tsv are PLACEHOLDER: the full census "
                         "(n2_report.py --floors) and a per-row G2 count pin them" % ph)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        # a crash is a failure, never a count of the checks that ran before it
        failed += 1
        raise
    finally:
        for u in unreached:
            print("UNREACHED: " + u)
        print("checks passed: %d" % passed)
        print("checks failed: %d" % failed)
    sys.exit(1 if failed else 0)
