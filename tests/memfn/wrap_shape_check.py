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
  walk-vector (R-64 unit U2; deny `--memfn=no-walk-vector`): the walk
      function. At a mover the diff is, per site, the inserted function pair
      `<H>wv__body` (`static inline __attribute__((always_inline, unused))
      size_t <H>wv__body(const unsigned char *<H>s, size_t <H>n, size_t
      <H>c)`, its ONE statement line, `return <H>c;`) and its selector
      `<H>wv` (always_inline, whose whole body is `return <H>wv__body(<H>s,
      <H>n, <H>c);`, no level is rendered at U2), and ONE inline find T
      replaced by the call `<H>c = <H>wv(<H>s, <H>n, <H>c); `, where T IS the
      body's statement, byte for byte (walk_vector.md §3.4.2: the interior is
      the chosen search row's find text; S5667 plants a body rendered from
      another row). wv_shape UNDOES that shape (cuts each pair, puts each
      body's T back in place of its call) and requires the deny's artifact
      exactly: one call per site, one pair per call, and any other byte (a
      stamp line, an extra character) fails.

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
            sys.exit(f"span_vector_identity: level {stamp} (family {family}): the dumper's vw {vw} is not "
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




# ---- THE WALK FUNCTION's shape (walk-vector, R-64 U2) ----------------------
# Checked by UNDOING the declared shape, never by reading diff hunks (diff may
# align an inserted function's braces and blank lines with the text around
# it): every function pair is cut out of the default artifact, each call is
# replaced by its pair's body statement T, and the result must be the deny's
# artifact byte for byte. <H> is the site's stem `<p>_mf<h>`.
# its call in the statement: `<H>c = <H>wv(<H>s, <H>n, <H>c); `
WVCALL = re.compile(rb"((\w+_mf\d+)_c) = (\2_wv)\(\2_s, \2_n, \1\); ")
# the inserted pair, whole: `<H>wv__body` (always_inline, unused; its ONE
# statement T, then `return <H>c;`) and the selector `<H>wv` (always_inline,
# whose whole body is the call of `__body`), each followed by a blank line
WV_PAIR = re.compile(
    rb"static inline __attribute__\(\(always_inline, unused\)\) size_t (\w+_mf\d+)_wv__body"
    rb"\(const unsigned char \*\1_s, size_t \1_n, size_t \1_c\)\n\{\n    ([^\n]+)\n"
    rb"    return \1_c;\n\}\n\n"
    rb"static inline __attribute__\(\(always_inline\)\) size_t \1_wv"
    rb"\(const unsigned char \*\1_s, size_t \1_n, size_t \1_c\)\n\{\n"
    rb"    return \1_wv__body\(\1_s, \1_n, \1_c\);\n\}\n\n")


def wv_shape(deny, dflt, level=None):
    """The default-vs-deny relation at a walk-function mover, in the declared
    shape (module docstring): (problems, calls, defs), the stems called and
    the stems whose pair is defined. `level` is unused: U2 renders no level
    (U3 adds its blocks)."""
    probs, bodies = [], {}
    defs = [m.group(1).decode() for m in WV_PAIR.finditer(dflt)]
    for m in WV_PAIR.finditer(dflt):
        bodies[m.group(1)] = m.group(2)
    calls = [m.group(2).decode() for m in WVCALL.finditer(dflt)]
    if sorted(calls) != sorted(defs) or len(set(calls)) != len(calls):
        probs.append(f"calls {sorted(calls)} vs definitions {sorted(defs)}: not one call per defined site")
    undone = WV_PAIR.sub(b"", dflt)
    undone = WVCALL.sub(lambda m: bodies.get(m.group(2), m.group(0)), undone)
    if b"_wv" in undone:
        probs.append("text naming a walk function lies outside the declared pair and call")
    if undone != deny:
        dl, ul = deny.split(b"\n"), undone.split(b"\n")
        i = next((k for k in range(min(len(dl), len(ul))) if dl[k] != ul[k]), min(len(dl), len(ul)))
        probs.append(f"the default with its pairs cut and calls replaced by their bodies is not the "
                     f"deny's text (line {i + 1}: deny {dl[i][:70] if i < len(dl) else b'END'!r}, "
                     f"undone {ul[i][:70] if i < len(ul) else b'END'!r})")
    return probs, calls, defs


# ---- THE FORMS ---------------------------------------------------------------
# name -> (its deny's option name, its call (bytes regex), its shape function)
FORMS = {
    "span-vector": ("span-vector", VCALL, v_shape),
    "walk-vector": ("walk-vector", WVCALL, wv_shape),
}


def shape_diff(form, deny, dflt, level=None):
    """(problems, calls, defs) of form `form`'s default-vs-deny diff."""
    return FORMS[form][2](deny, dflt, level)


def calls_in(form, text):
    """How many of the form's calls artifact `text` (bytes) holds."""
    return len(FORMS[form][1].findall(text))


# ---- THE MAKE-TIER ARM (walk-vector) ---------------------------------------
# THE FLOORS, per encoding at the default layer over the whole corpus
# (--every 1, AT the measure; at --every K half of 1/K of it, a sample's own
# margin): MEASURED by lane r64u2 on its tip build (gcc-16, 6297 byte / 6371
# utf8 compiled corpus patterns: 407 / 120 movers, every one in the declared
# shape; the same counts as tests/axes/memfn_arm.py's walk-vector DIFFER
# cells and emit_sweep's one-binary arm). A move is a re-pin with its reason.
FLOORS = {("walk-vector", "byte"): 407, ("walk-vector", "utf8"): 120}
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pcrec", required=True)
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))))
    ap.add_argument("--form", default="walk-vector", choices=["walk-vector"])
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--target", default="",
                    help="run the corpus cells at this -fmemfn-simd target too (a lane's movers "
                         "census; the floors are the default layer's and stand, the walk "
                         "function renders no level at U2)")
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
        need = fl if args.every == 1 else -(-fl // (2 * args.every))
        print(f"wrap shape {args.form} {en}: compiled={n} movers={movers} floor={need} (every {args.every})")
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
    for t in tg:
        for pat, fl, holds, what in WITNESSES:
            wcells += 1
            flags = fl + ["-fmemfn-simd=" + t]
            ok, mv, probs, wtxt = check_one(es, args.pcrec, args.form, pat.encode(), flags, args.timeout)
            body = re.search(rb"_wv__body\([^\n]*\)\n\{\n    ([^\n]*)\n", wtxt or b"")
            if not ok or not mv:
                probs.append("the witness does not move (compiled %s)" % ok)
            elif not body or holds.encode() not in body.group(1):
                probs.append(f"its body does not hold {holds!r} ({what})")
            if probs:
                fails += [f"[wrap-shape-witness] {pat} at {t} ({what}): {pr}" for pr in probs]
            else:
                passed += 1
    # the witness cells ran, all of them (r411 CHECKERS-2): an emptied or cut
    # WITNESSES list must not read as a clean pass. The literal 4 is the
    # list's size at U2, written by hand.
    print(f"wrap shape witnesses: {wcells} cells ({len(WITNESSES)} witnesses x {len(tg)} targets)")
    if len(WITNESSES) < 4 or wcells != len(WITNESSES) * len(tg):
        fails.append(f"[wrap-shape-witness-count] {wcells} witness cells ran, "
                     f"{len(WITNESSES)} witnesses (at least 4) x {len(tg)} targets expected")
    for f in fails[:40]:
        print("FAIL: " + f)
    print(f"checks passed: {passed}")
    print(f"checks failed: {len(fails)}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
