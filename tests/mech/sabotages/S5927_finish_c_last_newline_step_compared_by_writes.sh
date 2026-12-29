# S5927 ([ENG-TDFA] step T2, lane tagt2fix, 2026-12-29; review r418) -- The step over the last newline is told from another newline's by its writes alone.
# Meant for `(?:a$\n(b)?|a\n(b)?c)` (tests/captures/finish_pops.py, or the check the suite word names).
SAB_ID="S5927-finish-c-last-newline-step-compared-by-writes"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="moving"
SAB_DESC=$'the step over the last newline is told from another newline\'s by its writes alone'
SAB_DOC_FIGURE="docs/dev/lanes/tagt2fix_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S5927"
SAB_REACH=$'"$PCREC" --engine=dfa --features all -p rx -o - --pattern $\'(?:a$\\\\n(b)?|a\\\\n(b)?c)\' | grep -F $\'__groups(const\' >/dev/null && echo REACH-FINISH-C'
SAB_REACH_EXPECT="REACH-FINISH-C"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'(t->tr[d->ncls] != t->tr[nl] ||\n                      pcrec_dfa_step_op(t, d->ncls) != pcrec_dfa_step_op(t, nl));'
SAB_AFTER=$'(pcrec_dfa_step_op(t, d->ncls) != pcrec_dfa_step_op(t, nl));   /* SABOTAGE S5927 */'
