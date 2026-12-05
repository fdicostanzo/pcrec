#!/usr/bin/env bash
# S4088 -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE (lane u2e2b3c, 2026-12-04): the reverse walk records the LAST accept it meets, not the least `pos + adist` (the MIN rule)
# Detector: tests/lookaround/product_value.rxt under run_product_emit.sh's levers: `(?<=c|zca)a*` on "zca" answers (3,3) where PCRE2 answers (2,3).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4088
SAB_ID='S4088-reverse-last-wins'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the reverse walk records the LAST accept it meets, not the least `pos + adist` (the MIN rule)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4088.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<=c|zca)a*" && grep -q "(accept_cell - 1) < match_start_position" r.c && echo REACH-MIN'
SAB_REACH_EXPECT='REACH-MIN'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                     "%s  if (accept_cell && %s + (accept_cell - 1) < %s) %s = %s + (accept_cell - 1); }\n",
                  ind, expr, ind, pos, f->dir->recv, f->dir->recv, pos);'
SAB_AFTER='                     "%s  if (accept_cell) %s = %s + (accept_cell - 1); }\n",   /* SABOTAGE S4088 */
                  ind, expr, ind, f->dir->recv, pos);'
