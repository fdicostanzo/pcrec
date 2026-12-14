#!/usr/bin/env python3
"""u8census: build the candidate utf8 byte-count tables (T1/T2/T3) from the
shipped default byte prior (ASCII half) and official UCD 16.0.0 data.
usage: mktables.py OUTDIR   (writes T1.txt T2.txt T3.txt: 256 integer counts)"""
import re, sys, os
R = "/home/pcrec/projects/pcrec"
inc = open(R + "/src/core/findings_table.inc").read()
m = re.search(r"pcrec_find_tbl_counts_0\[256\] = \{(.*?)\};", inc, re.S)
asc = [int(x) for x in re.findall(r"(\d+)ull", m.group(1))][:128]
UCD = R + "/third_party/ucd-16.0.0/"
blocks = []
for l in open(UCD + "Blocks.txt"):
    l = l.split("#")[0].strip()
    if l:
        r, n = l.split(";"); a, b = r.split(".."); blocks.append((int(a, 16), int(b, 16), n.strip()))
assigned = []  # (cp)
first = None
for l in open(UCD + "UnicodeData.txt"):
    f = l.split(";"); cp = int(f[0], 16); nm = f[1]
    if nm.endswith(", First>"): first = cp; continue
    rng = range(first, cp + 1) if nm.endswith(", Last>") else [cp]
    first = None
    for c in rng:
        if c < 0x80: continue
        if f[2] in ("Cs", "Co"): continue          # surrogates, private use
        assigned.append(c)
def enc(cp): return chr(cp).encode("utf-8", "surrogatepass")
def block_of(cp):
    for a, b, n in blocks:
        if a <= cp <= b: return n
BIG = 10**12
def table(weight_of, nonascii=0.10):
    """weight_of: cp -> weight (>=0). ASCII half = default prior scaled to
    (1-nonascii); the non-ASCII share is split by weight, each cp's mass
    credited to every byte of its UTF-8 form (as the shipped cpfreq encode-utf8
    derivation does: out[b[k]] += count for each byte)."""
    cnt = [0.0] * 256
    ta = sum(asc)
    for i in range(128): cnt[i] = asc[i] / ta * (1 - nonascii)
    tw = sum(weight_of(c) for c in assigned) or 1
    for c in assigned:
        w = weight_of(c)
        if w:
            for b in enc(c): cnt[b] += w / tw * nonascii
    return [int(round(x * BIG)) for x in cnt]
COMMON = {"Latin-1 Supplement": 5, "Latin Extended-A": 5, "Latin Extended-B": 2,
          "Greek and Coptic": 2, "Cyrillic": 3, "General Punctuation": 5,
          "Currency Symbols": 1, "Letterlike Symbols": 1, "Arrows": 1,
          "Mathematical Operators": 1, "CJK Symbols and Punctuation": 2,
          "Hiragana": 2, "Katakana": 2, "CJK Unified Ideographs": 3,
          "Hangul Syllables": 2, "Latin Extended Additional": 1, "Box Drawing": 1,
          "Halfwidth and Fullwidth Forms": 1}
nblk = {}
for c in assigned: nblk[block_of(c)] = nblk.get(block_of(c), 0) + 1
tabs = {
 "T0": table(lambda c: 0.0, 0.0),   # control: the shipped byte prior alone, no non-ASCII mass
 "T1": table(lambda c: 1.0),
 "T2": table(lambda c: 1.0 / nblk[block_of(c)]),
 "T3": table(lambda c: COMMON.get(block_of(c), 0) / nblk[block_of(c)]),
}
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for k, t in tabs.items():
    open(f"{out}/{k}.txt", "w").write("\n".join(map(str, t)) + "\n")
    tot = sum(t)
    top = sorted(range(128, 256), key=lambda b: -t[b])[:6]
    print(k, "nonascii-bytes share %.3f" % (sum(t[128:]) / tot),
          "top:", " ".join("%02X=%.3f%%" % (b, 100 * t[b] / tot) for b in top),
          "C3=%.3f%% 20=%.2f%% 78(x)=%.3f%%" % (100*t[0xC3]/tot, 100*t[0x20]/tot, 100*t[0x78]/tot))
print("assigned non-ASCII cps:", len(assigned), "blocks:", len(nblk))
