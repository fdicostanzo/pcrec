#!/usr/bin/env python3
"""u3rev11 (r193 F21 (c)): THE R1 EXCEPTION SET, fixed before step 1's R1 lands.
A row is excepted from step 3's "acells0 equals R10-1's" re-score iff attempt
0's first checker group built MORE checkers (nlb, rev10.py) than the pattern
has lookaround NODES (counted on the pattern text: `(?=` `(?!` `(?<=` `(?<!`
`(?*` `(?<*` and the alpha spellings), i.e. a node expanded into copies, the
population R1 (node-keyed `nfa_chk`) changes. Rows whose TSV pattern is
truncated (>= 120 chars) are skipped, except the r161 family (13 nodes each,
by its generator in rev10.py). Usage: rev11_r1except.py rev10_<base>.tsv"""
import csv, re, sys
RX = re.compile(r"\(\?<?[=!*]|\(\*(?:napla|naplb|pla|plb|nla|nlb|positive_look|negative_look|non_atomic)", re.I)
out = []
for r in csv.DictReader(open(sys.argv[1]), delimiter="\t"):
    p = r["pattern"].encode().decode("unicode_escape")
    nodes = 13 if r["tag"].startswith("w:r161") else len(RX.findall(p))
    if len(r["pattern"]) >= 120 and not r["tag"].startswith("w:r161"): continue
    if int(r["nlb"]) > nodes: out.append((r["tag"], r["nlb"], nodes, r["acells0"], r["pattern"][:60]))
print("tag\tcheckers\tnodes\tacells0\tpattern")
for x in out: print(*x, sep="\t")
print("excepted rows: %d" % len(out))
