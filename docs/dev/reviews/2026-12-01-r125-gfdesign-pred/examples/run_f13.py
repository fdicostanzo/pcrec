import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
L = D.lit
def AND(a, b, neg=False): return ('and', a, (b, neg))
cases = [
  # family 3: the SPAN rows through the resolution table
  ("/a/ & /b*/",    AND(('rx', L("a")), L("b*")), ["a"]),
  ("/a/ & ~/b*/",   AND(('rx', L("a")), L("b*"), True), ["a"]),
  ("/ab/ & /a/",    AND(('rx', L("ab")), L("a")), ["ab"]),
  ("/ab/ & ~/a/",   AND(('rx', L("ab")), L("a"), True), ["ab"]),
  ("/\\d+/ & ~/7\\d*/", AND(('rx', L("\\d+")), L("7\\d*"), True), ["123", "712", "1"]),
  ("/[a-z]+/ & /b.*/", AND(('rx', L("[a-z]+")), L("b.*")), ["blah", "ab", "b"]),
  # operand-context: a lookahead pending at the TEST
  ("/a(?=b)/ & /a/", AND(('rx', L("a(?=b)")), L("a")), ["a", "ab"]),
]
for name, e, subs in cases:
    M = D.build(e)
    w = " ".join("%s:%s" % (s, "H" if D.wholerun(M, s) else "F") for s in subs)
    srch = " ".join("%s->%s" % (s, D.run(M, s, False)) for s in subs)
    print("RES_MODE=%-9s ABSENT=%-4s %-22s WHOLE %s | SEARCHED %s" % (D.RES_MODE, os.environ.get("ABSENT","pass"), name, w, srch))
