# S5295 -- [K245] THE STEPPED REVERSE WALK HAS NO FLOOR (src/gen/emit_dfa.c,
# `isl_back_floor`): it reads the character that holds `search_from` whole and
# steps back past it. `\b\w*\b` (--ucp) over C3 A9 61 from 1 reports (0,3).
#
# WHAT SEES IT: tests/utf8/run_startbnd_diff.sh section 7 (start_moves.py).
SAB_ID="S5295-k245-no-floor"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="startbnd"
SAB_DESC="under -fno-startpos-guard the character-stepped reverse walk steps back over a character that holds the start position, so a match may begin before it"
SAB_DOC_FIGURE="docs/dev/lanes/charstart_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5295"
SAB_REACH='"$PCREC" -p rx -e utf8 --features all --ucp -fno-startpos-guard -o "$REACH_TMP/o.c" --pattern "\\b\\w*\\b" && grep -qF "RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" "$REACH_TMP/o.h" && echo REACH-STEP'
SAB_REACH_EXPECT="REACH-STEP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!pcrec_opt_has(cx->opt, PCREC_NO_STARTPOS_GUARD)) return "";
    return "        if (pos'
SAB_AFTER='    return "";   /* SABOTAGE S5295 */
    return "        if (pos'
