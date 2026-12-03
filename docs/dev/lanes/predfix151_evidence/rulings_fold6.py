#!/usr/bin/env python3
r"""rulings_fold6.py -- lane predfix151: the rulings file item R-8 (the line held under R-4 renamed: a written label
of a name that is not a binding), folded after rulings_fold5.py (run once). Run from the worktree root."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import details_fold_lib as L  # noqa: E402
rep, add = L.rep, L.add
RL = '2026-12-02 OWNER RULING — label-rhs-binding: a label may not be SET to the name of a binding in scope'
HOLD = ' (a compile error under label-rhs-binding; no shorthand spelling keeps these answers: held for the manager)'
rep('core', "From a binding that uses the caller, written out: WHOLE `3xx!` HOLDS, `7xx!` FAILS / SEARCHED `7xx! 3xx!` `3xx!`@5 / FIND-ALL `3xx! 7xx! 4xx!` [`3xx!`@0, `4xx!`@10] (`X & (X.A.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`, X := `[pub = B([A = A])] .. \"!\"`)" + HOLD,
    "From a binding that uses the caller, labelled: WHOLE `3xx!` HOLDS, `7xx!` FAILS / SEARCHED `7xx! 3xx!` `3xx!`@5 / FIND-ALL `3xx! 7xx! 4xx!` [`3xx!`@0, `4xx!`@10] (`X & (X.a.h: <5)`, A := `/(?<h>\\d)/`, B(x) := `/${[p = x]}xx/`, X := `[pub = B([a = A])] .. \"!\"`)")
rep('core', "- The two part from a binding that uses the caller: the written label is exported with its exports, `X.A.h`\n  (core/labels/rule/caller-label), the shorthand is not (the last two lines).",
    "- The two part from a binding that uses the caller: the written label is exported with its exports, `X.a.h`\n  (core/labels/rule/caller-label), the shorthand is not (the last two lines). A public export of an argument's\n  labels needs a written label of a name that is not a binding; the shorthand stays protected (a reading, his rule\n  label-rhs-binding applied).")
add('core/labels/paths/shorthand-outside', 'readings', '- (R-8 of lane predfix151) a public export of an argument\'s labels needs a written label of a name that is not a binding, the shorthand staying protected — his rule label-rhs-binding applied; SUPPORTED as run: the line "From a binding that uses the caller, labelled" (`[pub = B([a = A])] .. "!"`, `X.a.h`) re-run, its answers those printed for the written-out `X.A.h` at the cut.')
add('core/labels/paths/shorthand-outside', 'history', '- 2026-12-02 (lane predfix151, R-8; record "%s"): the line held under R-4, "From a binding that uses the caller, written out" (`X.A.h`, X := `[pub = B([A = A])] .. "!"`), renamed: "…, labelled", `[a = A]`, `X.a.h`, answers unchanged (re-run); the bullet\'s `X.A.h` read `X.a.h`, and the reading beside it' % RL)
L.save()
print('rulings_fold6.py: done')
