# S3781 -- [GRAPH-FORM] U2b (lane gfu2b, 2026-12-03): eqclasses skips the fourth refine_by call kind (each checker's byte classes, graph_form.md §3.5): a product class can hold bytes its checker tells apart, so the checker steps on the class's representative byte and answers wrong.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Measured on the lane's tree before delivery;
# read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3781
SAB_ID="S3781-checker-classes-unrefined"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='eqclasses skips the fourth refine_by call kind (each checker'\''s byte classes, graph_form.md §3.5): a product class can hold bytes its checker tells apart, so the checker steps on the class'\''s representative byte and answers wrong'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3781."
SAB_REACH_POP="tests/core/product_check.c|a\+\(\?=a\?b\)|1"
SAB_COUNT=1
SAB_BEFORE='            ncls = refine_by(d, ncls, bits);'
SAB_AFTER='            (void)bits; /* SABOTAGE S3781: no fourth call kind */'
