# S5351 -- review r342, 2026-12-24. the refusal of an include line whose real path cannot be learned does not name the line (K256).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5351
SAB_ID="S5351-include-realpath-unnamed"
SAB_FILE="src/parse/rxt_source.c"
SAB_SUITES="cli"
SAB_DESC='the refusal of an include line whose real path cannot be learned does not name the line (K256)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5351."
SAB_REACH_POP='tests/cli/run_cli_tests.sh|K256 an include line whose real path|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='                const char *rp = rxt_realpath(&src->arena, &here, cand);'
SAB_AFTER='                const char *rp = rxt_realpath(&src->arena, NULL, cand);   /* SABOTAGE S5351 */'
