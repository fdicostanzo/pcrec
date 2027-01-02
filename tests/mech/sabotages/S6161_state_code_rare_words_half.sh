# In words of two-byte letters half of the states stand inside a letter and have one way on, so a majority of states with many ways refuses them.
# Seen by the form of eight Russian words at the default encoding in tests/core/state_code_check.py.
SAB_ID="S6161-state-code-rare-words-half"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'with byte rates a list of words of rare bytes needs many ways in half of its states'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6161"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:ошибка|сбой|паника|тревога|запрет|авария|утечка|разрыв)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-RUSSIAN'
SAB_REACH_EXPECT="REACH-RUSSIAN"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    w->rare = tells && hard * 2 <= many && choices * 4 > all;'
SAB_AFTER=$'    w->rare = tells && hard * 2 <= many && many * 2 > all && choices * 4 > all;   /* SABOTAGE S6161 */'
