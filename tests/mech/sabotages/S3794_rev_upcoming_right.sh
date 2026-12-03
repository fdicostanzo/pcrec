# S3794 -- [GRAPH-FORM] U2b r153 (lane gfu2bfix, 2026-12-03): the reverse machine reads its upcoming side as the RIGHT (r153 REV-EDGE, the defect U2b shipped): pending upcoming obligations resolve at the reverse scan's start, not at subject position 0.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): (?<=ab)\z reverse red (every positive subject); 1 line.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3794
SAB_ID="S3794-rev-upcoming-right"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='sides_of sets up_abs from the right edge in both directions: a reverse machine resolves its pending lookbehind obligations at its own start (pos == n) instead of at subject position 0, so (?<=ab)\z never matches in reverse'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3794."
SAB_REACH_POP="tests/core/product_check.c|\(\?<=ab\)\\\\\\\\z|1"
SAB_COUNT=1
SAB_BEFORE='    sd.up_abs    = m->reverse ? sd.left_abs : sd.right_abs;'
SAB_AFTER='    sd.up_abs    = sd.right_abs; /* SABOTAGE S3794 */'
