#!/usr/bin/env bash
# S5578 (lane joinphase1, 2026-12-26; docs/design/choice_join_plan.md phase 1) -- TWO PATHS OF THE MACHINE THAT MEET KEEP WHAT EITHER HOLDS, not what both
# do, so a run one of them lacks is said to be needed: a false yes. Detector: tests/core/scan_asks_check.py, the
# witness `(ab){2}?c` with its counts loosened.
SAB_ID="S5578-needs-walk-keeps-either-path"
SAB_FILE="src/facts/kset.c"
SAB_SUITES="core"
SAB_DESC='the search machine is said to need a run that only one of two meeting paths holds'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5578."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const uint32_t both = mark[t] ? must[t] & m : m;'
SAB_AFTER='            const uint32_t both = mark[t] ? must[t] | m : m;   /* SABOTAGE S5578 */'
