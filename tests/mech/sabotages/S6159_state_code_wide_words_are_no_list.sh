# Lists of words in two-byte letters ended as a DFA at 145 words, where the walker before took 190, and cost 5 to 16 % more cycles (ruling R-5, job 122).
# Seen by the forms of eight Russian words at the default encoding in tests/core/state_code_check.py.
SAB_ID="S6159-state-code-wide-words-are-no-list"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'with byte rates a list of words in letters of several bytes is none'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6159"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^.*(?:ошибка|сбой|паника|тревога|запрет|авария|утечка|разрыв)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-RUSSIAN'
SAB_REACH_EXPECT="REACH-RUSSIAN"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    w->wide = h && choices * 4 > all && begins_wide(h, home);'
SAB_AFTER=$'    w->wide = h && all < 0 && begins_wide(h, home);   /* SABOTAGE S6159 */'
