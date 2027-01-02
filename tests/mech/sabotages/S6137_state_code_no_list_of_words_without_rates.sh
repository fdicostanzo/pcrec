# The loss this rule mends: without byte rates no walk was a list of words, and lists from 150 words on fell from the DFA to the VM under -e utf8.
# Seen by the list of 300 words, the range witness, in tests/core/state_code_check.py, and by the forms there.
SAB_ID="S6137-state-code-no-list-of-words-without-rates"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'no walk without byte rates is a list of words'
SAB_DOC_FIGURE="docs/dev/lanes/walkutf_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6137"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-UTF8'
SAB_REACH_EXPECT="REACH-UTF8"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    return tells ? hard * 2 > all || w->wide : many * 2 > all && choices * 4 > all;'
SAB_AFTER=$'    return tells && (hard * 2 > all || w->wide);   /* SABOTAGE S6137 */'
