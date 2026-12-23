# S3995 -- [CHECKERS] U2e-2 R4 (lane u2e2b1, 2026-12-04): the side-reach accessor reading the CHARACTER reach (the node's first branch width) as the byte reach
#
# Witness: tests/core/ (product_check.c's reach agreement line, and the
# utf8-search@from line of `(?<=\xc3\xa9)c`: 2 bytes, 1 character).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3995
SAB_ID="S3995-side-reach-reads-chars"
SAB_FILE="src/ir/nfa.c"
SAB_SUITES="core"
SAB_DESC='pcrec_nfa_side_reach folds a lookbehind node character width, not the built checker byte reach (R4 agreement check)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3995."
SAB_REACH_POP='tests/core/product_check.c|reach_agree[(]cx|3'
SAB_COUNT=1
SAB_BEFORE='        const int r = nfa->chks[c].m->reach;'
SAB_AFTER='        const int r = nfa->chks[c].owner->u.look.behind && nfa->chks[c].owner->u.look.widths ? nfa->chks[c].owner->u.look.widths[0].hi : nfa->chks[c].m->reach;   /* SABOTAGE S3995 */'
