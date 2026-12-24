# S5278 -- lane notknown, 2026-12-23. K234: one error put back on the wrong list: a directory that may not be read is skipped, and a later one's file of that name is used.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5278
SAB_ID="S5278-permission-is-absent"
SAB_FILE="src/core/ksrc.c"
SAB_SUITES="resource"
SAB_DESC='a file call refused for want of permission is taken as no such file'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5278."
SAB_REACH_POP='tests/core/alloc_check.c|"an analysis file that shadows a built-in one", w10_compile_shadow|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case ENAMETOOLONG:'
SAB_AFTER='    case ENAMETOOLONG: case EACCES:   /* SABOTAGE S5278 */'
