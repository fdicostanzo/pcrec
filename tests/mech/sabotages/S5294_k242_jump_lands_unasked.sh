# S5294 -- [K242] THE ATTEMPT LOOP TESTS ONLY A STEPPED START
# (src/gen/emit_dfa.c, `emit_attempt`): behind the predecessor-byte jump the
# character-start test is not written, which is the state K242 was filed on:
# `(?m)^` over 61 0A A9 reports (2,2), a stray continuation byte.
#
# WHAT SEES IT: tests/utf8/run_startbnd_diff.sh section 7 (start_moves.py).
SAB_ID="S5294-k242-jump-lands-unasked"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="startbnd"
SAB_DESC="the attempt loop asks whether a start is a character start only of a start it stepped to, so a newline jump may land on a stray continuation byte"
SAB_DOC_FIGURE="docs/dev/lanes/charstart_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5294"
SAB_REACH='"$PCREC" -p rx -e utf8 --features all -o "$REACH_TMP/o.c" --pattern "(?m)^" && grep -qF "RX_DFA_PREFILTER \"memchr\"" "$REACH_TMP/o.c" "$REACH_TMP/o.h" && grep -qF "RX_DFA_SCAN \"attempt\"" "$REACH_TMP/o.c" "$REACH_TMP/o.h" && echo REACH-JUMP'
SAB_REACH_EXPECT="REACH-JUMP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (pcrec_startgate_needed(cx) &&
            pcrec_enc_start_guard('
SAB_AFTER='        if (!cpre && pcrec_startgate_needed(cx) &&   /* SABOTAGE S5294 */
            pcrec_enc_start_guard('
