# u3batri2 report: red make test of lane/u3ba (job 200-main-u3ba-test, rc=2)

## Summary
Two red sections out of 89 (verdict lines `*** [Makefile:1745: test-core] Error 1`, `*** [Makefile:1526: test-memfn-forms] Error 1`).
- test-core: class (b), stale pin. FIXED on the branch (one commit).
- test-memfn-forms (C12): NOT fixed, needs the manager's ruling (a new hand-spelled search form in src/gen/emit_dfa.c; fix is a src edit or a ceiling RAISE, both outside this lane's stop rule). Job NOT re-queued: it would go red again.

## Diagnosis
1. test-core, `product_check collide`: "823 passed (pinned 822), 82 notes (pinned 82), 0 failed". The only red of 27 core checks. 3d-A added the "window premise" line to tests/core/product_check.c (974039373: `pass_n++` per bounded priming table; log line "PASS: window premise: 65 bounded priming tables ..."), +1 PASS. Notes unchanged. Class (b): a pin the lane owed (PRODUCT_CHECK_COLLIDE_PASS in tests/core/run_core_tests.sh). Not a regression: 0 failed in product_check itself, answers unmoved.
2. test-memfn-forms, C12: `src/gen/emit_dfa.c walk-stmt: 2 form(s) spelled, ceiling 0 (emit_dfa.c:7011 and :7016, prime_walk_emit)`. 3d-A's new SYNC-PRIME walk spells `while (position > low && !%s[subject[position - 1]]) position--;` and the forward twin in emitted text. tests/memfn/c12_ceilings.tsv has no walk-stmt row for emit_dfa.c (R4h's REPLACE deleted it, 2 -> 0); the file header says "a RAISE is never routine: it needs a ruling". Class: not (b) in the lane's sense, since the pin is doing its job (a new form spelled outside the kit). Options for the manager: (i) route the two skips through the kit's ADVANCE (src edit, memfn/src/generic.c stmt_advance, D146/D147 delegation), (ii) rule a RAISE/listing of a new emit_dfa.c walk-stmt row at 2 with the ruling named in the commit. Not checked whether the loops are lever-only; the form count is by source literal so C12 is red either way. Checked: no other C12/C14 failure (checks 4 passed, 1 failed).

## Fix
- tests/core/run_core_tests.sh: PRODUCT_CHECK_COLLIDE_PASS 822 -> 823 with a history comment (one commit, cause 1).
- Re-run of test-core alone was queued under `boxlock run` but the box was held by queue:250-crit-rstheory-sweep, so it was killed unrun (it would not have finished within the lane's patience). The pin value is taken from the red log itself (823 passed, 82 notes). Re-run owed: `make test-core` on the tree, expect `product_check collide` green.

## STATE AT HANDOFF
- Branch lane/u3ba, tests/core pin commit atop 843cf9a04 (see git log). Rulings file empty (no R-n applied).
- Owed: manager ruling on C12 walk-stmt (option i or ii above) before re-queueing `200-main-u3ba-test` (job in failed/; retry with `scripts/boxqueue retry main-u3ba-test` after the C12 fix). Full run ~78 min; if it cannot finish by 19:55 give it `boxqueue: not-before 2026-12-10T01:00`.
- main was not merged into the branch.
