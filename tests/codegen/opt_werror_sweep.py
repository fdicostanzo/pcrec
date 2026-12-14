#!/usr/bin/env python3
"""tests/codegen/opt_werror_sweep.py -- K185: compile emitted artifacts with
gcc at -O2/-O3 under `-Wall -Wextra -Werror` and report every one that fails.

WHY. The harness compiles every generated matcher at its own GENCFLAGS
(-O1), and a consumer's build is not -O1: gcc's -O2 value-range and jump
threading see paths -O1 does not (K185: a redundant `!is_dead` test on the
seed made a sentinel-valued path that reached the accept-table read, an
`-Warray-bounds` error at -O2/-O3 only). This is the population instrument:
it enumerates the committed corpus (every `pattern`/`pattern-esc` row of
tests/**/*.rxt via `pcrec --list-source`, distinct bytes), emits each under
the requested ARMS, compiles each DISTINCT artifact text once per level, and
prints one line per failing (arm, level, pattern) plus a tally.

ARMS (comma list, `--arms`): `byte`, `utf8` (the default route, `-e utf8`;
the checker product since U3 step 4), `deny-byte`, `deny-utf8` (its deny
`-fno-long-lookaround-dfa`, the program before the flip; the arms were the
test-only lever's until U3 step 4c).
Every arm compiles with `-p rx --features all` (the module-gated rows need it).

THE POPULATION IS COUNTED, never assumed (K35): an empty enumeration, or an
arm whose every compile was refused, exits 2; the tally prints the per-arm
emitted/refused/failed counts.

The compiler is $CC (default gcc; -Warray-bounds at -O2 is gcc's: a clang CC
compiles the same artifacts but is not the instrument K185 was found with).

Usage: opt_werror_sweep.py --harness BIN [--arms LIST] [--levels -O2,-O3]
       [--every K] [--patterns-file F] [--jobs N] [--out DIR]
Exit: 0 no failure, 1 a failure, 2 a population problem.
"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TREE, "scripts"))
import emit_sweep  # noqa: E402  (enumerate_corpus, decode_escape, read_patterns_file)

ARM_ARGS = {
    "byte": [],
    "utf8": ["-e", "utf8"],
    "deny-byte": ["-fno-long-lookaround-dfa"],
    "deny-utf8": ["-fno-long-lookaround-dfa", "-e", "utf8"],
}
CFLAGS = ["-std=gnu11", "-Wall", "-Wextra", "-Werror", "-c"]


def emit(harness, pattern, arm, out_c, timeout):
    argv = [harness, "-p", "rx", "--features", "all", *ARM_ARGS[arm],
            "-o", out_c, "--pattern", pattern]
    try:
        r = subprocess.run(argv, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=timeout)
        return r.returncode == 0
    except subprocess.TimeoutExpired:
        return False


CC = os.environ.get("CC") or "gcc"


def gcc(c_file, level, timeout):
    o = c_file + level + ".o"
    try:
        r = subprocess.run([CC, level, *CFLAGS, c_file, "-o", o],
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                           timeout=timeout)
    except subprocess.TimeoutExpired:
        return "TIMEOUT"
    if os.path.exists(o):
        os.unlink(o)
    if r.returncode == 0:
        return None
    for line in r.stderr.decode("utf-8", "replace").splitlines():
        if "error:" in line:
            return line.split("error:", 1)[1].strip()
    return "rc=%d" % r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--harness", required=True)
    ap.add_argument("--arms", default="byte,utf8,deny-byte,deny-utf8")
    ap.add_argument("--levels", default="-O2,-O3")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--patterns-file")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--out")
    a = ap.parse_args()

    if a.patterns_file:
        rows = emit_sweep.read_patterns_file(a.patterns_file)
    else:
        rows = emit_sweep.enumerate_corpus(a.harness, TREE, a.timeout)
    pats = emit_sweep.distinct_patterns(rows, a.every)
    if not pats:
        print("opt_werror_sweep: empty population (K35)")
        return 2
    arms = a.arms.split(",")
    levels = a.levels.split(",")
    work = a.out or tempfile.mkdtemp(prefix="optwerror.")
    os.makedirs(work, exist_ok=True)

    # 1. emit every (arm, pattern); key artifacts by content
    jobs = [(arm, i, p) for arm in arms for i, p in enumerate(pats)]
    texts = {}    # sha -> path

    def do_emit(j):
        arm, i, p = j
        path = os.path.join(work, "%s.%d.c" % (arm, i))
        if not emit(a.harness, p, arm, path, a.timeout):
            return (arm, i, None)
        with open(path, "rb") as fh:
            sha = hashlib.sha1(fh.read()).hexdigest()
        return (arm, i, sha, path)

    emitted = {}
    with ThreadPoolExecutor(a.jobs) as ex:
        for r in ex.map(do_emit, jobs):
            arm, i = r[0], r[1]
            if r[2] is None:
                emitted[(arm, i)] = None
                continue
            sha, path = r[2], r[3]
            if sha in texts:
                os.unlink(path)
            else:
                texts[sha] = path
            emitted[(arm, i)] = sha

    # 2. compile each distinct text once per level
    cjobs = [(sha, lv) for sha in texts for lv in levels]
    verdict = {}
    with ThreadPoolExecutor(a.jobs) as ex:
        for (sha, lv), v in zip(cjobs, ex.map(lambda j: gcc(texts[j[0]], j[1], a.timeout), cjobs)):
            verdict[(sha, lv)] = v

    # 3. report
    nfail = 0
    rc = 0
    print("# population: %d distinct patterns, %d distinct artifacts" % (len(pats), len(texts)))
    for arm in arms:
        ok = [i for i in range(len(pats)) if emitted[(arm, i)]]
        fails = {lv: 0 for lv in levels}
        for i in ok:
            for lv in levels:
                v = verdict[(emitted[(arm, i)], lv)]
                if v:
                    fails[lv] += 1
                    nfail += 1
                    print("FAIL\t%s\t%s\t%s\t%s" % (
                        arm, lv, emit_sweep.encode_escape(pats[i]), v))
        print("# arm %s: emitted %d, refused %d, %s" % (
            arm, len(ok), len(pats) - len(ok),
            ", ".join("%s failed %d" % (lv, fails[lv]) for lv in levels)))
        if not ok:
            print("# arm %s: no artifact emitted (K35)" % arm)
            rc = 2
    if rc:
        return rc
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main())
