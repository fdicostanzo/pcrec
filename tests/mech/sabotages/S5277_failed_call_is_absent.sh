# S5277 -- lane notknown, 2026-12-23. K234: the code as it was: only want of memory says nothing about the file, so with no free descriptor the built-in table is used in place of the caller's file, exit 0.
# Witness: tests/core/alloc_check.c, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5277
SAB_ID="S5277-failed-call-is-absent"
SAB_FILE="src/core/ksrc.c"
SAB_SUITES="resource"
SAB_DESC='every error of a file call but want of memory is taken as no such file'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5277."
SAB_REACH_POP='tests/core/alloc_check.c|"an analysis file that shadows a built-in one", w10_compile_shadow|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    default:
        return (KsThere){ KS_NOT_KNOWN, why };'
SAB_AFTER='    default:   /* SABOTAGE S5277 */
        return why == ENOMEM ? (KsThere){ KS_NOT_KNOWN, why } : (KsThere){ KS_NOT_THERE, 0 };'
