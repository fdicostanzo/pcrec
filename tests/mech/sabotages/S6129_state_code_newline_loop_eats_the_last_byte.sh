# The loop that holds the newline has to stop before the text's last byte: a last newline has a step of its own.
# Witness `^[^,]*$\n` on "a\n".
SAB_ID="S6129-state-code-newline-loop-eats-the-last-byte"
SAB_FILE="src/gen/state_code.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/assertions/walker_ends.rxt"
SAB_DESC=$'the loop with the newline in it runs to the text\'s end, over the last newline'
SAB_DOC_FIGURE="docs/dev/lanes/walkmend_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6129"
SAB_REACH=$'"$PCREC" -p rx --features all -o - --pattern \'^[^,]*$\' | grep -F \'while (at + 1 < end\' >/dev/null && echo REACH-LOOP-BACK'
SAB_REACH_EXPECT="REACH-LOOP-BACK"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'        pcrec_sb_printf(b, "    while (at + 1 < %s && %s) at++;\\n", end,'
SAB_AFTER=$'        pcrec_sb_printf(b, "    while (at < %s && %s) at++;\\n", end,   /* SABOTAGE S6129 */'
