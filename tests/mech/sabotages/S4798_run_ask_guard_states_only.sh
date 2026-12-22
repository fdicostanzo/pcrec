#!/usr/bin/env bash
# S4798 (lane lookrm, 2026-12-22; look_locate.md "RM") -- THE GUARD ASKS FOR STATES ONLY, not for "states or
# marked final". A finished machine can have none (`^\B\b` matches nothing), so the compile of such a pattern
# is refused with an internal error. Detector: tests/codegen/run_dfa_stamps.sh, the empty-engine manifest.
SAB_ID="S4798-run-ask-guard-states-only"
SAB_FILE="src/facts/facts.c"
SAB_SUITES="dfastamps"
SAB_DESC='the run choice refuses every attempt whose forward machine has no states, the finished empty machine included'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/lookrm_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4798."
SAB_REACH_POP='tests/codegen/run_dfa_stamps.sh|[\\]B[\\]b|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        (pcrec_job_has_forward_scan(j) && j->dfa.n <= 0 && !j->machines_final))'
SAB_AFTER='        (pcrec_job_has_forward_scan(j) && j->dfa.n <= 0))   /* SABOTAGE S4798 */'
