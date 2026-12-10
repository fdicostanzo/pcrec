# S3935 -- [CHECKERS] r162 SIMULATE-1 (lane u2dfix, 2026-12-04): a RESOLVE state is expanded under the ADMIT Mach (`wm = &m`): below search_from the scan steps into ADMIT-phase states, answers unchanged; caught by the phase-closure clause of product_check's facts lines (a byte transition crosses the phase)
#
# Witness: tests/core/product_check.c's facts lines (the r162 phase-closure clause) and
# the two reverse COUNT rows (before that clause, the only net: r162 SIMULATE-1).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3935
SAB_ID="S3935-resolve-under-admit-mach"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='a RESOLVE state is expanded under the ADMIT Mach: its byte successors are ADMIT states (the phase is not closed under transitions), answers unchanged; caught by the phase-closure facts clause'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3935."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\{3\}\)b\*|1"
SAB_COUNT=1
SAB_BEFORE='        const Mach *wm = d->st[si].phase == PCREC_PHASE_RESOLVE ? &rm : &m;'
SAB_AFTER='        const Mach *wm = &m; /* SABOTAGE S3935 */'
