# S3664 -- [DFA-MIN-FAST] B2, design row S-b (lane minbuild, 2026-12-01;
# docs/design/min_fast.md §"Sabotage rows"): pcrec_partition_split gives the
# new block index to the MARKED part regardless of size, so the refinement
# processes the LARGER half of a split.
#
# Still correct (no answer moves), but quadratic on chains: this row is the
# REACH PROOF of tests/resource Section 1d's minimization witnesses
# ([MECH-REACH]) — a witness that stopped reaching minimization would pass
# forever without it. Measured on the dev box: the planted compiler takes
# 14-17 s of CPU on the witnesses against their 1 s bound (lane minbuild's
# report). RUN SOLO: under mech a load-guard INCONCLUSIVE does not count as
# a failure, so a contended box scores it not-DETECTED.
SAB_ID="S3664-partition-larger-half"
SAB_FILE="src/ir/partition.c"
SAB_SUITES="resource"
SAB_DESC="pcrec_partition_split always gives the new index to the marked part, so Valmari's smaller-half rule is lost and minimization goes quadratic on chains; tests/resource Section 1d's 1 s CPU witnesses see it"
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3664."
SAB_REACH_POP="tests/resource/run_resource_tests.sh|^minfast_case '|2"
SAB_COUNT=1
SAB_BEFORE='        if (p->nmark[s] <= p->past[s] - j) {'
SAB_AFTER='        if (1) {   /* SABOTAGE S3664: the marked part takes the new index whatever its size */'
