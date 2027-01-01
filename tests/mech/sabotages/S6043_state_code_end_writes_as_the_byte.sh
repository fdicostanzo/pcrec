# Row `after-writes` of state_code.c's end_forms[] is for equal writes alone. No customer hands such a state over yet: the machine `behind` of
# tests/core/state_code_check.c does.
SAB_ID="S6043-state-code-end-writes-as-the-byte"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the end of the match gets what a state writes before a byte, though it writes otherwise'
SAB_DOC_FIGURE="docs/dev/lanes/onewab_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6043"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$' && !s->has_last_nl && s->end.writes == s->writes;'
SAB_AFTER=$' && !s->has_last_nl;   /* SABOTAGE S6043 */'
