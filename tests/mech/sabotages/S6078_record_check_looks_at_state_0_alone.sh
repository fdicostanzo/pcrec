# Review r445 F7: broken record 23 of tests/core/state_code_check.c stands in state 1, and tests/captures/moving_check.py wants as many states checked as written.
SAB_ID="S6078-record-check-looks-at-state-0-alone"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core moving"
SAB_DESC=$'the record check looks at state 0 alone'
SAB_DOC_FIGURE="docs/dev/lanes/onewabfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6078"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (w->checked) check_state(w, s, t);\n'
SAB_AFTER=$'    if (w->checked && !s) check_state(w, s, t);   /* SABOTAGE S6078 */\n'
