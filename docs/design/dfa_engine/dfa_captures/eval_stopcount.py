#!/usr/bin/env python3
"""lane tdfaeval: per captures-only pattern, compile --no-captures (today's DFA LOCATE artifact) and count which
machines emit the [OPT-EDGE] is_stop accessor (scan-edge heads renumbered into the top range). Counts only."""
import csv, os, subprocess, sys
S = os.environ["EVAL_SCRATCH"]; B = os.environ.get("PCREC", "build/pcrec")   # S holds census.tsv; writes S/stop/t.c
from collections import Counter
tot = Counter(); n = 0
for r in csv.DictReader(open(S + "/census.tsv"), delimiter="\t"):
    if not (r["engine"] == "vm" and r["why"].startswith("capture group") and r["engine_nc"] == "dfa"): continue
    pat = r["pattern_esc"].encode("latin-1").decode("unicode_escape").encode("latin-1")
    a = [B, "--no-captures", "--features", "all", "-o", S + "/stop/t.c"]
    if r["enc"] == "utf8": a += ["-e", "utf8"]
    if "i" in r["flags"]: a.append("-i")
    p = subprocess.run(a + ["--pattern", pat], capture_output=True, timeout=120)
    if p.returncode: tot["fail"] += 1; continue
    t = open(S + "/stop/t.c", errors="replace").read(); n += 1
    hit = [m for m in ("forward", "reverse", "anchored") if "rx_%s_is_stop(rx_%s_state s)" % (m, m) in t]
    for m in hit: tot[m] += 1
    if hit: tot["any"] += 1
    if '#define RX_ENGINE "dfa"' in t: tot["dfa"] += 1
print("compiled", n, dict(tot))
