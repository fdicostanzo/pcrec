#!/usr/bin/env python3
"""One-pattern libpcre2 10.46 probe (verdict, offset, max lookbehind). Usage: python3 -I ora1.py WORKTREE PATTERN..."""
import sys
sys.path.insert(0, sys.argv[1] + "/docs/design/eng_brep_measurements/probes")
import pcre2_ctypes as P
for p in sys.argv[2:]:
    try:
        P.compile(p); print("%s\tCOMPILE OK" % p)
    except P.Pcre2Error as e:
        print("%s\tERR %s" % (p, e))
