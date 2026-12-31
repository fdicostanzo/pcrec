# S5212 -- lane oom2, 2026-12-23. K228: a part that ran out of memory ends the row instead of refusing the compile; W6 of alloc_check.c succeeds through it.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5212
SAB_ID="S5212-part-nomem-swallowed"
SAB_FILE="src/core/compound.c"
SAB_SUITES="resource compound"
SAB_GROUPS="compound:k235 resource:k7"
SAB_DESC='a compound part that ran out of memory is read as one that refused the pattern, so the compile ships the plain artifact (K228 re-opened)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5212."
SAB_REACH_POP='tests/core/alloc_check.c|"W6 \(compound split\)"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_INTERNAL:
    case PCREC_CAUSE_UNREAD:'
SAB_AFTER='    case PCREC_CAUSE_NOMEM:
        return;   /* SABOTAGE S5212 */
    case PCREC_CAUSE_INTERNAL:
    case PCREC_CAUSE_UNREAD:'
