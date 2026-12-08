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
red, never an empty population). C comments are blanked first (a comment in the
table holds double quotes); a row's facts field is read as text and skipped.
"""
import re
import sys

src = open(sys.argv[1], encoding="utf-8").read()
src = re.sub(r"/\*.*?\*/", lambda m: " " * len(m.group(0)), src, flags=re.S)
m = re.search(r"\}\s*decline_rows\s*\[\s*PCREC_DSITE_N\s*\]\s*=\s*\{(.*?)\n\};", src, re.S)
if not m:
    sys.exit("decline_witnesses: no `decline_rows[PCREC_DSITE_N]` table in " + sys.argv[1])
ROW = re.compile(r'\[PCREC_DSITE_\w+\]\s*=\s*\{\s*"([a-z-]+)"\s*,\s*[^,"]+,'
                 r'((?:\s*"(?:[^"\\]|\\.)*")*)\s*\}')
ESC = {"n": "\n", "t": "\t", "\\": "\\", '"': '"'}
for r in ROW.finditer(m.group(1)):
    lit = "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', r.group(2)))
    text = re.sub(r"\\(.)", lambda e: ESC.get(e.group(1), "\\" + e.group(1)), lit)
    for cell in (text.split("\n") if text else ["-"]):
        print(r.group(1) + "|" + cell)
