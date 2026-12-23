# S3911 -- [CHECKERS] r161 (lane u2c3fix, 2026-12-04): COMPLEXITY-1(a): a start-index column row whose closure projects to an existing state charges nothing (rows x closure uncharged)
#
# Witness: tests/core/product_check.c (vs libpcre2 or its own pins).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3911
SAB_ID="S3911-seedcol-rows-uncharged"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='COMPLEXITY-1(a): a start-index column row whose closure projects to an existing state charges nothing (rows x closure uncharged)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3911."
SAB_REACH_POP="tests/core/product_check.c|hij\(\?<=hij\)\)\*z|1"
# s3904fix: re-aimed from the [^a]{31} row (planted 736,236 vs window [745000,860000]: 0.15x its headroom) to the 8-node row (5,221 vs low edge 5418: 4.6x; both moved by 128 with r309 F2).
SAB_COUNT=1
SAB_BEFORE='                subset_charge(cx, d, seed >= 0 && d->st[seed].up[u].nlist > 0'
SAB_AFTER='                if (0) subset_charge(cx, d, seed >= 0 && d->st[seed].up[u].nlist > 0 /* SABOTAGE S3911 */'
