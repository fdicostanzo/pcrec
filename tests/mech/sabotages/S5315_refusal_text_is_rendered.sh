# S5315 -- lane inputfix, 2026-12-24. K240: the pass that puts the prefix into the compiler's own text runs over a refusal's, whose arguments are the caller's.
# Witness: tests/cli/run_cli_tests.sh, the K240 rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5315
SAB_ID="S5315-refusal-text-is-rendered"
SAB_FILE="src/core/compile.c"
SAB_SUITES="cli"
SAB_DESC='a path or name of the caller that holds the prefix placeholder is rewritten in the refusal'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5315."
SAB_REACH_POP='tests/cli/run_cli_tests.sh|\(ph_says |2'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (cx->user_prefix && cx->cause == PCREC_CAUSE_INTERNAL)'
SAB_AFTER='        if (cx->user_prefix)   /* SABOTAGE S5315 */'
