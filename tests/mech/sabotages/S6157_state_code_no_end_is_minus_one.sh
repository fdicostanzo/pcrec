# K294: a walk of many switches whose `last` begins as -1 takes gcc 14 to 16 up to three times the time for each state more.
# Seen by the text of tests/core/state_code_check.py (which value, which test) and by its compile of the two (?i) rows under two seconds of CPU.
SAB_ID="S6157-state-code-no-end-is-minus-one"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="core"
SAB_DESC=$'the walk of many switches marks "no end passed" by -1 again'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6157"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*?(?:ошибка|сбой|отказ|паника|тревога)\\z|^(?:failed)\' | grep -F \'last = subject_length + 1;\' >/dev/null && echo REACH-PAST'
SAB_REACH_EXPECT="REACH-PAST"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    const bool past = wrote.switches >= PCREC_WALK_MANY_SWITCHES;'
SAB_AFTER=$'    const bool past = wrote.switches < 0;   /* SABOTAGE S6157 */'
