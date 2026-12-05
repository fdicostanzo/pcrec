#!/usr/bin/env bash
# S4194 -- [CHECKERS] U2e-2 (d) EDGE-EMIT (lane u2e2b5, 2026-12-05): dist_accepts (dfa.c dr_reads) ignores the EDGE accept's distance, so a reverse machine whose only nonzero distance is at the edge takes the plain value kind and its edge record drops the distance
# Detector: emit_edge_table's loud refusal (an internal error naming a non-distance value kind) on any such machine the suites compile.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4194
SAB_ID='S4194-dist-fact-ignores-edge'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='dist_accepts ignores the reverse EDGE accept distance'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4194.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa -p rx --features all -o r.c --pattern "(?<!ab)c+" && grep -q "rx_reverse_is_accepting_at_edge" r.c && echo REACH-EDGE'
SAB_REACH_EXPECT='REACH-EDGE'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (dr_dist_read(d, v, 0) || pcrec_dfa_view_edge(d, v, UPC_PLAIN) > 0) return true;'
SAB_AFTER='    if (dr_dist_read(d, v, 0)) return true;   /* SABOTAGE S4194 */'
