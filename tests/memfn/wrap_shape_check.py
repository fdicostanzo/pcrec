#!/usr/bin/env python3
"""tests/memfn/wrap_shape_check.py -- THE WRAP SHAPE CHECK: a wrapping form's
default-vs-deny diff, same binary, same flags, held to that form's DECLARED
shape (docs/design/memfn/walk_vector.md §6 U2, the wrap identity check's arm
(3), split out of tests/memfn/span_vector_identity.py so it also runs at make
tier, r395 R18).

THE FORMS (FORMS below; one checker, a declared shape per form, the general-
mechanisms rule, never a second copy):
  span-vector (R-47; deny `--memfn=no-span-vector`): the vector span. At a
      mover the diff is one pure-insertion hunk per site (the
      `<p>_mf<h>_vs<j>__body` and selector definitions, plus at a LEVEL layer
      the level block, BLOCK's family shape) and one single-line walk hunk
      per site whose only change is the stretch replaced by exactly one call
      `<p>_mf<h>_vs<j>(S, C)` (v_shape, moved here verbatim from
      span_vector_identity.py's walk_diff);
  walk-vector (R-64 unit U2', walk_vector.md rev 4.1 §0.2, §6; deny
      `--memfn=no-walk-vector`): the walk MACRO. At a mover the diff is, per
      site, exactly ONE inserted line `#define <UP>_MF<h>_WV(<H>s, <H>n,
      <H>c) T` and ONE use `<UP>_MF<h>_WV(<H>s, <H>n, <H>c) ` in place of T,
      where `<H>` is the site's own stem `<p>_mf<h>_` (read from the handle;
      `<UP>` is `<p>` uppercased), T is the macro's body byte for byte,
      holding no `#`, and T IS the chosen search row's find text
      (§3.4.2; S5667 plants a body rendered from another row). This LITERAL
      declared shape IS the check of main's plain-name rule (r414 W13 choice
      (i)): its consequences A1-A4 (each argument a plain name, the use's
      list equal to the parameter list, three distinct names, none the
      body declares) are not separate clauses. S5890 (the arguments in
      another order) and S5891 (an argument written `(<H>c)`, answers and
      machine code unchanged) are its witnesses. wv_shape UNDOES the shape
      (cuts each define line, puts each body T back in place of its use)
      and requires the deny's artifact exactly: one use per site, one define
      per use, and any other byte (a stamp line, an extra character, a use
      not of the literal shape) fails. UNWITNESSED (r415 F3): the multi-site
      clauses (two uses of one name, `len(set(calls)) != len(calls)`; a
      stem's handle untied from its name's) have no artifact to reach them:
      every probed artifact (606 population rows, 52 identity artifacts, 31
      compound and alternation probes) holds at most one walk, at handle 1.
      Name uniqueness and the +97 two-digit figure rest on the design's
      closed form. PLAN: a crafted two-site in-script control, at the first
      artifact with two walk sites or at U3. From R-67 on, this form's
      default arm is compiled with `--memfn=no-walk-loop` (the loop slot
      hangs on the walk macro; walk_loop.md §9), its shape unchanged;
  walk-loop (R-67 unit U1, walk_loop.md rev 2 §2, §3, §9; deny
      `--memfn=no-walk-loop`): the LOOP MACRO. At a mover the diff is, per
      site, the WT line and the five lines of the `#if` block, in that order
      and directly after the site's walk-macro line, and the use
      `<UP>_MF<h>_WL(<H>s, <H>n, <H>c, <H>f) ` in place of today's loop.
      wl_shape UNDOES it (cuts the six lines; puts the `#else` arm's body,
      with WT's body back for its use, in place of WL's use) and requires
      the deny's artifact byte for byte; then the GCC ARM must be the
      design's literal spelling, built HERE from the walk macro's own body
      (its stop test, d) and the `#else` arm's bound (w), as R-69 mends it
      (docs/design/memfn/walk_bound.md rev 3 §2, §6.2): `P = S + C`, the
      STOP byte's bound `L = S + (N > d ? N - d : 0)` (`S + N` at d = 0),
      the stop at `P[d]` (`*P` at d = 0) under `__builtin_expect(.., 1)`,
      `C = (size_t)(P - S)`, the WINDOW's bound `if (!(C + w < N)) break; `
      (`C < N` at w = 0) at every site, w = d included, then
      `if WT(S, N, C) { F = 1; break; }`. The stop is the compare chain at
      every site (R-67's bit test left with R-69, §3.1). THE BAND CLAUSE
      reds a WL at a table walk, at five or more compares, or at d < 0.
      THIS IS THE HARD GATE ON THE BOUND (R-3 item 6; S6075, R-67's first
      form with the bound folded into the limit, reads "bound folded").
      THE LIMIT: it reads OUR TEXT, not what a later compiler does with it;
      a gcc that folds the test itself turns nothing red (the landing's
      stop-path listing, walk_bound.md §4.3, only reads it once), so A
      LATER COMPILER OWES A TIMING TOO, because the check reads our text
      only (R-10 item 2, walk_bound.md §6.5). d and w
      are read from the SAME artifact's walk macro and `#else` arm, never
      from the pattern; each witness declares its CLASS (d = 0 with w > 0,
      d > 0 with w > d, w = d > 0, w = d = 0, RAISE) and one whose read
      class differs reports "witness lost its class". IN-SCRIPT CONTROLS:
      THE PER-CLAUSE TABLE (R-10 item 4; review r448 SHAPE-1..SHAPE-5):
      every clause of this form (WL_CLAUSES: the shape's, the cell's, the
      witness's, the null's, each by the words only it writes) has ONE
      planted control at `\\d{8}` at the portable layout AND at one vector
      target (VECTOR_CONTROL_TARGET), red by EXACTLY its declared clauses,
      so a deleted clause fails its own control even where another clause
      reds the same text (docs/dev/lanes/r448fix_evidence/shapemut.py
      deletes each clause in turn: 22 of 22 fail their own control); a
      clause one layout cannot hold is N/A there and printed so. Among
      them: "bound folded" on S6075's text, the bound written from d in
      every WL arm (only the undo sees it), the one-arm not the `#else`
      copy and the pair dropped (the LIVE loop at a vector level), (iii)
      planted in both texts. Then the bound cut and LIM written with w at
      the d > 0 witness (at d = 0 the two LIMs are one text).

THE MAKE-TIER ARM (this file's main, run by tests/memfn/run_simd_floor.sh
beside C18, `make test-memfn-simdfloor`): over every distinct corpus pattern
(the emit_sweep enumeration, `--every K`) at the default layer, byte and
utf8, and over the named WITNESSES at every `--list-cpu-targets` target row,
each artifact is compiled by ONE binary with and without the form's deny:
(a) the deny moves an artifact iff it holds the form's call (a mover with no
call, or a call with no move, fails), (b) every mover's diff is the declared
shape, (c) the corpus movers per encoding are at least FLOORS (K35: a dead
slot cannot pass by moving nothing; a cell with population 0 fails), and (d)
each witness moves, its body holding the search row it names. At a vector
target (R-64 U3) the walk's default arm is compiled with its LEVEL rows
denied (walk_level_denies, read from --list-axes): the shape here is the
macro's at every target, and the vector redefinition after it is C18's
(simd_floor_check.py's amended lint and legs, ON against OFF). Independent
control: the expected shape is spelled HERE from the design, never read off
the kit; the subject's two artifacts come from one binary, so what this arm
cannot see is a deny that does not restore the PARENT's bytes, which is
span_vector_identity.py's delivery arm (a separate build of the parent).

Usage: wrap_shape_check.py --pcrec BIN [--root TREE] [--form walk-vector]
       [--every K] [--jobs N]
Exit 0 iff every cell and witness holds.
"""
import argparse
import collections
import concurrent.futures as cf
import os
import re
import subprocess
import sys
import tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp

# ---- THE VECTOR SPAN's shape (span-vector, R-47; moved from span_vector_identity.py) ----
# the call of a V stretch's selector in a walk (block_span.md §10.2's spelling)
VCALL = re.compile(rb"(\w+_mf\d+_vs\d+)\((\w+_mf\d+_s), (\w+_mf\d+_c)\)")
# the definition lines a V site may add (the file-scope __body + the selector)
DEF_HEAD = re.compile(r"^static inline __attribute__\(\(always_inline(?:, unused)?\)\) int "
                      r"(\w+_mf\d+_vs\d+)(__body)?\(const unsigned char \*\w+, size_t \w+\)$")
DEF_OTHER = re.compile(r"^(?:\{|\}|    return [^\n]*;|)$")
# THE BLOCK SHAPE per level FAMILY, spelled HERE from the designs (amd64:
# block_span.md §4.1; arm64: neon_v.md §3.3), never read off the kit. `b_params`
# is `_b`'s parameter list, `b_args` what follows `p + ..` in each `_b` call,
# `b_body` `_b`'s body lines IN ORDER (amd64: any number of its `const __m..i`
# lines, then the return), `setup` the per-call lines `__<s>` opens with
# before its `p` line (arm64: the two tables and their two loads, loaded ONCE
# per call and passed to `_b`, never loaded inside it). `<s>` is the dumper's
# (LEVEL_LAYERS); `vw` is a LITERAL per family (r224 CHECK-4, NEON V N3: the
# register width the B rule reads; arm64's 16 is the Q register, neon_v.md §9),
# and Level() FAILS when the dumper's vw differs: a levels.def vw plant would
# otherwise move the B rule here and in the kit together, unseen.
BLOCK = {
    "amd64": {
        "vw": 32,
        "include": "#include <immintrin.h>",
        "b_params": r"const unsigned char \*p",
        "b_args": r"",
        "b_body": [(r"^    const __m(?:256|128)i (?:x|b0|b1|bm|hn|bit) = _mm(?:256)?_\w+\(.*\);$", "+"),
                   (r"^    return [^\n]*;$", "1")],
        "setup": [],
    },
    "arm64": {
        "vw": 16,
        "include": "#include <arm_neon.h>",
        "b_params": r"const unsigned char \*p, uint8x16x2_t t, uint8x16_t b",
        "b_args": r", t, b",
        "b_body": [(r"^    const uint8x16_t x = vld1q_u8\(p\);$", "1"),
                   (r"^    const uint8x16_t y = vqtbl2q_u8\(t, vshrq_n_u8\(x, 3\)\);$", "1"),
                   (r"^    const uint8x16_t z = vqtbl1q_u8\(b, vandq_u8\(x, vdupq_n_u8\(7\)\)\);$", "1"),
                   (r"^    return vminvq_u8\(vtstq_u8\(y, z\)\) == 255;$", "1")],
        "setup": [r"^    static const unsigned char m\[32\] = \{ (?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d), ){31}"
                  r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d) \};$",
                  r"^    static const unsigned char bb\[16\] = \{ 1, 2, 4, 8, 16, 32, 64, 128, "
                  r"1, 2, 4, 8, 16, 32, 64, 128 \};$",
                  r"^    const uint8x16x2_t t = \{ \{ vld1q_u8\(m\), vld1q_u8\(m \+ 16\) \} \};$",
                  r"^    const uint8x16_t b = vld1q_u8\(bb\);$"],
    },
}
LEVEL_STAMP = re.compile(r"^#define \w+_(MEMFN_FORMS|SIMD_GUARDED_BYTES) (.*)$")


def block_rule(vw, k):
    """B for a stretch of K bytes at a level of register width vw (neon_v.md §3.4)."""
    return vw if k >= vw else 16


class Level:
    """One level layer's block shape: the family's BLOCK spellings around the
    dumper's stamp, the B rule from the dumper's vw."""
    def __init__(self, family, stamp, vw):
        sh = BLOCK[family]
        if int(vw) != sh["vw"]:
            sys.exit(f"wrap_shape_check: level {stamp} (family {family}): the dumper's vw {vw} is not "
                     f"BLOCK's literal {sh['vw']} (r224 CHECK-4)")
        self.family, self.stamp, self.vw = family, stamp, int(vw)
        self.include = sh["include"]
        self.token = f"span-vector@{stamp}"
        self.head = re.compile(r"^static inline __attribute__\(\(always_inline\)\) int (\w+_mf\d+_vs\d+)__"
                               + re.escape(stamp) + r"(_b)?\((?:(" + sh["b_params"] + r")|"
                               r"const unsigned char \*\w+, size_t \w+)\)$")
        self.b_body = [(re.compile(r), n) for r, n in sh["b_body"]]
        self.setup = [re.compile(r) for r in sh["setup"]]
        a = sh["b_args"]
        self.s_tail = [
            re.compile(r"^    const unsigned char \*p = \w+ \+ \w+(?: [+-] \d+)?;$"),
            re.compile(r"^    size_t i = 0;$"),
            re.compile(r"^    for \(; i \+ (\d+) < (\d+); i \+= (\d+)\) if \(!(\w+)__" + re.escape(stamp)
                       + r"_b\(p \+ i" + a + r"\)\) return 0;$"),
            re.compile(r"^    return (\w+)__" + re.escape(stamp) + r"_b\(p \+ \((\d+) - (\d+)\)" + a + r"\);$")]

    def check_b(self, body):
        """Problems of a `_b` body against the family's ordered line shape."""
        i = 0
        for r, n in self.b_body:
            c = 0
            while i < len(body) and r.match(body[i]) and (n == "+" or c < 1):
                i, c = i + 1, c + 1
            if c == 0:
                return [f"__{self.stamp}_b: line {i} {body[i][:70] if i < len(body) else 'END'!r} is not "
                        f"its {self.family} block shape"]
        if i != len(body):
            return [f"__{self.stamp}_b: extra line {body[i][:70]!r}"]
        return []

    def check_s(self, name, body):
        """Problems of a `__<s>` body: the setup lines, p, i, the loop and the
        flush, with B = the level's vw rule at the K both lines name."""
        want = self.setup + self.s_tail
        if len(body) != len(want):
            return [f"{name}__{self.stamp}: {len(body)} body lines, not {len(want)}"]
        for l, r in zip(body, want):
            if not r.match(l):
                return [f"{name}__{self.stamp}: line {l[:70]!r} is not its {self.family} block shape"]
        lm, fm = want[-2].match(body[-2]), want[-1].match(body[-1])
        b1, k1, b2, k2, b3 = int(lm.group(1)), int(lm.group(2)), int(lm.group(3)), int(fm.group(2)), int(fm.group(3))
        probs = []
        if lm.group(4) != name or fm.group(1) != name:
            probs.append(f"{name}__{self.stamp}: calls another site's _b")
        if k1 != k2 or not (b1 == b2 == b3 == block_rule(self.vw, k1)):
            probs.append(f"{name}__{self.stamp}: K {k1}/{k2} B {b1}/{b2}/{b3}, the level's rule "
                         f"(vw {self.vw}) says B {block_rule(self.vw, k1)}")
        return probs
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")



def v_shape(deny, dflt, level=None):
    """The default-vs-deny diff at a mover, in the declared shape (with the
    level block of `level`, a Level, where given). Returns (problems, calls, defs): `calls` the vs
    names called in the walk hunks, `defs` the selector names whose __body and
    selector heads were added."""
    probs, calls, defs = [], [], []
    tokens, includes, top_calls = 0, 0, set()
    with tempfile.TemporaryDirectory() as td:
        a, b = os.path.join(td, "deny.c"), os.path.join(td, "dflt.c")
        open(a, "wb").write(deny)
        open(b, "wb").write(dflt)
        out = subprocess.run(["diff", "-U0", a, b], capture_output=True).stdout
    lines = out.decode("utf-8", "surrogateescape").split("\n")
    i = 0
    while i < len(lines):
        m = HUNK.match(lines[i])
        if not m:
            i += 1
            continue
        oc = 1 if m.group(2) is None else int(m.group(2))
        nc = 1 if m.group(4) is None else int(m.group(4))
        old, new = [], []
        i += 1
        while i < len(lines) and not lines[i].startswith("@@"):
            if lines[i].startswith("-"):
                old.append(lines[i][1:])
            elif lines[i].startswith("+"):
                new.append(lines[i][1:])
            i += 1
        if oc == 0:                      # a pure insertion: the definitions
            heads = {}
            blk = None                   # [name, kind, body lines, "{" seen] of an open level function
            for l in new:
                if blk is not None:
                    if l == "{" and not blk[2] and not blk[3]:
                        blk[3].append(l)
                    elif l == "}":
                        nm, kind, body, _ = blk
                        probs.extend(level.check_b(body) if kind == "b" else level.check_s(nm, body))
                        blk = None
                    else:
                        blk[2].append(l)
                    continue
                dm = DEF_HEAD.match(l)
                lm = level.head.match(l) if level else None
                if dm:
                    heads.setdefault(dm.group(1), []).append("body" if dm.group(2) else "sel")
                elif lm:
                    kind = "b" if lm.group(2) else "s"
                    if (kind == "b") != (lm.group(3) is not None):
                        probs.append(f"{lm.group(1)}__{level.stamp}{lm.group(2) or ''}: parameters "
                                     f"not the {level.family} shape: {l[:100]!r}")
                    heads.setdefault(lm.group(1), []).append(f"{level.stamp}_{kind}")
                    blk = [lm.group(1), kind, [], []]
                elif level and l == level.include:
                    includes += 1
                elif not DEF_OTHER.match(l):
                    probs.append(f"inserted line outside the definitions: {l[:80]!r}")
                tm = re.match(r"^    return (\w+)__" + re.escape(level.stamp) + r"\((\w+), (\w+)\);$", l) \
                    if level else None
                if tm:
                    top_calls.add(tm.group(1))
            if blk is not None:
                probs.append(f"{blk[0]}: a level function not closed in its hunk")
            want = sorted(["body", "sel", f"{level.stamp}_s", f"{level.stamp}_b"]) if level else ["body", "sel"]
            for nm, kinds in heads.items():
                if sorted(kinds) != want:
                    probs.append(f"{nm}: definitions are {sorted(kinds)}, not {want}")
                defs.append(nm)
        elif level and oc == nc and all(LEVEL_STAMP.match(x) for x in old + new) and \
                [LEVEL_STAMP.match(x).group(1) for x in old] == [LEVEL_STAMP.match(x).group(1) for x in new]:
            for o, n in zip(old, new):           # the moved stamps
                mo, mn = LEVEL_STAMP.match(o), LEVEL_STAMP.match(n)
                if mo.group(1) == "MEMFN_FORMS":
                    to = [t for t in mo.group(2).strip('"').split(",") if t != "none"]
                    tn = mn.group(2).strip('"').split(",")
                    rest = list(tn)
                    for t in to:
                        if t in rest:
                            rest.remove(t)
                    if len(tn) != len(to) + len(rest) or any(t != level.token for t in rest):
                        probs.append(f"MEMFN_FORMS {mo.group(2)} -> {mn.group(2)}: not tokens of {level.token} added")
                    tokens += len(rest)
        elif oc == 1 and nc == 1:        # the walk line: stretch -> one call
            o, n = old[0].encode("utf-8", "surrogateescape"), new[0].encode("utf-8", "surrogateescape")
            ms = VCALL.findall(n)
            if len(ms) != 1:
                probs.append(f"a changed line holds {len(ms)} vector calls, not 1")
                continue
            mm = VCALL.search(n)
            pre, suf = n[:mm.start()], n[mm.end():]
            if not (o.startswith(pre) and o.endswith(suf) and len(o) > len(pre) + len(suf)
                    and not VCALL.search(o)):
                probs.append("the walk line changes more than the stretch -> one call")
            calls.append(mm.group(1).decode())
        else:
            probs.append(f"a hunk of {oc} old / {nc} new lines is not a V-site change")
    if sorted(calls) != sorted(defs) or len(set(calls)) != len(calls):
        probs.append(f"calls {sorted(calls)} vs definitions {sorted(defs)}: "
                     "not one call per defined site")
    if level and (tokens != len(defs) or top_calls != set(defs) or includes > 1):
        probs.append(f"{level.stamp} layer: {tokens} {level.token} token(s), selectors calling __{level.stamp} "
                     f"{sorted(top_calls)}, {includes} include line(s), for sites {sorted(defs)}")
    return probs, calls, defs




# ---- THE WALK MACRO's shape (walk-vector, R-64 U2', walk_vector.md §0.2) ----
# Checked by UNDOING the declared shape, never by reading diff hunks: every
# define line is cut out of the default artifact, each use is replaced by its
# define's body T, and the result must be the deny's artifact byte for byte.
# The stem <H> is `<p>_mf<h>_`, the name `<P>_MF<h>_WV` with <P> = <p>
# uppercased (checked per match, wv_stem_ok); the parameters and the
# arguments are spelled as the site's three names, LITERALLY (choice (i)).
# its use in the statement: `<UP>_MF<h>_WV(<H>s, <H>n, <H>c) ` (never the
# define line's own head, which reads the same: the lookbehind keeps out a
# match at the name's first byte, and `\b` one that starts INSIDE the name,
# `X_MF1_WV(` within `#define RX_MF1_WV(`, which calls_in counted, r415 F4)
WVCALL = re.compile(rb"(?<!#define )\b((\w+)_MF(\d+)_WV)\(((\w+)_mf\3_)s, \4n, \4c\) ")
# the inserted define line, whole: T is everything after the head, to the
# newline, and holds no `#` and no newline
WV_DEF = re.compile(rb"^#define ((\w+)_MF(\d+)_WV)\(((\w+)_mf\3_)s, \4n, \4c\) ([^\n#]*)\n", re.M)
# any text naming a walk macro (what must be gone once the shape is undone)
WV_ANY = re.compile(rb"_MF\d+_WV\b")


def wv_stem_ok(m):
    """The name's prefix is the stem's prefix uppercased (`RX_MF1_WV` <->
    `rx_mf1_`): a use or define of another site's stem is no match."""
    return m.group(2) == m.group(5).upper()


def wv_shape(deny, dflt, level=None):
    """The default-vs-deny relation at a walk-macro mover, in the declared
    shape (module docstring): (problems, calls, defs), the names used and
    the names defined. `level` is unused. Under a vector level (R-64 U3) the
    default arm is compiled with the walk's LEVEL rows denied (compile_pair,
    walk_level_denies): this shape is the MACRO's, at every target; the
    vector redefinition after it (bracket A, the level bodies, bracket B and
    its `#undef`/`#define` pair) is C18's, whose amended exclusivity lint and
    legs (b)-(d) read the ON text against OFF (simd_floor_check.py)."""
    probs, bodies = [], {}
    dm = [m for m in WV_DEF.finditer(dflt) if wv_stem_ok(m)]
    defs = [m.group(1).decode() for m in dm]
    for m in dm:
        bodies[m.group(1)] = m.group(6)
    cm = [m for m in WVCALL.finditer(dflt) if wv_stem_ok(m)]
    calls = [m.group(1).decode() for m in cm]
    if sorted(calls) != sorted(defs) or len(set(calls)) != len(calls):
        probs.append(f"uses {sorted(calls)} vs definitions {sorted(defs)}: not one use per defined site")
    undone = WV_DEF.sub(lambda m: b"" if wv_stem_ok(m) else m.group(0), dflt)
    undone = WVCALL.sub(lambda m: bodies.get(m.group(1), m.group(0)) if wv_stem_ok(m) else m.group(0),
                        undone)
    if WV_ANY.search(undone):
        probs.append("text naming a walk macro lies outside the declared define line and use")
    if undone != deny:
        dl, ul = deny.split(b"\n"), undone.split(b"\n")
        i = next((k for k in range(min(len(dl), len(ul))) if dl[k] != ul[k]), min(len(dl), len(ul)))
        probs.append(f"the default with its define lines cut and uses replaced by their bodies is not "
                     f"the deny's text (line {i + 1}: deny {dl[i][:70] if i < len(dl) else b'END'!r}, "
                     f"undone {ul[i][:70] if i < len(ul) else b'END'!r})")
    return probs, calls, defs


# ---- THE LOOP MACRO's shape (walk-loop, R-67 unit U1, walk_loop.md rev 2) ----
# Checked by UNDOING the declared shape, as the walk macro's: the six define
# lines are cut, the use is replaced by the `#else` arm's body with WT's body
# back in place of WT's use, and the result must be the deny's artifact byte
# for byte. Then the gcc arm is compared with the literal built here.
WLCALL = re.compile(rb"(?<!#define )\b((\w+)_MF(\d+)_WL)\(((\w+)_mf\3_)s, \4n, \4c, \4f\) ")
GNUC_IF = b"#if defined(__GNUC__) && !defined(__clang__)\n"
# THE BLOCK, found by its OWN lines (R-9, the kit manager's ruling; main agreed): the WT line, the `#if`, the two
# WL defines and the `#endif`, then at a vector level the PLACE CLAUSE's own bracket directly after it (R-7:
# `#undef WL` and the one-arm `#define`, a byte copy of the `#else` line). Named groups: up/lo the prefix upper
# and lower, h the handle, H `<H>` (`rx_mf1_`), wt WT's body, g the gcc arm, o the `#else` arm, pair the PLACE
# CLAUSE's two lines, o1 its one arm. The walk macro IN FORCE at the block is read separately (wl_wv_at): the last `#define` of
# the site's WV before the block, the base walk macro's or bracket B's redefinition under a vector level.
# THE ONE-ARM BLOCK (R-69 v2, P2, lane r69b; walk_bound.md rev 4 §2.5): where WT is `(1)` (w = d = 0) the kit
# writes no `#if`: the WT line, then the `#else` line alone, as WL's one `#define` (group g absent). Which sites
# take it is the one-arm clause's (wl_shape), read from WT's own body.
WL_BLOCK = re.compile(
    rb"^#define (?P<up>\w+)_MF(?P<h>\d+)_WT\((?P<H>(?P<lo>\w+)_mf(?P=h)_)s, (?P=H)n, (?P=H)c\) (?P<wt>[^\n]*)\n"
    rb"(?:" + re.escape(GNUC_IF) +
    rb"#define (?P=up)_MF(?P=h)_WL\((?P=H)s, (?P=H)n, (?P=H)c, (?P=H)f\) (?P<g>[^\n#]*)\n"
    rb"#else\n)?"
    rb"#define (?P=up)_MF(?P=h)_WL\((?P=H)s, (?P=H)n, (?P=H)c, (?P=H)f\) (?P<o>[^\n#]*)\n"
    rb"(?(g)#endif\n)"
    rb"(?P<pair>#undef (?P=up)_MF(?P=h)_WL\n"
    rb"#define (?P=up)_MF(?P=h)_WL\((?P=H)s, (?P=H)n, (?P=H)c, (?P=H)f\) (?P<o1>[^\n#]*)\n)?", re.M)
WV_LINE = rb"^(?:#undef %s\n)?#define %s\(%ss, %sn, %sc\) ([^\n]*)\n"
WL_GUARDED = re.compile(rb"^(#define \w+_SIMD_GUARDED_BYTES 0x)([0-9a-f]+)ULL$", re.M)


def wl_site_ok(m):
    """the block's prefix is its own `<H>` uppercased (the stem tie, as wv_stem_ok)"""
    return m.group("up") == m.group("lo").upper()


def wl_wv_at(text, m):
    """(base, in force, placed) for block m: the site's walk-macro BODIES, the first `#define` of its WV in the
    text and the last one before the block (None, None where none stands), and whether the block stands
    DIRECTLY after that in-force `#define` line (at file scope, where the kit writes it, walk_bound.md §2.3)."""
    wv = m.group("up") + b"_MF" + m.group("h") + b"_WV"
    H = re.escape(m.group("H"))
    rx = re.compile(WV_LINE % (re.escape(wv), re.escape(wv), H, H, H), re.M)
    before = [x for x in rx.finditer(text, 0, m.start())]
    if not before:
        return None, None, False
    return before[0].group(1), before[-1].group(1), before[-1].end() == m.start()


WL_ANY = re.compile(rb"_MF\d+_W[LT]\b")
# RAISE as the statement writes it directly before the loop macro's use (the
# kit's wf_raise: `if (C < k) C = k; `, or `if (C < FL + k) C = FL + k; `
# under an expression floor). Read from the USE's text, never from the kit's
# plan: where it stands C may exceed N at the use (N < k), so the gcc arm's
# start must be the clamped `S + (C < N ? C : N)` (R-12, r426 LOOP-1), and
# where it does not, the plain `S + C` (C <= N: the start LO does hold it).
WL_RAISED = re.compile(rb"if \(((\w+)_mf(\d+)_)c < (?:\1fl \+ )?\d+\) \1c = (?:\1fl \+ )?\d+; "
                       rb"((\w+)_MF\3_WL)\(\1s, \1n, \1c, \1f\) ")
# the walk macro's body as B-walk writes it, and the `#else` arm's bound
WV_WALK = re.compile(rb"^while \((\w+_mf\d+_)c( \+ (\d+))? < \1n && !\((.*)\)\) \1c\+\+; $")
WL_ELSE = re.compile(rb"^for \(;;\) \{ (\w+_MF\d+_WV)\((\w+_mf\d+_)s, \2n, \2c\) "
                     rb"if \(!\(\2c( \+ (\d+))? < \2n\)\) break; if (\w+_MF\d+_WT)\(\2s, \2n, \2c\) "
                     rb"\{ \2f = 1; break; \} \2c\+\+; \} $")
WALK_LOOP_CMPS = 4      # R-67's band, 1 to 4 written compares (walk_loop.md §3), written HERE


def wl_members(test, byte):
    """(written compares, compared constants, member set) of a walk's stop
    test `test` (bytes) over its byte expression `byte`, read from the text:
    the kit's set test ORs `x == k`, `x <= k`, `x >= k`, `(x >= a && x <= b)`."""
    e = test.replace(byte, b"x").decode()
    n = len(re.findall(r"<=|>=|==", e))
    ks = [int(k) for k in re.findall(r"(?:<=|>=|==) (\d+)", e)]
    if not re.fullmatch(r"[x0-9()<>=&| ]*", e):
        return n, ks, None
    f = eval("lambda x: " + e.replace("&&", " and ").replace("||", " or "))   # validated just above
    return n, ks, [x for x in range(256) if f(x)]


def wl_gcc_arm(wv_body, w, raised=False):
    """The gcc arm's literal (bytes) for a walk macro body `wv_body`, the
    `#else` arm's bound offset w, and whether RAISE stands before the use
    (`raised`: the start is clamped into [S, S + N]), or (None, why)."""
    m = WV_WALK.match(wv_body)
    if not m:
        return None, "the walk macro's body is not B-walk's (a table walk takes no loop macro)"
    H, d, test = m.group(1).decode(), int(m.group(3) or 0), m.group(4)
    byte = (f"{H}s[{H}c + {d}]" if d else f"{H}s[{H}c]").encode()
    n, ks, mem = wl_members(test, byte)
    if not 1 <= n <= WALK_LOOP_CMPS:
        return None, f"a loop macro at a walk of {n} compares (the band is 1 to {WALK_LOOP_CMPS})"
    if mem is None:
        return None, "the walk's stop test is not a compare chain over its byte"
    pb = f"{H}p[{d}]" if d else f"*{H}p"
    stop = test.replace(byte, pb.encode()).decode()
    wt = f"{H[:H.rindex('_mf')].upper()}_MF{H[H.rindex('_mf') + 3:-1]}_WT"
    start = f"{H}s + ({H}c < {H}n ? {H}c : {H}n)" if raised else f"{H}s + {H}c"
    def arm(lim_off, bound):
        lim = f"{H}s + {H}n" if not lim_off else f"{H}s + ({H}n > {lim_off} ? {H}n - {lim_off} : 0)"
        bnd = (f"if (!({H}c + {w} < {H}n)) break; " if w else f"if (!({H}c < {H}n)) break; ") if bound else ""
        return (f"{{ const unsigned char *{H}p = {start}, *{H}l = {lim}; for (; {H}p < {H}l; {H}p++) "
                f"{{ if (__builtin_expect(!({stop}), 1)) continue; {H}c = (size_t)({H}p - {H}s); "
                f"{bnd}if {wt}({H}s, {H}n, {H}c) {{ {H}f = 1; break; }} }} }} ").encode()
    # R-69: the STOP byte's bound in LIM (d), the WINDOW's on the stop path (w); R-67's first form
    # (the window's bound folded into LIM, no test) is returned too, so a fold is named as one
    return arm(d, True), arm(w, False)


def wl_class(dflt):
    """The CLASS of an artifact's first loop-macro site, read from its own text (walk macro d, `#else` w, RAISE
    before the use): 'raise', 'w=d=0', 'd=0<w', 'w=d>0', '0<d<w', or None where no WL block stands."""
    bm = [m for m in WL_BLOCK.finditer(dflt or b"") if wl_site_ok(m)]
    if not bm:
        return None
    m = bm[0]
    base = wl_wv_at(dflt, m)[0]
    wv, e = WV_WALK.match(base or b""), WL_ELSE.match(m.group("o"))
    if not wv or not e:
        return None
    if any(r.group(5) == r.group(2).upper() for r in WL_RAISED.finditer(dflt)):
        return "raise"
    d, w = int(wv.group(3) or 0), int(e.group(4) or 0)
    return "w=d=0" if w == d == 0 else "d=0<w" if d == 0 else "w=d>0" if w == d else "0<d<w"


# ---- THE HARD GATE'S PER-CLAUSE TABLE (R-10 item 4; r448 SHAPE-1..SHAPE-5) ----------------------------------
# Every clause of the walk-loop form (wl_shape's, the cell's, the witness's, the null's) by the words only it writes,
# and, per clause, ONE planted control that is red THROUGH it: the control's red clauses must be EXACTLY its declared
# set, which holds the clause, so deleting the clause (or weakening it) turns its own control into a failure even
# where another clause also reds the same text. Each control runs on CONTROL_WITNESS (d = w = 0 with a real test,
# since lane r69z1; `\d{8}` before) at the portable layout and
# at one vector target (VECTOR_CONTROL_TARGET: its walk is the level's, so the PLACE CLAUSE's pair stands); a clause
# one layout cannot hold (a pair at the portable layout) is N/A there, and says so. Edits are made on the default
# text (and on the deny's where the edit must not reach the undo); GUARDED_BYTES is kept as the kit counts it.
WL_CLAUSES = {
    "no-walk-macro": "is defined before the WL block",
    "place": "does not stand directly after the walk macro in force",
    "pair-dropped": "the one-arm WL pair does not stand directly after the block",
    "pair-at-scalar": "a one-arm WL pair where no vector level's walk is in force",
    "pair-copy": "the one-arm WL pair is not the #else line's byte copy",
    "else-arm": "the #else arm is not today's loop",
    "not-b-walk": "the walk macro's body is not B-walk's",
    "band": "a loop macro at a walk of",
    "not-chain": "the walk's stop test is not a compare chain",
    "bound-folded": "bound folded",
    "literal": "the gcc arm is not the design's literal",
    "one-arm": "P2's one-arm rule",
    "redefined": "is redefined between the WL block and its use",
    "uses": "not one use per defined site",
    "guarded": "bytes are not in the artifact's SIMD_GUARDED_BYTES",
    "stray": "lies outside the declared block and use",
    "undo": "is not the deny's text",
    "move-call": "moves=",
    "class": "witness lost its class",
    "holds": "its body does not hold",
    "no-move": "the witness does not move",
    "null-no-walk": "holds no walk macro",
    "null-text": "a text other than the deny's, at a null of the band",
}
CONTROL_WITNESS = "\\b[A-Z]"   # the controls' witness (d = w = 0, a real test: the gcc arm stands; lane r69z1)
CONTROL_CLASS = "w=d=0"
VECTOR_CONTROL_TARGET = "armv8-a"     # the one vector target the controls run at (R-10 item 4): the Mac's own family


def wl_fired(probs):
    """the WL_CLAUSES keys whose words stand in `probs` (a problem naming no clause is "?", never dropped)"""
    got = {k for k, v in WL_CLAUSES.items() for p in probs if v in p}
    if any(not any(v in p for v in WL_CLAUSES.values()) for p in probs):
        got.add("?")
    return got


def cell_probs(form, wtxt, dtxt):
    """(moves, problems) of one compiled default/deny pair: the cell's own clause, then the form's shape"""
    moves = wtxt != dtxt
    nc = calls_in(form, wtxt)
    probs = []
    if moves != (nc > 0) or calls_in(form, dtxt):
        probs.append(f"moves={moves} calls={nc} (the deny's artifact holds {calls_in(form, dtxt)})")
    if moves:
        probs += shape_diff(form, dtxt, wtxt)[0]
    return moves, probs


def witness_probs(form, ok, mv, wtxt, holds, what, wcls):
    """a witness cell's own clauses over its default text: its declared class (walk-loop), that it moves, and that
    its body holds the substring it names"""
    probs = []
    if form == "walk-loop" and wcls and wl_class(wtxt) != wcls:
        probs.append(f"witness lost its class: declared {wcls}, read {wl_class(wtxt)}")
    if form == "walk-loop":
        bm = WL_BLOCK.search(wtxt or b"")
        # the gcc arm's body; at a one-arm block (P2), the #else line and the walk macro in force there
        # (the BASE walk macro, the chain the witness names: under a vector level the one in force is the level's)
        body = (bm.group("g") or bm.group("o") + b" " + (wl_wv_at(wtxt, bm)[0] or b"")) if bm and wl_site_ok(bm) \
            else None
    else:
        body = WV_DEF.search(wtxt or b"")
        body = body.group(6) if body and wv_stem_ok(body) else None
    if not ok or not mv:
        probs.append("the witness does not move (compiled %s)" % ok)
    elif not body or holds.encode() not in body:
        probs.append(f"its body does not hold {holds!r} ({what})")
    return probs


def null_probs(wok, wtxt, dok, dtxt):
    """a null witness's clauses: it compiles, walks, and keeps the deny's text"""
    if not (wok and dok):
        return [f"does not compile (default {wok}, deny {dok})"]
    if b"_WV(" not in wtxt:
        return ["holds no walk macro (the null no longer walks)"]
    if b"_WL(" in wtxt or wtxt != dtxt:
        return ["a loop macro, or a text other than the deny's, at a null of the band"]
    return []


def _guarded_by(txt, delta):
    """txt with its SIMD_GUARDED_BYTES value moved by `delta` (as the kit would count an edited pair), width kept"""
    gm = WL_GUARDED.search(txt)
    if not gm:
        return txt
    v = b"%0*x" % (len(gm.group(2)), int(gm.group(2), 16) + delta)
    return txt[:gm.start(2)] + v + txt[gm.end(2):]


def wl_clause_controls(deny, dflt, layout, holds):
    r"""[(clause, control, declared red set, fired set or None where the edit did not apply)] over the `\d{8}`
    pair (deny, dflt) at `layout` ("portable" or "vector"); N/A rows are left out and listed by wl_clause_na."""
    bm = [m for m in WL_BLOCK.finditer(dflt) if wl_site_ok(m)]
    if not bm:
        return [("(no WL block)", f"the control's witness at the {layout} layout", {"-"}, None)]
    m = bm[0]
    g, o, H = m.group("g"), m.group("o"), m.group("H")
    pre = m.group("up") + b"_MF" + m.group("h")
    wv, wl = pre + b"_WV", pre + b"_WL"
    e = WL_ELSE.match(o)
    w = int(e.group(4) or 0) if e else 0
    base = wl_wv_at(dflt, m)[0] or b""
    use = WLCALL.search(dflt, m.end())
    block = dflt[m.start():m.end()]
    gnu = lambda arm: dflt[:m.start("g")] + arm + dflt[m.end("g"):]
    rows = []

    def row(clause, name, want, d, dn=None, form_cell=True, **kw):
        if d is None or (d == dflt and (dn is None or dn == deny)):
            rows.append((clause, name, want, None))
            return
        dn = deny if dn is None else dn
        mv, probs = cell_probs("walk-loop", d, dn)
        if kw.get("witness"):
            probs += witness_probs("walk-loop", True, mv, d, kw.get("holds", holds), "control", kw.get("cls", CONTROL_CLASS))
        rows.append((clause, name, want, wl_fired(probs)))

    def in_both(old, new):
        """the same one edit in the default and the deny (it must not reach the undo)"""
        return (dflt.replace(old, new, 1) if old in dflt else None), (deny.replace(old, new, 1) if old in deny else None)

    # wl_shape's clauses
    head = re.sub(rb"^(?:#undef|#define) " + re.escape(wv) + rb"\b[^\n]*\n", b"", dflt[:m.start()], flags=re.M)
    # (the site is skipped past this clause, so its use stays unreplaced: the stray clause and the undo red too)
    row("no-walk-macro", "(i) every walk-macro line ahead of the block cut", {"no-walk-macro", "stray", "undo"},
        head + dflt[m.start():])
    if use:
        ls = dflt.rfind(b"\n", 0, use.start()) + 1
        row("place", "the block moved into the function body", {"place"},
            dflt[:m.start()] + dflt[m.end():ls] + block + dflt[ls:])
    pair = m.group("pair")
    if layout == "vector":
        row("pair-dropped", "the PLACE CLAUSE's pair dropped (its GUARDED bytes with it)", {"pair-dropped"},
            _guarded_by(dflt[:m.start("pair")] + dflt[m.end("pair"):], -len(pair or b"")) if pair else None)
        o1 = m.group("o1") or b""
        cut1 = re.sub(rb"if \(!\(" + re.escape(H) + rb"c( \+ \d+)? < " + re.escape(H) + rb"n\)\) break; ", b"", o1,
                      count=1)
        row("pair-copy", "the one-arm's window bound cut (the LIVE loop at a vector level)", {"pair-copy"},
            _guarded_by(dflt[:m.start("o1")] + cut1 + dflt[m.end("o1"):], len(cut1) - len(o1))
            if pair and cut1 != o1 else None)
        gm = WL_GUARDED.search(dflt)
        row("guarded", "SIMD_GUARDED_BYTES written under the pair's bytes", {"guarded", "undo"},
            dflt[:gm.start(2)] + b"0" * len(gm.group(2)) + dflt[gm.end(2):] if gm and pair else None)
    else:
        row("pair-at-scalar", "a one-arm pair written where no level's walk is in force",
            {"pair-at-scalar", "guarded"},
            dflt[:m.end()] + b"#undef " + wl + b"\n#define " + wl + b"(" + H + b"s, " + H + b"n, " + H + b"c, "
            + H + b"f) " + o + b"\n" + dflt[m.end():] if not pair else None)
    # (the one-arm too, at a vector level, so it stays the #else line's copy; the site is skipped past this clause)
    oe = o.replace(H + b"c++; } ", b"} ", 1)
    row("else-arm", "the #else arm's advance cut", {"else-arm", "stray", "undo"},
        _guarded_by(dflt[:m.start()] + block.replace(o, oe) + dflt[m.end():], len(oe) - len(o) if pair else 0)
        if e and oe != o else None)
    bl = b"#define " + wv + b"(" + H + b"s, " + H + b"n, " + H + b"c) " + base + b"\n"
    def wv_edit(nb):
        d, dn = in_both(bl, b"#define " + wv + b"(" + H + b"s, " + H + b"n, " + H + b"c) " + nb + b"\n")
        return d, dn
    d, dn = wv_edit(base.replace(b"while (", b"while  (", 1))
    row("not-b-walk", "the walk macro's body not B-walk's (both texts)", {"not-b-walk"}, d, dn)
    tm = WV_WALK.match(base)
    byte = tm.group(1) + b"s[" + tm.group(1) + b"c]" if tm and not tm.group(3) else None
    if tm and byte:
        t5 = b"(" + tm.group(4) + b" || " + b" || ".join(byte + b" == %d" % k for k in (1, 2, 3)) + b")"
        d, dn = wv_edit(base.replace(tm.group(4), t5, 1))
        row("band", "the walk's stop test at five compares (both texts)", {"band"}, d, dn)
        tc = b"(" + tm.group(4) + b" || " + byte + b" == K)"
        d, dn = wv_edit(base.replace(tm.group(4), tc, 1))
        row("not-chain", "the walk's stop test not a compare chain (both texts)", {"not-chain"}, d, dn)
    folded = wl_gcc_arm(base, w)[1] if tm else None
    row("bound-folded", "the gcc arm written as R-67's first form (S6075's text)", {"bound-folded"},
        gnu(folded) if folded else None)
    cut = re.sub(rb"if \(!\(" + re.escape(H) + rb"c( \+ \d+)? < " + re.escape(H) + rb"n\)\) break; ", b"", g, count=1)
    if not w:   # at w = 0 the bound cut IS R-67's fold (bound-folded's control): the literal's cuts the hint (S5991's)
        cut = re.sub(rb"if \(__builtin_expect\(!\((.*?)\), 1\)\) continue; ", rb"if (!(\1)) continue; ", g, count=1)
    row("literal", "the gcc arm's window bound cut" if w else "the gcc arm's hint cut (w = 0)", {"literal"},
        gnu(cut) if cut != g else None)
    # P2 (R-69 v2): the gcc arm dropped at a site whose WT is not (1): the one-arm clause alone (the undo still holds)
    two = GNUC_IF + b"#define " + wl + b"(" + H + b"s, " + H + b"n, " + H + b"c, " + H + b"f) " + g + b"\n#else\n"
    row("one-arm", "the gcc arm dropped at a test site (the control's WT is not (1))", {"one-arm"},
        dflt[:m.start()] + block.replace(two, b"", 1).replace(b"#endif\n", b"", 1) + dflt[m.end():]
        if g and two in block and m.group("wt") != b"(1)" else None)   # the BLOCK's #endif (lane r69z1: not the file's first)
    if use:
        redef = b"#undef " + wv + b"\n#define " + wv + b"(" + H + b"s, " + H + b"n, " + H + b"c) " + base + b"\n"
        after = dflt[m.end():m.end() + 160]
        at = deny.find(after) if after else -1
        row("redefined", "(iii) the walk macro redefined between the block and the use (both texts)", {"redefined"},
            dflt[:m.end()] + redef + dflt[m.end():] if at >= 0 else None,
            deny[:at] + redef + deny[at:] if at >= 0 else None)
        row("uses", "the use written twice", {"uses", "undo"},
            dflt[:use.end()] + use.group(0) + dflt[use.end():])
    row("stray", "a loop macro's name outside the block and the use (both texts)", {"stray"},
        dflt + b"/* " + wl + b" */\n", deny + b"/* " + wl + b" */\n")
    # SHAPE-1: the bound written from d in EVERY WL arm (gcc, #else, the one-arm), literal and arms consistent:
    # only the undo sees it (the deny keeps wf_bound's w)
    if w:
        bw = b"if (!(" + H + b"c + %d < " % w + H + b"n)) break; "
        b0 = b"if (!(" + H + b"c < " + H + b"n)) break; "
        nb = block.replace(bw, b0)
        row("undo", "the window bound written from d (0) in every WL arm (SHAPE-1's fear class)", {"undo"},
            _guarded_by(dflt[:m.start()] + nb + dflt[m.end():], -(block.count(bw) - 1) * (len(bw) - len(b0))
                        if pair else 0) if nb != block else None)
    else:       # w = 0 (lane r69z1): the undo's own control edits WT's body (the test both arms name) in the default
        wtl = m.group("wt")
        row("undo", "WT's body edited (not the deny's test)", {"undo"},
            dflt[:m.start("wt")] + wtl + b" " + dflt[m.end("wt"):] if wtl else None)
    # the cell's, the witness's and the null's clauses
    row("move-call", "a mover holding no loop macro's use", {"move-call", "undo"},
        deny + b"/* moved */\n")
    rows.append(("class", "the witness declared at another class", {"class"},
                 wl_fired(witness_probs("walk-loop", True, True, dflt, holds, "control", "w=d>0"))))
    stopb = g.replace(b"*" + H + b"p", H + b"p[0]")
    rows.append(("holds", "the witness's body without the substring it names", {"holds"},
                 wl_fired(witness_probs("walk-loop", True, True, gnu(stopb), holds, "control", CONTROL_CLASS))
                 if stopb != g else None))
    rows.append(("no-move", "a witness that does not move", {"no-move"},
                 wl_fired(witness_probs("walk-loop", True, False, deny, holds, "control", "")) ))
    rows.append(("null-no-walk", "a null with no walk macro", {"null-no-walk"},
                 wl_fired(null_probs(True, deny.replace(b"_WV(", b"_XV("), True, deny))))
    rows.append(("null-text", "a null holding the loop macro", {"null-text"},
                 wl_fired(null_probs(True, dflt, True, deny))))
    return rows


def wl_clause_na(layout):
    """the clauses one layout cannot hold, by name (their control runs at the other layout)"""
    return ["pair-at-scalar"] if layout == "vector" else ["pair-dropped", "pair-copy", "guarded"]


def wl_shape(deny, dflt, level=None):
    """The default-vs-deny relation at a loop-macro mover (module docstring):
    (problems, calls, defs). `level` is unused: a vector level is READ from the text, by the walk macro in
    force at the block (wl_wv_at), never taken from the caller."""
    probs, arms = [], {}
    bm = [m for m in WL_BLOCK.finditer(dflt) if wl_site_ok(m)]
    defs = [(m.group("up") + b"_MF" + m.group("h") + b"_WL").decode() for m in bm]
    raised = {m.group(4) for m in WL_RAISED.finditer(dflt) if m.group(5) == m.group(2).upper()}
    for m in bm:
        pre = m.group("up") + b"_MF" + m.group("h")
        name, wt, wv, H = pre + b"_WL", pre + b"_WT", pre + b"_WV", m.group("H")
        base, force, placed = wl_wv_at(dflt, m)
        if base is None:
            probs.append(f"{name.decode()}: no walk macro {wv.decode()} is defined before the WL block")
            continue
        if not placed:
            probs.append(f"{name.decode()}: the WL block does not stand directly after the walk macro in force "
                         f"(its file-scope place, walk_bound.md §2.3)")
        vector = force != base
        one = m.group("g") is None
        # a ONE-ARM block (WT (1), P2) takes no pair at a vector level: its one `#define` IS the #else line, which
        # names WV, and bracket B's WV is the level's walk (wf_loop_define: "none is written there"; lane r69z1
        # found this clause red at every vector target on P2's own witnesses, ba9473e61 included)
        if vector and not m.group("pair") and not one:
            probs.append(f"{name.decode()}: a vector level's walk is in force and the one-arm WL pair does not "
                         f"stand directly after the block (the PLACE CLAUSE, R-7)")
        if not vector and m.group("pair"):
            probs.append(f"{name.decode()}: a one-arm WL pair where no vector level's walk is in force")
        if m.group("pair") and m.group("o1") != m.group("o"):
            probs.append(f"{name.decode()}: the one-arm WL pair is not the #else line's byte copy")
        e = WL_ELSE.match(m.group("o"))
        if not e or e.group(1) != wv or e.group(5) != wt:
            probs.append(f"{name.decode()}: the #else arm is not today's loop through the walk macro and WT")
            continue
        arms[name] = m.group("o").replace(b"if " + wt + b"(" + H + b"s, " + H + b"n, " + H + b"c) {",
                                          b"if " + m.group("wt") + b" {", 1)
        if one != (m.group("wt") == b"(1)"):
            probs.append(f"{name.decode()}: P2's one-arm rule: WT is {m.group('wt')[:60]!r} and the block "
                         f"{'has no' if one else 'has a'} gcc arm (one arm exactly where WT is (1))")
        want, folded = wl_gcc_arm(base, int(e.group(4) or 0), name in raised)
        if one:
            pass                # no gcc arm: no literal to compare (the walk is the #else line's)
        elif want is None:
            probs.append(f"{name.decode()}: {folded}")
        elif m.group("g") == folded and folded != want:
            probs.append(f"{name.decode()}: bound folded: the gcc arm is R-67's first form (the window's bound "
                         f"in the limit, no test on the stop path), not the design's literal")
        elif m.group("g") != want:
            probs.append(f"{name.decode()}: the gcc arm is not the design's literal: "
                         f"{m.group('g')[:160]!r} vs {want[:160]!r}")
        use = WLCALL.search(dflt, m.end())
        if use and re.search(rb"^(?:#undef|#define) " + re.escape(wv) + rb"\b", dflt[m.end():use.start()], re.M):
            probs.append(f"{name.decode()}: the walk macro {wv.decode()} is redefined between the WL block and its use")
    cm = [m for m in WLCALL.finditer(dflt) if m.group(2) == m.group(5).upper()]
    calls = [m.group(1).decode() for m in cm]
    if sorted(calls) != sorted(defs) or len(set(calls)) != len(calls):
        probs.append(f"uses {sorted(calls)} vs definitions {sorted(defs)}: not one use per defined site")
    undone = WL_BLOCK.sub(lambda m: b"" if wl_site_ok(m) else m.group(0), dflt)
    # the PLACE CLAUSE's pairs are GUARDED text (they stand for no SIMD-off text, limits.md §8.3¶1): the
    # artifact's `<UP>_SIMD_GUARDED_BYTES` counts them, so the undo takes their bytes off that count
    pb = sum(len(m.group("pair")) for m in bm if m.group("pair"))
    if pb:
        gm = WL_GUARDED.search(undone)
        if not gm or int(gm.group(2), 16) < pb:
            probs.append(f"the one-arm WL pairs' {pb} bytes are not in the artifact's SIMD_GUARDED_BYTES")
        else:
            v = b"%0*x" % (len(gm.group(2)), int(gm.group(2), 16) - pb)
            undone = undone[:gm.start(2)] + v + undone[gm.end(2):]
    undone = WLCALL.sub(lambda m: arms.get(m.group(1), m.group(0)) if m.group(2) == m.group(5).upper()
                        else m.group(0), undone)
    if WL_ANY.search(undone) or undone.count(GNUC_IF) != deny.count(GNUC_IF):
        probs.append("text naming a loop macro, or R-67's condition line, lies outside the declared block and use")
    if undone != deny:
        dl, ul = deny.split(b"\n"), undone.split(b"\n")
        i = next((k for k in range(min(len(dl), len(ul))) if dl[k] != ul[k]), min(len(dl), len(ul)))
        probs.append(f"the default with its loop block cut and its use replaced by the #else arm is not "
                     f"the deny's text (line {i + 1}: deny {dl[i][:70] if i < len(dl) else b'END'!r}, "
                     f"undone {ul[i][:70] if i < len(ul) else b'END'!r})")
    return probs, calls, defs


# ---- THE FORMS ---------------------------------------------------------------
# name -> (its deny's option name, its call (bytes regex), its shape function)
FORMS = {
    "span-vector": ("span-vector", VCALL, v_shape),
    "walk-vector": ("walk-vector", WVCALL, wv_shape),
    "walk-loop": ("walk-loop", WLCALL, wl_shape),
}
# the options a form's DEFAULT arm is compiled with: walk-vector's default is
# read with the loop slot denied, so its diff stays the walk macro's alone
# (walk_loop.md §9; the deny `no-walk-vector` empties both slots)
DEFAULT_EXTRA = {"walk-vector": ["--memfn=no-walk-loop"]}


def shape_diff(form, deny, dflt, level=None):
    """(problems, calls, defs) of form `form`'s default-vs-deny diff."""
    return FORMS[form][2](deny, dflt, level)


def calls_in(form, text):
    """How many of the form's calls artifact `text` (bytes) holds."""
    return len(FORMS[form][1].findall(text))


# ---- THE MAKE-TIER ARM (walk-vector) ---------------------------------------
# THE FLOORS, per encoding at the default layer over the whole corpus
# (--every 1, AT the measure; under --every K > 1 NO floor, memfn_arm.py's
# rule: a 1/K sample of 122 utf8 movers can hold 0 at K = 100, so a scaled
# floor reds a clean tree (r415 F5); the WITNESSES, run at any K, carry the
# reach then): MEASURED by lane r64u2p on its tip build (gcc-16, the walk macro;
# base 1c85db268's corpus, 6739 byte / 6813 utf8 compiled patterns: 411 / 122
# movers, every one in the declared shape; the same counts as
# tests/axes/memfn_arm.py's walk-vector DIFFER cells and emit_sweep's
# one-binary arm). Lane r64u2's 407 / 120 were the same slot over its own,
# smaller corpus (6297 / 6371). A move is a re-pin with its reason.
FLOORS = {("walk-vector", "byte"): 411, ("walk-vector", "utf8"): 122,
          # walk-loop: MEASURED by lane r67u1 on its tip build (gcc-16; the
          # corpus of a8c7020f0): the movers of the loop slot at the default
          # layer, every one in the declared shape. A move is a re-pin with its reason.
          # (--every 1, 6803 byte / 6877 utf8 compiled patterns, 2026-12-30): 214 / 104.
          # RE-PINNED by lane r69build (R-69, walk_bound.md §6.2; gcc-16, 2027-01-01) at the re-based tip:
          # 222 / 108 over 6906 byte / 6977 utf8 compiled patterns, every one in the mended shape (the
          # corpus grew with main since R-67's count; the band and d >= 0 rule are R-67's, unchanged).
          # RE-PINNED by lane r69z1 (R-69 v2 at class z, R-1; gcc-16, 2027-01-02): 190 / 73 over 6906 byte / 6977
          # utf8 compiled patterns: the row admits d = w = 0 sites only, so the w > 0 movers (32 byte) keep today's
          # loop (r69z1_report.md's census: 183 one-arm + 7 real-test z sites at byte).
          ("walk-loop", "byte"): 190, ("walk-loop", "utf8"): 73}
ENCS = {"byte": [], "utf8": ["-e", "utf8"]}
# THE WITNESSES, each compiled at every --list-cpu-targets target row: the
# pattern, its flags, and a substring its body's statement must hold (the
# search row it names: B-walk's `while (`, B-walk-table's stop table `_st[`).
WITNESSES = {"walk-vector": [
    ("\\d{8}", ["--no-captures"], "while (", "B-walk, d = 0"),
    ("\\w", ["--no-captures"], "_st[", "B-walk-table (R-62), d = 0"),
    ("([a-z]{2})[0-9]", ["--features", "all,bool-ops", "--no-captures"], "+ 2 < ", "B-walk, d = 2"),
    ("\\d{30}", ["--no-captures"], "while (", "B-walk beside a vector span (R-47's V)"),
], "walk-loop": [   # the substring is the gcc arm's (walk_loop.md §2.1; walk_bound.md §2, §6.2); the 5th
                    # field is the witness's declared CLASS, read back from its artifact (wl_class). A w = d = 0
                    # witness's is the ONE arm's text since P2 (R-69 v2; walk_bound.md rev 4): the #else line and
                    # the walk macro in force, so its chain is the walk macro's over `s[c]`
    # R-69 v2 at class z (lane r69z1, R-1): the row admits d = w = 0 only; the controls' witness is a REAL window
    # test there (the gcc arm stands), `\b[A-Z]` (tests/shown/group_shapes.rxt); the w > 0 witnesses are NULLS below
    ("\\b[A-Z]", ["--no-captures"], "(*rx_mf1_p >= 65 && *rx_mf1_p <= 90)", "the chain, d = w = 0, a real test", "w=d=0"),
    ("(?<![a-c])\\d", ["--no-captures"], "(*rx_mf1_p >= 48 && *rx_mf1_p <= 57)",
     "the chain, d = w = 0, a lookbehind test (tests/ucp/ctxnode.rxt)", "w=d=0"),
    ("(?:[.!?])", ["--no-captures"], "rx_mf1_s[rx_mf1_c] == 33 || rx_mf1_s[rx_mf1_c] == 46 || rx_mf1_s[rx_mf1_c] == 63",
     "the chain at three compares (n0569's set; R-67's bit test left, walk_bound.md §3.1)", "w=d=0"),
    ("[^ac]", ["--no-captures"], "rx_mf1_s[rx_mf1_c] <= 96 || rx_mf1_s[rx_mf1_c] == 98 || rx_mf1_s[rx_mf1_c] >= 100",
     "the chain over the non-members' compares (R-67's negated bit test left)", "w=d=0"),
    # R-9 (RECHECK-1): constants within 64 values, members and non-members not: the chain, never a wrapped mask
    ("[\\xbe\\xc3\\xc8-\\xff]", ["--no-captures"], "!((rx_mf1_s[rx_mf1_c] == 190 || rx_mf1_s[rx_mf1_c] == 195 || rx_mf1_s[rx_mf1_c] >= 200))",
     "a mixed set: the chain (tests/memfn/walkloop_mixed.rxt pins its answers)", "w=d=0"),
    # R-12 (r426 LOOP-1): a RAISE site (a leading \b, a core offset < 0): the start clamped into [S, S + N]
    ("\\b[\\xc7-\\xff]", ["--features", "all"], "rx_mf1_s + (rx_mf1_c < rx_mf1_n ? rx_mf1_c : rx_mf1_n)",
     "a RAISE site at d = w = 0: the clamped start (lane r69z1; g0008 `\\b[\\xc7-\\xff][A-Z]`, w = 1, is a null)", "raise"),
    # R-69 (walk_bound.md §6.2): the bound written where w = d = 0
    ("[ab]|[cd]", ["--no-captures"], "if (!(rx_mf1_c < rx_mf1_n)) break; if RX_MF1_WT(",
     "w = d = 0: the window's bound written on the stop path too (one form, R-2 item 2)", "w=d=0"),
]}

# walk-loop's NULLS (pattern, what): today's text where the loop slot must not hold.
NULL_WITNESSES = [
    ("[jkxzq][a-z]", "five compares, outside the band 1 to 4"),
    # R-69 v2 at class z (lane r69z1, R-1): a window whose bound lies past the candidate (w > 0) keeps today's text
    # (job 114's class c.wd FAILED; the text's home is ba9473e61): R-69's former witnesses, one per w > 0 class
    ("\\d{8}", "w > 0, d = 0 < w (class c.wd): today's loop"),
    ("[a-z]{2}[A-Z]", "w = d = 2: today's loop"),
    ("[a-z][QXZ][a-z][a-z]", "d = 1 < w = 3 (class c.wd): today's loop"),
    ("\\b[\\xc7-\\xff][A-Z]", "a RAISE site at w = 1: today's loop"),
    ("[A-Za-z0-9]", "six compares: byte-table's table walk (R-4: table walks keep today's text)"),
]


def targets(pcrec, timeout):
    """The `target` rows of `--list-cpu-targets` (their names)."""
    out = subprocess.run([pcrec, "--list-cpu-targets"], capture_output=True, timeout=timeout).stdout
    return [l.split("\t")[1] for l in out.decode().splitlines() if l.startswith("target\t")]


_LEVEL_DENIES = {}


def walk_level_denies(pcrec, timeout=60):
    """The `--memfn=` flag denying every walk LEVEL row, read from pcrec's own
    `--list-axes` (rows `walk-vector-<level>`, kind deny, layer simd), never a
    copied list; at least the three of R-64 U3 (w32, w16, q16), else it raises."""
    if pcrec not in _LEVEL_DENIES:
        out = subprocess.run([pcrec, "--list-axes"], capture_output=True, timeout=timeout).stdout.decode()
        names = [l.split("\t")[0] for l in out.splitlines()
                 if re.match(r"walk-vector-\w+\tdeny\t[^\t]*\tsimd\t", l)]
        if len(names) < 3:
            raise RuntimeError("--list-axes lists %d walk level denies %r, under 3" % (len(names), names))
        _LEVEL_DENIES[pcrec] = "--memfn=" + ",".join("no-" + n for n in names)
    return _LEVEL_DENIES[pcrec]


def memfn_one(flags):
    """`flags` with every `--memfn=` word list joined into ONE flag at the first one's place:
    across two `--memfn=` flags the later WINS (cli.md §1.16¶4), so two of them would drop
    the first's words (the B0 re-base joined U3's level denies and R-67's DEFAULT_EXTRA as two
    flags, and the level denies were lost: this form read red at every vector target)."""
    words = [w for f in flags if f.startswith("--memfn=") for w in f[len("--memfn="):].split(",") if w]
    out, put = [], False
    for f in flags:
        if not f.startswith("--memfn="):
            out.append(f)
        elif not put:
            out.append("--memfn=" + ",".join(words))
            put = True
    return out


def compile_pair(es, pcrec, form, pat, flags, timeout):
    """(ok_default, default text, ok_deny, deny text) from one binary. At a
    vector target the walk's default arm denies its level rows (wv_shape).
    Each side's `--memfn=` words go in one flag (memfn_one)."""
    deny = ["--memfn=no-" + FORMS[form][0]]
    if form == "walk-vector" and any(f.startswith("-fmemfn-simd=") for f in flags):
        flags = flags + [walk_level_denies(pcrec, timeout)]
    wok, wtxt, _ = es.compile_stream_c(pcrec, pat, timeout, extra=memfn_one(flags + DEFAULT_EXTRA.get(form, [])))
    dok, dtxt, _ = es.compile_stream_c(pcrec, pat, timeout, extra=memfn_one(flags + deny))
    return wok, wtxt, dok, dtxt


def check_one(es, pcrec, form, pat, flags, timeout):
    """(compiled, moves, problems, default text) of one cell."""
    wok, wtxt, dok, dtxt = compile_pair(es, pcrec, form, pat, flags, timeout)
    if wok != dok:
        return True, True, ["one arm refuses, the other compiles"], None
    if not wok:
        return False, False, [], None
    moves, probs = cell_probs(form, wtxt, dtxt)
    return True, moves, probs, wtxt


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pcrec", required=True)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))))
    ap.add_argument("--form", default="walk-vector", choices=["walk-vector", "walk-loop"])
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--target", default="",
                    help="run the corpus cells at this -fmemfn-simd target too (a lane's movers "
                         "census; the floors are the default layer's and stand, the walk "
                         "macro renders no level at U2')")
    args = ap.parse_args()
    sys.path.insert(0, os.path.join(args.root, "scripts"))
    import emit_sweep as es
    fails, passed = [], 0
    pats = es.distinct_patterns(es.enumerate_corpus(args.pcrec, args.root, 60), args.every)
    if not pats:
        fails.append("[wrap-shape-population] the corpus enumeration is empty")
    for en, ef in ENCS.items():
        if args.target:
            ef = ef + ["-fmemfn-simd=" + args.target]
        n = movers = 0
        with cf.ThreadPoolExecutor(args.jobs) as ex:
            for pat, (ok, mv, probs, _) in zip(pats, ex.map(
                    lambda p: check_one(es, args.pcrec, args.form, p, ef, args.timeout), pats)):
                n += ok
                movers += mv
                for pr in probs:
                    fails.append(f"[wrap-shape-{en}] {pat!r}: {pr}")
        fl = FLOORS[(args.form, en)]
        if fl is None and args.every == 1:
            fails.append(f"[wrap-shape-{en}] no floor pinned for {args.form} (measured: {movers})")
        fl = fl or 0
        need = fl if args.every == 1 else 0
        print(f"wrap shape {args.form} {en}: compiled={n} movers={movers} floor={need} (every {args.every}"
              + ("" if args.every == 1 else ": a sample, no floor; the witnesses carry the reach") + ")")
        if n == 0:
            fails.append(f"[wrap-shape-{en}] population 0: the cell compiled nothing")
        elif movers < need:
            fails.append(f"[wrap-shape-{en}] movers {movers} below the floor {need}")
        else:
            passed += 1
    tg = targets(args.pcrec, args.timeout)
    if len(tg) < 4:
        fails.append(f"[wrap-shape-targets] --list-cpu-targets lists {len(tg)} target rows, under 4")
    wcells = 0
    wits = WITNESSES[args.form]
    for t in tg:
        for pat, fl, holds, what, *wcls in wits:
            wcells += 1
            flags = fl + ["-fmemfn-simd=" + t]
            ok, mv, probs, wtxt = check_one(es, args.pcrec, args.form, pat.encode(), flags, args.timeout)
            probs += witness_probs(args.form, ok, mv, wtxt, holds, what, wcls[0] if wcls else None)
            if probs:
                fails += [f"[wrap-shape-witness] {pat} at {t} ({what}): {pr}" for pr in probs]
            else:
                passed += 1
    # THE NULL WITNESSES (walk-loop only, R-67's nulls, walk_loop.md §3): a walk
    # outside the band (five compares) and a table walk keep today's text:
    # each compiles, holds a walk macro, no loop macro, and equals its deny's
    # artifact byte for byte, at every target. A sample run (--every K) then
    # still sees a band that grew (S5995) or a table walk taken in.
    for t in (tg if args.form == "walk-loop" else []):
        for pat, what in NULL_WITNESSES:
            wcells += 1
            flags = ["--no-captures", "-fmemfn-simd=" + t]
            wok, wtxt, dok, dtxt = compile_pair(es, args.pcrec, args.form, pat.encode(), flags, args.timeout)
            probs = null_probs(wok, wtxt, dok, dtxt)
            if probs:
                fails += [f"[wrap-shape-null] {pat} at {t} ({what}): {pr}" for pr in probs]
            else:
                passed += 1
    # THE WALK-LOOP CONTROLS (walk_bound.md §6.2; R-10 item 4): the per-clause table (WL_CLAUSES) on `\d{8}` at the
    # portable layout and at VECTOR_CONTROL_TARGET, each control red by EXACTLY its declared clauses; then the two
    # class-bound controls at the d > 0 witness (the bound cut, LIM written with w: at d = 0 LIM is one text either
    # way). A control that reads other than declared means a clause cannot fail there, or fails through another.
    if args.form == "walk-loop":
        d8 = next(x for x in wits if x[0] == CONTROL_WITNESS)
        seen = collections.Counter()
        for layout, lflags in (("portable", []), ("vector", ["-fmemfn-simd=" + VECTOR_CONTROL_TARGET])):
            wok, wtxt, dok, dtxt = compile_pair(es, args.pcrec, args.form, d8[0].encode(), d8[1] + lflags,
                                                args.timeout)
            for clause, name, want, got in wl_clause_controls(dtxt or b"", wtxt or b"", layout, d8[2]):
                seen[clause] += 1
                tag = f"[{clause}] {name} at {layout}"
                if got is None:
                    fails.append(f"[wrap-shape-control] {tag}: did not apply")
                elif got != want:
                    fails.append(f"[wrap-shape-control] {tag}: red by {sorted(got) or 'nothing'}, declared "
                                 f"{sorted(want)} (the clause cannot fail there, or fails through another)")
                else:
                    passed += 1
                    print(f"wrap shape control {tag}: red by {sorted(got)}, as declared")
            for clause in wl_clause_na(layout):
                print(f"wrap shape control [{clause}] at {layout}: N/A (the layout holds no such text)")
            # (ii) the layout as built reads green (the rule admits what the kit writes)
            mv, probs = cell_probs(args.form, wtxt or b"", dtxt or b"")
            if probs or not mv:
                fails.append(f"[wrap-shape-control] (ii) the {layout} layout as built: {probs[:2]} (moves {mv})")
            else:
                passed += 1
                print(f"wrap shape control (ii) the {layout} layout as built: green, as it must be")
        missing = sorted(k for k in WL_CLAUSES if not seen[k])
        if missing:
            fails.append(f"[wrap-shape-control] clauses with no control at either layout: {missing}")
        for pat, fl, _h, _w, cls in [x for x in wits if x[4] == "0<d<w"]:
            wok, wtxt, dok, dtxt = compile_pair(es, args.pcrec, args.form, pat.encode(), fl, args.timeout)
            bm = [m for m in WL_BLOCK.finditer(wtxt or b"") if wl_site_ok(m)]
            if not bm:
                fails.append(f"[wrap-shape-control] no WL block at the {cls} witness {pat}")
                continue
            m = bm[0]
            g, H = m.group("g"), m.group("H")
            w = int(WL_ELSE.match(m.group("o")).group(4) or 0)
            cut = re.sub(rb"if \(!\(" + re.escape(H) + rb"c( \+ \d+)? < " + re.escape(H) + rb"n\)\) break; ", b"",
                         g, count=1)
            limw = re.sub(rb"\*" + re.escape(H) + rb"l = [^;]*;", lambda _: b"*" + H + b"l = " + H + b"s + (" + H
                          + b"n > %d ? " % w + H + b"n - %d : 0);" % w, g, count=1)
            for name, arm in (("the bound cut", cut), ("LIM written with w", limw)):
                got = wl_fired(cell_probs(args.form, wtxt[:m.start("g")] + arm + wtxt[m.end("g"):], dtxt)[1]) \
                    if arm != g else None
                if got == {"literal"}:
                    passed += 1
                    print(f"wrap shape control [literal] {name} ({cls}) at {pat}: red by ['literal'], as declared")
                else:
                    fails.append(f"[wrap-shape-control] [literal] {name} ({cls}) at {pat}: red by {got}")
    # the witness cells ran, all of them (r411 CHECKERS-2): an emptied or cut
    # WITNESSES list must not read as a clean pass. The literal 4 is the
    # list's size at U2 (kept at U2'), written by hand.
    nulls = len(NULL_WITNESSES) if args.form == "walk-loop" else 0
    print(f"wrap shape witnesses: {wcells} cells ({len(wits)} witnesses + {nulls} nulls x {len(tg)} targets)")
    if len(wits) < 4 or wcells != (len(wits) + nulls) * len(tg):
        fails.append(f"[wrap-shape-witness-count] {wcells} witness cells ran, "
                     f"{len(wits)} witnesses (at least 4) x {len(tg)} targets expected")
    for f in fails[:40]:
        print("FAIL: " + f)
    print(f"checks passed: {passed}")
    print(f"checks failed: {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
