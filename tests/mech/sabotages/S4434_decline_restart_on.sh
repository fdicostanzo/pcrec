# S4434 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): decline-product restarts the size term: the trace build's table self-check (COMPILE_MAX_ATTEMPTS against the table's bound) fails
#
# Witness: Every trace-build compile of tests/codegen/run_fallback_table.sh refuses with the self-check's internal error.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4434
SAB_ID="S4434-decline-restart-on"
SAB_FILE="src/core/compile.c"
SAB_SUITES="fallbacktable"
SAB_DESC='decline-product restarts the size term: the trace build'"'"'s table self-check (COMPILE_MAX_ATTEMPTS against the table'"'"'s bound) fails (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4434."
SAB_COUNT=1
SAB_BEFORE='                FIT_CARRY_LOOKWHY, false, false, FIT_COMP_KEEP },'
SAB_AFTER='                FIT_CARRY_LOOKWHY, false, true, FIT_COMP_KEEP },'
