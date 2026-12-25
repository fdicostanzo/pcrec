"""rungs_patch.py TREE -- after rerun_patch.py, scratch copy only: every ladder row but the four that only shrink the same search ends the one-pass run (the design's `ends_one_pass` column)."""
import sys, re
F = sys.argv[1] + "/src/core/compile.c"; s = open(F).read()
a = "(rung->act == FIT_SEL1_COLLAPSE ||"; assert s.count(a) == 1
i = s.index(a); j = s.index(")) {", i) + 1
s = s[:i] + "rung->act != FIT_PROPAGATE && rung->act != FIT_TERM_NEXT && rung->act != FIT_DROP_COMPOUND && rung->act != FIT_DROP_END_MARK && rung->act != FIT_DROP_LANDMARK_WALK && rung->act != FIT_DROP_ANCHORED && rung->act != FIT_DROP_PREMUL" + s[j:]
open(F, "w").write(s)
