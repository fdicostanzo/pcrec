# S5352 -- review r342, 2026-12-24. an empty header name is written as #include "" (K252).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5352
SAB_ID="S5352-empty-header-name"
SAB_FILE="src/core/compile.c"
SAB_SUITES="core"
SAB_DESC='an empty header name is written as #include "" (K252)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5352."
SAB_REACH_POP='tests/core/features_opt_check.c|opt\.header_name = NAMES|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (!name || (*name && !strpbrk(name, "\"\n\r"))) return true;'
SAB_AFTER='    if (!name || !strpbrk(name, "\"\n\r")) return true;   /* SABOTAGE S5352 */'
