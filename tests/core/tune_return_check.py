#!/usr/bin/env python3
"""tests/core/tune_return_check.py ROOT: the list of `--tune` positions a compile refused for its size is run at
(TUNE_RETURN, src/core/compile.c) covers every cell of the dial. Prints PASS:/FAIL: lines; run by run_core_tests.sh.

THE RULE. A position not in the list never fits a pattern that every listed one refuses. For each such position COVER names
the listed position it is compared with and every cell the two differ in, each with both values and the reason the
difference never makes the source text smaller. The cells are read from the sources, never typed here:
  - the columns of TUNE_TABLE (src/core/tune.c), whatever columns its rows name;
  - the rows of ROWS and TAB_ROWS (src/gen/clskit.c) each position reads, from their position masks.
A new column, row or value, a moved mask, a position dropped from the list: each is a difference COVER does not state, or one
it states and that is gone, and is red until the list has been looked at. So is a new reader of the position itself.
tests/codegen/tune_refusals.py measures the two orders the reasons claim, in bytes of source.
"""
import os
import re
import sys

ROOT = sys.argv[1]
TOKENS = ("MIN_SIZE", "SIZE", "BALANCED", "SPEED", "MAX_SPEED")
BITS = ("TP_M2", "TP_M1", "TP_0", "TP_P1", "TP_P2")
OWN = {"pos", "token"}          # the position's own names, no cell

COVER = {
    "SIZE": ("MIN_SIZE", {
        "size_term_bar": ("85", "95", "over a limit the ladder takes any factor that fits, whatever the bar"),
        "size_term_threshold": ("80000", "40000", "the lower threshold runs the ladder wherever the higher does"),
        "deny": ("{ 0, { 0 } }", "{ .flags_or = 0, .xdeny_or = PCREC_XSET_INIT(PREMUL_TABLE) }",
                 "the premultiplied table has larger numbers and more rows of them"),
    }),
    "SPEED": ("BALANCED", {
        "vm_inline_chain_max": ("8192", "0", "the larger term only copies entry bodies or lengthens an attribute"),
    }),
}

# Every reader of the position under src/, by file: a new file reads a cell this check does not know.
READERS = {
    "src/core/tune.c": "the table and its accessors",
    "src/core/compile.c": "the ladder's bar and threshold, the deny mask, the list",
    "src/core/internal.h": "declarations",
    "src/gen/clskit.c": "ROWS and TAB_ROWS",
    "src/gen/emit_vm.c": "the entry chain's term; hands the position to clskit.c",
    "src/gen/emit_dfa.c": "the stamp; hands the position to clskit.c",
    "src/gen/emit_finish.c": "hands the position to clskit.c",
    "src/gen/part_layout.c": "the three part_* columns",
    "src/parse/rxt_source.c": "the `tune` line of a .rxt file, a request and no cell",
}
READ = re.compile(r"(?:->|\.)tune\b|\bpcrec_tune_\w+\s*\(")

npass = nfail = 0


def say(good, text):
    global npass, nfail
    npass, nfail = npass + good, nfail + (not good)
    print(("PASS: " if good else "FAIL: ") + "tune-return: " + text)


def source(path):
    """The file's text without its comments."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return re.sub(r"/\*.*?\*/", " ", f.read(), flags=re.S)


def body(text, head, path):
    """The text between the braces of the initializer that `head` starts."""
    m = re.search(head + r"[^={;]*=\s*\{", text)
    if not m:
        sys.exit("FAIL: tune-return: no %s in %s" % (head, path))
    return text[m.end():closing(text, m.end())]


def closing(text, i):
    depth = 1
    while depth:
        depth += {"{": 1, "}": -1}.get(text[i], 0)
        i += 1
    return i - 1


def groups(text):
    """The top-level { ... } groups of `text`, without their braces."""
    out, i = [], 0
    while (i := text.find("{", i)) >= 0:
        j = closing(text, i + 1)
        out.append(text[i + 1:j])
        i = j + 1
    return out


def split(text):
    """`text` at its top-level commas; strings, (), {} are kept whole."""
    out, depth, quoted, last = [], 0, False, 0
    for i, c in enumerate(text):
        if c == '"' and text[i - 1] != "\\":
            quoted = not quoted
        elif not quoted:
            depth += (c in "({") - (c in ")}")
            if c == "," and depth == 0:
                out.append(text[last:i])
                last = i + 1
    return [" ".join(x.split()) for x in out + [text[last:]] if x.strip()]


def table_cells():
    """{position: {column: value}} of TUNE_TABLE."""
    cells = {}
    for g in groups(body(source("src/core/tune.c"), r"\bTUNE_TABLE\b", "src/core/tune.c")):
        row = dict(re.fullmatch(r"\.(\w+) = (.*)", x).groups() for x in split(g))
        cells[row["pos"].removeprefix("PCREC_TUNE_")] = {k: v for k, v in row.items() if k not in OWN}
    return cells


def class_rows():
    """{row name: the positions that read it} of the two class-form tables."""
    text, rows = source("src/gen/clskit.c"), {}
    every = re.search(r"#define TP_ALL (.*)", text).group(1)
    for table in ("ROWS", "TAB_ROWS"):
        for g in groups(body(text, r"\b%s\b" % table, "src/gen/clskit.c")):
            name, _, mask = split(g)[:3]
            bits = re.findall(r"TPOS\((\w+)\)", mask.replace("TP_ALL", every))
            if not bits or set(bits) - set(BITS):
                sys.exit("FAIL: tune-return: %s row %s: cannot read the positions %r" % (table, name, mask))
            rows["%s %s" % (table, name.strip('"'))] = {TOKENS[BITS.index(b)] for b in bits}
    return rows


def main():
    listed = re.findall(r"PCREC_TUNE_(\w+)", body(source("src/core/compile.c"), r"\bTUNE_RETURN\b", "src/core/compile.c"))
    cells, rows = table_cells(), class_rows()
    say(set(cells) == set(TOKENS) and len({frozenset(c) for c in cells.values()}) == 1 and len(cells["SIZE"]) >= 7 and len(rows) >= 13,
        "read %d columns at %d positions and %d class-form rows" % (len(cells["SIZE"]), len(cells), len(rows)))
    say(len(set(listed)) == len(listed) and set(listed) <= set(TOKENS), "the list: " + ", ".join(listed))
    for pos in TOKENS:
        if pos in listed:
            continue
        if pos not in COVER:
            say(False, "%s is not in the list and COVER does not say which listed position never writes more" % pos)
            continue
        base, stated = COVER[pos]
        found = {k: (v, cells[base].get(k)) for k, v in cells[pos].items() if v != cells[base].get(k)}
        found.update({n: (pos in at, base in at) for n, at in rows.items() if (pos in at) != (base in at)})
        bad = [] if base in listed else ["%s is not in the list" % base]
        bad += ["%s differs (%s against %s) and COVER does not say so" % (k, *v) for k, v in found.items() if k not in stated]
        bad += ["COVER states %s as %s against %s, the sources have %s" % (k, *v[:2], "%s against %s" % found[k] if k in found else "no difference")
                for k, v in stated.items() if found.get(k) != v[:2]]
        say(not bad, "%s is covered by %s, %d cells stated%s" % (pos, base, len(stated), ": " + "; ".join(bad) if bad else ""))
    readers = set()
    for d, _, files in os.walk(os.path.join(ROOT, "src")):
        for f in files:
            path = os.path.relpath(os.path.join(d, f), ROOT)
            if f.endswith((".c", ".h")) and READ.search(source(path)):
                readers.add(path)
    say(readers == set(READERS), "%d files read the position%s" % (len(readers), "" if readers == set(READERS) else
        ": new %s, gone %s" % (sorted(readers - set(READERS)), sorted(set(READERS) - readers))))
    return 1 if nfail else 0


sys.exit(main())
