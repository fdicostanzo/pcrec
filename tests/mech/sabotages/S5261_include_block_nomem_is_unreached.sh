# S5261 -- lane oom2fix, 2026-12-23. review r318 F1, K226 class: `--include-block` out of memory says that the fragment is not a file the entry's include lines reach.
# Witness: tests/core/cli_alloc_check.py, through tests/resource Section 2b.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5261
SAB_ID="S5261-include-block-nomem-is-unreached"
SAB_FILE="cli/main.c"
SAB_SUITES="resource"
SAB_DESC='a path --include-block could not resolve for want of memory is reported as a file that is not included'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5261."
SAB_REACH_POP='tests/core/cli_alloc_check.py|"--include-block: out of memory"|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (there.is == KS_NOT_KNOWN)
            cli_err("--include-block: %s finding'
SAB_AFTER='        if (there.is == KS_NOT_KNOWN && !frag && real)   /* SABOTAGE S5261 */
            cli_err("--include-block: %s finding'
