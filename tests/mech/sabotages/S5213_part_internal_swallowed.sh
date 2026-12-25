# S5213 -- lane oom2, 2026-12-23. K228: the internal half; the kit has no answer for out of memory, so its failures reach the walk as internal errors.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5213
SAB_ID="S5213-part-internal-swallowed"
SAB_FILE="src/core/compound.c"
SAB_SUITES="resource compound"
SAB_DESC='a compound part that met an internal error (a kit call out of memory reads as one, K222) is read as a refusal, so the compile ships the plain artifact'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5213."
SAB_REACH_POP='tests/core/alloc_check.c|"W6 \(compound split\)"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_INTERNAL:
    case PCREC_CAUSE_UNREAD:'
SAB_AFTER='    case PCREC_CAUSE_INTERNAL:
        return;   /* SABOTAGE S5213 */
    case PCREC_CAUSE_NOMEM:
    case PCREC_CAUSE_UNREAD:'
