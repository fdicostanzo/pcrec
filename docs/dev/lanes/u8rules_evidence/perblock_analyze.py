#!/usr/bin/env python3
"""usage: perblock_analyze.py pb.jsonl  -- classify per block/shape/arm; BAD = a scanned byte is a
UTF-8 lead byte (>=0xC2) that begins the witness char (C, or D for the class shape) and is one of the
block's lead bytes; WHOLE = the block has exactly that one lead byte (every assigned cp shares it)."""
import sys, json, collections
rows = [json.loads(l) for l in open(sys.argv[1])]
ARMS = ["base", "T1_2", "T1_10", "T1_30", "G12_2", "G12_10", "G12_30", "G12P_2", "G12P_10", "G12P_30", "T1P_10"]
def lead(c): return chr(c).encode("utf8")[0]
def cls(r, sh, arm):
    sc = r["shapes"][sh]["scan"][arm]
    if sc is None: return "FAIL"
    if not sc: return "NONE"
    ls = {lead(r["C"])} | ({lead(r["D"])} if sh == "class" else set())
    bad = [b for b in sc if b in ls and b in r["leads"]]
    if bad: return "BADW" if len(r["leads"]) == 1 else "BADP"
    return "GOOD"
print("blocks", len(rows), "; fallback-witness blocks:", sum(1 for r in rows if r["rule"].startswith("FALL")))
print("answers differ in any compile group:", [(r["block"], s) for r in rows for s, v in r["shapes"].items() if not v["answers_same"]])
print("compile failures:", sum(1 for r in rows for s in r["shapes"].values() for a in ARMS if s["scan"][a] is None))
print("\nBAD blocks per arm (a block is BAD if ANY of the 3 shapes is BAD); cells: blocks BAD / whole-block-lead BAD / per shape lookbehind,literal,class")
print("%-9s %5s %5s | %4s %4s %4s | NONE-cells" % ("arm", "BAD", "WHOLE", "lb", "lit", "cls"))
badsets = {}
for a in ARMS:
    bb = set(); bw = set(); per = collections.Counter(); none = 0
    for r in rows:
        for sh in r["shapes"]:
            c = cls(r, sh, a)
            if c in ("BADW", "BADP"): bb.add(r["block"]); per[sh] += 1
            if c == "BADW": bw.add(r["block"])
            if c == "NONE": none += 1
    badsets[a] = bb
    print("%-9s %5d %5d | %4d %4d %4d | %d" % (a, len(bb), len(bw), per["lookbehind"], per["literal"], per["class"], none))
if len(sys.argv) > 2:
    for a in sys.argv[2:]:
        print("\nBAD blocks under", a)
        for r in rows:
            if r["block"] in badsets[a]:
                print("  %-45s U+%04X %s shapes:%s leads:%s" % (r["block"], r["C"], r["rule"][:5],
                      ",".join(s for s in r["shapes"] if cls(r, s, a).startswith("BAD")), [hex(x) for x in r["leads"]]))

# per-script roll-up (Scripts.txt of the witness code point C; UCD dir = env UCD)
import os, re
ucd = os.environ.get("UCD")
if ucd:
    sc = []
    for ln in open(ucd + "/Scripts.txt", encoding="utf8"):
        ln = ln.split("#")[0].strip()
        if not ln: continue
        r, n = [x.strip() for x in ln.split(";")]
        lo, _, hi = r.partition("..")
        sc.append((int(lo, 16), int(hi or lo, 16), n))
    def script(c):
        for lo, hi, n in sc:
            if lo <= c <= hi: return n
        return "Unknown"
    per = collections.defaultdict(lambda: collections.defaultdict(set)); tot = collections.Counter()
    for r in rows:
        s_ = script(r["C"]); tot[s_] += 1
        for a in ARMS:
            if r["block"] in badsets[a]: per[s_][a].add(r["block"])
    print("\nper script (script of the witness C): blocks, then BAD blocks under base / T1_10 / G12_2 / G12_10 / G12_30 / G12P_*")
    for s_, n in sorted(tot.items(), key=lambda kv: -kv[1]):
        print("  %-22s %3d | %3d %3d %3d %3d %3d %3d" % (s_, n, *(len(per[s_][a]) for a in ("base", "T1_10", "G12_2", "G12_10", "G12_30", "G12P_10"))))
