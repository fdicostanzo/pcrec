#!/usr/bin/env python3
"""tests/litscan/pair_price.py -- [PAIR, R-60] A SEARCH IS PRICED IN CYCLES, ITS
PASSES OVER THE TEXT AND ITS HITS (docs/spec/tuning.md §2.60; docs/design/memfn/look_locate.md, PAIR).

    pair_price.py PCREC [ROOT]      (run by tests/memfn/run_handoff_reach.sh)

TEXT: one row per place that prices a position, as emitted and under
`--memfn=no-pair-price`; every value is written by hand. `site` names the place.
`the run choice` is the place that must NOT price (tuning.md §2.28¶4): which run
is stated reads the summed rate alone, so its rows are the same both ways.
The run's `next` place shows as a refused compile where it alone is unpriced:
the kit ranks a position twice and says so.
SAME: without a byte-rate the switch moves nothing, byte for byte.
GROWTH: the pattern that turned quadratic when the run choice was priced (review
r313 F1), counted loads at 4, 8 and 16 KiB: about twice as many each time.
COST: counted loads (gate_growth.py's driver, never a clock) of a find-all over
a text that holds neither the pair nor the byte: one read a byte as emitted,
two switched."""
import os, re, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib"))
import pcrec_tmproot  # noqa: F401  (roots tempfile under the pcrec temp root)
import gate_growth as gg

OFF = "no-pair-price"
LONE = "no-lone-byte"       # row PL leads with the byte whatever it costs
# (site, pattern, --memfn list, REQ_BYTE, REQ_RUN, {byte: memchr count})
TEXT = [
    ("the run's scan position", r"(ab|cd)e", "", "101", "[6163][6264]65@2", {"e": 2}),
    ("the run's scan position", r"(ab|cd)e", OFF, "101", "[6163][6264]65@0", {"e": 1}),
    ("the run's next position", r"et(?i:z)[^c]*j", "", "106", "65745a@2/ffffdf", {"j": 1}),
    ("the run's next position", r"et(?i:z)[^c]*j", OFF, "106", "65745a@2/ffffdf", {"j": 1}),
    ("the lead", r"at (?i:z)[^c]*j", LONE, "106", "6174205a@3/ffffffdf", {"j": 1}),
    ("the lead", r"at (?i:z)[^c]*j", LONE + "," + OFF, "106", "6174205a@3/ffffffdf", {"j": 0}),
    ("the window's stop", r"[0-9]e", "", "101", "none", {"e": 1}),
    ("the window's stop", r"[0-9]e", OFF, "101", "none", {"e": 0}),
    ("pcrec's estimate", r"e(?i:t)(\d+)y", "", "101", "65[5474][30-39]@0", {}),
    ("pcrec's estimate", r"e(?i:t)(\d+)y", OFF, "121", "65[5474][30-39]@1", {}),
    # a pair whose bytes are less than 0.8 as common as the byte keeps the search
    # (priced at twice a byte's hit, `c` at 2 would win: the price before D221 addendum 3)
    ("a pair that is worth it", r"(?i)ab(?-i:c)", "", "99", "414263@1/dfdfff", {"b": 1, "B": 1, "c": 0}),
    # two rare bytes against one not so rare: the second pass over the text decides
    ("the passes over the text", r"a[\18]b", "", "98", "61[0138]62@2", {"b": 1}),
    # three members are a table walk, not a pair: priced as a pair, the class (0.22%) beats `v` (0.65%)
    ("pcrec's estimate, three members", r"[jqz]vve\d*X", "", "118", "[6a717a]767665@2", {}),
    ("the run choice", r"(?i:z)ee.*qq(?i:e)", "", "113", "5a6565@0/dfffff", {}),
    ("the run choice", r"(?i:z)ee.*qq(?i:e)", OFF, "113", "5a6565@0/dfffff", {}),
]
SAME = [r"(ab|cd)e", r"et(?i:z)[^c]*j", r"at (?i:z)[^c]*j", r"[0-9]e", r"e(?i:t)(\d+)y"]
# (pattern, one unit, the text's end); every size is a find-all from 0
GROWTH = [(r" *(?i:g)e +(?i:e)c(?:(\w+)\1)?", b" ", b"ecx")]
COST = [(r"(ab|cd)e", b"xyz "), (r"(?:x(?<=ax)|y)cd", b"abz ")]


def emit(pcrec, pat, enc, opts):
    r = subprocess.run([pcrec, "-p", "rx", "--features", "all", "-e", enc] + (["--memfn=" + opts] if opts else []) +
                       ["-o", "-", "--pattern", pat], capture_output=True, timeout=60)
    return r.stdout.decode("latin1") if r.returncode == 0 else None, r.stderr.decode("latin1").strip()


def main():
    pcrec = sys.argv[1]
    root = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(gg.HERE, "..", ".."))
    failed = 0

    def say(ok, m):
        nonlocal failed
        failed += not ok
        print(("PASS: pair price " if ok else "FAIL: pair price ") + m)

    for site, pat, opts, byte, run, counts in TEXT:
        name = "%s: %s (%s)" % (site, pat, opts or "as emitted")
        c, err = emit(pcrec, pat, "byte", opts)
        if c is None:
            say(False, "%s: refused: %s" % (name, err[:200]))
            continue
        got = tuple((re.search(r'^#define RX_%s "(.*)"$' % n, c, re.M) or [0, "<absent>"])[1] for n in ("REQ_BYTE", "REQ_RUN"))
        n = {b: len(re.findall(r"\bmemchr\([^,;]*, %d," % ord(b), c)) for b in counts}
        say((got, n) == ((byte, run), counts), "%s: %s %s, expected %s %s" % (name, got, n, (byte, run), counts))
    for pat in SAME:
        a, b = emit(pcrec, pat, "utf8", ""), emit(pcrec, pat, "utf8", OFF)
        say(a[0] is not None and a[0] == b[0], "no byte-rate: %s (utf8): the switch %s" %
            (pat, "moves nothing" if a[0] == b[0] else "MOVES the artifact"))
    for pat, unit in COST:
        try:
            got = []
            for flags in ([], ["--memfn=" + OFF]):
                with tempfile.TemporaryDirectory(prefix="pairprice.") as d:
                    if gg.build(pcrec, root, d, pat, "byte", flags) is None:
                        raise RuntimeError("does not compile")
                    gg.counter(root, d)
                    got.append(gg.loads(d, b"", unit, 8192, b""))
            (n, on), (_, off) = got
            say(on <= 1.01 * n and off >= 1.9 * n, "cost: %s over %r: %d loads in %d bytes, switched %d" % (pat, unit.decode(), on, n, off))
        except (RuntimeError, subprocess.SubprocessError) as e:
            say(False, "cost: %s: %s" % (pat, e))
    for pat, unit, end in GROWTH:
        try:
            with tempfile.TemporaryDirectory(prefix="pairprice.") as d:
                if gg.build(pcrec, root, d, pat, "byte", []) is None:
                    raise RuntimeError("does not compile")
                gg.counter(root, d)
                n = [gg.loads(d, b"", unit, k, end)[1] for k in (4096, 8192, 16384)]
            say(n[1] <= 2.2 * n[0] and n[2] <= 2.2 * n[1], "growth: %s over %r then %r: %s loads at 4, 8, 16 KiB" % (pat, unit.decode(), end.decode(), n))
        except (RuntimeError, subprocess.SubprocessError) as e:
            say(False, "growth: %s: %s" % (pat, e))
    print("pair price: %d text, %d same, %d cost and %d growth rows, %d failed" % (len(TEXT), len(SAME), len(COST), len(GROWTH), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
