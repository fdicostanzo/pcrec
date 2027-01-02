# Where a free run may end the match before a last newline, every newline comes back to it: a way on, and no first letter of a word. Counted as one, three words become a list, which costs cycles (job 121).
# Seen by the form of `^[^,]*(?:(?:error|warning|fatal),)?$` in tests/core/state_code_check.py.
SAB_ID="S6163-state-code-way-back-is-a-first-letter"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="core"
SAB_DESC=$'the way back of the state a walk stands in most counts as the first letter of a word'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6163"
SAB_REACH=$'! "$PCREC" -p rx --features all -o - --pattern \'^[^,]*(?:(?:error|warning|fatal),)?$\' | grep -F \'goto *to[\' >/dev/null && "$PCREC" -p rx --features all -o - --pattern \'(?m)^.*(?:error|warning|fatal|panic)\' | grep -F \'goto *to[\' >/dev/null && echo REACH-FIRST'
SAB_REACH_EXPECT="REACH-FIRST"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'ways_but(h, home) < PCREC_WORDLIST_MIN_FIRST'
SAB_AFTER=$'ways_on(h) < PCREC_WORDLIST_MIN_FIRST /* SABOTAGE S6163 */'
