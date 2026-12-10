# S3907 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): CHECKS-4: the priming window before a start is one byte short of the widest consumed checker reach
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3907
SAB_ID="S3907-priming-before-short"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='CHECKS-4: the priming window before a start is one byte short of the widest consumed checker reach'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3907."
SAB_REACH_POP="tests/core/product_check.c|xa\+\(\?=bc\)|1"
SAB_COUNT=1
SAB_BEFORE='    pt->before = pcrec_nfa_side_reach(nfa, CHK_CONSUMED);'
SAB_AFTER='    pt->before = pcrec_nfa_side_reach(nfa, CHK_CONSUMED); if (pt->before > 0) pt->before--;   /* SABOTAGE S3907 */'
# re-anchored by u2e2b1 (U2e-2 R4, 2026-12-04): the fold is pcrec_nfa_side_reach's
