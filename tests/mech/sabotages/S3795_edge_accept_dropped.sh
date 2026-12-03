# S3795 -- [GRAPH-FORM] U2b r153 (lane gfu2bfix, 2026-12-03): make_state never fills the reverse EDGE ACCEPT column (r153 REV-EDGE, graph_form.md §3.4): a reverse product state whose pending negative lookbehind discharges at subject position 0 reads its plain accept there.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): 6 lines red ((?<!ab)c, (?<!ab)b+, (?<=bb)|(?<!ab)a, (?<!ab)b(?!cb), ... reverse).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3795
SAB_ID="S3795-edge-accept-dropped"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='make_state leaves every view'\''s EDGE ACCEPT 0: at subject position 0 a reverse product machine reads its plain (accept, adist), so a pending negative lookbehind that discharges at the left edge never accepts'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3795."
SAB_REACH_POP="tests/core/product_check.c|\(\?<!ab\)c\\\\\\\\z|1"
SAB_COUNT=1
SAB_BEFORE='            vw[v][u].edge   = prod && m->edge && u == UPC_PLAIN'
SAB_AFTER='            vw[v][u].edge   = 0 && u == UPC_PLAIN /* SABOTAGE S3795 */'
