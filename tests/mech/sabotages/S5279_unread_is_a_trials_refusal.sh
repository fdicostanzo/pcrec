# S5279 -- lane notknown, 2026-12-23. K234: a file that could not be read inside a trial of the unroll ladder reads "this factor does not fit", and another is shipped, exit 0.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5279
SAB_ID="S5279-unread-is-a-trials-refusal"
SAB_FILE="src/core/compile.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:alloc"
SAB_DESC='a file that could not be read is a refusal of the attempt, not of the compile'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5279."
SAB_REACH_POP='tests/core/alloc_check.c|"pcrec_compile, an analysis file in the unroll ladder"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case PCREC_CAUSE_UNREAD:   return FIT_L_UNREAD;'
SAB_AFTER='    case PCREC_CAUSE_UNREAD:   return 0;   /* SABOTAGE S5279 */'
