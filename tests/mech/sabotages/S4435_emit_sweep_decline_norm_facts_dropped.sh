# S4435 -- [CHECKERS] U3 step 3 (lane u3s3, 2026-12-08; D206; checkers.md U3, Plants): emit_sweep's decline normalizer without its facts rows: stream 6 reddens on every declared decline (r194 F1)
#
# Witness: scripts/tests/emit_sweep.py.test's decline-normalizer block and the pins' facts comparison go red.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S4435
SAB_ID="S4435-emit-sweep-decline-norm-facts-dropped"
SAB_FILE="scripts/emit_sweep.py"
SAB_SUITES="emitsweep declinepins"
SAB_DESC='emit_sweep'"'"'s decline normalizer without its facts rows: stream 6 reddens on every declared decline (r194 F1) (U3 step 3)'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4435."
SAB_REACH_POP='scripts/tests/emit_sweep.py.test|decline normalizer|1'
SAB_COUNT=1
SAB_BEFORE='    ("facts", re.compile(rb'"'"'^[a-z0-9]+\t[A-Za-z0-9_]+_ENGINE_SEL\t.*\n'"'"', re.M)),'
SAB_AFTER='    ("facts-planted", re.compile(rb'"'"'^[a-z0-9]+\t[A-Za-z0-9_]+_ENGINE_SEL\t.*\n'"'"', re.M)),'
SAB_FILE2="scripts/emit_sweep.py"
SAB_COUNT2=1
SAB_BEFORE2='    ("facts", re.compile(rb'"'"'^[a-z0-9]+\t[A-Za-z0-9_]+_ENGINE_WHY\t.*\n'"'"', re.M)),'
SAB_AFTER2='    ("facts-planted", re.compile(rb'"'"'^[a-z0-9]+\t[A-Za-z0-9_]+_ENGINE_WHY\t.*\n'"'"', re.M)),'
