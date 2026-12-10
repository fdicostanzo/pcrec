import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
h = L("(?-i)a[^\n]")
print("host dot as a class written under (?-i): marks", [x.mk for x in h.xs])
M = D.build(AND(('rx', h), L("ab")))
print("CLOSURE=1 (?i)${/(?-i)a<dot as own class>/ & /ab/} WHOLE", " ".join("%s:%s" % (s, "H" if D.wholerun(M, s) else "F") for s in ["AB", "ab", "aB", "Ab"]))
