# A start that enters a list of words by an address jumps to `done` at the text's end; where that end writes (a match of no bytes) it must not.
# Witness: `^[a-z]*(?:(?:error|..)\n)*$` on the empty text (review r457 F6).
SAB_ID="S6152-state-code-start-by-address-skips-the-end-that-writes"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness core"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'a start enters by an address also a state whose end writes the match, so that the empty text has none'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6152"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^[a-z]*(?:(?:error|warning|fatal|panic|timeout|refused|denied|failed)\\n)*$\' | grep -F \'goto *to[\' >/dev/null && echo REACH-TABLE'
SAB_REACH_EXPECT="REACH-TABLE"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'    if (!one_end(s) || s->end.to != CODE_DONE || s->end.writes || none(s->stay)) return false;'
SAB_AFTER=$'    if (!one_end(s) || s->end.to != CODE_DONE || none(s->stay)) return false;   /* SABOTAGE S6152 */'
