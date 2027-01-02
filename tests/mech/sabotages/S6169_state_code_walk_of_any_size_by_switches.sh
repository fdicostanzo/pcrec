# A walk of any number of `switch`es is written with them: gcc 14 and 15 take 3 s for 200 of them in `^(?:\d{1,N}[;,])*`, 30 s for 400 (review r458 F3).
# Seen by tests/core/state_code_check.py: the forms at 48 and 49 switches, and its bound on the compile of 299.
SAB_ID="S6169-state-code-walk-of-any-size-by-switches"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'no number of switches makes a walk one of tables'
SAB_DOC_FIGURE="docs/dev/lanes/walkfin_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6169"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^(?:\\d{1,50}[;,])*\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLES'
SAB_REACH_EXPECT="REACH-TABLES"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'switches > PCREC_WALK_MAX_SWITCHES ||'
SAB_AFTER=$'(switches > PCREC_WALK_MAX_SWITCHES && false) ||   /* SABOTAGE S6169 */'
