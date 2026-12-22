# S4830 -- K193/K200 (lane subsetwide, 2026-12-22): step key drops atom.
#
# Drilled by hand on a scratch build: 3 of the file's 97 cases, on the two word-boundary rows and the newline row; tests/assertions without this file stayed green under it.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4830
SAB_ID="S4830-step-key-drops-atom"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/step_memo.rxt"
SAB_DESC="the step memo's key leaves out the consumed byte's context atom, so a pre-set reached on a word byte answers with the state built after a non-word byte (or the reverse): wrong spans on \b patterns"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4830."
SAB_REACH_POP="tests/assertions/step_memo.rxt|^pattern |8"
SAB_COUNT=1
SAB_BEFORE='    key[K_ATOM] = cons_atom;'
SAB_AFTER='    key[K_ATOM] = 0;   /* SABOTAGE S4830 */'
