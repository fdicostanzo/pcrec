#!/usr/bin/env bash
# S4255 -- [CHECKERS] U2e-2 (i) (lane u2e2b6, 2026-12-05): the `pinned` decline site's DELETION plant: RECOVER `pinned`'s decline role emptied (CDR_NONE): a primed machine takes the pinned start
# Detector: tests/lookaround/run_product_emit.sh's DECLINE section (one libpcre2 cell per decline site, under the lever).
# The structural census (start_readers_check.py) stays GREEN on this plant: the site is still NAMED, only its read is gone,
# so the answer cell is the net (checkers.md (i), r164 R-14).
# HISTORY (pre-pinproof; no longer the plant's behaviour, see below): ACTUAL red cell on the plant (lane u2e2b6, a planted harness through the DECLINE cells): `(?<!ab)c*` on `abc` from 2: got 2,3, libpcre2 3,3. DELTA: RX_DFA_START "reverse-pass" -> "pinned" (94 lines)
# Since lane pinproof (r188 F7) `start_pinned_assert_routing` reads the primed fact, so this plant is red as a COMPILE
# failure on that cell ("the RECOVER row `pinned`'s P0 routing premise fails");
# S4413 removes that read too and is red as the answer.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4255
SAB_ID='S4255-pinned-decline-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the pinned decline site deleted: RECOVER `pinned`s decline role emptied (CDR_NONE): a primed machine takes the pinned start'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4255.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c*" && grep -qF "RX_DFA_START \"reverse-pass\"" r.c && echo REACH-PINNED'
SAB_REACH_EXPECT='REACH-PINNED'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_PINNED, CDR_SEL },'
SAB_AFTER='      .decline = { PCREC_DSITE_PINNED, CDR_NONE },   /* SABOTAGE S4255 */'
