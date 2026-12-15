#!/usr/bin/env python3
"""spanspike: summarise census_<machine>.txt (job.py's run-length census) into one row per (cell, subject, site):
calls, bytes walked, the median run, the share of CALLS with a run < 8 and < 16, the share of BYTES in runs >= 16
and >= 64 (exact lengths 0..63 are exact; >= 64 buckets are log2, counted at their lower bound for the median).
usage: census_table.py census_mac.txt"""
import re, sys

cur = None
print("| cell | subject | site (kind:form) | calls | bytes | median run | calls < 8 | calls < 16 | bytes in runs >= 16 | bytes in runs >= 64 |")
print("|---|---|---|---|---|---|---|---|---|---|")
for line in open(sys.argv[1]):
    if line.startswith("== "):
        _, cell, subj, forms = line.split()
        forms = forms.split(",")
        continue
    m = re.match(r"census site (\d+) calls (\d+) bytes (\d+)(.*)", line)
    if not m:
        continue
    site, calls, nbytes = int(m.group(1)), int(m.group(2)), int(m.group(3))
    hist = []
    for k, v in re.findall(r" =(\d+):(\d+)", m.group(4)):
        hist.append((int(k), int(k), int(v)))
    for k, v in re.findall(r" >=(\d+):(\d+)", m.group(4)):
        hist.append((int(k), 2 * int(k) - 1, int(v)))
    hist.sort()
    acc, med = 0, None
    for lo, hi, v in hist:
        acc += v
        if med is None and acc * 2 >= calls:
            med = str(lo) if lo == hi else "%d-%d" % (lo, hi)
    lt = lambda L: sum(v for lo, hi, v in hist if hi < L) / calls
    # bytes in long runs: exact rows exact; a log2 bucket's bytes are not stored, so use the remainder
    exact_bytes_below = lambda L: sum(lo * v for lo, hi, v in hist if hi < L)
    ge = lambda L: (nbytes - exact_bytes_below(L)) / nbytes if nbytes else 0
    print("| %s | %s | %d (%s) | %d | %d | %s | %.0f%% | %.0f%% | %.0f%% | %.0f%% |" % (
        cell, subj, site, forms[site - 1] if site - 1 < len(forms) else "?", calls, nbytes, med,
        100 * lt(8), 100 * lt(16), 100 * ge(16), 100 * ge(64)))
