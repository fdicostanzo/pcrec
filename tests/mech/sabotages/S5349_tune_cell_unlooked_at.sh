# S5349 -- [K244] a position outside TUNE_RETURN gets a cell value that no position of the list takes.
SAB_ID="S5349-tune-cell-unlooked-at"
SAB_FILE="src/core/tune.c"
SAB_SUITES="core"
SAB_DESC='the dial changes and nobody asks whether the list still covers it'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5349."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='.token = "speed", .size_term_bar = 0,
      .size_term_threshold = 0,'
SAB_AFTER='.token = "speed", .size_term_bar = 0,
      .size_term_threshold = 60000,   /* SABOTAGE S5349 */'
