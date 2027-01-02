# Words of three first letters: the states inside them have five ways on, the free run where the walk stands has fewer (review r457 F2).
# Seen by the form of `^.*(?:error|warning|fatal)` in tests/core/state_code_check.py.
SAB_ID="S6150-state-code-home-of-a-list-not-asked"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'a walk is a list of words although the state it stands in most is easy to guess'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6150"
SAB_REACH=$'! "$PCREC" -p rx --features all -o - --pattern \'^.*(?:error|warning|fatal)\' | grep -F \'goto *to[\' >/dev/null && "$PCREC" -p rx --features all -o - --pattern \'^.*(?:error|warning|fatal|panic|timeout|refused|denied|failed)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-HOME'
SAB_REACH_EXPECT="REACH-HOME"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (h && (ways_but(h, home) < PCREC_WORDLIST_MIN_FIRST || !none_likely(w, h))) hard = 0;'
SAB_AFTER=$'    if (h && home >= w->m->nstate) hard = 0;   /* SABOTAGE S6150 */'
