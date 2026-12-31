# Review r445 F6: row `with-the-way` of state_code.c's end_forms[] is for one way, which writes nothing. No customer reaches the row yet: the machines
# `firstway` and `waywrites` of tests/core/state_code_check.c hold the two conditions.
SAB_ID="S6081-state-code-only-way-not-asked"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a state ends the walk though it has other ways, or its way writes'
SAB_DOC_FIGURE="docs/dev/lanes/onewabfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6081"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'end_alone(s) && s->nway == 1 && !s->way->go.writes && s->way->go.to < 0'
SAB_AFTER=$'end_alone(s) && /* SABOTAGE S6081 */ s->way->go.to < 0'
