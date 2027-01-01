# Without byte rates nothing was measured, and a walk is no list of words.
# Seen by the form of the eight words under -e utf8 in tests/core/state_code_check.py.
SAB_ID="S6135-state-code-list-of-words-without-rates"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a list of words is one without byte rates too, by the number of the bytes'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6135"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'switch (\' >/dev/null && echo REACH-UTF8'
SAB_REACH_EXPECT="REACH-UTF8"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (many * 2 > all && pcrec_find_byte_rate_answers(w->m->cx))'
SAB_AFTER=$'    if (many * 2 > all)   /* SABOTAGE S6135 */'
