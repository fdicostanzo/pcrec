# S5296 -- [K245] THE FLOOR REACHES ONE CHARACTER TOO FAR (src/gen/emit_dfa.c,
# `isl_back_floor`): AT `search_from` the character before it is context and
# must be read whole. Cut, a word boundary after a non-ASCII letter holds.
#
# WHAT SEES IT: tests/utf8/run_startbnd_diff.sh section 7 (start_moves.py).
SAB_ID="S5296-k245-floor-at-start"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="startbnd"
SAB_DESC="the floor of the character-stepped reverse walk also cuts the character BEFORE the start position, which is context to both walks"
SAB_DOC_FIGURE="docs/dev/lanes/charstart_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5296"
SAB_REACH='"$PCREC" -p rx -e utf8 --features all --ucp -fno-startpos-guard -o "$REACH_TMP/o.c" --pattern "\\b\\w*\\b" && grep -qF "RX_DFA_SCAN \"char-step\"" "$REACH_TMP/o.c" "$REACH_TMP/o.h" && echo REACH-STEP'
SAB_REACH_EXPECT="REACH-STEP"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='if (pos > search_from && l > pos - search_from) l = 0;'
SAB_AFTER='if (l > pos - search_from) l = 0;'
