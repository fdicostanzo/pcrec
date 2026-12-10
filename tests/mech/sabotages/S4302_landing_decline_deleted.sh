#!/usr/bin/env bash
# S4302 -- [CHECKERS] U2e-2 (i) r175 GENERAL-2 (lane u2e2b6fix, 2026-12-05): the `landing` decline site's DELETION plant (the coordinator's VLAND edit): RECOVER `landing`'s decline role emptied, so a primed forward machine reaches the landing row (r175 measured 0 answer diff on five single-first-byte shapes; lane landproof found the wrong answers on two-first-byte shapes)
# Detector: tests/lookaround/run_product_emit.sh's `landing` DECLINE cells (`[ab](?:c(?<=xac)|)` on `xa`, `[ab](?:c(?<!xac)|)`
# on `zxacb`), red as a COMPILE failure: `start_landing_assert_unseeded` reads the start-index column (lane landproof,
# 2026-12-07) and refuses the primed machine. The decline is NOT answer-free (lane landproof refuted start_landing.md
# §2.4 on a primed machine); S4412 removes the assert's read too and is red as the wrong answer.
# ACTUAL red cells (lane landproof probe build): both cells "does not compile: internal error: the RECOVER row
# `landing` reached a SEEDED or PRIMED machine ...". Before lane landproof the net was five DECLINE_REACH route rows
# (`a(?:c(?<=xac)|...)`, a single first byte with a required-byte handoff, so answer-free), now deleted.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4302
SAB_ID='S4302-landing-decline-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the landing decline site deleted: a primed forward machine reaches the landing row, refused by its assert (compile failure)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4302.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product -p rx --features all -o r.c --pattern "[ab](?:c(?<=xac)|)" && grep -qF "RX_DFA_START \"reverse-pass\"" r.c && echo REACH-LANDING'
SAB_REACH_EXPECT='REACH-LANDING'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_LANDING, CDR_JOB_DFA },'
SAB_AFTER='      .decline = { PCREC_DSITE_LANDING, CDR_NONE },   /* SABOTAGE S4302 */'
