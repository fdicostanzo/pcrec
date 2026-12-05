#!/usr/bin/env bash
# S4257 -- [CHECKERS] U2e-2 (i) (lane u2e2b6, 2026-12-05): the `rev-end` decline site's DELETION plant: LOCATE `rev-end`'s decline role emptied (CDR_NONE): a primed `rdfa` (a lookahead-only product) takes rev-end's one-byte seed (re-aimed per r174 GENERAL-4: rev-end's set is `primed` alone)
# Detector: tests/lookaround/run_product_emit.sh's DECLINE section (one libpcre2 cell per decline site, under the lever).
# The structural census (start_readers_check.py) stays GREEN on this plant: the site is still NAMED, only its read is gone,
# so the answer cell is the net (checkers.md (i), r164 R-14).
# ACTUAL red cell on the plant (lane u2e2b6, a planted harness through the DECLINE cells): `x(?=a\n)a$` on `xxa\n` from 0: got - (nomatch), libpcre2 1,3. DELTA: RX_DFA_SCAN "unanchored" -> "rev-end" (175 lines)
# r175 CHECKS-4 ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), prodemit: the DECLINE cell above AND product_value.rxt `passed 55 failed 4` under the levers.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4257
SAB_ID='S4257-rev-end-decline-deleted'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='(i) the rev-end decline site deleted: LOCATE `rev-end`s decline role emptied (CDR_NONE): a primed `rdfa` (a lookahead-only product) takes rev-ends one-byte seed (re-aimed per r174 GENERAL-4: rev-ends set is `primed` alone)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4257.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "x(?=a\\n)a$" && grep -qF "RX_DFA_SCAN \"unanchored\"" r.c && echo REACH-REV-END'
SAB_REACH_EXPECT='REACH-REV-END'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='      .decline = { PCREC_DSITE_REV_END, CDR_JOB_RDFA },'
SAB_AFTER='      .decline = { PCREC_DSITE_REV_END, CDR_NONE },   /* SABOTAGE S4257 */'
