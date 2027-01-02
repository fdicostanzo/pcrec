# A walk of any number of tests between two ways is written with them: every gcc takes 10 s for 1,000 of them, where tables take 3 (review r458 F3's rule, the second number).
# Seen by tests/core/state_code_check.py: the forms at 256 and 257 tests.
SAB_ID="S6170-state-code-walk-of-any-size-by-tests"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'no number of tests makes a walk one of tables'
SAB_DOC_FIGURE="docs/dev/lanes/walkfin_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6170"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^(?:.{1,256}\\n)*\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLES'
SAB_REACH_EXPECT="REACH-TABLES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$' || tests > PCREC_WALK_MAX_TESTS;'
SAB_AFTER=$' || tests < 0;   /* SABOTAGE S6170 */'
