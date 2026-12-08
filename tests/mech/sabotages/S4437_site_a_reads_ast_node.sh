# S4437 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): site A also sums an AST lookaround node (the record's first product node) instead of only nfa->chks[]: a (?(DEFINE)...) body counts (r193 F14 (a))
#
# Witness: w-lb-chks, (?(DEFINE)(?<=a{20000})x)(?<=ab{3})y, declines at site A where the correct build admits it at 113 cells.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4437
SAB_ID="S4437-site-a-reads-ast-node"
SAB_FILE="src/opt/dfamemo.c"
SAB_SUITES="declinepins"
SAB_DESC='site A also sums an AST lookaround node (the record'"'"'s first product node) instead of only nfa->chks[]: a (?(DEFINE)...) body counts (r193 F14 (a)) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4437."
SAB_REACH_POP='tests/lookaround/run_decline_pins.py|w-lb-chks|1'
SAB_COUNT=1
SAB_BEFORE='    long long lb = 0;'
SAB_AFTER='    long long lb = 0; { const Ast *pf = pcrec_look_product_first(cx); if (pf) { pcrec_build_nfa(cx, pf->l, bn, reverse, false, &lo, false); long long a0, b0; pcrec_width_walk(cx, bn, &a0, &b0); lb = a0 < 0 ? 1 : a0 + 1; } } /* SABOTAGE S4437 */'
