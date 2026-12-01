#!/usr/bin/env python3
"""lb-budget probe: libpcre2 10.46 via the repo's ctypes binding. Usage: python3 -I lbbudget.py WORKTREE"""
import sys, time
sys.path.insert(0, sys.argv[1] + "/docs/design/eng_brep_measurements/probes")
import pcre2_ctypes as P
def dbl(k):   # ()(\1\1)(\2\2)...(\{k-1}\{k-1})(?<=\k)x : k groups
    return "()" + "".join("(\\%d\\%d)" % (j, j) for j in range(1, k)) + "(?<=\\%d)x" % k
def single(k):  # (a)(\1)(\2)...(\{k-1})(?<=\k)x
    return "(a)" + "".join("(\\%d)" % j for j in range(1, k)) + "(?<=\\%d)x" % k
def run(name, p):
    t = time.process_time()
    try:
        P.compile(p); r = "COMPILE OK"
    except P.Pcre2Error as e:
        r = "ERR %s" % e
    print("%s\tlen=%d\t%s\tcpu=%.3fs" % (name, len(p), r, time.process_time() - t))
for k in (20, 2000, 2001):
    run("dbl k=%d" % k, dbl(k))
for k in (2000, 2001):
    run("single k=%d" % k, single(k))
