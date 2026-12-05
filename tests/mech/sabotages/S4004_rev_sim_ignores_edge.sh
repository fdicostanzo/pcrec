# S4004 -- [CHECKERS] U2e-2 R8 (lane u2e2b1, 2026-12-04): product_check's reverse simulator ignores the scan edge (r168 B1: the simulator lagging the pass the driver runs)
#
# Witness: tests/core/ (product_check.c's reverse lines on the chain-bearing
# cases `(?<=ab)\d{4,8}c`, `(?<=ab)c+\d{4}`, `(?<!ab)c+\d{4}`, `(?<=ab{3})b*`).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4004
SAB_ID="S4004-rev-sim-ignores-edge"
SAB_FILE="tests/core/product_check.c"
SAB_SUITES="core"
SAB_DESC='rev_start_from steps tr only though the reverse machine carries scan edges (the arm disabled)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4004."
SAB_REACH_POP='tests/core/product_check.c|"[(][?]<!ab[)]c[+][\\][\\]d[{]4[}]"|1'
SAB_COUNT=1
SAB_BEFORE='        if (pos > floor && pcrec_scan_has(h, d->clsmap[s[pos - 1]])) {'
SAB_AFTER='        if (false && pos > floor && pcrec_scan_has(h, d->clsmap[s[pos - 1]])) {   /* SABOTAGE S4004 */'
