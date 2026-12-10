# S3993 -- [CHECKERS] U2e-2 R3 (lane u2e2b1, 2026-12-04): the valued measures row dropped
#
# Witness: tests/core/ (harness_levers_check.py, run by run_core_tests.sh).
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S3993
SAB_ID="S3993-lever-measures-row-dropped"
SAB_FILE="src/core/harness_levers.def"
SAB_SUITES="core"
SAB_DESC='the valued `measures=` row dropped from harness_levers.def (the structural check)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S3993."
SAB_REACH_POP='tests/core/run_core_tests.sh|harness_levers_check[.]py|1'
SAB_COUNT=1
SAB_BEFORE='PCREC_LEVER(MEASURES,     VALUE, "measures=",    measures,     lever_parse_measures)'
SAB_AFTER='/* SABOTAGE S3993: the measures row dropped */'
