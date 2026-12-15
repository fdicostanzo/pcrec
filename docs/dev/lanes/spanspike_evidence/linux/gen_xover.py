#!/usr/bin/env python3
"""spanspike crossover kernels: writes xover_kern.h, every arm's ss_K body (xform.body) for three stay sets:
  nl   STAY = [^\\n]           (EXIT 1 byte: the `.*` / `(.*)$` runs, C4)
  q2   STAY = [^"']           (EXIT 2 bytes: quoted-delim's start scan, C1)
  ws7  STAY = [^\\t\\n\\v\\f\\r @] (EXIT 7 bytes: the \\S stay of the `at` control; memchr/SWAR n/a -> WT)
usage: gen_xover.py OUT.h"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xform import body
ARMS = ["Tt", "N", "M", "W", "WT", "WM", "R8", "R16", "R32"]
SETS = {"nl": [10], "q2": [34, 39], "ws7": [9, 10, 11, 12, 13, 32, 64]}
out = ["#include <stdint.h>", "#include <string.h>", "#define SS_REC(k,a,b) ((void)0)"]
k, tab = 0, []
for sname, ex in SETS.items():
    stay = [0 if b in ex else 1 for b in range(256)]
    for a in ARMS:
        k += 1
        fn, form, _ = body(a, k, stay)
        out.append(fn)
        out.append("static __attribute__((noinline)) size_t walk_%d(const unsigned char *s, size_t n)"
                   " { size_t p = 0, c = 0; while (p < n) { p = ss_%d(s, p, n); p++; c++; } return c; }" % (k, k))
        tab.append('{"%s","%s","%s",walk_%d,ss_%d}' % (sname, a, form, k, k))
out.append("typedef size_t (*ssfn)(const unsigned char *, size_t);")
out.append("typedef size_t (*ssraw)(const unsigned char *, size_t, size_t);")
out.append("static const struct { const char *set, *arm, *form; ssfn f; ssraw ss; } KERN[] = {%s};" % ",".join(tab))
open(sys.argv[1], "w").write("\n".join(out) + "\n")
