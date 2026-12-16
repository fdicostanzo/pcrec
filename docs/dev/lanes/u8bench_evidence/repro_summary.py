#!/usr/bin/env python3
"""usage: repro_summary.py repro.jsonl -- verdict of repro.py: proto vs shipped mismatches (text/scan), answer
differences, compile failures, and per-arm counts of BAD cells (a scanned byte that is a lead byte >= 0xC2
beginning the witness character, as u8rules_evidence/perblock_analyze.py)."""
import sys, json, collections
rows = [json.loads(l) for l in open(sys.argv[1])]
ARMS = ["u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50", "u8t1s10", "u8t0"]
def lead(c): return chr(c).encode("utf8")[0]
mm = [(r["block"], s, a) for r in rows for s, v in r["shapes"].items() for a in ARMS
      if not (v["arms"][a]["same_text"] and v["arms"][a]["same_scan"])]
dg = [(r["block"], s, a) for r in rows for s, v in r["shapes"].items() for a in ARMS
      if v["arms"][a]["proto_stamp"].split(":")[1] != v["arms"][a]["ship_stamp"].split(":")[1]]
fail = sum(1 for r in rows for v in r["shapes"].values() for a in ARMS if v["arms"][a]["ship_scan"] is None or v["arms"][a]["proto_scan"] is None)
print("blocks", len(rows), "cells (block x shape x arm)", len(rows) * 3 * len(ARMS))
print("proto-vs-shipped mismatches (text or scan):", len(mm), mm[:10])
print("digest mismatches:", len(dg), dg[:10])
print("compile failures:", fail)
print("answers differ across emitted texts:", [(r["block"], s) for r in rows for s, v in r["shapes"].items() if not v["answers_same"]])
print("%-9s BAD cells lb/lit/cls" % "arm")
for a in ["base"] + ARMS:
    per = collections.Counter()
    for r in rows:
        ls = {lead(r["C"])}
        for s, v in r["shapes"].items():
            sc = v["base_scan"] if a == "base" else v["arms"][a]["ship_scan"]
            L = ls | ({lead(r["D"])} if s == "class" else set())
            if sc and any(b in L and b >= 0xC2 for b in sc): per[s] += 1
    print("%-9s %d / %d / %d" % (a, per["lookbehind"], per["literal"], per["class"]))
