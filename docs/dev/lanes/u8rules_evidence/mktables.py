#!/usr/bin/env python3
"""u8rules: tables for arms T1 (=G1), G12 (G1+G2) at non-ASCII shares 2/10/30 %.
G1: byte counts derive from uniform-per-assigned-code-point counts, each cp crediting
every byte of its UTF-8 form (as u8census T1). G2: a lead byte's count is raised to the
max count over every continuation byte that follows it in some assigned cp.
usage: mktables.py OUTDIR"""
import re, sys, os
R = "/home/pcrec/projects/pcrec"
inc = open(R + "/src/core/findings_table.inc").read()
m = re.search(r"pcrec_find_tbl_counts_0\[256\] = \{(.*?)\};", inc, re.S)
asc = [int(x) for x in re.findall(r"(\d+)ull", m.group(1))][:128]
UCD = R + "/third_party/ucd-16.0.0/"
assigned = []; first = None
for l in open(UCD + "UnicodeData.txt"):
    f = l.split(";"); cp = int(f[0], 16); nm = f[1]
    if nm.endswith(", First>"): first = cp; continue
    rng = range(first, cp + 1) if nm.endswith(", Last>") else [cp]
    first = None
    for c in rng:
        if c >= 0x80 and f[2] not in ("Cs", "Co"): assigned.append(c)
BIG = 10**12
follow = {}  # lead -> set of continuation bytes
for c in assigned:
    b = chr(c).encode("utf-8")
    follow.setdefault(b[0], set()).update(b[1:])
def table(share, g2):
    cnt = [0.0] * 256; ta = sum(asc)
    for i in range(128): cnt[i] = asc[i] / ta * (1 - share)
    for c in assigned:
        for b in chr(c).encode("utf-8"): cnt[b] += share / len(assigned)
    if g2:
        for lead, cs in follow.items(): cnt[lead] = max(cnt[lead], max(cnt[x] for x in cs))
    return [int(round(x * BIG)) for x in cnt]
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for s in (2, 10, 30):
    for name, g2 in (("T1", False), ("G12", True)):
        t = table(s / 100, g2); tot = sum(t)
        open(f"{out}/{name}_{s}.txt", "w").write("\n".join(map(str, t)) + "\n")
        print(name, s, "C3=%.4f%% x=%.4f%% a=%.3f%% E3=%.4f%% F0=%.4f%%" % tuple(100*t[b]/tot for b in (0xC3,0x78,0x61,0xE3,0xF0)))
