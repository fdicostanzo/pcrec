#!/usr/bin/env bash
# S5065 (lane stackfix, review r304 UNROLL-1) -- an allocation that fails in the probe attempt is answered by the probe's landing, as a pattern too large; tests/resource Section 2b (alloc_check W9)
SAB_ID='S5065-probe_answers_allocation_failure'
SAB_FILE='src/core/compile.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/core/alloc_check.c|"W9 \(the probe at K=1\)"|1'
SAB_DESC='an allocation that fails in the probe attempt is answered by the probe'"'"'s landing, as a pattern too large; tests/resource Section 2b (alloc_check W9)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5065.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (labels & FIT_L_BROKEN) {'
SAB_AFTER='            if ((labels & FIT_L_BROKEN) && st_phase != ST_PROBE) {   /* SABOTAGE S5065 */'
