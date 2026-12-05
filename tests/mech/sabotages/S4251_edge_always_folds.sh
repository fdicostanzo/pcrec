#!/usr/bin/env bash
# S4251 -- [CHECKERS] U2e-2 r174 STRUCTURE-2 (lane u2e2b6, 2026-12-05): the EDGE fold fires on every resolves form, so a negative lookbehind loses its edge table and its floor-0 edge record
# Detector: tests/lookaround/run_product_emit.sh (product_edge.rxt's answers and its edge-table REACH; the RESOLVE edge cells).
# ACTUAL red cells (lane u2e2b6, the planted harness through run_product_emit.sh's RESOLVE cells, ASan+UBSan;
# the .rxt files' cells were not separately listed): `(?<!ab)c+` "cc"/0 got 1,2 want 0,2; "bcc"/1 got 2,3 want 1,3;
# -fno-premul-table "c"/0 got - want 0,1; -fno-premul-table "cc"/1 (reach text absent); `(?<!ab)c*\z` ""/0 got - want 0,0.
# Each also loses its `rx_reverse_is_accepting_at_edge[` REACH text (the edge table folded away where it differs).
# ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d) (r175 CHECKS-4 supersedes any RESOLVE answer cell listed above: the RESOLVE loop prints only
# the missing reach text), prodemit 8 distinct FAIL lines: RESOLVE `(?<!ab)c+` (and its -fno-premul-table cell) carries
# no `rx_reverse_is_accepting_at_edge[`; product_edge.rxt `passed 141 failed 44`, `4 of 13 blocks reach`, and the blocks
# `[ab]+(?<!ab)$`, `(?<!x{300})c+`, `(?<!b\n)c*$`, `(?<!ab)c+\d{4}` (and the rest of the negative blocks) carry no edge table.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4251
SAB_ID='S4251-edge-always-folds'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the edge fold ignores the cells: every resolves form drops its edge table and record'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4251.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -qF "rx_reverse_is_accepting_at_edge[reverse_state]" r.c && echo REACH-EDGE-KEPT'
SAB_REACH_EXPECT='REACH-EDGE-KEPT'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (acc_edge_cell(d, i) != acc_cell(d, i)) return false;'
SAB_AFTER='        if (0) return false;   /* SABOTAGE S4251 */'
