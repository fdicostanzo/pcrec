# The loop that holds the newline, where every byte stays: `if (at + 1 < end) at = end - 1;`. S6129 plants the other form.
# Witness: `^(?s:.)*?$` on two newlines (review r457 F6).
SAB_ID="S6153-state-code-loop-back-of-every-byte-takes-the-last"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'where no byte leaves it the newline\'s loop runs over the last byte too'
SAB_DOC_FIGURE="docs/dev/lanes/walkfix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6153"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'(?s)^x.*?$\' | grep -F \'if (at + 1 < end) at = end - 1;\' >/dev/null && echo REACH-JUMP'
SAB_REACH_EXPECT="REACH-JUMP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        pcrec_sb_printf(b, "    if (at + 1 < %s) at = %s - 1;\\n", end, end);'
SAB_AFTER=$'        pcrec_sb_printf(b, "    if (at + 1 < %s) at = %s;\\n", end, end);   /* SABOTAGE S6153 */'
