# S3663 -- [DFA-MIN-FAST] B1/B2, design row S-a (lane minbuild, 2026-12-01;
# docs/design/dfa_engine/min_fast.md §"Sabotage rows"): pcrec_refine_coarsest starts the
# cords as ONE cord [0, m) instead of one per nonempty label.
#
# With mark idempotent (contract (c)) the repeated tails inside that cord are
# absorbed, so the result UNDER-REFINES: states whose per-label targets differ
# merge. Net: partition_check drill (ii) (pair-table mismatch, core).
#
# The corpus (harness) arm was DROPPED at B2 (measured 2026-12-01, f71a722a0):
# it does see the plant (6228 failing cases), but the under-refined DFAs emit
# C that trips -Werror=maybe-uninitialized in the harness's generated-code
# compile, and mech scores an undeclared compile failure as ANOMALY. The core
# arm is the row's designed witness; the corpus count is recorded here only.
# RE-MEASURED in lane minfix (r139 CHECKS-1, 2026-12-01, tree 601ee8a82): the
# reason DOES reproduce on the unscoped corpus arm (this row with SAB_SUITES set
# to "core harness"). Exact command:
#   bash tests/mech/run_sabotage_matrix.sh S3663
# -> corpus:6228fail/110842pass, ANOMALY "gen.c:504:45: error: 'window' may be
# used uninitialized [-Werror=maybe-uninitialized]" (the pattern's gen.c was in
# the harness's deleted temp dir). The review's scoped run (tests/revend, 146
# failing, 0 compile errors) shows the trip is shape-specific, so a scoped arm
# (SAB_HARNESS_TARGET) is possible but needs a target that avoids the shape.
SAB_ID="S3663-refine-labels-ignored"
SAB_FILE="src/ir/partition.c"
SAB_SUITES="core"
SAB_DESC="pcrec_refine_coarsest leaves the cord partition as one block over all transitions (labels ignored): minimization under-refines and merges states with different targets; partition_check's pair-table drill sees it"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3663."
SAB_REACH_POP="tests/core/partition_check.c|run_one\\(a, n, L, tr, init, ninit, lmap, nlabel, 1\\)|1"
SAB_COUNT=1
SAB_BEFORE='    group_by_key(&C, in->label, in->nlabel, ckey);'
SAB_AFTER='    /* SABOTAGE S3663: one cord over every label */'
