#!/usr/bin/env python3
"""tests/lookaround/vlb2_cells.py — gate 1's STAGE-2 cell set: backreferences
inside a lookbehind ([VLOOKBEHIND] stage 2, docs/design/vlookbehind.md §6.2.6
gate 1). Compared against libpcre2 10.46 by run_lookaround_diff.sh §8 through
the same per-pattern runner as stage 1 (vlb_one.sh): every subject of the
mode's set, every startpos (character boundaries under UTF-8), the match span
AND every group span.

Written from the spec's rule (pattern_language.md §7.4¶5c: a reference counts
its group's length at both ends) and the design's axes (§6.2.6 gate 1, F15),
never from the emitter. The axes, crossed PAIRWISE rather than as a full
product, each axis value reached at least once per mode:
  POSITION   where the reference sits against its group: the group before
             the lookbehind; inside it; inside but written before the group;
             forward (the group after the lookbehind); inside a called group;
             inside a referenced group (chained); inside a DEFINE on the
             width path (a call into a DEFINE'd group holding the reference)
  CLASS      the referenced group: fixed, varying, fixed over the 255 cap,
             zero-width (empty, `{0}`), holding a DEFINE body, unset-able,
             quantified, containing a reference, containing a call,
             containing a lookaround
  SPELLING   \\N, \\gN, \\g{N}, \\g{-N}, \\g{+N}, \\k<n>, \\k'n', \\k{n}, (?P=n),
             \\g{n}
  CASE       (?i) off and on
  POLARITY   (?<=, (?<!, (?<*
The POSITION x CLASS product is complete (every pair); spelling, case and
polarity rotate through it, so each of their values meets many of both.

A generated pattern libpcre2 refuses is DROPPED here (it is gate 3's and
gate 7's question, not an answer cell), and the number dropped is printed
with the population: a growing drop is visible (K35). pcrec is never asked.

Modes: `byte` (every cell), `utf8` (every cell whose group class is under
the cap, on UTF-8 subjects), `utf8-invalid` (one cell per class).

Usage: vlb2_cells.py <out-patterns.tsv> <subjects-root>
  writes `<mode>\\t<pattern>` lines and one subject directory per mode, and
  prints `vlb2_cells: byte=N utf8=N utf8-invalid=N dropped=N` on stderr.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "docs", "design",
                                "eng_brep_measurements", "probes"))
import pcre2_ctypes as P                                    # noqa: E402

# (name, group body, under-the-cap?) — the referenced group's CLASS. `@` is
# replaced by a reference to group 1 where a class needs one (the
# "containing a reference" class refers to a group written before it).
CLASSES = [
    ("fixed",    "ab",               True),
    ("varying",  "a|bc",             True),
    ("overcap",  "a{300}",           False),
    ("empty",    "",                 True),
    ("zero",     "a{0}",             True),
    ("define",   "a(?(DEFINE)b+)",   True),
    ("quant",    "a{1,2}",           True),
    ("look",     "a(?=b)|bc",        True),
    ("call",     "a(?&w)",           True),
    ("ref",      "c\\k<p>|d",         True),
]

SPELLINGS = ["\\%d", "\\g%d", "\\g{%d}", "\\g{-R}", "\\g{+F}",
             "\\k<n>", "\\k'n'", "\\k{n}", "(?P=n)", "\\g{n}"]
POLARITY = [("(?<=", ")"), ("(?<!", ")"), ("(?<*", ")")]
CASES = ["", "(?i)"]

# Shared prefix definitions every pattern may name: group `p` (the
# "containing a reference" class's target) and group `w` (the "containing a
# call" class's callee), both DEFINE'd so they add no match of their own.
PRE = "(?(DEFINE)(?<w>b)(?<p>a))"   # groups 1 (w) and 2 (p)
NPRE = 2


def ref(spelling, g, at_g_relative):
    """The reference text for group number `g` (named `n`); `at_g_relative`
    is the relative distance for \\g{-R}/\\g{+F} (negative: back)."""
    if "%d" in spelling:
        return spelling % g
    if "-R" in spelling:
        return "\\g{-%d}" % at_g_relative if at_g_relative > 0 else "\\g{%d}" % g
    if "+F" in spelling:
        return "\\g{+%d}" % -at_g_relative if at_g_relative < 0 else "\\g{%d}" % g
    return spelling


def build(position, body, spelling, case, pol):
    """One pattern: the group (named `n`, number NPRE + 1 or later) placed
    by POSITION, its reference by SPELLING, the lookbehind by POL."""
    o, c = pol
    grp = "(?<n>%s)" % body
    g = NPRE + 1
    if position == "before":
        # group, then the lookbehind with the reference
        r = ref(spelling, g, 1)
        return case + PRE + grp + o + r + c + "x"
    if position == "inside":
        r = ref(spelling, g, 1)
        return case + PRE + o + grp + r + c + "x"
    if position == "inside_before":
        # the reference written before its group, both inside: an unset
        # group fails the reference, so this matches nothing on most
        # subjects; the answer is still compared
        r = ref(spelling, g, -1)
        return case + PRE + o + "(?:" + r + "|z)" + grp + c + "x"
    if position == "forward":
        r = ref(spelling, g, -1)
        return case + PRE + o + "x" + r + c + grp
    if position == "called":
        # a called group holding the reference
        r = ref(spelling, g, 2)   # inside a second group: two back
        return case + PRE + grp + "(?<c>y" + r + "){0}" + o + "(?&c)" + c + "x"
    if position == "chained":
        r = ref(spelling, g, 2)   # inside a second group: two back
        return case + PRE + grp + "(?<m>" + r + ")" + o + "\\k<m>" + c + "x"
    if position == "define":
        r = ref(spelling, g, 2)   # inside a second group: two back
        return (case + PRE + grp + "(?(DEFINE)(?<d>" + r + "))" + o
                + "(?&d)" + c + "x")
    raise ValueError(position)


POSITIONS = ["before", "inside", "inside_before", "forward", "called",
             "chained", "define"]

SUBJECTS = {
    "byte": ["", "x", "ax", "abx", "ababx", "aabx", "bcx", "abcx", "bcbcx",
             "ax", "aax", "ABx", "abABx", "Bcx", "bCbcx", "yabx", "yax",
             "ybcx", "abyabx", "cabx", "ab" + "a" * 300 + "x",
             "a" * 300 + "x", "a" * 600 + "x", "ca", "da", "cax", "dx",
             "xab", "xbc", "xa", "abcabx", "aabyabx", "bcybcx", "x" * 4],
    "utf8": ["", "x", "ax", "abx", "éabx", "bcéx", "aax",
             "éx", "ABx", "ababéx", "ybcx", "bcbcx", "xab"],
    "utf8-invalid": [b"\xffabx", b"ab\xa9x", b"\xc3abx", b"bc\xffbcx",
                     b"\xc3\xa9abx", b"ax"],
}


def accepts(mode, pat):
    opts = 0 if mode == "byte" else P.PCRE2_UTF
    try:
        P.compile(pat.encode("utf-8"), opts)
        return True
    except P.Pcre2Error:
        return False


def generated():
    rows = []
    k = 0
    seen_invalid = set()
    for pos in POSITIONS:
        for name, body, under in CLASSES:
            sp = SPELLINGS[k % len(SPELLINGS)]
            case = CASES[(k // 3) % len(CASES)]
            pol = POLARITY[k % len(POLARITY)]
            k += 1
            pat = build(pos, body, sp, case, pol)
            rows.append(("byte", pat))
            if under:
                rows.append(("utf8", pat))
                if name not in seen_invalid:
                    seen_invalid.add(name)
                    rows.append(("utf8-invalid", pat))
    # every spelling once more, on the plainest varying cell, per polarity
    for i, sp in enumerate(SPELLINGS):
        for pol in POLARITY:
            pat = build("before", "a|bc", sp, CASES[i % 2], pol)
            rows.append(("byte", pat))
            rows.append(("utf8", pat))
    return rows


def main():
    patfile, root = sys.argv[1], sys.argv[2]
    seen, rows, dropped = set(), [], 0
    for mode, pat in generated():
        if (mode, pat) in seen:
            continue
        seen.add((mode, pat))
        if not accepts(mode, pat):
            dropped += 1
            continue
        rows.append((mode, pat))
    with open(patfile, "w", encoding="utf-8") as f:
        for mode, pat in rows:
            f.write("%s\t%s\n" % (mode, pat))
    for mode, subs in SUBJECTS.items():
        d = os.path.join(root, mode)
        os.makedirs(d, exist_ok=True)
        for i, s in enumerate(subs):
            with open(os.path.join(d, "s%02d" % i), "wb") as f:
                f.write(s if isinstance(s, bytes) else s.encode("utf-8"))
    counts = {}
    for mode, _ in rows:
        counts[mode] = counts.get(mode, 0) + 1
    sys.stderr.write("vlb2_cells: %s dropped=%d\n" % (" ".join(
        "%s=%d" % (m, counts.get(m, 0)) for m in SUBJECTS), dropped))


if __name__ == "__main__":
    main()
