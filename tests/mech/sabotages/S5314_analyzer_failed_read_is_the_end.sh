# S5314 -- lane inputfix, 2026-12-24. K239: a read of the analyzer's input that fails is taken for the end of the file.
# Witness: tests/core/file_calls_check.py, through tests/core/run_core_tests.sh; tests/findings/run_analyzer_tests.py (K239) sees the wrong bundle, and no matrix arm runs it.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5314
SAB_ID="S5314-analyzer-failed-read-is-the-end"
SAB_FILE="analyze/count.c"
SAB_SUITES="core"
SAB_DESC='pcrec-analyze counts what came before a failed read and prints a whole bundle, exit 0'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5314."
SAB_REACH_POP='tests/core/run_core_tests.sh|file_calls_check\.py|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    const int why = ferror(f) ? errno : 0;'
SAB_AFTER='    const int why = 0;   /* SABOTAGE S5314 */'
