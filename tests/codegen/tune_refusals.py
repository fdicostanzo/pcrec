#!/usr/bin/env python3
"""tests/codegen/tune_refusals.py: no `--tune` position decides which patterns compile (docs/spec/tuning.md §5.5¶2-¶3).

usage: tune_refusals.py PCREC [--every N] [--jobs N]     (run by run_tune_dial.sh §7; prints PASS:/FAIL: lines)

THE RULE, held at every position: all five compile or all five refuse. Three populations, each counted:
  RETURN  patterns that fit at some positions only. Each row names the position whose artifact the others ship (`min-size`,
          `balanced` or `max-speed`: one row or more for each that src/core/compile.c's TUNE_RETURN asks) and the positions that
          fit by themselves. The others must ship that artifact with their own token in RX_TUNE and `size-cap-retry` in
          RX_ENGINE_SEL, and say so once on stderr; under --size-cap=refuse they keep the refusal;
  LARGE   shapes stepped over the size limits, and the growth sweep's explicit emitted-size, node and product cells;
  CORPUS  one distinct corpus pattern in N, in both encodings (--every 1: all of them, about 65,000 compiles).
The corpus alone cannot see the fault: no pattern of it fits at some positions only. So a RETURN row whose positions
fit otherwise than it says fails here and is to be re-aimed, never dropped.

THE ORDER TUNE_RETURN rests on is measured too, over LARGE and CORPUS, in the bytes of source the limits count: `size` never
writes less than `min-size`, nor `speed` less than `balanced`, so those two are not asked. That holds rung for rung: where a
size limit made either artifact a fallback (`size-cap-retry`), the pair says nothing and is skipped; SKIPPED is one such.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "tests", "growth"), os.path.join(ROOT, "tests", "lib")]
import pcrec_tmproot   # noqa: E402,F401  roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
import emit_sweep   # noqa: E402  the corpus reader
import run_growth   # noqa: E402  the growth cells

POSITIONS = (("-2", "min-size"), ("-1", "size"), ("0", "balanced"), ("1", "speed"), ("2", "max-speed"))
U = ["-e", "utf8"]
WORDS = r"(?:\p{L}{1,50} ){3}"
MIN, BAL, MAX = "-2", "0", "2"
CAPITALS = r"\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}"


def letters(n):
    """n distinct classes, each `\\p{L}` and one arrow: their matcher is less text at `balanced` than at `min-size`."""
    return "(" + "".join(r"[\p{L}\x{%x}]" % (0x2190 + i) for i in range(n)) + ")"


def steps(n):
    """n distinct classes of every third character from U+0100 on: the matcher `max-speed` takes is the least text."""
    return "(" + "".join("[" + "".join(chr(0x100 + k + 3 * i) for i in range(1000)) + "]" for k in range(n)) + r")\1"


# (pattern, flags, the position whose artifact the others ship, the positions that fit by themselves)
RETURN = [(WORDS, U, MIN, (MIN,)), (WORDS, U + ["--unroll=8"], MIN, (MIN,)), (WORDS, U + ["-fno-size-term"], MIN, (MIN,)),
          (WORDS, U + ["--no-captures"], MIN, (MIN,)), (r"(?:\p{L}{1,80} ){2}\p{Lu}", U, MIN, (MIN,)),
          (r"\b\p{L}{1,160}\b\p{P}", U, MIN, (MIN,)), (r"(\p{L}{1,160}) \p{Lu}", U, MIN, (MIN,)),
          # the first run ends in the one attempt more that asks whether --unroll=1 helps
          (r"(\p{L}{1,2000}) \p{Lu}", U + ["-fno-size-term"], MIN, (MIN,)),
          (letters(72), U, BAL, (BAL, "1")), (letters(86), U, BAL, (BAL, "1")), (steps(47), U, MAX, (MAX,)),
          # K278: refused at every position with the prefilter a DFA overflow left; without it, only these positions fit
          (CAPITALS + "(?!" + letters(72) + ")", U, BAL, (BAL, "1")),
          # the entry that takes the callout declarations
          ("(?C1)" + letters(76), U + ["--callout", "1:once"], BAL, (BAL, "1"))]
# refused at every position, with other figures at min-size than at the others
SKIPPED = (r"([\p{L}\x{2190}][aeiou1][^\p{Cyrillic}\x{402}][Dd][aeiou4])+", U)   # `size` drops the prefilter `min-size` keeps
BOTH_REFUSE = (r"(?:(?:(?:(?:(?:(ab|c)){4}){4}){4}){4}){4}", ["-fprefilter"])
STEPPED = [(r"(?:\p{L}{1,N} ){3}", U, (4, 10, 30, 120)), (r"\p{L}{1,N}@", U, (5, 200, 400)),
           (r"(?:\p{Greek}|\p{Cyrillic}x|\p{Han}{2}){1,N}", U, (2, 5)),
           (r"(\p{L})(?:[^\p{Lu}]\1){N}", U, (20, 120, 480)),
           (r"(?:(?:(a|b)c{1,N}){N}){N}", [], (8, 14, 20)), (r"(?:(?:(?:(a|bc|d[ef])){N}x){N}y){N}\1", [], (5, 8, 12)),
           (r"(?:[a-z]+\d|x[^ ]y){N}z", [], (10, 200, 800)), (r"a.{N}b", ["--engine=dfa"], (8, 12)),
           (r"(a)(?:\w+\d\1|[^x]y){N}", [], (20, 140, 300)),
           (letters, U, (40, 71, 73, 80, 87, 120)), (steps, U, (20, 46, 48))]
GROWTH_LIMITS = {"PCREC_MAX_VM_EMIT_CODE_BYTES", "PCREC_MAX_EMIT_BYTES", "PCREC_MAX_VM_NODES"}
ARG_MAX = 100000            # one argv string holds 128 KB
FLOOR_LARGE, FLOOR_REFUSED, FLOOR_CORPUS, FLOOR_ORDER = 54, 15, 6000, 20
NOTE = "instead, which fits"
TOKEN = dict(POSITIONS)
STAMP_BAND = 10             # `min-size`'s RX_UNROLL_K_WHY can read `capacity-declined` where `size`'s reads `default`
NOT_LESS = (("size", "min-size"), ("speed", "balanced"))
RXT = "target w = words\n\npattern %s\nname words\nencoding utf8\nfeatures unicode-props\n" % WORDS
STAMPS = re.compile(rb'#define RX_(?:_[A-Z0-9]+_)?(TUNE|ENGINE_SEL) "([^"]*)"\n')
QUOTED = re.compile(rb'(VM_PREFILTER_WHY "size cap retry, hybrid )\d+')   # a refused attempt's size, stamps included (tuning.md §5.5¶2)
npass = nfail = 0


def text_of(artifact):
    """The artifact without what may differ between two positions that ship the same one."""
    return QUOTED.sub(rb"\1N", STAMPS.sub(b"", artifact))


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


def own_text(got):
    """position -> bytes of source, for the positions whose artifact no size limit made a fallback."""
    return {t: len(STAMPS.sub(b"", a)) for (_, t), (a, _) in zip(POSITIONS, got)
            if a is not None and (b"ENGINE_SEL", b"size-cap-retry") not in STAMPS.findall(a)}


def even(name, jobs, pool):
    """Holds the rule and the order over `jobs`; returns (patterns refused everywhere, uneven)."""
    refused = uneven = held = less = 0
    for (pattern, flags), got in pool.map(row, jobs):
        fits = [a is not None for a, _ in got]
        refused += not any(fits)
        if len(set(fits)) > 1:
            uneven += 1
            say(False, "%s: %s %r compiles at some positions only: %s" % (
                name, " ".join(flags), pattern[:80], ", ".join("%s %s" % (t, "yes" if f else "no")
                                                               for (_, t), f in zip(POSITIONS, fits))))
        text = own_text(got)
        for more, base in NOT_LESS:
            if more in text and base in text:
                held += 1
                if text[more] + STAMP_BAND < text[base]:
                    less += 1
                    say(False, "%s: %s %r: %s writes %d bytes, %s %d" % (
                        name, " ".join(flags), pattern[:80], more, text[more], base, text[base]))
    say(held >= 2 * FLOOR_ORDER and not less, "%s: `size` never writes less than `min-size`, nor `speed` less than `balanced` "
        "(%d pairs, floor %d)" % (name, held, 2 * FLOOR_ORDER))
    return refused, uneven


def returned(pool):
    for (pattern, flags, at, fit), (_, got) in zip(RETURN, pool.map(row, [r[:2] for r in RETURN])):
        art_at = dict(zip(TOKEN, got))[at][0]
        bad = [] if art_at is not None else ["%s itself does not ship it" % TOKEN[at]]
        for (pos, tok), (art, err) in zip(POSITIONS, got):
            told = [w for w in err.splitlines() if NOTE in w]
            if art is None:
                bad.append("%s refuses it: %s" % (tok, err.strip()[-160:]))
            elif pos in fit:
                if told:
                    bad.append("%s no longer fits by itself: re-aim this row" % tok)
            elif not told:
                bad.append("%s fits by itself: re-aim this row" % tok)
            elif len(told) != 1 or "--tune=%s; built at --tune=%s instead" % (tok, TOKEN[at]) not in told[0]:
                bad.append("%s does not say once that it was built at %s: %s" % (tok, TOKEN[at], told))
            elif art_at is not None and text_of(art) != text_of(art_at):
                bad.append("%s ships other bytes than %s" % (tok, TOKEN[at]))
            elif STAMPS.findall(art) != [(b"TUNE", tok.encode()), (b"ENGINE_SEL", b"size-cap-retry")]:
                bad.append("%s stamps %s" % (tok, STAMPS.findall(art)))
        say(not bad, "%s %s: the positions it is too large at ship %s's artifact and say so%s" % (
            " ".join(flags), pattern[:60], TOKEN[at], ": " + "; ".join(bad) if bad else ""))

    pattern, flags, _, fit = RETURN[0]
    got = row((pattern, flags + ["--size-cap=refuse"]))[1]
    say(got[0][0] is not None and all(a is None and "pattern too large" in e and NOTE not in e for a, e in got[1:]),
        "--size-cap=refuse keeps the refusal of the position asked for")
    err = compile_at("0", pattern, flags + ["--analysis", "default"])[1]
    say(err.count("declares no query") == 1 and err.count(NOTE) == 1, "a compile of two runs prints the analysis note once")
    small, asked = (compile_at(p, pattern, flags, ("--emit-ir",)) for p in ("-2", "0"))
    say(small[0] is not None and small[0] == asked[0] and asked[1].count(NOTE) == 1, "--emit-ir lists the program of the artifact that ships")
    facts = compile_at("0", pattern, flags, ("--emit-facts",))
    say(facts[0] is not None and facts[1].count(NOTE) == 1, "--emit-facts lists a pattern only another position fits")
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        src = os.path.join(d, "words.rxt")
        with open(src, "w", encoding="utf-8") as f:
            f.write(RXT)
        r = subprocess.run([ARGS.pcrec, "-o", "-", src], capture_output=True, timeout=600)
        say(r.returncode == 0 and r.stderr.count(NOTE.encode()) == 1 and b'_TUNE "balanced"' in r.stdout,
            "a .rxt target only another position fits compiles%s" % ("" if r.returncode == 0 else ": " + r.stderr.decode()[-200:]))
    got = row(SKIPPED)[1]
    sizes = [len(a or b"") for a, _ in got]
    say(all(sizes) and sizes[1] < sizes[0] and "size" not in own_text(got),
        "an artifact that lost its prefilter to a size limit is left out of the order: %s" % sizes)
    got = row(BOTH_REFUSE)[1]
    say(all(a is None and "pattern too large" in e for a, e in got) and all(e != got[0][1] for _, e in got[1:]),
        "a pattern every run refuses gets the refusal of the position asked for")


def main():
    with ThreadPoolExecutor(ARGS.jobs) as pool:
        returned(pool)

        large = [(t(n) if callable(t) else t.replace("N", str(n)), f) for t, f, ns in STEPPED for n in ns]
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
