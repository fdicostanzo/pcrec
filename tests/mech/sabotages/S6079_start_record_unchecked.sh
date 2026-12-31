# Review r445 F3: the cases of a start are records too. Broken records 25 to 33 of tests/core/state_code_check.c are starts.
SAB_ID="S6079-start-record-unchecked"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the record check does not look at a start'
SAB_DOC_FIGURE="docs/dev/lanes/onewabfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6079"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (w->checked) check_start(w, c, n);\n'
SAB_AFTER=$'    (void)check_start;   /* SABOTAGE S6079 */\n'
