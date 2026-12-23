#!/usr/bin/env bash
# S5072 (lane stackfix, found by r304 UNROLL-1) -- the allocation of an attempt's Job fails and the caller reads 'invalid arguments'; tests/resource Section 2b (alloc_check, every witness)
SAB_ID='S5072-job_allocation_reads_invalid_arguments'
SAB_FILE='src/core/compile.c'
SAB_SUITES='resource'
SAB_REACH_POP='tests/core/alloc_check.c|_exit\(7\);|1'
SAB_DESC='the allocation of an attempt'"'"'s Job fails and the caller reads '"'"'invalid arguments'"'"'; tests/resource Section 2b (alloc_check, every witness)'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5072.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            const bool nomem = !cx.job;'
SAB_AFTER='            const bool nomem = false;   /* SABOTAGE S5072 */'
