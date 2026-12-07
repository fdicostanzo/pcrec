#!/usr/bin/env bash
# S4300 -- [CHECKERS] U2e-2 r175 ANSWERS-2/-1 (lane u2e2b6fix, 2026-12-05): the edge table's cells read EVERY state again, not the views a reverse run reads (`PcrecDfaFacts.edge_read`, the population of `dist_accepts`), so the edge guard refuses dead-branch lever compiles whose unread states carry an edge distance (the pre-fix over-refusal)
# Detector: tests/lookaround/run_product_emit.sh: product_edge.rxt's dead-branch blocks (`c$|\Z\w(?<=\nb)$`, `c|\z\w+(?<=[^a]b)`) fail to compile under the levers (the edge guard's internal error). (K178, lane k178fix: the third, `(?m)(?<=\n[ab])$[ab]+?`, is a whole-pattern never-match the proof now calls empty; it moved to product_never.rxt and no longer reaches the edge table. The figures below predate the move.)
# ACTUAL red cells (KEEP=1 plant run, lane u2e2b6fix, at aa546f00d), prodemit 6 FAIL lines: product_edge.rxt's three dead-branch blocks do not compile
# (`c$|\Z\w(?<=\nb)$`, `c|\z\w+(?<=[^a]b)`, `(?m)(?<=\n[ab])$[ab]+?`: the edge_guard internal error), so the file is
# `passed 138 failed 47 compile failures 3` and `10 of 13 blocks reach`; `edge folds: 1 of 4 listed blocks fold`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4300
SAB_ID='S4300-edge-population-every-state'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='the edge cells read every state, not the run-read views: dead-branch lever compiles refuse'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4300.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "c\$|\\Z\\w(?<=\\nb)\$" && grep -qF "rx_reverse_twin[" r.c && echo REACH-DEADEDGE'
SAB_REACH_EXPECT='REACH-DEADEDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return f->edge_read[i] ? acc_edge_cell(f->d, i) : 0;'
SAB_AFTER='    return acc_edge_cell(f->d, i);   /* SABOTAGE S4300 */'
