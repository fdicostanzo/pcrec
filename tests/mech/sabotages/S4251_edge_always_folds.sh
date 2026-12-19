#!/usr/bin/env bash
# S4251 -- [CHECKERS] U2e-2 r174 STRUCTURE-2 (lane u2e2b6, 2026-12-05): the EDGE fold fires on every resolves form, so a negative lookbehind loses its edge table and its floor-0 edge record
# Detector: tests/lookaround/run_product_emit.sh (product_edge.rxt's answers and its edge-table REACH; the RESOLVE edge cells).
# ACTUAL red cells (lane u2e2b6, the planted harness through run_product_emit.sh's RESOLVE cells, ASan+UBSan;
# the .rxt files' cells were not separately listed): `(?<!ab)c+` "cc"/0 got 1,2 want 0,2; "bcc"/1 got 2,3 want 1,3;
# --harness=no-premul-table "c"/0 got - want 0,1; --harness=no-premul-table "cc"/1 (reach text absent); `(?<!ab)c*\z` ""/0 got - want 0,0.
# Each also loses its `rx_reverse_is_accepting_at_edge[` REACH text (the edge table folded away where it differs).
# ACTUAL red cells (KEEP=1 plant run, lane land1205c, at e5133ca53; r175b CHECKS-A): prodemit 16 FAIL lines, 14 distinct.
# RESOLVE cells (no `rx_reverse_is_accepting_at_edge[` in the artifact): `(?<!ab)c+` (2 lines, plus its --harness=no-premul-table cell, 2 lines)
# and `(?<!ab)c*\z`. product_edge.rxt: `passed 141 failed 44`, `4 of 13 blocks reach`, and the blocks `(?<!ab)c+`, `(?<!ab)c+\d{4}`,
# `(?<!ab)c*\z`, `(?<![a-z]{2})\b\w+`, `(?<![a-z]{2})\B\w+`, `(?<!b\n)c*$`, `(?<![\s\S]{2})c+`, `(?<!x{300})c+`, `[ab]+(?<!ab)$` carry no edge table.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4251
SAB_ID='S4251-edge-always-folds'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the edge fold ignores the cells: every resolves form drops its edge table and record'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4251.'
SAB_REACH='"$TREE/build/pcrec-harness" --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -qF "rx_reverse_is_accepting_at_edge[reverse_state]" r.c && echo REACH-EDGE-KEPT'
SAB_REACH_EXPECT='REACH-EDGE-KEPT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (acc_edge_cell(d, i) != acc_cell(d, i)) return false;'
SAB_AFTER='        if (0) return false;   /* SABOTAGE S4251 */'
