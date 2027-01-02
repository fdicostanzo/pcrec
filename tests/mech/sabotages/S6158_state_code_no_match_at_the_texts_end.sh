# K294: the value for "no end passed" is a position past the text, and the text's own end is a match's end like any other.
# Seen by the answers of tests/assertions/walker_ends.rxt (lists that end at the text's end, `^(?:\d{1,14}[;,])*` on the empty text).
SAB_ID="S6158-state-code-no-match-at-the-texts-end"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="assertions core"
SAB_DESC=$'a match that ends at the text\'s end is no match in a walk of many switches'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6158"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*?(?:ошибка|сбой|отказ|паника|тревога)\\z|^(?:failed)\' | grep -F \'(last <= subject_length, 0)\' >/dev/null && echo REACH-END'
SAB_REACH_EXPECT="REACH-END"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'past ? "<= subject_length" : "!= (size_t)-1");'
SAB_AFTER=$'past ? "< subject_length" : "!= (size_t)-1");   /* SABOTAGE S6158 */'
