# S5337 -- lane readfix, 2026-12-24. K253: output that could not be written is exit 0.
# Witness: tests/cli/stdout_full_check.py, through tests/cli/run_cli_tests.sh.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5337
SAB_ID="S5337-cut-output-is-a-success"
SAB_FILE="cli/main.c"
SAB_SUITES="cli"
SAB_DESC='the exit code does not look at what became of stdout'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5337."
SAB_REACH_POP='tests/cli/run_cli_tests.sh|stdout_full_check\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (fflush(stdout) == 0 && !ferror(stdout)) return rc;'
SAB_AFTER='    if (1) return rc;   /* SABOTAGE S5337 */'
