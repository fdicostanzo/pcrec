# S4831 -- K193/K200 (lane subsetwide, 2026-12-22): step key drops gchk.
#
# Drilled by hand on a scratch build: 1 of the file's 97 cases, a lookbehind row; this was the lane's own first bug (the key held the PENDING sentinel, 13 movers in the bench sweep).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4831
SAB_ID="S4831-step-key-drops-gchk"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/step_memo.rxt"
SAB_DESC="the step memo's key leaves out the pending checker tuple, so two transitions that differ only in what a lookbehind has read share one state"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4831."
SAB_REACH_POP="tests/assertions/step_memo.rxt|^pattern |8"
SAB_COUNT=1
SAB_BEFORE='    const int npend = gchk == GCHK_PENDING ? sc->pr->npend : 0;'
SAB_AFTER='    const int npend = 0;   /* SABOTAGE S4831 */'
