#!/usr/bin/env bash
# S4910 (lane ledgerbuild, 2026-12-22, K196) -- every save list is built although their total is past the size stop.
#
# WHAT IT BREAKS. The memory of a call chain grows with the square of its length before it is refused.
#
# WHERE IT IS SEEN. tests/thread/run_compile_stack.sh, the MEMORY arm, "a chain of 1000 calls".
SAB_ID="S4910-save-lists-built-past-the-stop"
SAB_FILE="src/gen/emit_vm.c"
SAB_SUITES="compilestack"
SAB_DESC='every save list is built although their total is past the size stop'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4910."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            if (count_only) { restores += (unsigned long long)n; continue; }'
SAB_AFTER='            /* SABOTAGE S4910 */'
