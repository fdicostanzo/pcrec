# S3798 -- [GRAPH-FORM] U2b r153 (lane gfu2bfix, 2026-12-03): subset_charge returns overflow on K7 for a MANDATORY machine too, instead of refusing at the charge (r153 CHARGE-UNTESTED, the mandatory half): the build runs on past the budget.
#
# Witness: tests/core/product_check.c (core), the checker product against
# libpcre2 below any emitter. Drilled on a scratch copy of the lane's tree
# (lane gfu2bfix, 2026-12-03): the k = 26 decline row red (out of memory under the check's ulimit); 1 line.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3798
SAB_ID="S3798-mandatory-no-refuse"
SAB_FILE="src/ir/dfa.c"
SAB_SUITES="core"
SAB_DESC='subset_charge reports K7 overflow to every caller without refusing a mandatory machine: the mid-closure sites discard the answer, so a mandatory build grows past K7 until the allocator fails'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3798."
SAB_REACH_POP="tests/core/product_check.c|\(\?:\(\?=a\{25\}b\)\|\)|1"
SAB_COUNT=1
SAB_BEFORE='        if (d->optional) return true;
        pcrec_build_trace_refused(cx);'
SAB_AFTER='        return true; /* SABOTAGE S3798 */
        pcrec_build_trace_refused(cx);'
