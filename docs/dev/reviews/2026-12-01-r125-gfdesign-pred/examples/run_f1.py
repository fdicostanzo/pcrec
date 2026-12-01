import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
# /(?i)${A & B}/ with the place's closure live over the node (5.4), host-edge marks gate the widening
cases = [
  ("(?i)${C}, C:=[a-z]x & [A-Z]x", AND(('rx', L("[a-z]x")), L("[A-Z]x")), ["ax", "AX", "aX", "Ax"]),
  ("(?i)${A & A}, A:=(?-i)ab",      AND(('rx', L("(?-i)ab")), L("(?-i)ab")), ["AB", "ab", "aB"]),
  ("(?i)${/ab/ & /(?-i)a./}",       AND(('rx', L("ab")), L("(?-i)a.")), ["AB", "ab", "aB", "Ab"]),
  ("(?i)${/(?-i)a./ & /ab/}",       AND(('rx', L("(?-i)a.")), L("ab")), ["AB", "ab", "aB", "Ab"]),
  ("(?i)${/[abAB]{2}/ & ~/ab/}",    AND(('rx', L("[abAB]{2}")), L("ab"), True), ["ab", "aB", "AB", "ac"]),
  ("(?i)${/[abAB]{2}/ & ~/(?i)ab/}",AND(('rx', L("[abAB]{2}")), L("(?i)ab"), True), ["ab", "AB", "aa", "Ab"]),
  ("(?i)${/x(?!ab)../ & /x.*/}",    AND(('rx', L("x(?!ab)..")), L("x.*")), ["xab", "xAb", "xcd"]),
]
for name, e, subs in cases:
    M = D.build(e)
    w = " ".join("%s:%s" % (s, "H" if D.wholerun(M, s) else "F") for s in subs)
    print("CLOSURE=%s %-34s WHOLE %s" % (os.environ.get("CLOSURE", ""), name, w))
