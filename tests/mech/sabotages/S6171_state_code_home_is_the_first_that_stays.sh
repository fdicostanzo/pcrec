# The state a walk stands in most is taken for the first one where bytes stay: a list of words behind a field, `^[a-z]*=.*(?:..)`, is no list then, and its 39 tables are 39 switches (review r458 F11).
# Seen by the form of that pattern and of `^\w+ .*(?:..)` in tests/core/state_code_check.py.
SAB_ID="S6171-state-code-home-is-the-first-that-stays"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the home of a walk is the first state where bytes stay'
SAB_DOC_FIGURE="docs/dev/lanes/walkfin_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6171"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^[a-z]*=.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLES'
SAB_REACH_EXPECT="REACH-TABLES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'into[todo[i]] > into[home]'
SAB_AFTER=$'into[todo[i]] < 0 /* SABOTAGE S6171 */'
