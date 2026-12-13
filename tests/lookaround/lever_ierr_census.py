#!/usr/bin/env python3
"""tests/lookaround/lever_ierr_census.py -- the LEVER INTERNAL-ERROR census
(K186, review r208 ANSWERS-2 ruling; opt-in, run as a queue job).

WHAT IT ANSWERS. Does any pattern refuse with an `internal error:` under the
checker product (docs/spec/tuning.md §2.32 row 2; the test-only lever
`--harness=product` until [CHECKERS] U3 step 4c, the default since step 4a)?
An internal error is pcrec's own defect class (a premise one site relies on
and another broke), never a pattern's fault, and U3 step 4 (the lever's
default flip) does not flip with one open (docs/design/checkers/checkers.md, step 4's
preconditions). The census reads 0 or it is red.

POPULATION. Every distinct pattern of every `.rxt` row in the tree
(`scripts/emit_sweep.py`'s own corpus enumeration, `--features all`), under
the byte and the UTF-8 encodings, PLUS the cousins file (one pattern per line,
`#` comments): the constructed fact-FAILS cousins review r208 found, which no
corpus row carries. The population is counted and an empty one is red (K35).

CONTROL. `--bin` takes any harness binary; run it with r208's frozen subject
(c935b3e90) over the cousins alone (`--no-corpus`) and it reads the K186
internal errors (red), which is the census failing on its defect.

OUTPUT. One `IERR\t<enc>\t<pattern-escaped>\t<message>` line per internal
error (`TIMEOUT\t...` per compile over the bound, which is red too: an
unread compile is not a 0), then `== lever_ierr_census DONE patterns=N
compiles=M ierr=K timeout=T`. Exit 0 iff K == 0, T == 0 and N > 0.

usage: python3 -I tests/lookaround/lever_ierr_census.py --bin BUILD/pcrec-harness
           [--tree TREE] [--cousins FILE] [--no-corpus] [--jobs N]
"""
import argparse
import concurrent.futures as cf
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TREE, "scripts"))
sys.path.insert(0, os.path.join(TREE, "tests", "lib"))
import pcrec_tmproot  # noqa: E402,F401  (roots tempfile + TMPDIR under the temp root, never /tmp)
import emit_sweep  # noqa: E402  (the corpus enumeration, shared on purpose)

ENCODINGS = (("byte", []), ("utf8", ["-e", "utf8"]))


def read_cousins(path):
    out = []
    with open(path, "rb") as fh:
        for line in fh:
            line = line.rstrip(b"\n")
            if not line or line.startswith(b"#"):
                continue
            out.append(line)   # bytes, as the corpus enumeration's
    return out


def compile_one(binp, pattern, enc_args, timeout):
    # a real output path (pcrec writes `<out>.h` beside `-o`, so /dev/null
    # cannot be the target), in a per-compile directory under TMPDIR
    with tempfile.TemporaryDirectory(prefix="lever_ierr.") as d:
        argv = [binp, "-p", "rx", "--features", "all"] + enc_args
        argv += ["-o", os.path.join(d, "a.c"), "--pattern", pattern]
        try:
            p = subprocess.run(argv, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               timeout=timeout)
        except subprocess.TimeoutExpired:
            return "TIMEOUT"
    err = p.stderr.decode("utf-8", "replace")
    for line in err.splitlines():
        if "internal error" in line:
            return line.strip()
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bin", required=True)
    ap.add_argument("--tree", default=TREE)
    ap.add_argument("--cousins", default=os.path.join(HERE, "lever_ierr_cousins.txt"))
    ap.add_argument("--no-corpus", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--timeout", type=float, default=60.0)
    a = ap.parse_args()

    pats = set()
    if not a.no_corpus:
        rows = emit_sweep.enumerate_corpus(a.bin, a.tree, a.timeout)
        pats.update(r[2] for r in rows)
    ncorpus = len(pats)
    pats.update(read_cousins(a.cousins))
    pats = sorted(pats)
    if not pats or (not a.no_corpus and ncorpus == 0):
        print("== lever_ierr_census EMPTY population (K35)", flush=True)
        return 2
    tasks = [(p, enc, args) for p in pats for enc, args in ENCODINGS]
    nierr = ntimeout = 0
    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = {ex.submit(compile_one, a.bin, p, args, a.timeout): (p, enc)
                for p, enc, args in tasks}
        for fut in cf.as_completed(futs):
            p, enc = futs[fut]
            msg = fut.result()
            if msg is None:
                continue
            if msg == "TIMEOUT":
                ntimeout += 1
                print(f"TIMEOUT\t{enc}\t{emit_sweep.encode_escape(p)}",
                      flush=True)
                continue
            nierr += 1
            print(f"IERR\t{enc}\t{emit_sweep.encode_escape(p)}\t{msg}",
                  flush=True)
    print(f"== lever_ierr_census DONE patterns={len(pats)} corpus={ncorpus} "
          f"compiles={len(tasks)} ierr={nierr} timeout={ntimeout}", flush=True)
    return 0 if nierr == 0 and ntimeout == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
