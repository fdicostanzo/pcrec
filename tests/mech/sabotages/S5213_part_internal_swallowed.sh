# S5213 -- lane oom2, 2026-12-23. K228: the internal half.
# Witness: tests/core/alloc_check.c's W9, an internal error planted at 60 points of a compound's compile, through
# tests/resource Section 2b. (Until K222 was fixed the kit's refused allocations, read as internal errors, showed it too.)
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5213
SAB_ID="S5213-part-internal-swallowed"
SAB_FILE="src/core/compound.c"
SAB_SUITES="resource compound"
SAB_GROUPS="compound:k235 resource:k7"
SAB_DESC='a compound part that met an internal error is read as a refusal, so the compile ships the plain artifact'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5213."
SAB_REACH_POP='tests/core/alloc_check.c|"W9 internal \(the compound'"'"'s two parts\)"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_INTERNAL:
    case PCREC_CAUSE_UNREAD:'
SAB_AFTER='    case PCREC_CAUSE_INTERNAL:
        return;   /* SABOTAGE S5213 */
    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_UNREAD:'
