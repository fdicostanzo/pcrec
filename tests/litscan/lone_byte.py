#!/usr/bin/env python3
"""tests/litscan/lone_byte.py -- [K199's class, R-58] THE NEEDED BYTE'S EARLY
TEST STAYS UNLESS SOMETHING IMPLIES IT (docs/spec/tuning.md §2.59;
docs/design/memfn/look_locate.md, KEEP).

    lone_byte.py PCREC [ROOT]      (run by tests/memfn/run_handoff_reach.sh)

COST: counted loads (gate_growth.py's driver, never a clock) of a find-all
over unit*k . suffix at 2, 4 and 8 KiB, as emitted and under
`--memfn=no-lone-byte`. The `default` side is held to a cap in loads a byte.
The switched side is held to what it shows: `quadratic` (x3.5 or more a
doubling), `linear` (inside the cap too: the one-pass search re-reads nothing),
`more` (at least 1.25 times the default's loads) or `same` (a
control: the byte is tested by an older row, so the switch must move nothing).
`price` is the one case where the lone test costs: at most 2 loads a byte more
than the switched artifact, and more than it (the test is really there).

TEXT: the stamps, and how often a byte's `memchr` is written, by hand. The rows
under both switches (`no-lone-byte,no-fd-pres-g1`) carry the values of the tree
before the row under `no-fd-pres-g1` alone (5e979a56d, lane keepbyte): a reply
field set from the pick and not from the row shows there and nowhere else.

`(?<=key=)[a-z ]*,` is a TEXT row: its fault is the scan's cost a byte, and a
scan reads each byte once, as the `memchr` does, so loads cannot see it."""
import os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib"))
import pcrec_tmproot  # noqa: F401  (roots tempfile under the pcrec temp root)
import gate_growth as gg

OFF = "no-lone-byte"
ATTEMPT = ["-fno-one-pass-caret"]   # by default these patterns are searched in one pass
G1 = "no-fd-pres-g1"
K199 = r"(?<=key=)[a-z]+[^#]*d(?:$|^)"
TESTED = r"(?<=key=)[a-z]+[^#]*zbcdefghijklmnopqrs[^#]*z(?:$|^)"

# (pattern, encoding, unit, suffix, cap in loads a byte, the switched side[, options of both sides])
COST = [
    (K199, "byte", b"key=ab ", b"", 1.01, "quadratic", ATTEMPT),
    (K199, "byte", b"key=ab ", b"", 1.01, "linear"),
    # `z` is in the run, but outside the 8 positions the pre-check compares
    (TESTED, "utf8", b"key=ab bcdefghijklmnopqrs ", b"", 1.01, "quadratic", ATTEMPT),
    (TESTED, "utf8", b"key=ab bcdefghijklmnopqrs ", b"", 1.01, "linear"),
    (r"(?m)^ab*c", "byte", b"ab\n", b"", 1.01, "more"),
    (r"foo\d*,", "byte", b"foo12 ", b"", 1.01, "more"),
    (r"(?:alpha|alps|alp)x", "utf8", b"alpha ", b"", 1.01, "more"),
    # tested by an older row today; SPAN (look_locate.md) would drop it without
    # this one
    (r"(?<=id=)[a-z ]*,", "byte", b"id=on ", b"", 1.01, "same"),
    (r"foo\d*,", "byte", b"foo12, ", b"", 4.0, "price"),
    (r"foo\d*,", "byte", b"aaaaaaaa", b",", 2.01, "price"),
]
# (pattern, encoding, --memfn list, REQ_WHY, REQ_HANDOFF, {byte: memchr count}, first byte tested before the run)
TEXT = [
    (r"foo\d*,", "byte", "", "emitted", "none", {",": 1, "f": 1}, None),
    (r"foo\d*,", "byte", OFF, "dominated", "none", {",": 0, "f": 1}, None),
    (r"foo\d*,", "byte", OFF + "," + G1, "emitted", "0", {}, None),
    (r"(?<=key=)[a-z ]*,", "byte", "", "emitted", "none", {",": 1}, None),
    (r"(?<=key=)[a-z ]*,", "byte", OFF, "dominated", "none", {",": 0}, None),
    (r"(?<=ab|b)a", "byte", "", "emitted", "none", {"a": 1}, None),
    (r"(?<=ab|b)a", "byte", OFF + "," + G1, "emitted", "0", {}, None),
    (r"(?<=ab|b)a", "byte", G1, "emitted", "0", {}, None),
    (r"foo.*bar", "byte", "", "emitted", "none", {"b": 1, "f": 1}, None),
    # an older row's until a pair was priced as two searches (tuning.md §2.60):
    # the search stops on `e` now, and only the lone test keeps `y`
    (r"(?i:t)e +y", "byte", "", "emitted", "none", {"y": 1}, None),
    (r"(?i:t)e +y", "byte", OFF, "dominated", "none", {"y": 0}, None),
    (r"x\d*", "byte", "", "dominated", "none", {"x": 1}, None),
    (r"(?:alpha|alps|alp)x", "utf8", "", "emitted", "0", {"x": 1}, "x"),
    (r"(?:alpha|alps|alp)x", "utf8", OFF, "emitted", "0", {"x": 0}, ""),
]
COST_FLOOR, TEXT_FLOOR = 10, 14


def loads3(pcrec, root, pat, enc, flags, unit, suffix):
    with tempfile.TemporaryDirectory(prefix="lonebyte.") as d:
        if gg.build(pcrec, root, d, pat, enc, flags) is None:
            raise RuntimeError("does not compile")
        gg.counter(root, d)
        return [gg.loads(d, b"", unit, n, suffix) for n in (2048, 4096, 8192)]


def cost(a):
    pcrec, root, (pat, enc, unit, suffix, cap, side, *more) = a
    both = more[0] if more else []
    name = "cost %s (%s, %r)" % (" ".join(both + [pat]), enc, (unit + b".." + suffix).decode())
    try:
        on = loads3(pcrec, root, pat, enc, both, unit, suffix)
        off = loads3(pcrec, root, pat, enc, both + ["--memfn=" + OFF], unit, suffix)
    except (RuntimeError, subprocess.SubprocessError) as e:
        return False, "%s: %s" % (name, e)
    k, s = [t for _, t in on], [t for _, t in off]
    ok = all(t <= cap * n for n, t in on)
    ok = ok and {"quadratic": s[1] >= 3.5 * s[0] and s[2] >= 3.5 * s[1],
                 "linear": all(t <= cap * n for n, t in off),
                 "more": all(y >= 1.25 * x for x, y in zip(k, s)),
                 "same": k == s,
                 "price": all(y < x <= y + 2 * n for (n, x), y in zip(on, s))}[side]
    return ok, "%s: loads %s, switched (%s) %s, cap %.2f a byte" % (name, k, side, s, cap)


def text(a):
    pcrec, root, (pat, enc, opts, why, hand, counts, lead) = a
    name = "text %s (%s%s)" % (pat, enc, ", " + opts if opts else "")
    with tempfile.TemporaryDirectory(prefix="lonebyte.") as d:
        try:
            c = gg.build(pcrec, root, d, pat, enc, ["--memfn=" + opts] if opts else [])
        except RuntimeError as e:
            return False, "%s: %s" % (name, e)
    if c is None:
        return False, name + ": does not compile"
    stamp = lambda n: (re.search(r'^#define RX_%s "(.*)"$' % n, c, re.M) or [0, "<absent>"])[1]
    got = {b: len(re.findall(r"\bmemchr\([^,;]*, %d," % ord(b), c)) for b in counts}
    bad = []
    if (stamp("REQ_WHY"), stamp("REQ_HANDOFF")) != (why, hand):
        bad.append("REQ_WHY %s REQ_HANDOFF %s, expected %s %s" % (stamp("REQ_WHY"), stamp("REQ_HANDOFF"), why, hand))
    if got != counts:
        bad.append("memchr counts %s, expected %s" % (got, counts))
    if lead is not None:
        run = c.find("rx_reqrun(subject")
        m = re.search(r"!memchr\([^,;]*, (\d+),", c[:run]) if run >= 0 else None
        first = chr(int(m[1])) if m else ""
        if run < 0 or first != lead:
            bad.append("the byte tested before the run's search is %r, expected %r (run call %s)"
                       % (first, lead, "found" if run >= 0 else "ABSENT"))
    return not bad, name + ": " + ("; ".join(bad) or "as expected")


def main():
    pcrec = sys.argv[1]
    root = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else os.path.join(gg.HERE, "..", ".."))
    with ThreadPoolExecutor(min(6, os.cpu_count() or 1)) as ex:
        c = list(ex.map(cost, [(pcrec, root, r) for r in COST]))
        t = list(ex.map(text, [(pcrec, root, r) for r in TEXT]))
    for ok, m in c + t:
        print(("PASS: lone byte " if ok else "FAIL: lone byte ") + m)
    failed = sum(not ok for ok, _ in c + t)
    for what, n, floor in (("cost", len(c), COST_FLOOR), ("text", len(t), TEXT_FLOOR)):
        if n < floor:
            failed += 1
            print("FAIL: lone byte: %d %s rows, below the floor of %d" % (n, what, floor))
    print("lone byte: %d cost and %d text rows, %d failed" % (len(c), len(t), failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
