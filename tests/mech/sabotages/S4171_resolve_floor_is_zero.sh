#!/usr/bin/env bash
# S4171 -- [CHECKERS] U2e-2 (b) RESOLVE nets (lane u2e2b4fix, 2026-12-05, r173 CHECKS-5/MEMORY-1): every RESOLVE walk takes the unbounded floor 0: answer-identical, O(start) bytes per search
# Detector: tests/lookaround/run_product_emit.sh's RESOLVE row text-pins `reverse_resolve_floor = search_from > 2 ? search_from - 2 : 0;` on `(?<=ab)c+` (no answer moves).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4171
SAB_ID='S4171-resolve_floor_is_zero'
SAB_FILE='src/gen/emit_dfa.c'
SAB_SUITES='prodemit'
SAB_DESC='every RESOLVE walk takes the unbounded floor 0: answer-identical, O(start) bytes per search'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4171.'
SAB_REACH='"$TREE/build/pcrec-harness" --harness=product --harness=product-emit --engine=dfa  -p rx --features all -o r.c --pattern "(?<=ab)c+" && grep -qF "reverse_resolve_floor = search_from > 2 ? search_from - 2 : 0;" r.c && echo REACH-FLOOR'
SAB_REACH_EXPECT='REACH-FLOOR'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pcrec_sb_printf(c, "%sconst size_t %s = search_from > %d ? search_from - %d : 0;\n",
                    ind, f->resolve_floor, b, b);'
SAB_AFTER='    pcrec_sb_printf(c, "%sconst size_t %s = 0;   /* SABOTAGE S4171 */\n", ind, f->resolve_floor); (void)b;'
