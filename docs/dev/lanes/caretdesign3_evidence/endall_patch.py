"""endall_patch.py TREE -- after held_patch.py, scratch copy only: CARET_ENDALL=1 treats EVERY compile's first run as a one-pass run, with or without `^` (the lever the unit of the
second run is tested by before the row exists). The artifact must be today's to the byte: the second run is today's compile."""
import sys
F = sys.argv[1] + "/src/core/compile.c"; s = open(F).read()
a = "if ((cx.caret_moved || cx.caret_maybe) && !caret_deny"; assert s.count(a) == 1
s = s.replace(a, "if ((cx.caret_moved || cx.caret_maybe || caret_env(\"CARET_ENDALL\", '1')) && !caret_deny")
a = "if (!cx.caret_moved && cx.size_stopped"; assert s.count(a) == 1
s = s.replace(a, "if (!cx.caret_moved && !(caret_env(\"CARET_ENDALL\", '1') && !caret_deny) && cx.size_stopped")
a = "cx->job->adfa.overflowed && cx->caret_moved &&"; assert s.count(a) == 1
s = s.replace(a, "cx->job->adfa.overflowed && (cx->caret_moved || caret_env(\"CARET_ENDALL\", '1')) &&")
a = "this_run->lost_mh = cx.caret_moved &&"; assert s.count(a) == 1
s = s.replace(a, "this_run->lost_mh = (cx.caret_moved || caret_env(\"CARET_ENDALL\", '1')) &&")
open(F, "w").write(s)
