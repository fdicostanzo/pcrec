# S5288 -- lane notknownfix, 2026-12-23. review r324 F3: a measurement set whose read fails after a good open is judged by the bytes that came.
# Witness: tests/cli/run_cli_tests.sh, the K234 block.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5288
SAB_ID="S5288-measures-read-error-is-content"
SAB_FILE="src/core/ks_measures.c"
SAB_SUITES="cli"
SAB_DESC='a failed read of a measurement set is not asked for, and the set is refused for its content'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5288."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        why = ferror(f) ? pcrec_ks_there(false).why : 0;'
SAB_AFTER='        why = 0;   /* SABOTAGE S5288 */'
