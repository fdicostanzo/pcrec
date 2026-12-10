#!/usr/bin/env bash
# S4413 -- [CHECKERS] U3, review r188 F7 (lane pinproof, 2026-12-07): the `pinned` decline's DEFENCE-IN-DEPTH PAIR
# removed together: RECOVER `pinned`'s decline role emptied (S4255's edit) AND `start_pinned_assert_routing`'s
# primed read dropped (the assert back to its pre-pinproof P0 + \G terms), so a primed forward machine takes the
# pinned start SILENTLY. Two sites because one is not falsifiable at the answer: S4255 alone is now red as a compile
# failure (the assert), and the assert's read alone is unreachable while the decline stands (S4412's shape).
# Detector: tests/lookaround/run_product_emit.sh's DECLINE cell `(?<!ab)c*` on `abc` from 2 (libpcre2 3,3).
# ACTUAL red cell (lane pinproof plant build, the same two edits): `abc` from 2 got 2,3. The hunt, on a tree with the decline
# deleted and the assert's primed read off (the decline-only plant is a compile failure now; 272 generated patterns,
# abcxz^<=6, every startpos, 131,836 cells each; 228 took `pinned`, 212 of them moved from another form; 135 of the 228
# wrong, 255,368 cells; the other 77 movers answer-free) found the wrong ones to be every one a multi-byte negative lookbehind gating every empty-path accept (docs/dev/lanes/pinproof_report.md).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4413
SAB_ID='S4413-pinned-decline-and-assert-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the pinned decline AND its assert'"'"'s primed read deleted: a primed forward machine takes the pinned start silently (wrong answers)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4413.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c*" && grep -qF "RX_DFA_START \"reverse-pass\"" r.c && echo REACH-PINNED'
SAB_REACH_EXPECT='REACH-PINNED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_PINNED, CDR_SEL },'
SAB_AFTER='      .decline = { PCREC_DSITE_PINNED, CDR_NONE },   /* SABOTAGE S4413 */'
SAB_FILE2='src/gen/emit_dfa.c'
SAB_COUNT2=1
SAB_BEFORE2='if (pcrec_dfa_start_beyond_seed(fd) || pcrec_dfa_needs_gseed(fd))'
SAB_AFTER2='if (fd->s0 != fd->s1u[UPC_PLAIN] || pcrec_dfa_needs_gseed(fd))   /* SABOTAGE S4413 */'
