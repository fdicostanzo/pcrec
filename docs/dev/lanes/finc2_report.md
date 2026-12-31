# finc2: the FIX-NOW items of review r442 (the finisher table)

## Summary

All of F1 to F6 are applied on lane/finc, code commit 5201c4b50 (on 5ec3ff499). No finding proved wrong against the code. Both emit
sweeps against 5ec3ff499 have 0 movers. F7 and F8 needed nothing; F9 is main's, at the landing (main was not merged).
Rulings file: empty at every read; no R-n applied.

## Fixes

- F1: the reject row of the review's verify.patch (tests/reject/run_reject_tests.sh). Green on the tree before any other change
  (727 passed, 0 failed). Red under the swapped rows: the coordinator's run, not re-run here.
- F2: the one-writer pattern in tests/core/run_core_tests.sh is the short form; the expected text gains the `by[]` line; the comment
  says it does not see a pointer, a memcpy or a whole-struct write. In a borrowed copy of 5201c4b50: clean GREEN; RED for each of
  `cx.job->fit.search |= ENGM_VM;`, `cx.job->fit.chosen =` with the value on the next line, `cx.job->fit.by[1] = NULL;`.
- F3: S6012's SAB_REACH asks for `RX_DFA_SCAN "empty"`. The same command says REACH-NEVER-MATCHES for `(a)\b(b)` and nothing for
  `(a)b` and `abc` (both "cover").
- F4: `ir_needs_vm` is `!fin_hosted(q)`. No other reader and no sabotage anchor on the line.
- F5: compile.c (the overflow comment and the groups-refusal table's), internal.h (`dfa_disabled`), select_engine.c (the header's
  "WHAT FORCES THE VM TODAY" and the `dfa_overflow` row), run_core_tests.sh, run_kreset_diff.sh (the comment and one ok message),
  run_trie_identity.sh, S5602's header and SAB_DESC. No anchor line changed, so no row was re-aimed.
  Beyond the review's list: the two overflow comments also said the retry always drops the prefilter; the count-collapsed rescue
  rung keeps one (`pfa_overflow_drop`), and they now say so.
  Left as they are: two check labels in run_core_tests.sh that begin "override:" (names, not sentences about the mechanism).
- F6: finisher_design.md, G3: the 0 is for a row with an existing `fills`.

## Checks

| check | result |
|---|---|
| make strict | rc 0 |
| test-core | rc 0, 144 passed, 0 failed |
| test-reject | rc 0, 727 passed, 0 failed |
| run_fixed_captures.sh (fixedcaps) | rc 0, 7 passed, 0 failed |
| run_split.sh (vmfree) | rc 0, 7 passed, 0 failed |
| test-fallback-table | rc 0, 334 passed, 0 failed |
| run_vm_identity.sh (vmidentity) | rc 0, 11 passed, 0 failed |
| m6read_check_sab_anchors.py | rc 0, all plants apply |
| test-doc-lint, test-plan-lint, test-spec-history | rc 0, 0 failed |
| summary_lint.py --drift | 0 drifted |
| emit_sweep vs 5ec3ff499, default | 0 movers, 0 asymmetric, self-check passed |
| emit_sweep vs 5ec3ff499, `--extra=--engine=dfa --no-differ-floor` | 0 movers, 0 asymmetric, self-check passed |

The core total is the sum of the section's five count lines.

## STATE AT HANDOFF

Every local process of the lane has ended.

OWED: none. The cloud runs (`make test`; rows S6012, S40, S5445, S5602, S5606, S5918, S5953, S5988, S6013) are dispatched at this
report's commit and not waited for; their verdicts go to main.

## Cloud runs

Both dispatched, neither waited for, at 71bb839e3; only this section of this file changed after it. From
`git ls-remote origin 'refs/heads/cloud/*/*finc2*'`:

    71bb839e35ffc0d452db79fbd1e93fe511ba5f9c refs/heads/cloud/main/mechrows/finc2-rows.rows.S6012_S40_S5445_S5602_S5606_S5918_S5953_S5988_S6013
    71bb839e35ffc0d452db79fbd1e93fe511ba5f9c refs/heads/cloud/main/test/finc2
