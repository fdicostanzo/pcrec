#!/usr/bin/env bash
# S4799 (lane lookrm, 2026-12-22; look_locate.md "RM") -- `req_restored` IS DROPPED: the walk no longer runs
# inside the run's own derivation, so the choice lists the arms from the record; here it does not. A listing
# defect alone. Detector: tests/codegen/run_facts_checks.sh, the `harness:<arm>` tokens of req_whole_run.
SAB_ID="S4799-run-choice-drops-restored"
SAB_FILE="src/facts/facts.c"
SAB_SUITES="facts"
SAB_DESC='the run choice does not list the walk restored arms as its own, so its row loses the harness:<arm> token'
SAB_DOC_FIGURE="Validated by plant at landing (docs/dev/lanes/lookrm_report.md); read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4799."
SAB_REACH_POP='tests/codegen/run_facts_checks.sh|harness:zero|1'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    pf->arms_seen |= pf_walk_arms_of(pf->req_restored, PF_REQ_WHOLE_RUN);'
SAB_AFTER='    (void)pf_walk_arms_of;   /* SABOTAGE S4799 */'
