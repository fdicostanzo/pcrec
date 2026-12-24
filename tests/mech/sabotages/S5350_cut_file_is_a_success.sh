# S5350 -- review r342, 2026-12-24. a write that fails ends the copy and is taken for a whole file (K253, the file side).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5350
SAB_ID="S5350-cut-file-is-a-success"
SAB_FILE="cli/main.c"
SAB_SUITES="cli"
SAB_DESC='a write that fails ends the copy and is taken for a whole file (K253, the file side)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5350."
SAB_REACH_POP='tests/cli/run_cli_tests.sh|ulimit -f 4|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (w <= 0) { path_err(tmp, "write error"); ok = 0; }'
SAB_AFTER='        if (w <= 0) break;   /* SABOTAGE S5350 */'
