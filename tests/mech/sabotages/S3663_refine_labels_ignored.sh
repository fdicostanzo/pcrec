# S3663 -- [DFA-MIN-FAST] B1/B2, design row S-a (lane minbuild, 2026-12-01;
# docs/design/min_fast.md §"Sabotage rows"): pcrec_refine_coarsest starts the
# cords as ONE cord [0, m) instead of one per nonempty label.
#
# With mark idempotent (contract (c)) the repeated tails inside that cord are
# absorbed, so the result UNDER-REFINES: states whose per-label targets differ
# merge. Nets: partition_check drill (ii) (pair-table mismatch, core) and, once
# minimization runs on the primitive (B2), the corpus answers (harness).
SAB_ID="S3663-refine-labels-ignored"
SAB_FILE="src/ir/partition.c"
SAB_SUITES="core harness"
SAB_DESC="pcrec_refine_coarsest leaves the cord partition as one block over all transitions (labels ignored): minimization under-refines and merges states with different targets; partition_check's pair-table drill and the corpus answers see it"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3663."
SAB_REACH_POP="tests/core/partition_check.c|run_one\\(a, n, L, tr, init, ninit, lmap, nlabel, 1\\)|1"
SAB_COUNT=1
SAB_BEFORE='    group_by_key(&C, in->label, in->nlabel, ckey);'
SAB_AFTER='    /* SABOTAGE S3663: one cord over every label */'
