# With the start for the home every list behind something fixed (a date, a field) loses its table.
# Seen by the form of `^\d{4}-\d\d-\d\d .*(?:error|warning|..)` in tests/core/state_code_check.py.
SAB_ID="S6151-state-code-home-is-the-start"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the state a walk stands in most is taken to be the one it starts in'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6151"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^\\d{4}-\\d\\d-\\d\\d .*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-PREFIX'
SAB_REACH_EXPECT="REACH-PREFIX"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    const int home = tells ? home_of(todo, all, into, stays) : -1;'
SAB_AFTER=$'    const int home = tells && home_of(todo, all, into, stays) >= 0 ? todo[0] : -1;   /* SABOTAGE S6151 */'
