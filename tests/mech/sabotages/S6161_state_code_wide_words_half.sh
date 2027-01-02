# Half of the states of such a list stand inside a letter and have one way on, so a majority of states with many ways refuses it.
# Seen by the forms of eight Russian words at the default encoding in tests/core/state_code_check.py.
SAB_ID="S6161-state-code-wide-words-half"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'with byte rates a list of words in two-byte letters needs many ways in half of its states'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6161"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:ошибка|сбой|паника|тревога|запрет|авария|утечка|разрыв)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-RUSSIAN'
SAB_REACH_EXPECT="REACH-RUSSIAN"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    w->wide = h && choices * 4 > all && begins_wide(h, home);'
SAB_AFTER=$'    w->wide = h && many * 2 > all && choices * 4 > all && begins_wide(h, home);   /* SABOTAGE S6161 */'
