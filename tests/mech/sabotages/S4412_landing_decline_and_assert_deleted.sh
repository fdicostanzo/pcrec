#!/usr/bin/env bash
# S4412 -- [CHECKERS] U3 prerequisite LANDING-DELETE-OR-PROVE (lane landproof, 2026-12-07): the `landing` decline's
# DEFENCE-IN-DEPTH PAIR removed together: RECOVER `landing`'s decline role emptied (S4302's edit) AND
# `start_landing_assert_unseeded`'s start-index-column read dropped, so a primed forward machine takes the landing
# start SILENTLY. Two sites because one is not falsifiable at the answer: S4302 alone goes red as a compile
# failure (the assert), and the assert's read alone is unreachable while the decline stands.
# Detector: tests/lookaround/run_product_emit.sh's DECLINE cells `[ab](?:c(?<=xac)|)` on `xa` from 0 (libpcre2 1,2)
# and `[ab](?:c(?<!xac)|)` on `zxacb` from 0 (libpcre2 2,3): the landing records the checker's context byte `x`.
# ACTUAL red cells (lane landproof probe build, the same two edits): `xa` from 0 got 0,2; the sweep over abcxz^<=6
# at every startpos gave 13,242 of 131,836 cells wrong on each of the two patterns.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4412
SAB_ID='S4412-landing-decline-and-assert-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the landing decline AND its assert'"'"'s start-index-column read deleted: a primed forward machine takes the landing start silently (wrong answers)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4412.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product -p rx --features all -o r.c --pattern "[ab](?:c(?<=xac)|)" && grep -qF "RX_DFA_START \"reverse-pass\"" r.c && echo REACH-LANDING'
SAB_REACH_EXPECT='REACH-LANDING'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_LANDING, CDR_JOB_DFA },'
SAB_AFTER='      .decline = { PCREC_DSITE_LANDING, CDR_NONE },   /* SABOTAGE S4412 */'
SAB_FILE2='src/gen/emit_dfa.c'
SAB_COUNT2=1
SAB_BEFORE2='bool seeded = pcrec_dfa_start_from_context(fd) || pcrec_dfa_needs_gseed(fd);'
SAB_AFTER2='bool seeded = pcrec_dfa_needs_seed(fd) || fd->s1u[UPC_PLAIN] != fd->s0 || pcrec_dfa_needs_gseed(fd);   /* SABOTAGE S4412 */'
