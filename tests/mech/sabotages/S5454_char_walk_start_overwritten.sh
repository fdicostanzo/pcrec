#!/usr/bin/env bash
# S5454 (D208 add. 10, lane backfloor) -- THE CHARACTER WALK OVERWRITES THE CALLER'S START (`emit_island`; r368 A1): `isl_back_floor`
# then reads the character that holds it whole. Seen only under -fno-startpos-guard: `\bfoo` from 1 over
# C3 A9 66 6F 6F is lost. Detector: tests/utf8/start_moves.py (arm startbnd).
SAB_ID='S5454-char_walk_start_overwritten'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='startbnd'
SAB_DESC='the character walk moves search_from to the hand-off as the byte scan does, so its stray-byte rule no longer knows the caller'\''s start'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5454.'
SAB_REACH='"$PCREC" --features all -p rx -e utf8 -fno-startpos-guard -o "$REACH_TMP/o.c" --pattern "(*UCP)\\bfoo" && grep -qF "if (pos <= handoff_position) break;" "$REACH_TMP/o.c" && echo REACH-S5454'
SAB_REACH_EXPECT='REACH-S5454'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_puts(c, "    if (last == (size_t)-1) return 0;\n");
    pcrec_sb_cmt_open'
SAB_AFTER='    if (strcmp(stop, "search_from")) pcrec_sb_printf(c, "    search_from = %s;\n", stop);   /* SABOTAGE S5454 */
    pcrec_sb_puts(c, "    if (last == (size_t)-1) return 0;\n");
    pcrec_sb_cmt_open'
