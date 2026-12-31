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
      artifact with two walk sites or at U3.

  skip-floor (R-68 unit (a), hop_limits.md rev 3 section 2.6 and 2.8; deny
      `--memfn=no-skip-floor`): NOT a wrapping form, the same arm over the
      same corpus: the hop's shortest window. Its "call" is a SHORT HOP, a
      D-hors site (`<H>sh[256]`) whose probe bound `<H>c + D < <H>n` states
      a window of k = D + 1 <= 2 positions, read HERE from the emitted text
      (never from the kit). k = D + 1 holds only where the window starts at
      offset 0 (the fact counts whi - wlo + 1): the CHECKED ASSUMPTION
      (r429 CODE-3, sf_wlo_probs) requires wlo = 0 proven from the text (the
      shift table's largest entry is D + 1, or the window test's lowest read is
      `<H>s[<H>c]`) and fails loudly where neither holds. At every cell: the default holds no short hop;
      the deny moves the artifact iff the DENY's text holds one; at a mover
      the default is the same binary's `--memfn=no-window-skip` text byte
      for byte (the row below D-hors, sf_shape) wherever every hop of the
      deny is short, and otherwise keeps every long hop's table. Its NULL
      witnesses (k >= 3) keep the hop and equal the deny's text.

THE MAKE-TIER ARM (this file's main, run by tests/memfn/run_simd_floor.sh
beside C18, `make test-memfn-simdfloor`): over every distinct corpus pattern
(the emit_sweep enumeration, `--every K`) at the default layer, byte and
utf8, and over the named WITNESSES at every `--list-cpu-targets` target row,
each artifact is compiled by ONE binary with and without the form's deny:
(a) the deny moves an artifact iff it holds the form's call (a mover with no
call, or a call with no move, fails), (b) every mover's diff is the declared
shape, (c) the corpus movers per encoding are at least FLOORS (K35: a dead
slot cannot pass by moving nothing; a cell with population 0 fails), and (d)
each witness moves, its body holding the search row it names. Independent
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
    the names defined. `level` is unused: U2' renders no level (U3 adds the
    function under a vector level)."""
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


# ---- THE HOP'S SHORTEST WINDOW (skip-floor, R-68 unit (a), hop_limits.md rev 3) ----
# A D-hors site is its shift table `<H>sh[256]` and its probe loop, whose bound
# `if (!(<H>c + D < <H>n))` names the probe's offset D: the window's last
# position. k = D + 1 positions only where the window's FIRST position is at
# offset 0 (wlo = 0; the fact counts whi - wlo + 1), and the artifact does
# not print wlo. CHECKED, not assumed (r429 CODE-3), from the table: a byte
# that can sit at no window position shifts by the window's whole length k,
# and every other byte by less, so where the table's largest entry is
# D + 1, wlo > 0 is ruled out (it gives entries <= k <= D) and so is any
# wlo < 0 with a byte at no position (its largest entry is k > D + 1); the
# one case the table cannot see is wlo < 0 with EVERY byte at some position
# and one whose nearest earlier position is -1. Any other largest entry
# fails this first proof. It is NOT true of every window: `\w\W\w` and the
# corpus's `\p{L}\P{L}\p{L}` read D + 1 = 3 and largest shift 2 (every
# byte sits at some position). The SECOND proof reads the window test the
# loop runs after the probe (between the probe's `continue; }` and the
# resume): its lowest read `<H>s[<H>c + d]` is the window's first position
# where the test is written per position (`<H>s[<H>c]` is 0). A site that
# neither proof reaches FAILS LOUDLY (sf_wlo_probs) by name. Spelled here.
SF_TAB = re.compile(rb"static const unsigned char (\w+?)sh\[256\] = \{ ([0-9, ]+) \};")
SF_WIN_MIN = 3          # R-68 (a): the hop needs three positions (HORS_WIN_MIN), written HERE


def sf_hops(text):
    """[(stem, k, proven)] of every D-hors site of an artifact (k None: the bound is not read; proven:
    wlo = 0 by the table's largest entry or by the window test's lowest read, the two proofs above)."""
    out = []
    for m in SF_TAB.finditer(text or b""):
        h = re.escape(m.group(1))
        b = re.search(rb"for \(;;\) \{ if \(!\(" + h + rb"c(?: \+ (\d+))? < " + h + rb"n\)\)", text)
        k = int(b.group(1) or 0) + 1 if b else None
        top = max(int(x) for x in m.group(2).replace(b" ", b"").split(b",") if x)
        low = None
        if b:
            t = re.search(rb"continue; \} (.*?)" + h + rb"c \+= " + h + rb"sh\[", text[b.end():b.end() + 200000], re.S)
            offs = [(-int(d) if sg == b"-" else int(d)) if d else 0 for sg, d in
                    re.findall(h + rb"s\[" + h + rb"c(?: ([+-]) (\d+))?\]", t.group(1))] if t else []
            low = min(offs) if offs else None
        out.append((m.group(1), k, top == k or low == 0))
    return out


def sf_wlo_probs(text):
    """CODE-3's checked assumption: k = D + 1 holds (wlo = 0) at every hop, by one of the two proofs."""
    return [f"the hop {st.decode()} reads D + 1 = {k}, but neither its table's largest entry nor its window "
            f"test's lowest read proves wlo = 0: k = D + 1 is not read (CODE-3)" for st, k, pr in sf_hops(text)
            if k is not None and not pr]


def sf_short(text):
    return sum(1 for _, k, _w in sf_hops(text) if k is None or k < SF_WIN_MIN)


def sf_shape(deny, dflt, below):
    """problems of a skip-floor mover: `below` is the same binary's --memfn=no-window-skip text."""
    probs = []
    dh, wh = sf_hops(deny), sf_hops(dflt)
    if any(k is None for _, k, _w in dh + wh):
        probs.append("a hop whose probe bound is not read")
    longs = sorted(k for _, k, _w in dh if k is not None and k >= SF_WIN_MIN)
    if sorted(k for _, k, _w in wh if k is not None) != longs:
        probs.append(f"the default's hops {sorted(k for _, k, _w in wh)} are not the deny's long ones {longs}")
    if not longs and dflt != below:
        probs.append("the default is not the row below D-hors (--memfn=no-window-skip's text)")
    return probs, sf_short(deny), 0


# ---- THE FORMS ---------------------------------------------------------------
# name -> (its deny's option name, its call (bytes regex), its shape function)
FORMS = {
    "span-vector": ("span-vector", VCALL, v_shape),
    "walk-vector": ("walk-vector", WVCALL, wv_shape),
    "skip-floor": ("skip-floor", None, None),   # not a wrap: check_one_sf
}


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
          # skip-floor: MEASURED by lane r68b on its tip build (gcc-16; the
          # corpus of 71612097e, --every 1, 2026-12-31): the artifacts the deny
          # moves at the default layer (the k = 2 hops), every one the row below
          # D-hors: byte `..` `\N{2}` `[^a]{2}(?=a|)` `[^abc]{2,4}?` `\w\B\w`
          # `\b\w*?\B\w`; utf8 the last two (lane r68a's figures at R-67's base, unmoved). A move is a re-pin with its reason.
          ("skip-floor", "byte"): 6, ("skip-floor", "utf8"): 2}
ENCS = {"byte": [], "utf8": ["-e", "utf8"]}
# THE WITNESSES, each compiled at every --list-cpu-targets target row: the
# pattern, its flags, and a substring its body's statement must hold (the
# search row it names: B-walk's `while (`, B-walk-table's stop table `_st[`).
WITNESSES = [
    ("\\d{8}", ["--no-captures"], "while (", "B-walk, d = 0"),
    ("\\w", ["--no-captures"], "_st[", "B-walk-table (R-62), d = 0"),
    ("([a-z]{2})[0-9]", ["--features", "all,bool-ops", "--no-captures"], "+ 2 < ", "B-walk, d = 2"),
    ("\\d{30}", ["--no-captures"], "while (", "B-walk beside a vector span (R-47's V)"),
]
# skip-floor's witnesses: k = 2 windows the fact declines; the substring: the deny's hop table
SF_WITNESSES = [
    ("\\b(\\w\\w)\\b", ["--no-captures"], "sh[256]", "the fixed point (R-3), B-walk-table below"),
    ("..", ["--no-captures"], "sh[256]", "common tests, B-walk below"),
    ("\\w\\B\\w", ["--no-captures"], "sh[256]", "an assertion-bounded window"),
    ("[^abc]{2,4}?", ["--no-captures"], "sh[256]", "a three-compare walk below"),
]
# skip-floor's NULLS (pattern, what): windows of three positions and more keep the hop, the deny's text.
SF_NULLS = [
    ("...", "k = 3, the shortest window that keeps the hop"),
    ("\\b[0-9a-f]{8}\\b", "k = 8, job 581's hex8 (the hop's measured win)"),
    ("\\W{2}(?=a|)\\W", "k = 3 across a lookahead"),
]


def targets(pcrec, timeout):
    """The `target` rows of `--list-cpu-targets` (their names)."""
    out = subprocess.run([pcrec, "--list-cpu-targets"], capture_output=True, timeout=timeout).stdout
    return [l.split("\t")[1] for l in out.decode().splitlines() if l.startswith("target\t")]


def compile_pair(es, pcrec, form, pat, flags, timeout):
    """(ok_default, default text, ok_deny, deny text) from one binary."""
    deny = ["--memfn=no-" + FORMS[form][0]]
    wok, wtxt, _ = es.compile_stream_c(pcrec, pat, timeout, extra=flags)
    dok, dtxt, _ = es.compile_stream_c(pcrec, pat, timeout, extra=flags + deny)
    return wok, wtxt, dok, dtxt


def check_one(es, pcrec, form, pat, flags, timeout):
    """(compiled, moves, problems, default text) of one cell."""
    wok, wtxt, dok, dtxt = compile_pair(es, pcrec, form, pat, flags, timeout)
    if wok != dok:
        return True, True, ["one arm refuses, the other compiles"], None
    if not wok:
        return False, False, [], None
    moves = wtxt != dtxt
    nc = calls_in(form, wtxt)
    probs = []
    if moves != (nc > 0) or calls_in(form, dtxt):
        probs.append(f"moves={moves} calls={nc} (the deny's artifact holds {calls_in(form, dtxt)})")
    if moves:
        probs += shape_diff(form, dtxt, wtxt)[0]
    return True, moves, probs, wtxt


def check_one_sf(es, pcrec, pat, flags, timeout):
    """skip-floor's cell: (compiled, moves, problems, deny text)."""
    wok, wtxt, dok, dtxt = compile_pair(es, pcrec, "skip-floor", pat, flags, timeout)
    if wok != dok:
        return True, True, ["one arm refuses, the other compiles"], None
    if not wok:
        return False, False, [], None
    moves = wtxt != dtxt
    nd, nw = sf_short(dtxt), sf_short(wtxt)
    probs = sf_wlo_probs(dtxt) + sf_wlo_probs(wtxt)
    if nw:
        probs.append(f"the default holds {nw} hop(s) of a window under {SF_WIN_MIN} positions")
    if moves != (nd > 0):
        probs.append(f"moves={moves} short hops in the deny's artifact={nd}")
    if moves:
        bok, btxt, _ = es.compile_stream_c(pcrec, pat, timeout, extra=flags + ["--memfn=no-window-skip"])
        probs += sf_shape(dtxt, wtxt, btxt if bok else None)[0]
    return True, moves, probs, dtxt


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pcrec", required=True)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))))
    ap.add_argument("--form", default="walk-vector", choices=["walk-vector", "skip-floor"])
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
                    lambda p: (check_one_sf(es, args.pcrec, p, ef, args.timeout) if args.form == "skip-floor"
                               else check_one(es, args.pcrec, args.form, p, ef, args.timeout)), pats)):
                n += ok
                movers += mv
                for pr in probs:
                    fails.append(f"[wrap-shape-{en}] {pat!r}: {pr}")
        fl = FLOORS[(args.form, en)]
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
    wits = SF_WITNESSES if args.form == "skip-floor" else WITNESSES
    for t in tg:
        for pat, fl, holds, what in wits:
            wcells += 1
            flags = fl + ["-fmemfn-simd=" + t]
            if args.form == "skip-floor":
                ok, mv, probs, wtxt = check_one_sf(es, args.pcrec, pat.encode(), flags, args.timeout)
                body = wtxt   # the DENY's text: it must hold the hop the default declines
            else:
                ok, mv, probs, wtxt = check_one(es, args.pcrec, args.form, pat.encode(), flags, args.timeout)
                body = WV_DEF.search(wtxt or b"")
                body = body.group(6) if body and wv_stem_ok(body) else None
            if not ok or not mv:
                probs.append("the witness does not move (compiled %s)" % ok)
            elif not body or holds.encode() not in body:
                probs.append(f"its body does not hold {holds!r} ({what})")
            if probs:
                fails += [f"[wrap-shape-witness] {pat} at {t} ({what}): {pr}" for pr in probs]
            else:
                passed += 1
    # skip-floor's NULLS (R-68 (a)): windows of three positions and more keep
    # the hop: each compiles, holds a hop, no short one, and equals its deny's
    # artifact byte for byte, at every target.
    for t in (tg if args.form == "skip-floor" else []):
        for pat, what in SF_NULLS:
            wcells += 1
            flags = ["--no-captures", "-fmemfn-simd=" + t]
            wok, wtxt, dok, dtxt = compile_pair(es, args.pcrec, args.form, pat.encode(), flags, args.timeout)
            probs = []
            if not (wok and dok):
                probs.append(f"does not compile (default {wok}, deny {dok})")
            elif sf_wlo_probs(wtxt):
                probs += sf_wlo_probs(wtxt)
            elif not sf_hops(wtxt) or sf_short(wtxt):
                probs.append(f"the default's hops are {[k for _, k, _w in sf_hops(wtxt)]}: a long window lost its hop")
            elif wtxt != dtxt:
                probs.append("a text other than the deny's at a window of three positions or more")
            if probs:
                fails += [f"[wrap-shape-null] {pat} at {t} ({what}): {pr}" for pr in probs]
            else:
                passed += 1
    # the witness cells ran, all of them (r411 CHECKERS-2): an emptied or cut
    # WITNESSES list must not read as a clean pass. The literal 4 is the
    # list's size at U2 (kept at U2'), written by hand.
    nulls = len(SF_NULLS) if args.form == "skip-floor" else 0
    print(f"wrap shape witnesses: {wcells} cells ({len(wits)} witnesses + {nulls} nulls x {len(tg)} targets)")
    if len(wits) < 4 or wcells != (len(wits) + nulls) * len(tg):
        fails.append(f"[wrap-shape-witness-count] {wcells} witness cells ran, "
                     f"{len(wits)} witnesses (at least 4) + {nulls} nulls x {len(tg)} targets expected")
    for f in fails[:40]:
        print("FAIL: " + f)
    print(f"checks passed: {passed}")
    print(f"checks failed: {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
