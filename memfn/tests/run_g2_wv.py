#!/usr/bin/env python3
# SPDX-License-Identifier: 0BSD
# Provenance: original pcrec-memory-functions text (G2-WV, R-64 U3, lane r64u3).
"""memfn/tests/run_g2_wv.py -- G2-WV, THE WALK FORM'S LEVEL BODIES at both layers
(docs/design/memfn/walk_vector.md rev 4.1 §5.2 U3, §6 "Where each runs", §9.3 U3.2).
run_g2_win.sh's section WV (`--wv` alone); runnable alone.

  run_g2_wv.py --root ROOT [--pcrec BIN] --work DIR [--target T] [--cc CC]
               [--seed N] [--sets N] [--run-prefix CMD]

THE SPACE (generated, seeded): stop sets written by THIS FILE as regex classes
(`[\\xHH-\\xHH...]`), by member count (1..4: the EQ-OR edge 3/4), by range count
(1..6: WF_WV_RMAX = 4, so 4 and 5 are R_MAX and R_MAX + 1, with a counted floor
of R_MAX + 1 sets), by density (a handful of bytes to ~200), with bytes >= 0x80;
each at offset d = 0 (the pattern `CLS`) and d > 0 (`[a-z]{d}CLS`, d 1..3, where
the stop is the class at position d). Each pattern is compiled by build/pcrec at
-fno-memfn-simd (the OFF layer: the walk macro, today's loop) and at
-fmemfn-simd=TARGET (the ON layer: the macro redefined to call the selector, its
level bodies), `--no-captures --features all,bool-ops`.

THE CONTROL: each set's 256-entry membership is python `re.fullmatch(CLS,
bytes([b]))` over the class string this file WRITES, never the kit's set, table
or text. The reference step, written in the driver from that table and the
pattern's CONSTRUCTED offset d, is the walk's contract (walk_vector.md §3.4.2):
`while (c + d < n && !mem[s[c + d]]) c++; return c;`. A case is COMPARED only
where the OFF artifact's macro names the constructed offset (`_c + d <` or, at
d = 0, `_c <`); every other case is LISTED with its reason and counted. The
expected MEMFN_FORMS token per target is THIS FILE's reading of §4.2's COVERS
rule over the spec's own member and range counts, held to the ON artifact's
stamp (a disagreement is a failure).

THE DRIVER (one binary, every case's two artifacts each in its own TU with a
wrapper that EXPANDS the artifact's own macro, so the ON wrapper runs the
redefinition, the selector and the level ladder exactly as the statement does):
per case, every n in 0..3*32+1, every c in [max(0, -d), n] (c = n: search_from =
N; at d > 0 the cells with c + d > n are the entry clause's), five densities x
two seeds of subject bytes, in three LAYOUTS: U (the subject flush against a
PROT_NONE page after s + n), L (flush against one before s) and S (layout U with
every byte below the entry position a MEMBER: a read below it finds a false hit).
Each cell compares the OFF step and the ON step with the reference.

Floors are LITERALS below (K35), measured on the Mac (seed 20261230, 320 sets), less ~10%.
Every pcrec, compiler and driver call is bounded (K37: subprocess timeouts).
Prints `checks passed: N` / `checks failed: M`; exit 0 iff M == 0.
"""
import argparse
import concurrent.futures
import os
import random
import re
import subprocess
import sys

# --- the floors (K35): literals measured on the Mac 2026-12-30 (seed 20261230, 320 sets; q16
# native gcc-16 -O2, w16/w32 clang -target x86_64 under Rosetta: every target read 363 cases,
# 112 at d > 0, 59 R_MAX + 1 sets, 22 / 19 sets of 3 / 4 members, 52,827,390 cells, 485,820
# entry-clause cells; writers q16 bitmap 363, x86-64 eqor 44 + ranges 191, x86-64-v3 eqor 44
# + truffle 319), less ~10%. Raise them when the space grows; never lower one to pass a run.
FLOOR_CASES = {"armv8-a": 325, "x86-64": 325, "x86-64-v3": 325}  # cases compared
FLOOR_CELLS = 47000000               # cells (each: OFF and ON against the reference)
FLOOR_DPOS = 100                     # compared cases with d > 0
FLOOR_RMAX1 = 53                     # compared sets with exactly R_MAX + 1 (= 5) ranges
FLOOR_K3 = 19                        # compared sets of exactly 3 members (EQ-OR edge)
FLOOR_K4 = 17                        # compared sets of exactly 4 members (past it)
FLOOR_ENTRY = 437000                 # cells at d > 0 with c + d > n (the entry clause)
FLOOR_ALG = {                        # compared cases per top writer, per target
    "armv8-a": {"bitmap": 325},
    "x86-64": {"eqor": 39, "ranges": 171},
    "x86-64-v3": {"eqor": 39, "truffle": 287},
}
WF_WV_EQ = 3      # walk_vector.md §4.2: EQ-OR where the set has at most 3 members
WF_WV_RMAX = 4    # ... WV-w16 covers at most 4 ranges (UNMEASURED, labelled)

passed = 0
failed = 0


def check(ok, msg):
    global passed, failed
    if ok:
        passed += 1
    else:
        failed += 1
        print("FAIL: " + msg)


def ranges_of(mem):
    out, b = [], 0
    while b < 256:
        if mem[b]:
            e = b
            while e + 1 < 256 and mem[e + 1]:
                e += 1
            out.append((b, e))
            b = e + 1
        else:
            b += 1
    return out


def cls_text(rs):
    return "[" + "".join("\\x%02x" % lo if lo == hi else "\\x%02x-\\x%02x" % (lo, hi)
                         for lo, hi in rs) + "]"


def gen_sets(rng, nsets):
    """Stop sets as range lists, the space's axes: members 1..4 (single bytes), range
    counts 1..6, dense sets, high-byte sets."""
    sets = []
    for i in range(nsets):
        kind = i % 6
        if kind == 0:          # k members, 1..4 bytes, anywhere (EQ-OR edge 3 / 4)
            k = 1 + (i // 6) % 4
            bs = sorted(rng.sample(range(256), k))
            rs = ranges_of([1 if b in bs else 0 for b in range(256)])
        elif kind in (1, 2):   # r ranges, 1..6 (R_MAX = 4, R_MAX + 1 = 5)
            r = 1 + (i // 6) % 6
            if kind == 2:
                r = 5
            cuts = sorted(rng.sample(range(1, 255), 2 * r))
            rs = [(cuts[2 * j], cuts[2 * j + 1]) for j in range(r)]
            rs = [(lo, hi) for lo, hi in rs]
            mem = [0] * 256
            for lo, hi in rs:
                for b in range(lo, hi + 1):
                    mem[b] = 1
            rs = ranges_of(mem)
        elif kind == 3:        # high bytes only
            lo = rng.randrange(0x80, 0xf0)
            rs = [(lo, min(255, lo + rng.randrange(0, 40)))]
        elif kind == 4:        # dense: a random ~half of the bytes
            mem = [1 if rng.random() < 0.6 else 0 for _ in range(256)]
            mem[0] = 0
            rs = ranges_of(mem)
        else:                  # one or two members near the ASCII digits / letters
            a = rng.randrange(0x20, 0x7f)
            rs = ranges_of([1 if b in (a, (a + rng.randrange(1, 9)) & 0x7f) else 0
                            for b in range(256)])
        if rs:
            sets.append(rs)
    return sets


def expected_token(target, k, nr):
    """§4.2's COVERS rule over the spec's own counts (this file's reading)."""
    w16 = k <= WF_WV_EQ or nr <= WF_WV_RMAX
    if target == "armv8-a":
        return "walk-vector@q16"
    if target == "x86-64":
        return "walk-vector@w16" if w16 else None
    if target == "x86-64-v3":
        return "walk-vector@w32+w16" if w16 else "walk-vector@w32"
    return None


def expected_alg(target, k, nr):
    """The top level body's membership writer (§4.2's table, this file's reading)."""
    if target == "armv8-a":
        return "bitmap"
    if k <= WF_WV_EQ:
        return "eqor"
    return "ranges" if target == "x86-64" else "truffle"


# THE RENDERED WRITER (review r424 ANSWERS-1): the top level body's membership writer READ from
# the ON artifact by its SIGNATURE OP, never this file's prediction, so the per-writer floors
# count the writers actually rendered (a population nobody counted: learnings §3). First match:
SIG_OPS = (("bitmap", re.compile(r"\bvqtbl2q_u8\(")),           # the bitmap's 32-entry lookup
           ("truffle", re.compile(r"\b_mm(256)?_shuffle_epi8\(")),  # the nibble tables
           ("ranges", re.compile(r"\b_mm(256)?_min_epu8\(")),       # a range's lane test
           ("eqor", re.compile(r"\b_mm(256)?_cmpeq_epi8\(x, v0\)")))  # one compare per member


def rendered_alg(txt, p, tok):
    """The membership writer of the ON artifact's top level body `<p>_mf1_wv__<stamp>`, by its
    signature op; None where the body is absent, "?" where no signature op is in it."""
    st = tok.split("@", 1)[1].split("+")[0] if "@" in tok else None
    m = st and re.search(r"^static inline [^\n]*\b%s_mf1_wv__%s\(.*?^\}$" % (p, st), txt, re.M | re.S)
    if not m:
        return None
    return next((n for n, rx in SIG_OPS if rx.search(m.group(0))), "?")


def run(cmd, timeout, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, **kw)


DRIVER_HEAD = r'''
#include <signal.h>
#include <setjmp.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
typedef size_t (*step_fn)(const unsigned char *, size_t, size_t);
typedef struct { const char *id; step_fn off, on; long long d; unsigned char mem[256]; } wv_case;
'''

DRIVER_MAIN = r'''
static size_t ref_step(const unsigned char *s, size_t n, size_t c, long long d,
                       const unsigned char *mem)
{
    while ((long long)c + d < (long long)n && !mem[s[(size_t)((long long)c + d)]]) c++;
    return c;
}

static sigjmp_buf jb;
static void on_fault(int sig) { (void)sig; siglongjmp(jb, 1); }

int main(void)
{
    long pg = sysconf(_SC_PAGESIZE);
    unsigned char *m = mmap(NULL, (size_t)pg * 4, PROT_READ | PROT_WRITE,
                            MAP_PRIVATE | MAP_ANON, -1, 0);
    if (m == MAP_FAILED) { puts("SETUP mmap"); return 2; }
    mprotect(m, (size_t)pg, PROT_NONE);              /* guard before: layout L */
    mprotect(m + 3 * pg, (size_t)pg, PROT_NONE);     /* guard after: layouts U, S */
    unsigned char *lo_s = m + pg, *hi_end = m + 3 * pg;
    signal(SIGSEGV, on_fault);
    signal(SIGBUS, on_fault);
    /* WHAT WAS DRIVEN: each guard page faults (else a layout proves nothing) */
    volatile unsigned char sink = 0;
    if (sigsetjmp(jb, 1)) puts("GUARD-LOW-LIVE"); else { sink = lo_s[-1]; puts("GUARD-LOW-DEAD"); }
    if (sigsetjmp(jb, 1)) puts("GUARD-HIGH-LIVE"); else { sink = hi_end[0]; puts("GUARD-HIGH-DEAD"); }
    (void)sink;
    static const unsigned dens[5] = { 0, 4, 32, 128, 256 };   /* of 256: member chance */
    unsigned long long cells = 0, entry = 0, bad = 0, faults = 0;
    for (size_t ci = 0; ci < NCASES; ci++) {
        const wv_case *k = &cases[ci];
        unsigned char memb[256], non[256];
        unsigned nm = 0, nn = 0;
        for (unsigned b = 0; b < 256; b++) { if (k->mem[b]) memb[nm++] = (unsigned char)b; else non[nn++] = (unsigned char)b; }
        unsigned long long cbad = 0;
        for (size_t n = 0; n <= 97; n++)
          for (unsigned di = 0; di < 5; di++)
            for (unsigned seed = 1; seed <= 2; seed++)
              for (int lay = 0; lay < 3; lay++) {
                unsigned char *s = lay == 1 ? lo_s : hi_end - n;
                unsigned r = seed * 2654435761u + (unsigned)n * 40503u + di * 977u + (unsigned)ci;
                for (size_t i = 0; i < n; i++) {
                    r = r * 1103515245u + 12345u;
                    unsigned v = (r >> 8) & 255;
                    int member = nm && (!nn || v < dens[di]);
                    r = r * 1103515245u + 12345u;
                    s[i] = member ? memb[(r >> 8) % nm] : non[(r >> 8) % nn];
                }
                size_t c0 = k->d < 0 ? (size_t)(-k->d) : 0;
                for (size_t c = c0; c <= n; c++) {
                    if (lay == 2 && nm)                 /* S: members below the entry */
                        for (size_t i = 0; i < n && (long long)i < (long long)c + k->d; i++)
                            s[i] = memb[i % nm];
                    size_t want = ref_step(s, n, c, k->d, k->mem), a = 0, b = 0;
                    if (sigsetjmp(jb, 1)) { faults++; cbad++; if (cbad <= 3) printf("FAULT %s n=%zu c=%zu lay=%d\n", k->id, n, c, lay); continue; }
                    a = k->off(s, n, c);
                    b = k->on(s, n, c);
                    cells++;
                    if (k->d > 0 && c + (size_t)k->d > n) entry++;
                    if (a != want || b != want) {
                        cbad++;
                        if (cbad <= 3) printf("MISMATCH %s n=%zu c=%zu lay=%d dens=%u ref=%zu off=%zu on=%zu\n", k->id, n, c, lay, dens[di], want, a, b);
                    }
                }
              }
        bad += cbad;
    }
    printf("CELLS %llu ENTRY %llu MISMATCHES %llu FAULTS %llu\n", cells, entry, bad, faults);
    return bad ? 1 : 0;
}
'''

WRAP = r'''
#include "%(art)s"
size_t %(fn)s(const unsigned char *%(p)s_mf1_s, size_t %(p)s_mf1_n, size_t %(p)s_mf1_c)
{
    %(UP)s_MF1_WV(%(p)s_mf1_s, %(p)s_mf1_n, %(p)s_mf1_c)
    return %(p)s_mf1_c;
}
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--pcrec")
    ap.add_argument("--work", required=True)
    ap.add_argument("--target", default=None)
    ap.add_argument("--cc", default=os.environ.get("CC", "gcc"))
    ap.add_argument("--cflags", default="-O2")
    ap.add_argument("--run-prefix", default="", help="e.g. `arch -x86_64` (Rosetta)")
    ap.add_argument("--seed", type=int, default=20261230)
    ap.add_argument("--sets", type=int, default=320)
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    pcrec = a.pcrec or os.path.join(a.root, "build", "pcrec")
    target = a.target
    if not target:
        import platform
        target = "armv8-a" if platform.machine() in ("arm64", "aarch64") else "x86-64-v3"
    os.makedirs(a.work, exist_ok=True)
    rng = random.Random(a.seed)
    sets = gen_sets(rng, a.sets)
    cases, listed = [], {}
    for si, rs in enumerate(sets):
        cls = cls_text(rs)
        mem = [1 if re.fullmatch(cls.encode("latin-1"), bytes([b])) else 0 for b in range(256)]
        # the spec's own sanity: re's reading equals the range list this file wrote
        check(ranges_of(mem) == rs, "set %d: re's reading of %s is not its ranges" % (si, cls))
        k, nr = sum(mem), len(rs)
        for d in (0, 1 + si % 3):
            pat = cls if d == 0 else "[a-z]{%d}%s" % (d, cls)
            cases.append({"id": "s%dd%d" % (si, d), "pat": pat, "d": d, "mem": mem, "k": k, "nr": nr})

    def build(ci):
        c = cases[ci]
        out = {}
        for lay, extra in (("off", []), ("on", ["-fmemfn-simd=" + target])):
            p = "w%s%d" % (lay[1], ci)
            art = os.path.join(a.work, "%s_%s.c" % (c["id"], lay))
            r = run([pcrec, "-p", p, "-o", art, "--no-captures", "--features", "all,bool-ops"]
                    + extra + ["--pattern", c["pat"]], 60)
            if r.returncode:
                return ci, None, "pcrec rc %d (%s)" % (r.returncode, r.stderr.strip()[:80])
            txt = open(art, encoding="latin-1").read()
            # B-walk's `while (C[ + d] <` or B-walk-table's `{ size_t K = C; while (K[ + d] <`
            m = re.search(r"^#define %s_MF1_WV\(\S+, \S+, \S+\) (?:\{ size_t %s_mf1_k = %s_mf1_c; "
                          r"while \(%s_mf1_k|while \(%s_mf1_c)( \+ (\d+))? <"
                          % (p.upper(), p, p, p, p), txt, re.M)
            if lay == "off":
                if not m:
                    return ci, None, "no walk macro at OFF"
                if int(m.group(2) or 0) != c["d"]:
                    return ci, None, "stop at offset %s, not %d" % (m.group(2) or 0, c["d"])
            tok = re.search(r'^#define %s_MEMFN_FORMS "([^"]*)"' % p.upper(), txt, re.M)
            out[lay] = (art, p, tok.group(1) if tok else "")
            if lay == "on":
                wt = [t for t in out[lay][2].split(",") if t.startswith("walk-vector@")]
                out["alg"] = rendered_alg(txt, p, wt[0]) if wt else None
            wrap = os.path.join(a.work, "%s_%s_w.c" % (c["id"], lay))
            with open(wrap, "w") as f:
                f.write(WRAP % {"art": art, "fn": "%s_step_%d" % (lay, ci), "p": p, "UP": p.upper()})
            o = wrap[:-2] + ".o"
            r = run([a.cc] + a.cflags.split() + ["-Wall", "-Wextra", "-Wshadow", "-Werror",
                    "-Wno-unused-function", "-c", wrap, "-o", o], 300)
            if r.returncode:
                return ci, None, "BUILD %s: %s" % (lay, r.stderr.strip()[:300])
            out[lay + "o"] = o
        return ci, out, None

    built = {}
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        for ci, out, why in ex.map(build, range(len(cases))):
            if out is None:
                if why.startswith("BUILD"):
                    check(False, "case %s (%s): %s" % (cases[ci]["id"], cases[ci]["pat"], why))
                listed[why.split(" (")[0].split(":")[0]] = listed.get(why.split(" (")[0].split(":")[0], 0) + 1
                continue
            built[ci] = out
    for why, n in sorted(listed.items()):
        print("LISTED %d case(s): %s" % (n, why))
    # the stamp against this file's COVERS reading; per-writer counts
    algs = {}
    for ci, out in built.items():
        c = cases[ci]
        want = expected_token(target, c["k"], c["nr"])
        got = [t for t in out["on"][2].split(",") if t.startswith("walk-vector@")]
        check(got == ([want] if want else []), "case %s %s: MEMFN_FORMS walk token %s, want %s"
              % (c["id"], c["pat"], got, want))
        check(out["off"][2] in ("none",) or "walk-vector" not in out["off"][2],
              "case %s: the OFF artifact stamps a walk token" % c["id"])
        if want:
            al, ra = expected_alg(target, c["k"], c["nr"]), out.get("alg")
            check(ra == al, "case %s %s: rendered top writer %s (its signature op), predicted %s"
                  % (c["id"], c["pat"], ra, al))
            if ra:
                algs[ra] = algs.get(ra, 0) + 1
    drv = os.path.join(a.work, "drv.c")
    with open(drv, "w") as f:
        f.write(DRIVER_HEAD)
        ids = sorted(built)
        for ci in ids:
            f.write("size_t off_step_%d(const unsigned char *, size_t, size_t);\n" % ci)
            f.write("size_t on_step_%d(const unsigned char *, size_t, size_t);\n" % ci)
        f.write("static const wv_case cases[] = {\n")
        for ci in ids:
            c = cases[ci]
            f.write('  { "%s", off_step_%d, on_step_%d, %d, { %s } },\n'
                    % (c["id"], ci, ci, c["d"], ", ".join(str(x) for x in c["mem"])))
        f.write("};\n#define NCASES (sizeof cases / sizeof cases[0])\n")
        f.write(DRIVER_MAIN)
    exe = os.path.join(a.work, "drv")
    objs = [built[ci][k] for ci in sorted(built) for k in ("offo", "ono")]
    r = run([a.cc] + a.cflags.split() + [drv] + objs + ["-o", exe], 600)
    check(r.returncode == 0, "driver link: " + r.stderr.strip()[:300])
    cells = entry = 0
    if r.returncode == 0:
        r = run(a.run_prefix.split() + [exe], 3600)
        sys.stdout.write("\n".join(r.stdout.splitlines()[-12:]) + "\n")
        check("GUARD-LOW-LIVE" in r.stdout and "GUARD-HIGH-LIVE" in r.stdout,
              "driver: a guard page did not fault (layouts L / U prove nothing)")
        m = re.search(r"CELLS (\d+) ENTRY (\d+) MISMATCHES (\d+) FAULTS (\d+)", r.stdout)
        check(m is not None and r.returncode == 0 and m.group(3) == "0" and m.group(4) == "0",
              "driver: answers differ or faulted (rc %d)" % r.returncode)
        if m:
            cells, entry = int(m.group(1)), int(m.group(2))
    cmp_ = [cases[ci] for ci in built]
    dpos = sum(1 for c in cmp_ if c["d"] > 0)
    rmax1 = len({c["id"].split("d")[0] for c in cmp_ if c["nr"] == WF_WV_RMAX + 1})
    k3 = len({c["id"].split("d")[0] for c in cmp_ if c["k"] == 3})
    k4 = len({c["id"].split("d")[0] for c in cmp_ if c["k"] == 4})
    print("G2-WV %s: cases compared %d (d>0 %d), sets R_MAX+1 %d, k=3 %d, k=4 %d, cells %d, "
          "entry cells %d, writers rendered %s" % (target, len(cmp_), dpos, rmax1, k3, k4, cells, entry,
                                          " ".join("%s:%d" % kv for kv in sorted(algs.items()))))
    check(len(cmp_) >= FLOOR_CASES.get(target, 10 ** 9),
          "cases compared %d < floor %s" % (len(cmp_), FLOOR_CASES.get(target)))
    check(cells >= FLOOR_CELLS, "cells %d < floor %d" % (cells, FLOOR_CELLS))
    check(dpos >= FLOOR_DPOS, "d > 0 cases %d < floor %d" % (dpos, FLOOR_DPOS))
    check(rmax1 >= FLOOR_RMAX1, "R_MAX + 1 sets %d < floor %d" % (rmax1, FLOOR_RMAX1))
    check(k3 >= FLOOR_K3 and k4 >= FLOOR_K4, "k=3 %d / k=4 %d < floors %d/%d" % (k3, k4, FLOOR_K3, FLOOR_K4))
    check(entry >= FLOOR_ENTRY, "entry-clause cells %d < floor %d" % (entry, FLOOR_ENTRY))
    for al, fl in FLOOR_ALG.get(target, {}).items():
        check(algs.get(al, 0) >= fl, "writer %s: %d case(s) < floor %d" % (al, algs.get(al, 0), fl))
    print("checks passed: %d" % passed)
    print("checks failed: %d" % failed)
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
