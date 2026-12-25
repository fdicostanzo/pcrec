# Lane cutsuite: a test group that stops early is never scored "0 failed" (K259)
## Summary
The matrix read a count from a runner's log and never read the runner's exit status. S3908 was
scored `core:0fail/8pass` from a sub-check's total after a later check failed to build. Fixed at one
place; S3908 and six more plants repaired; S3908 reads DETECTED (`core:1fail/61pass`).

## Decisions
- Signal: `ARMT` is now `(arm_bounded)`, which records every non-zero end (the wall's 124 and a
  signal included). `score_arm` reads count 0 plus such a record as unmeasured (red), on the plant
  and on the clean tree. A new arm cannot miss it: `check_matrix_arm_bounds.py` (per PR) already
  requires `"${ARMT[@]}"` on every suite an arm runs. A count above 0 is scored as before.
- Excused, listed in `arm_stopped`: `pc4` status 1 (empty population by design), `framebuffer`
  status 3 (no ASan). Found by reading each suite's ending; the cloud run is the measurement.
- R-1 applied: S3839 and S3786 repaired; S4883 left to main.

## Census (compile of every core-suite row planting src/ir/dfa.c or a header, unit-check flags)
- 78 rows compiled. 6 did not build beside S3908: S3786 S3839 S3869 (unused function), S3827
  (unused parameter), S3904 S3968 (misleading indentation). After the repairs: 0 of 78.
- Not covered: rows of other suites planting a header a unit check includes. The scoring rule
  covers their verdict (unmeasured, not undetected).
- Overlap with lane plantcheck: it compiles plants with the build's flags, not -Wall -Wextra
  -Werror, so it cannot see these. Its branch also edits tests/mech/CLAUDE.md (possible conflict).

## Checks run
- Scoring self-test (every matrix start) and scoring_mutants.py: 53 mutants, 47 killed, 6 gone, 0
  survive. With the new scoring line disabled the self-test is red on the K259 stub case.
- `run_sabotage_matrix.sh S3908` at 5941d1e7b: DETECTED, 0 anomalies, clean-tree core 46 s.
- check_matrix_arm_bounds.py: 129 commands, 0 unbounded. m6read_check_sab_anchors.py: all apply.
- No make test-* section (box rule). The six census rows were compiled, not run as matrix rows.
- doc_lint, spec_history pass. summary_lint --drift: drifts not from this lane (no plan row or D entry moved).

## State at handoff
- Branch lane/cutsuite. No src/ change, abi none. Last rulings entry applied: R-1.
- OWED: the full cloud mech run's verdicts (dispatched last; sha and `git ls-remote` line in the
  message to main). It shows which other rows were being misread.
