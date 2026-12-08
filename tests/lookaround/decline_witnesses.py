#!/usr/bin/env python3
"""tests/lookaround/decline_witnesses.py -- [CHECKERS] U3 step 1 FOLD-FAMILY (2)
ONE-DECLINE-TABLE (r175 GENERAL-5, ruling R-2): the ONE reader of the `witness`
column of src/ir/dfa.c's `decline_rows[]`, for tests/lookaround/run_product_emit.sh
(which keeps no witness list of its own).

Usage: decline_witnesses.py DFA_C
Prints one `site|cell` line per witness cell (`entry|subject|startpos|answer|
pattern`, the C string's lines with C escapes decoded), `site|cost` for a row of
the declared kind `cost`, and `site|-` for a row whose column is EMPTY (the
runner's tie reds it). Exit 1 when the table is not found (a renamed table is
red, never an empty population). C comments are blanked first, by a scan that
leaves string literals alone (a comment in the table holds double quotes, a
witness may hold `/*` or `//`: r195 NEWCHECKS-2); a row's facts field is read
as text and skipped. A MALFORMED CELL is exit 1 (r195 NEWCHECKS-1): a cell is
`s|m` `|` subject `|` digits `|` (`-` | digits[,digits]) `|` a non-empty pattern
(which may itself hold `|`), never silently skipped.
"""
import re
import sys

src = open(sys.argv[1], encoding="utf-8").read()


def blank_comments(t):
    """Comments blanked (newlines kept), string and char literals copied whole."""
    out, i, n = [], 0, len(t)
    while i < n:
        if t.startswith("/*", i) or t.startswith("//", i):
            j = t.find("*/" if t[i + 1] == "*" else "\n", i + 2)
            j = n if j < 0 else (j + 2 if t[i + 1] == "*" else j)
            out.append(re.sub(r"[^\n]", " ", t[i:j])); i = j
        elif t[i] in "\"'":
            j = i + 1
            while j < n and t[j] != t[i]:
                j += 2 if t[j] == "\\" else 1
            out.append(t[i:j + 1]); i = j + 1
        else:
            out.append(t[i]); i += 1
    return "".join(out)


src = blank_comments(src)
m = re.search(r"\}\s*decline_rows\s*\[\s*PCREC_DSITE_N\s*\]\s*=\s*\{(.*?)\n\};", src, re.S)
if not m:
    sys.exit("decline_witnesses: no `decline_rows[PCREC_DSITE_N]` table in " + sys.argv[1])
ROW = re.compile(r'\[PCREC_DSITE_\w+\]\s*=\s*\{\s*"([a-z-]+)"\s*,\s*[^,"]+,'
                 r'((?:\s*"(?:[^"\\]|\\.)*")*)\s*\}')
CELL = re.compile(r"[sm]\|[^|]*\|\d+\|(?:-|\d+(?:,\d+)?)\|.+", re.S)
ESC = {"n": "\n", "t": "\t", "\\": "\\", '"': '"'}
for r in ROW.finditer(m.group(1)):
    lit = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', r.group(2)))
    text = re.sub(r"\\(.)", lambda e: ESC.get(e.group(1), "\\" + e.group(1)), lit)
    for cell in (text.split("\n") if text else ["-"]):
        if cell not in ("-", "cost") and not CELL.fullmatch(cell):
            sys.exit(f"decline_witnesses: site `{r.group(1)}`: malformed witness cell {cell!r} "
                     "(want entry|subject|startpos|answer|pattern)")
        print(r.group(1) + "|" + cell)
