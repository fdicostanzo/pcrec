# Where the walk goes on by bytes far more frequent than the newline, the loop that holds it was measured dearer.
# Seen by the form of `^(?:[0-9\n]+(?:$|[a-z]))*$` in tests/core/state_code_check.py.
SAB_ID="S6132-state-code-newline-loop-at-any-weight"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the row loop-back does not ask how frequent the newline is against the one way on'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6132"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^[^,]*$\' | grep -F \'while (at + 1 < end\' >/dev/null && echo REACH-LOOP-BACK'
SAB_REACH_EXPECT="REACH-LOOP-BACK"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'                   (uint64_t)mass(w, back->in) * 100 >= (uint64_t)mass(w, on->in) * PCREC_NEWLINE_LOOP_PERCENT);'
SAB_AFTER=$'                   (mass(w, back->in) || on));   /* SABOTAGE S6132 */'
