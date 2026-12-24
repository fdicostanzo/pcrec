# S5335 -- lane readfix, 2026-12-24. K251: an edge with a pin and no digest passes.
# Witness: tests/code/run_code_tests.sh, the K251 row on /proc/version (Linux).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5335
SAB_ID="S5335-pin-without-a-digest-passes"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="code"
SAB_DESC='a pinned line whose file could not be read whole passes the check'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5335."
SAB_REACH_POP='tests/code/run_code_tests.sh|refuse "K251 a pin on a file that could not be read whole|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (!e->pin || (e->digest && !strcasecmp(e->pin, e->digest))) continue;'
SAB_AFTER='        if (!e->pin || !e->digest || !strcasecmp(e->pin, e->digest)) continue;   /* SABOTAGE S5335 */'
