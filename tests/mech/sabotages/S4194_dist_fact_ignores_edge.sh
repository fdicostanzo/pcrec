#!/usr/bin/env bash
# S4194 -- [CHECKERS] U2e-2 (d) EDGE-EMIT (lane u2e2b5, 2026-12-05): dist_accepts (dfa.c dr_reads) ignores the EDGE accept's distance, so a reverse machine whose only nonzero distance is at the edge takes the plain value kind and its edge record drops the distance
# Detector: the edge guard's loud refusal (`edge_guard`, run in dfa_form_derive ahead of the fold since r175; an internal error naming a non-distance value kind; its population is the run-read views, which still include the edge-only state), reached by tests/lookaround/product_edge.rxt's block `(?<![\s\S]{2})c+` (its only nonzero-distance accept is the EDGE one: `xc` -> (1,2)) under run_product_emit.sh's levers: the block fails to compile. Second, independent detector (r174 GENERAL-1; the refusal reads the accessor the plant edits): tests/core/product_check.c's case `(?<![\s\S]{2})c+` on `xc` (dist_accepts 0 vs the simulator's nonzero edge read; `core` arm).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4194
SAB_ID='S4194-dist-fact-ignores-edge'
SAB_FILE='src/ir/dfa.c'
SAB_SUITES='prodemit core'
SAB_DESC='dist_accepts ignores the reverse EDGE accept distance'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4194.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --engine=dfa -p rx --features all -o r.c --pattern "(?<![\\s\\S]{2})c+" && grep -q "rx_reverse_is_accepting_at_edge" r.c && grep -qF "accept_cell - 1" r.c && echo REACH-EDGE-DIST'
SAB_REACH_EXPECT='REACH-EDGE-DIST'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# Re-anchored by lane k178fix (K178, 2026-12-06): `dr_reads` takes the read as a parameter (`rd`, the dist read for dist_accepts); the plant still drops the edge term, which only the dist read lacks.
SAB_BEFORE='    if (rd(d, v, 0) || pcrec_dfa_view_edge(d, v, UPC_PLAIN) > 0) return true;'
SAB_AFTER='    if (rd(d, v, 0)) return true;   /* SABOTAGE S4194 */'
