# S3925 -- [CHECKERS] r163 R-6/R-7 (lane u2c2fix2, 2026-12-04): the `facts-arms` row unwinds nothing: a forced ask that fails mid derivation leaves `PatFacts.arms_seen` at the derivation's partial value.
#
# Witness: tests/core/scope_check.c's frame drill (7b) (core). No reader of the
# top-level value exists today (every derivation zeroes it at entry).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3925
SAB_ID="S3925-facts-arms-row-dropped"
SAB_FILE="src/core/frame.c"
SAB_SUITES="core"
SAB_DESC='the facts-arms row'\''s unwind restores nothing'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3925."
SAB_REACH_POP="tests/core/scope_check.c|restores the facts' arms_seen|1"
SAB_COUNT=1
SAB_BEFORE='    if (cx->job) cx->job->pf.arms_seen = (unsigned)m.a;
'
SAB_AFTER='    (void)cx; (void)m; /* SABOTAGE S3925 */
'
