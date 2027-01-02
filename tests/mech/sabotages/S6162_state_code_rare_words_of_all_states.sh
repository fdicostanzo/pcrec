# Fixed bytes in front of three usual words make the hard states less than half of all; the words are no rarer for that.
# Seen by the forms of `^level=.*(?:error|warning|fatal)` and `^.*(?:erreur|échec|panne)\b` in tests/core/state_code_check.py.
SAB_ID="S6162-state-code-rare-words-of-all-states"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'words count as rare as soon as the hard states are at most half of all states, in place of those with many ways'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6162"
SAB_REACH=$'x=$("$PCREC" -p rx --features all -o - --pattern \'^level=.*(?:error|warning|fatal)\') && grep -F \'switch (\' <<<"$x" >/dev/null && ! grep -F \'goto *to[\' <<<"$x" >/dev/null && echo REACH-LEVEL'
SAB_REACH_EXPECT="REACH-LEVEL"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    w->rare = tells && hard * 2 <= many && choices * 4 > all;'
SAB_AFTER=$'    w->rare = tells && hard * 2 <= all && choices * 4 > all;   /* SABOTAGE S6162 */'
