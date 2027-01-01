# Review r445 F6: a line of steps passes over no state that writes, before a byte or at its end. No customer hands such a line over yet: the machines
# `atend` and `before` of tests/core/state_code_check.c do.
SAB_ID="S6077-state-code-line-over-a-writing-state"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a line of steps passes over states that write'
SAB_DOC_FIGURE="docs/dev/lanes/onewabfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6077"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'           !t->writes && !t->end.writes && !t->nend_way'
SAB_AFTER=$'           !t->nend_way /* SABOTAGE S6077 */'
