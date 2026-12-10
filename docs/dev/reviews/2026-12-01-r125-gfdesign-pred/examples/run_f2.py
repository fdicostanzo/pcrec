import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D, pgraph as P
# the place-walk descending into a WHERE_PLACED A_LOOK (row 3): widen every open/file edge of the literal, body included
r = D.lit("x(?!ab)..")
P.apply_flag(r, True)
M = D.build(('rx', r))
print("row3 placed (?i) x(?!ab).. WHOLE", " ".join("%s:%s" % (s, "H" if D.wholerun(M, s) else "F") for s in ["xab", "xAb", "xcd", "XCD"]),
      "SEARCHED xAb_xcd ->", D.run(M, "xAb xcd", False))
r2 = D.lit("x(?!ab)..")
M2 = D.build(('rx', r2))
print("mutated (no widening into the body) WHOLE", " ".join("%s:%s" % (s, "H" if D.wholerun(M2, s) else "F") for s in ["xab", "xAb", "xcd"]))
