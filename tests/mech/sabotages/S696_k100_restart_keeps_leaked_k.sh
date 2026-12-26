# S696 — [K100] A RESTARTING ROW NO LONGER RESTORES THE CALLER'S K
# (tests/codegen/run_size_term.sh §10).
#
# A row whose `sets.restart` cell is set (`prefilter-collapse`,
# `drop-prefilter`) restarts the size term: the artifact the ladder chose K
# for no longer exists. Its routine in `compile_driver` puts back
# `defo.unroll_k`, which the ladder's trials and FINAL attempt overwrote
# (K100). This plant drops that write, so the restarted default attempt runs
# at the leaked K, its term reads `option` and the ladder never runs again:
# K100 as filed. At the shipped limits no corpus pattern reaches it
# (population 0); §10's lowsize reference compiler does. Since K207's late
# ladder a refusal it causes is rescued, so what is left to see is the stamp:
# `(?>a){3,30}?cccc` ships `_UNROLL_K_WHY "option"` with no --unroll given.
SAB_ID="S696-k100-restart-keeps-leaked-k"
SAB_FILE="src/core/compile.c"
SAB_SUITES="sizeterm"
SAB_DESC="a restarting fallback row resets the size term's phase and record but not defo.unroll_k, so the restarted default attempt runs at the K the ladder wrote and never re-runs the ladder -- K100 undone; the lowsize witness ships UNROLL_K_WHY 'option' with no --unroll"
SAB_DOC_FIGURE="tests/codegen/run_size_term.sh §10 fails one check (the restarted term did not run its ladder: 'option'). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S696."
SAB_COUNT=1
SAB_BEFORE='                defo.unroll_k = user_unroll_k;'
SAB_AFTER='                (void)user_unroll_k;   /* SABOTAGE S696: the restart keeps the leaked K */'
