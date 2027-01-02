# Words in capitals or digits are rare to the rates as well, and by the table they cost 26 to 54 % more cycles on ordinary texts (job 122).
# Seen by the forms of eight capitals and eight numbers in tests/core/state_code_check.py.
SAB_ID="S6162-state-code-capitals-are-a-list"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a list of words of rare bytes jumps by the table whatever its letters are'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6162"
SAB_REACH=$'! "$PCREC" -p rx --features all -o - --pattern \'^.*(?:GET|POST|PUT|DELETE|HEAD|PATCH|TRACE|OPTIONS)\' | grep -F \'goto *to[\' >/dev/null && "$PCREC" -p rx --features all -o - --pattern \'^.*(?:ошибка|сбой|паника|тревога|запрет|авария|утечка|разрыв)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-CAPITALS'
SAB_REACH_EXPECT="REACH-CAPITALS"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'if (s->way[i].go.to >= 0 && s->way[i].go.to != self && count(s->way[i].in, 0, 0x7F)) return false;'
SAB_AFTER=$'if (s->way[i].go.to < CODE_READ - 4096) return false;   /* SABOTAGE S6162 */'
