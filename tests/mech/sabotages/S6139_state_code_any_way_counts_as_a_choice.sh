# Under utf8 the ways of `.` above 0x7F lead to states with one way on; counted, one literal behind `.*` is a list of words.
# Seen by the form of `^.*healthcheck` under -e utf8 in tests/core/state_code_check.py.
SAB_ID="S6139-state-code-any-way-counts-as-a-choice"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'without byte rates every way counts, also one to a state that has no choice itself'
SAB_DOC_FIGURE="docs/dev/lanes/walkutf_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6139"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*healthcheck\' | grep -F \'switch (\' >/dev/null && echo REACH-SWITCH'
SAB_REACH_EXPECT="REACH-SWITCH"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    for (int i = 0; i < s->nway; i++) n += s->way[i].go.to >= 0 && on[s->way[i].go.to] > 1;'
SAB_AFTER=$'    for (int i = 0; i < s->nway; i++) n += s->way[i].go.to >= 0 && on[s->way[i].go.to] >= 0;   /* SABOTAGE S6139 */'
