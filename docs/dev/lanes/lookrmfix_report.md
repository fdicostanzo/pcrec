# Lane lookrmfix: review r281's small fixes to unit RM

Branch lane/lookrmfix, on lane/lookrm a4c0a93f2. Review: docs/dev/reviews/2026-12-22-r281-lookrm-code.md, "Rulings".

## Summary

- F1 to F4 are applied from the review's tested diffs; F5 to F8, F10 (comment), F12 and F13 are text.
- One new sabotage row, S4802: the guard forgets the unchosen engine. The cloud mech table is regenerated for it.
- 0 moved artifacts against lane/lookrm.

## Dispositions of r281

| id | done |
|---|---|
| F1 | first_row_check.py fails a table with a preprocessor line in it, or a last row that is not a brace initializer. Premise: the five shapes (plants 1, 2, 3, 12, 15 of the review's feed.py) were green before and are red after; the tree stays green. |
| F2 | the guard also refuses while no engine is chosen; fifth case in run_asked_check.c (run_core_tests.sh now wants 5). Premise: the case answered "3 byte(s)" before the fix and is refused after. |
| F3 | the findings print before the self-test. |
| F4 | table floor 17. |
| F5 | facts.c comment: the guard proves "built once", not "final"; a row that reads the machine owes the swap argument. |
| F6, F7 | one line each under "WHAT IT CANNOT SEE" in the check's header. |
| F8 | each place checked and corrected: run_facts_checks.sh comment, headers and SAB_DESC of S3481 to S3483, internal.h ("once per derivation"), cli/CLAUDE.md (lever 13, run-choice), src/facts/CLAUDE.md (when req_whole_run may be asked; its sabotage id list became a grep, to stay within the size limit). |
| F10 | req.c comments say "the run comparison" for rn_cmp. No rename. |
| F12 | architecture.md register row 58. |
| F13 | S494's header: confirmed by plant on `(ab)\1`, refused by the "spliced subroutine call nested" internal error. |
| F9, F11 | not this lane's; noted. |

S4797 and S4798 are re-anchored on the two-line guard.

## Checks run

On the dev box, at most 4 processes, under the box lock for the suites.

- Identity, lane/lookrm a4c0a93f2 against this branch: 8,762 patterns (corpus 6,262, review's generated 2,500) at default, `--engine=vm`, `-e utf8`, each of the six `--harness=restore=` arms and all six together. C, exit code, stderr and listing: 0 moved in all 10, 0 internal errors.
- `make strict`, test-core, test-codegen, test-registry, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population: rc 0.
- Mech rows S3481, S3482, S3483, S4797, S4798, S4802, S494: 7 DETECTED, 0 unreached, 0 anomalies.
- m6read_check_sab_anchors.py rc 0; check_sab_reach_arms.py --selftest green.
- Not run: `make test` as a whole, the sabotage rows whose only change is a req.c comment in their file.

## Cloud runs

None. The landing runs the cloud suites on the merged tree.

## STATE AT HANDOFF

- Committed; nothing owed. Rulings file read: empty.
- Scratch: /var/tmp/pcrec-pcrec/scratch/lookrmfix/.
