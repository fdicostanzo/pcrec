# Review r445 F7: a state a line of steps passes over is asked for and never written, so the count of states does not miss it. Broken record 24 of
# tests/core/state_code_check.c is one.
SAB_ID="S6080-record-check-misses-what-a-line-passes-over"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the record check does not look at the states a line of steps passes over'
SAB_DOC_FIGURE="docs/dev/lanes/onewabfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6080"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (w->checked) check_state(w, s, t);\n'
SAB_AFTER=$'    if (w->checked && t != &w->next) check_state(w, s, t);   /* SABOTAGE S6080 */\n'
