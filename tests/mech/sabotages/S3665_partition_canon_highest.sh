# S3665 -- [DFA-MIN-FAST] B1, design row S-c (lane minbuild, 2026-12-01;
# docs/design/dfa_engine/min_fast.md §"Sabotage rows"): pcrec_partition_canon ranks blocks
# by their HIGHEST element instead of their lowest (contract (e)).
#
# Not an emitted-byte net: minimize.c's kept rebuild re-ranks by lowest member
# (`seq`), so no byte moves (r128 READINESS-5). Net: partition_check drill (i),
# which asserts lowest-element numbering on literals (three, one separating
# lowest from first-stored and highest), and drill (ii), whose
# reference numbers its classes by lowest member (core).
SAB_ID="S3665-partition-canon-highest"
SAB_FILE="src/ir/partition.c"
SAB_SUITES="core"
SAB_DESC="pcrec_partition_canon ranks blocks by highest element: partition_check's literal canon drill and its pair-table comparison see the numbering change"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3665."
SAB_REACH_POP="tests/core/partition_check.c|canon renumbers a block|1
tests/core/partition_check.c|if \\(!run_one\\(a, n, L, tr, init, ninit, lmap, nlabel, 1\\)\\) bad_n\\+\\+;|1"
SAB_COUNT=1
SAB_BEFORE='            if (p->elem[i] < lo) lo = p->elem[i];'
SAB_AFTER='            if (p->elem[i] > lo) lo = p->elem[i];   /* SABOTAGE S3665: highest element */'
