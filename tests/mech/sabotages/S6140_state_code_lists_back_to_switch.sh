# Lists of words and large walks jump by tables of label addresses: as `switch`es some of them take gcc -O2 seconds to minutes (K294 and review r458 F3 to F5; the two lists of K294 itself no longer do, for the value `last` begins as).
# Seen in tests/core/state_code_check.py by the forms and by the limit on their compile.
SAB_ID="S6140-state-code-lists-back-to-switch"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'no step is written with the table of label addresses: lists of words and large walks go back to switch'
SAB_DOC_FIGURE="docs/dev/known_issues.md K294. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6140"
SAB_REACH=$'"$PCREC" -p rx --features all -e utf8 -o - --pattern \'^.*?(?:error|warning|fatal|panic|timeout|refused)\\z|^(?:failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-K294'
SAB_REACH_EXPECT="REACH-K294"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'return c->step && w->table; }'
SAB_AFTER=$'(void)w; return c->step && false; }   /* SABOTAGE S6140 */'
