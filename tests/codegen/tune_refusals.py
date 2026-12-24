#!/usr/bin/env python3
"""tests/codegen/tune_refusals.py: no `--tune` position decides which patterns compile (docs/spec/tuning.md §5.5¶2-¶3).

usage: tune_refusals.py PCREC [--every N] [--jobs N]     (run by run_tune_dial.sh §7; prints PASS:/FAIL: lines)

THE RULE, held at every position against `min-size`: both compile or both refuse. Three populations, each counted:
  SECOND  patterns only min-size's cells fit: every other position must ship min-size's artifact with its own token
          in RX_TUNE and `size-cap-retry` in RX_ENGINE_SEL, say so once on stderr, and say nothing about another position under --size-cap=refuse, which keeps the refusal;
  LARGE   shapes stepped over the size limits, and the growth sweep's explicit emitted-size, node and product cells;
  CORPUS  one distinct corpus pattern in N, in both encodings (--every 1: all of them, about 65,000 compiles).
The corpus alone cannot see the fault: no pattern of it fits at one position only. So a SECOND row that stops
needing a second run fails here and is to be re-aimed, never dropped.
"""
import argparse
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "tests", "growth")]
import emit_sweep   # noqa: E402  the corpus reader
import run_growth   # noqa: E402  the growth cells

POSITIONS = (("-2", "min-size"), ("-1", "size"), ("0", "balanced"), ("1", "speed"), ("2", "max-speed"))
U = ["-e", "utf8"]
WORDS = r"(?:\p{L}{1,50} ){3}"
SECOND = [(WORDS, U), (WORDS, U + ["--unroll=8"]), (WORDS, U + ["-fno-size-term"]), (WORDS, U + ["--no-captures"]),
          (r"(?:\p{L}{1,80} ){2}\p{Lu}", U), (r"\b\p{L}{1,160}\b\p{P}", U), (r"(\p{L}{1,160}) \p{Lu}", U)]
# refused at every position, with other figures at min-size than at the position asked for
BOTH_REFUSE = (r"(?:(?:(?:(?:(?:(ab|c)){4}){4}){4}){4}){4}", ["-fprefilter"])
STEPPED = [(r"(?:\p{L}{1,N} ){3}", U, (4, 10, 30, 120)), (r"\p{L}{1,N}@", U, (5, 200, 400)),
           (r"(?:\p{Greek}|\p{Cyrillic}x|\p{Han}{2}){1,N}", U, (2, 5)),
           (r"(\p{L})(?:[^\p{Lu}]\1){N}", U, (20, 120, 480)),
           (r"(?:(?:(a|b)c{1,N}){N}){N}", [], (8, 14, 20)), (r"(?:(?:(?:(a|bc|d[ef])){N}x){N}y){N}\1", [], (5, 8, 12)),
           (r"(?:[a-z]+\d|x[^ ]y){N}z", [], (10, 200, 800)), (r"a.{N}b", ["--engine=dfa"], (8, 12)),
           (r"(a)(?:\w+\d\1|[^x]y){N}", [], (20, 140, 300))]
GROWTH_LIMITS = {"PCREC_MAX_VM_EMIT_CODE_BYTES", "PCREC_MAX_EMIT_BYTES", "PCREC_MAX_VM_NODES"}
ARG_MAX = 100000            # one argv string holds 128 KB
FLOOR_LARGE, FLOOR_REFUSED, FLOOR_CORPUS = 45, 15, 6000
NOTE = "built at --tune=min-size instead"
STAMPS = re.compile(rb'#define RX_(TUNE|ENGINE_SEL) "([^"]*)"\n')
npass = nfail = 0


def say(good, text):
    global npass, nfail
    npass, nfail = npass + good, nfail + (not good)
    print(("PASS: §7: " if good else "FAIL: §7: ") + text, flush=True)


def compile_at(pos, pattern, flags, what=("-o", "-")):
    """(the artifact, or None where refused; stderr) of one compile; a crash or a timeout stops the check."""
    r = subprocess.run([ARGS.pcrec, "-p", "rx", "--features=all", "--tune=" + pos, *what] + flags +
                       ["--pattern", pattern], capture_output=True, timeout=600)
    err = r.stderr.decode("utf-8", "replace")
    if r.returncode not in (0, 1) or "internal error" in err or "out of memory" in err:
        sys.exit("FAIL: §7: --tune=%s %s %r: rc %d %s" % (pos, " ".join(flags), pattern[:80], r.returncode, err[-300:]))
    return (r.stdout if r.returncode == 0 else None), err


def row(job):
    pattern, flags = job
    return job, [compile_at(p, pattern, flags) for p, _ in POSITIONS]


def even(name, jobs, pool):
    """Holds the rule over `jobs`; returns (patterns refused everywhere, uneven)."""
    refused = uneven = 0
    for (pattern, flags), got in pool.map(row, jobs):
        fits = [a is not None for a, _ in got]
        refused += not any(fits)
        if len(set(fits)) > 1:
            uneven += 1
            say(False, "%s: %s %r compiles at some positions only: %s" % (
                name, " ".join(flags), pattern[:80], ", ".join("%s %s" % (t, "yes" if f else "no")
                                                               for (_, t), f in zip(POSITIONS, fits))))
    return refused, uneven


def second_runs(pool):
    for (pattern, flags), got in pool.map(row, SECOND):
        what = "%s %r" % (" ".join(flags), pattern)
        small = got[0][0]
        bad = []
        if small is None or b'#define RX_TUNE "min-size"' not in small:
            bad.append("min-size itself does not ship it")
        if NOTE in got[0][1]:
            bad.append("min-size says it was built at another position")
        for (_, tok), (art, err) in zip(POSITIONS[1:], got[1:]):
            if art is None:
                bad.append("%s refuses it: %s" % (tok, err.strip()[-160:]))
            elif STAMPS.sub(b"", art) != STAMPS.sub(b"", small):
                bad.append("%s ships other bytes than min-size (or it fits there now: re-aim this row)" % tok)
            elif STAMPS.findall(art) != [(b"TUNE", tok.encode()), (b"ENGINE_SEL", b"size-cap-retry")]:
                bad.append("%s stamps %s" % (tok, STAMPS.findall(art)))
            elif err.count(NOTE) != 1 or "--tune=%s;" % tok not in err:
                bad.append("%s does not say once that it was built at min-size" % tok)
        say(not bad, "%s: every position ships min-size's artifact and says so%s" % (what, ": " + "; ".join(bad) if bad else ""))

    pattern, flags = SECOND[0]
    got = row((pattern, flags + ["--size-cap=refuse"]))[1]
    say(got[0][0] is not None and all(a is None and "pattern too large" in e and NOTE not in e for a, e in got[1:]),
        "--size-cap=refuse keeps the refusal of the position asked for")
    err = compile_at("0", pattern, flags + ["--analysis", "default"])[1]
    say(err.count("declares no query") == 1 and err.count(NOTE) == 1, "a compile of two runs prints the analysis note once")
    small, asked = (compile_at(p, pattern, flags, ("--emit-ir",)) for p in ("-2", "0"))
    say(small[0] is not None and small[0] == asked[0] and asked[1].count(NOTE) == 1, "--emit-ir lists the program of the artifact that ships")
    got = row(BOTH_REFUSE)[1]
    say(all(a is None and "pattern too large" in e for a, e in got) and all(e != got[0][1] for _, e in got[1:]),
        "a pattern both runs refuse gets the refusal of the position asked for")


def main():
    with ThreadPoolExecutor(ARGS.jobs) as pool:
        second_runs(pool)

        large = [(t.replace("N", str(n)), f) for t, f, ns in STEPPED for n in ns]
        large += [(c.pattern, []) for c in run_growth.build_cells(0, 250)
                  if c.limit in GROWTH_LIMITS and c.family in ("spine", "memory") and len(c.pattern) < ARG_MAX]
        refused, uneven = even("large", large, pool)
        say(len(large) >= FLOOR_LARGE and refused >= FLOOR_REFUSED and not uneven,
            "large shapes: %d patterns (floor %d), %d refused everywhere (floor %d), %d uneven" % (
                len(large), FLOOR_LARGE, refused, FLOOR_REFUSED, uneven))

        every = emit_sweep.distinct_patterns(emit_sweep.enumerate_corpus(ARGS.pcrec, ROOT, 60))
        some = [p for p in every[::ARGS.every] if b"\0" not in (p if isinstance(p, bytes) else p.encode("utf-8", "surrogateescape"))]
        refused, uneven = even("corpus", [(p, e) for p in some for e in ([], U)], pool)
        say(len(every) >= FLOOR_CORPUS and len(some) * ARGS.every >= FLOOR_CORPUS and not uneven,
            "corpus: %d of %d distinct patterns (floor %d), both encodings, %d refused everywhere, %d uneven" % (
                len(some), len(every), FLOOR_CORPUS, refused, uneven))
    print("tune-refusals: %d passed, %d failed" % (npass, nfail))
    return 1 if nfail else 0


ap = argparse.ArgumentParser()
ap.add_argument("pcrec")
ap.add_argument("--every", type=int, default=10)
ap.add_argument("--jobs", type=int, default=2)
ARGS = ap.parse_args()
sys.exit(main())
