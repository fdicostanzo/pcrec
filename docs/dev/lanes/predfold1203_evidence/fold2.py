#!/usr/bin/env python3
r"""fold2.py -- lane predfold1203: the sweep sentence in argument-default's readings restated to the run's own count
(SWEEP1203 also counts a binding named on the same line, so the call-prefix prose, the "Written out" line and the
clash example in lib/builtin/pattern count). Run once after fold.py, from the worktree root."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details_fold_lib as L  # noqa: E402
L.rep('core_details', "named like a first-level name of core/modules/default-set\'s table or a binding of the same line: 0 hits, so no answer moves; the 4 prose sites that set such a label are ABOUT the error (argument-default\'s `(?<count>…)` and `[count = …]`, default-set\'s `[range = …]` and `(?<range>…)`), and call-prefix\'s printed `[hits = …]` line is the error itself.",
      "named like a first-level name of core/modules/default-set\'s table (49 names, read from its text) or a binding of the same line, except on a line that IS the error, so no answer moves: of 1,513 settings scanned, 9 are so named, 2 printed lines that are the compile error itself (call-prefix\'s `[hits = …]`, argument-default\'s \"Written out\" `B([A = A])`), 6 prose sentences about the error (call-prefix\'s `[hits = …]`, argument-default\'s `(?<count>…)` and `[count = …]`, default-set\'s `[range = …]` and `(?<range>…)`, lib/builtin/pattern\'s hole-binding clash example) and his quoted `[ hits = occurences(...) ]` (lib/search/occurrences).")
L.save()
print('fold2.py: done')
